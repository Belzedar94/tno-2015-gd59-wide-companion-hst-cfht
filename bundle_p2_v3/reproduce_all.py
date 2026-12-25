"""Recomputes every number from the frozen cutouts in data/. No network, no input from outputs/.
Usage: python -B -W error::RuntimeWarning reproduce_all.py --out DIR [--workers 4]
Stages run as separate processes with one thread each, at most two of the memory-hungry 2023 stages at a time (about 1.1 GB in total with 4 workers). Every stage has its own seeds, so the order does not matter. If the computer runs out of memory because of other programs, a stage waits and is repeated (gd59/patient.py)."""
import argparse, json, os, shutil, sys, tempfile, threading, time
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gd59.env
from gd59.patient import start

NEEDED = ('cfht2015.npz', 'cfht2016.npz', 'cfht2023.npz', 'decam2018.npz', 'hst2020.npz', 'static2015.npz', 'static2016.npz', 'pred_2016.json', 'protocol_v2.json', 'ephem_v3.json', 'ephem_track.json', 'gaia_dr3.json', 'revision2_positions.json')
# The order below is the order in which free workers take the stages: first what the long chain of steps waits for
EMPTY = tuple(f'empty_{y} {i} 2' for i in (0, 1) for y in (2023, 2016))
PAIR = tuple(f'pair_{y} {i} 2' for i in (0, 1) for y in (2023, 2016))
CLOSED = tuple(f'chain {p} {s}' for p in (1, 0) for s in (1, 2))
OPEN = tuple(f'chain {p} {s}' for p in (2, 3) for s in (1, 2))
STAGES = {s: () for s in ('c2016', 'c2023', 'hst') + PAIR}
STAGES['fits'] = ('c2016', 'c2023', 'hst') + PAIR
STAGES.update({s: ('fits',) for s in CLOSED})
STAGES.update({f'last {k}': ('fits',) + CLOSED for k in ('4', '2')})
STAGES.update({s: () for s in EMPTY + ('gaia',)})
STAGES.update({s: ('fits',) for s in OPEN})
STAGES.update({f'last {k}': ('fits',) + CLOSED for k in ('1', 'nudged')})
STAGES['after'] = ('fits', 'hst') + CLOSED + OPEN
STAGES.update({s: ('fits',) for s in ('cases 0', 'cases 1', 'boot closed', 'boot line', 'weak 2018', 'weak 2015', 'weak 2016')})
STAGES.update({f'alone_2023 {i} 2': ('c2023', 'empty_2023 0 2', 'empty_2023 1 2') for i in (0, 1)})
STAGES['split_2023'] = ('c2023',)
HEAVY = {s for s in STAGES if '2023' in s}


def missing():
    """plain words for every input that is absent, empty or unreadable"""
    import numpy as np
    L = []
    for n in NEEDED:
        p = os.path.join(HERE, 'data', n)
        if not os.path.isfile(p):
            L.append(f'data/{n} is missing')
            continue
        try:
            if n.endswith('.json'):
                with open(p, encoding='utf8') as f:
                    json.load(f)
            else:
                with np.load(p) as z:
                    if 'meta' not in z.files:
                        L.append(f'data/{n} has no table of frames')
        except Exception as e:
            L.append(f'data/{n} cannot be read ({type(e).__name__})')
    return L


def run(tmp, workers, say):
    """returns the first failure as text, or None"""
    done, busy, bad = set(), {}, []
    lock = threading.Condition()

    def work(s):
        a = s.split()
        code, o, e = start([sys.executable, '-B', '-W', 'error::RuntimeWarning', os.path.join(HERE, 'stages.py'), a[0], tmp, *a[1:]], tmp)
        with lock:
            busy.pop(s)
            if code or e or o:
                bad.append(f'stage {s}: exit {code}\n{e[-1500:]}{o[-300:]}')
            else:
                done.add(s)
                say('finished', s)
            lock.notify()
    with lock:
        while len(done) < len(STAGES) and not bad:
            for s, need in STAGES.items():
                if s in done or s in busy or len(busy) >= workers or not set(need) <= done or (s in HEAVY and len(HEAVY & set(busy)) >= 2):
                    continue
                busy[s] = 1
                threading.Thread(target=work, args=(s,)).start()
            lock.wait()
        while busy:
            lock.wait()
    return bad[0] if bad else None


def main(out, workers=4, quiet=False):
    t0 = time.time()
    say = (lambda *a: None) if quiet else (lambda *a: print(f'[{time.time() - t0:5.0f} s]', *a, flush=True))
    L = missing()
    if L:
        print('Cannot start: ' + '; '.join(L), flush=True)
        return 2
    import numpy as np
    from stages import load, plain
    from gd59.join import join, write_csv, HEAD_SURVIVAL
    from gd59.verdict import verdict
    os.makedirs(out, exist_ok=True)
    tmp = tempfile.mkdtemp(dir=out)
    try:
        e = run(tmp, workers, say)
        if e:
            print(e, flush=True)
            return 1
        R, M, rows, lines = join(tmp, load)
        R = plain(R)
        V = plain(verdict(R))
        for n, q in (('results.json', R), ('VERDICT.json', V)):
            with open(os.path.join(out, n), 'w', newline='\n', encoding='utf8') as f:
                json.dump(q, f, indent=1, allow_nan=False, ensure_ascii=False)
                f.write('\n')
        np.savez_compressed(os.path.join(out, 'maps.npz'), **{k: M[k] for k in sorted(M)})
        write_csv(os.path.join(out, 'controls.csv'), rows)
        write_csv(os.path.join(out, 'survival.csv'), lines, HEAD_SURVIVAL)
    finally:
        shutil.rmtree(tmp)
    if not quiet:
        for c in V['claims']:
            print('claim', c['number'], c['class'].encode('ascii', 'replace').decode(), '|', c['claim'])
        for k, g in V['gates'].items():
            print('   ', 'pass' if g['pass'] else 'open' if 'needed_for' in g else 'FAIL', k)
        say('done')
    return 0


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--out', required=True)
    a.add_argument('--workers', type=int, default=4)
    a = a.parse_args()
    sys.exit(main(os.path.abspath(a.out), a.workers))
