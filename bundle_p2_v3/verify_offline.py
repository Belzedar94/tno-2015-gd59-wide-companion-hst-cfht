"""Offline check of this folder. It stops at the first stage that fails.
1 inputs, hashes and the test of a single two-body step; 2 the sealed products against each other; 3 a complete new run from the raw cutouts, network blocked, compared byte by byte; 4 planted faults in the data, which must fail named tests; 5 false products, resealed, which must be rejected.
Usage: python -B -W error::RuntimeWarning verify_offline.py [--digest SHA256 of SHA256SUMS.txt] [--workers 4]
Exit 0: all checks passed. 1: a check failed. 2: cannot start or go on (missing input, other versions, a processor that rounds in another way, or no free memory). There is no weaker mode."""
import argparse, hashlib, io, json, os, re, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gd59.env
from gd59.patient import start
LIST = 'SHA256SUMS.txt'
TEXTS = ('README.md', 'REPORT.md', 'RED_TEAM_AUDIT.md', 'R3_CHANGES_VS_ASTRA_R2.md')
FIGS = ('fig1_stacks_and_controls.png', 'fig2_relative_path.png', 'fig3_matched_controls.png', 'fig4_places_2027_2028.png')
PRODUCTS = {'results.json': 'outputs/results.json', 'VERDICT.json': 'outputs/VERDICT.json', 'maps.npz': 'outputs/maps.npz', 'controls.csv': 'outputs/controls.csv', 'survival.csv': 'outputs/survival.csv', **{t: t for t in TEXTS}, **{f: 'figures/' + f for f in FIGS}}
SEALED = {**{v: k for k, v in PRODUCTS.items()}, 'VERDICT.json': 'VERDICT.json'}          # file in the bundle: file of the new run
RESULT = []


def check(name, ok, note=''):
    RESULT.append(bool(ok))
    print(('ok   ' if ok else 'FAIL ') + (name + (': ' + str(note) if note != '' else '')).encode('ascii', 'backslashreplace').decode(), flush=True)
    return bool(ok)


def end(code=None):
    if code is None:
        code = 0 if all(RESULT) else 1
    print('%d of %d checks passed. %s' % (sum(RESULT), len(RESULT), 'PASS' if code == 0 else 'NOT PASSED'), flush=True)
    return code


def data(p):
    with open(p, 'rb') as f:
        return f.read()


def sha(b):
    return hashlib.sha256(b).hexdigest()


# ---------------------------------------------------------------- 1 files
def listed(root):
    """(hashes by name, faults) of the file list"""
    L, bad = {}, []
    for i, l in enumerate(data(os.path.join(root, LIST)).decode('utf8').splitlines(), 1):
        m = re.fullmatch(r'([0-9a-f]{64})  (\S.*)', l)
        if not m:
            bad.append(f'line {i} of {LIST} cannot be read')
            continue
        n = m[2]
        if n in L:
            bad.append(n + ' is listed twice')
        if n == LIST or os.path.isabs(n) or '\\' in n or ':' in n or '..' in n.split('/'):
            bad.append(n + ' is not an allowed name')
        L[n] = m[1]
    return L, bad


def on_disk(root):
    return sorted(os.path.relpath(os.path.join(d, f), root).replace(os.sep, '/') for d, _, fs in os.walk(root) for f in fs)


def absent(root, L, need=()):
    return [n + ' is missing' for n in sorted(set(L) | set(need)) if not os.path.isfile(os.path.join(root, n))]


def changed(root, L):
    return [n + ' has another hash' for n, h in L.items() if os.path.isfile(os.path.join(root, n)) and sha(data(os.path.join(root, n))) != h] + [n + ' is not in the list' for n in on_disk(root) if n not in L and n != LIST]


def seal(root):
    b = ''.join(f'{sha(data(os.path.join(root, n)))}  {n}\n' for n in on_disk(root) if n != LIST).encode('utf8')
    with open(os.path.join(root, LIST), 'wb') as f:
        f.write(b)
    return sha(b)


# ---------------------------------------------------------------- 2 and 3 products
def strict(b):
    """JSON without NaN, without infinities and without a key given twice"""
    def pairs(p):
        if len({k for k, _ in p}) != len(p):
            raise ValueError('a key appears twice')
        return dict(p)

    def no(c):
        raise ValueError('number that is not finite')
    return json.loads(b.decode('utf8'), object_pairs_hook=pairs, parse_constant=no)


def differ(a, b, path=''):
    """list of places where two result trees differ in any digit, type, name or length"""
    if type(a) is not type(b):
        return [path + ' has another type']
    if isinstance(a, dict):
        if list(a) != list(b):
            return [path + ' has other keys']
        return [x for k in a for x in differ(a[k], b[k], path + '/' + k)]
    if isinstance(a, list):
        if len(a) != len(b):
            return [path + ' has another length']
        return [x for i, (p, q) in enumerate(zip(a, b)) for x in differ(p, q, f'{path}[{i}]')]
    return [] if a == b else [f'{path} is {a!r}, new run {b!r}']


def arrays(b):
    """maps.npz as a dict; anything that is not a clean archive of plain arrays raises ValueError"""
    import numpy as np
    if len(b) < 100000 or b[:2] != b'PK':
        raise ValueError('not an archive of arrays (%d bytes)' % len(b))
    try:
        with np.load(io.BytesIO(b), allow_pickle=False) as z:
            if z.zip.testzip() or len(set(z.files)) != len(z.files):
                raise ValueError('damaged archive')
            return {k: z[k] for k in z.files}
    except ValueError:
        raise
    except Exception as e:
        raise ValueError('cannot be read: ' + type(e).__name__)


SHAPES = {'z_2016': (121, 121), 'z_2023': (121, 121), 'static_2016': (121, 121), 'sky_2023': (121, 121), 'hst_target': (201, 201), 'hst_sky': (201, 201), 'hst_detector': (201, 201), 'hst_cd': (2, 2), 'null_sn_2016': (300,), 'null_sn_2023': (300,), 'null_eligible_2016': (300,), 'null_eligible_2023': (300,), 'pair_error_2016': (300, 2), 'pair_error_2023': (300, 2),
          'late_mass_prior': (2, 2, 1200), 'late_flat_log_mass': (2, 2, 1200), 'late_open': (2, 2, 1200), 'late_open_flat': (2, 2, 1200), 'states_mass_prior': (7, 200), 'states_flat_log_mass': (7, 200), 'states_open': (7, 200), 'states_open_flat': (7, 200), 'track_mjd': (259,), 'track_best_closed': (2, 259), 'track_line': (2, 259), 'track_open_1': (2, 259), 'tracks_mass_prior': (2, 259, 25), 'tracks_flat_log_mass': (2, 259, 25), 'tracks_open': (2, 259, 25)}


def shape_faults(M):
    import numpy as np
    if set(M) != set(SHAPES):
        return ['other arrays than expected: ' + ', '.join(sorted(set(M) ^ set(SHAPES)))]
    L = [f'{k} has shape {M[k].shape}' for k, s in SHAPES.items() if M[k].shape != s]
    L += [f'{k} has type {v.dtype}' for k, v in M.items() if v.dtype != (bool if 'eligible' in k else np.float64 if k in ('hst_cd', 'track_mjd') else np.float32)]
    for k, v in M.items():
        g = np.isfinite(v)
        if not (g.all() or (k in ('z_2016', 'z_2023', 'static_2016', 'sky_2023', 'hst_target', 'hst_sky', 'hst_detector') and g.mean() > .5)) or not np.ptp(v[g].astype(float)) > 0:
            L.append(k + ' has values that are not finite, or only one value')
    return L


def against(root, new):
    """every product of a folder against the new run: list of faults, each beginning with the name of the file"""
    import numpy as np
    L = []
    for n, m in SEALED.items():
        p = os.path.join(root, n)
        if not os.path.isfile(p):
            L.append(n + ': missing')
            continue
        a, b = data(p), data(os.path.join(new, m))
        if a == b:
            continue
        if m.endswith('.json'):
            try:
                d = differ(strict(a), strict(b))
            except ValueError as e:
                d = [str(e)]
            L.append(n + ': ' + (d[0] if d else 'same numbers, other bytes'))
        elif m == 'maps.npz':
            try:
                A, B = arrays(a), arrays(b)
                d = shape_faults(A) or [k + ' has other values' for k in B if not np.array_equal(A[k], B[k], equal_nan=A[k].dtype != bool)]
            except ValueError as e:
                d = [str(e)]
            L.append(n + ': ' + (d[0] if d else 'same arrays, other bytes'))
        else:
            L.append(n + ': other text than the new run' if not m.endswith('.png') else n + ': other image than the new run')
    return L


def child(script, *a):
    """a presentation script in its own process, so that its memory is given back"""
    code, _, e = start([sys.executable, '-B', '-W', 'error::RuntimeWarning', os.path.join(HERE, script), *a])
    return '' if code == 0 else script + ': ' + (e.strip().splitlines() or ['exit %d' % code])[-1]


def dress(out):
    """texts and figures from the numbers in out"""
    with ThreadPoolExecutor(2) as x:
        a, b = x.submit(child, 'make_report.py', '--out', out, '--to', out), x.submit(child, 'make_figures.py', '--out', out, '--fig', out)
        return a.result() or b.result()


def tests(V):
    """names of the tests that fail and must not"""
    return [k for k, g in V['gates'].items() if not g['pass'] and 'needed_for' not in g]


# ---------------------------------------------------------------- 5 false products
def forge(new):
    """(name, function that changes a folder, file that must be named). The first and the fifth are the two changes that the verifier of revision 2 accepted"""
    def text(n, f):
        def g(d):
            p = os.path.join(d, n)
            b = data(p)
            c = f(b)
            if c == b:
                raise RuntimeError('the planted change did nothing')
            with open(p, 'wb') as h:
                h.write(c)
        return g

    def numbers(f, n='outputs/results.json'):
        def g(b):
            R = json.loads(b.decode('utf8'))
            f(R)
            return (json.dumps(R, indent=1, ensure_ascii=False) + '\n').encode('utf8')
        return text(n, g)

    def put(R, path, f):
        for k in path[:-1]:
            R = R[k]
        R[path[-1]] = f(R[path[-1]])

    def first_e(step):
        def f(R):
            put(R, ('orbit', 'rows', 0, 'E'), lambda v: v + step)
            put(R, ('orbit', 'y', 0), lambda v: v + step)
            put(R, ('cfht2016', 'bins', 'Feb and Mar', 'E'), lambda v: v + step)
        return numbers(f)

    def zero(V):
        V['gates']['cfht2016_strongest_in_frozen_box']['value']['sn'] = 0.
        V['gates']['cfht2016_strongest_in_frozen_box']['pass'] = True

    def rest(d):
        """verdict and texts rebuilt from the changed numbers, so that the folder agrees with itself"""
        from gd59.verdict import verdict
        from stages import plain
        R = json.loads(data(os.path.join(d, 'outputs/results.json')).decode('utf8'))
        b = (json.dumps(plain(verdict(R)), indent=1, allow_nan=False, ensure_ascii=False) + '\n').encode('utf8')
        for n in ('VERDICT.json', 'outputs/VERDICT.json'):
            with open(os.path.join(d, n), 'wb') as f:
                f.write(b)
        import make_report
        make_report.main(os.path.join(d, 'outputs'), d)

    def all_of(*F):
        def g(d):
            for f in F:
                f(d)
        return g

    def maps(f):
        def g(b):
            import numpy as np
            M = arrays(b)
            f(M)
            o = io.BytesIO()
            np.savez_compressed(o, **M)
            return o.getvalue()
        return text('outputs/maps.npz', g)

    def digit(b):
        L = b.split(b'\n')
        c = L[1].split(b',')
        c[3] = c[3][:-1] + (b'1' if c[3][-1:] != b'1' else b'2')
        L[1] = b','.join(c)
        return b'\n'.join(L)

    def one(k, i, v):
        def f(M):
            M[k][i] = v
        return f
    empty, fake, orbit0 = text('outputs/maps.npz', lambda b: b'EMPTY'), numbers(zero, 'outputs/VERDICT.json'), text('REPORT.md', lambda b: b'orbit 0, position 0\n')
    both = lambda f: all_of(numbers(f, 'VERDICT.json'), numbers(f, 'outputs/VERDICT.json'))
    r = 'outputs/results.json'
    return [
        ('first E changed by +0.005 arcsec', first_e(.005), r),
        ('maps.npz replaced by the word EMPTY', empty, 'outputs/maps.npz'),
        ('outputs/VERDICT.json with target S/N 0 and pass', fake, 'outputs/VERDICT.json'),
        ('REPORT.md replaced by "orbit 0, position 0"', orbit0, 'REPORT.md'),
        ('the last three together', all_of(empty, fake, orbit0), ('outputs/maps.npz', 'outputs/VERDICT.json', 'REPORT.md')),
        ('first E changed by +0.005 arcsec, verdict and texts rebuilt to match', all_of(first_e(.005), rest), r),
        ('first E changed by +0.000002 arcsec', first_e(2e-6), r),
        ('first E changed by +0.7 arcsec, verdict and texts rebuilt to match', all_of(first_e(.7), rest), r),
        ('Hubble S/N in the sky stack set to 28', numbers(lambda R: put(R, ('hst2020', 'sn', 'sky'), lambda v: 28.)), r),
        ('flux ratio of 2016 set to 0.49', numbers(lambda R: put(R, ('cfht2016', 'epoch', 'ratio'), lambda v: .49)), r),
        ('chi2 of the closed orbit set to 100', numbers(lambda R: put(R, ('orbit', 'families', 'closed_mass_prior', 'chi2'), lambda v: 100.)), r),
        ('time of the Hubble position moved by 59 days', numbers(lambda R: put(R, ('orbit', 'rows', 3, 'mjd_utc'), lambda v: v + 59.)), r),
        ('empty fields as strong set to 0', numbers(lambda R: put(R, ('controls2023', 'promoted_as_strong_all', 'count'), lambda v: 0)), r),
        ('hash of an input changed', numbers(lambda R: put(R, ('inputs_sha256', 'pred_2016.json'), lambda v: '0' * 64)), r),
        ('a number replaced by text', numbers(lambda R: put(R, ('hst2020', 'E'), str)), r),
        ('a number replaced by NaN', numbers(lambda R: put(R, ('hst2020', 'E'), lambda v: float('nan'))), r),
        ('class S written into both verdict files', both(lambda V: put(V, ('claims', 0, 'class'), lambda v: v.replace('A', 'S', 1))), 'VERDICT.json'),
        ('claim 2 raised to E2 in both verdict files', both(lambda V: put(V, ('claims', 1, 'class'), lambda v: v.replace('E1', 'E2'))), 'VERDICT.json'),
        ('one map pixel changed by 0.01', maps(lambda M: one('z_2023', (60, 60), M['z_2023'][60, 60] + .01)(M)), 'outputs/maps.npz'),
        ('one map replaced by zeros', maps(lambda M: M.update(z_2016=M['z_2016'] * 0)), 'outputs/maps.npz'),
        ('one array left out', maps(lambda M: M.pop('late_open')), 'outputs/maps.npz'),
        ('one control field deleted', text('outputs/controls.csv', lambda b: b''.join(b.splitlines(True)[:50] + b.splitlines(True)[51:])), 'outputs/controls.csv'),
        ('one orbit of survival.csv changed from left to survives', text('outputs/survival.csv', lambda b: b.replace(b',left,', b',survives,', 1)), 'outputs/survival.csv'),
        ('first start state of survival.csv changed in its last digit', text('outputs/survival.csv', digit), 'outputs/survival.csv'),
        ('number of surviving orbits set to 200', numbers(lambda R: put(R, ('survival', 'mass_prior', 'runs', '1', 'survive'), lambda v: 200)), r),
        ('chi2 of the open path at 5 m/s set to the value missed in revision 3', numbers(lambda R: put(R, ('orbit', 'families', 'open', 6, 'chi2'), lambda v: 84.95685)), r),
        ('one number changed in README.md', text('README.md', lambda b: b.replace(b'2.44 arcsec', b'2.94 arcsec')), 'README.md'),
        ('one figure replaced by another', lambda d: shutil.copy(os.path.join(d, 'figures', FIGS[0]), os.path.join(d, 'figures', FIGS[1])), 'figures/' + FIGS[1]),
    ]


def self_test(new, L):
    tmp = tempfile.mkdtemp()
    try:
        base = os.path.join(tmp, 'base')
        for n, m in SEALED.items():
            os.makedirs(os.path.dirname(os.path.join(base, n)), exist_ok=True)
            shutil.copy(os.path.join(new, m), os.path.join(base, n))
        d0 = seal(base)
        check('self-test: the products of the new run pass', not against(base, new))
        for i, (t, f, n) in enumerate(forge(new)):
            d = os.path.join(tmp, str(i))
            shutil.copytree(base, d)
            f(d)
            d1 = seal(d)
            S, b = listed(d)
            fine = not b and not absent(d, S, SEALED) and not changed(d, S)                       # resealed: the hashes alone do not show it
            q = against(d, new)
            hit = [next((x for x in q if x.startswith(k + ': ')), '') for k in ((n,) if isinstance(n, str) else n)]
            check(f'self-test: {t}, resealed, rejected', fine and all(hit) and d1 != d0, '; '.join(x[:150] for x in hit))
            shutil.rmtree(d)
        d = os.path.join(tmp, 'files')
        shutil.copytree(base, d)
        S = dict(listed(d)[0], **{'data/pred_2016.json': L['data/pred_2016.json']})
        check('self-test: a missing input is named', absent(d, S) == ['data/pred_2016.json is missing'], absent(d, S)[0])
        p = os.path.join(d, 'REPORT.md')
        b = bytearray(data(p))
        b[100] ^= 1
        with open(p, 'wb') as f:
            f.write(b)
        check('self-test: one changed bit, not resealed, rejected', changed(d, listed(d)[0]) == ['REPORT.md has another hash'])
        with open(os.path.join(d, LIST), 'ab') as f:
            f.write(b'0' * 64 + b'  REPORT.md\n')
        check('self-test: a file listed twice is rejected', listed(d)[1] == ['REPORT.md is listed twice'])
    finally:
        shutil.rmtree(tmp)


# ----------------------------------------------------------------
def main(digest, workers):
    p = os.path.join(HERE, LIST)
    if not os.path.isfile(p):
        print(f'Cannot start: {LIST} is missing')
        return 2
    L, bad = listed(HERE)
    m = absent(HERE, L, list(SEALED) + ['data/platform.json'])
    if m:
        print('Cannot start: ' + '; '.join(m))
        return 2
    try:
        want = strict(data(os.path.join(HERE, 'data/platform.json')))
        from gd59.machine import here
        have = here()
    except (ImportError, ValueError) as e:
        print('Cannot start: ' + str(e))
        return 2
    if have['versions'] != want['versions']:
        print('Cannot start: this check needs ' + ', '.join(f'{k} {v}' for k, v in want['versions'].items()) + '; found ' + ', '.join(f'{k} {v}' for k, v in have['versions'].items()))
        return 2
    if have['digits_sha256'] != want['digits_sha256']:
        print('Cannot start: this processor rounds in another way than the one that sealed the numbers, so the bytes cannot agree. It needs AVX2 and FMA. No looser comparison is made; reproduce_all.py runs without this limit')
        return 2
    from reproduce_all import missing
    m = missing()
    if m:
        print('Cannot start: ' + '; '.join(m))
        return 2

    d = sha(data(p))
    if digest:
        check('digest of the file list is the one given', digest.lower() == d, d)
    else:
        print('note no --digest given: the check shows that the folder agrees with itself, not that it is the sealed one')
    c = bad + changed(HERE, L)
    check('file list', not c, '; '.join(c[:5]) or f'{len(L)} files, all hashes right, no other file')
    T = [n for n in L if n.endswith(('.md', '.py', '.json', '.txt', '.csv'))]
    dash = [n for n in T if re.search('[\u2013\u2014]', data(os.path.join(HERE, n)).decode('utf8'))]
    check('no long dash in any text file', not dash, ', '.join(dash) or f'{len(T)} files')
    net = [n for n in L if n.endswith('.py') and n != 'verify_offline.py' and not n.startswith('receipts/') and re.search(r'^\s*(import|from)\b.*\b(requests|urllib|socket|http|astroquery)\b', data(os.path.join(HERE, n)).decode('utf8'), re.M)]
    check('no network module in the measuring code', not net, ', '.join(net))
    from gd59 import faults, survive
    o, ok = survive.step_test()
    check('one two-body step of the referee keeps its energy and ends at the independent place', ok, 'energy %.8e before, %.8e after, %.1e km from the independent end; %d random orbits, largest change of energy %.1e, of angular momentum %.1e' % (o['energy_before'], o['energy_after'], o['distance_from_independent_end_km'], o.get('random_orbits', 0), o.get('largest_energy_change', 9), o.get('largest_momentum_change', 9)))
    o, ok = survive.step_test(faults.step_of_revision_3, False)
    check('planted fault: the two-body step of revision 3, test of one step fails', not ok and o['energy_after'] > 0, 'energy %.8e before, %+.8e after, %.0f km from the independent end' % (o['energy_before'], o['energy_after'], o['distance_from_independent_end_km']))
    if not all(RESULT):
        return end()

    from gd59.guard import guard
    guard(HERE, False)
    import socket
    try:
        socket.create_connection(('localhost', 9), 1)
        r = 'open'
    except OSError as e:
        r = str(e)
    check('network is blocked in this process', r == 'network blocked by the check')
    from gd59.verdict import verdict
    from stages import plain
    tmp = tempfile.mkdtemp()
    try:
        q = os.path.join(HERE, 'outputs')
        a = data(os.path.join(HERE, 'VERDICT.json'))
        check('both verdict files are the same bytes', a == data(os.path.join(q, 'VERDICT.json')))
        try:
            R, V = strict(data(os.path.join(q, 'results.json'))), strict(a)
            W = plain(verdict(R))
            check('verdict follows from the sealed numbers', V == W and not differ(V, json.loads(json.dumps(W))))
        except (ValueError, KeyError, TypeError, IndexError) as e:
            check('verdict follows from the sealed numbers', False, f'{type(e).__name__}: {e}')
        try:
            f = shape_faults(arrays(data(os.path.join(q, 'maps.npz'))))
        except ValueError as e:
            f = [str(e)]
        check('maps.npz holds the expected arrays', not f, '; '.join(f[:3]) or f'{len(SHAPES)} arrays')
        if all(RESULT):
            old = os.path.join(tmp, 'old')
            os.makedirs(old)
            for n in ('results.json', 'VERDICT.json', 'maps.npz'):
                shutil.copy(os.path.join(q, n), old)
            e = dress(old)
            f = [e] if e else [n + ' does not follow from the sealed numbers' for n in TEXTS + FIGS if data(os.path.join(old, n)) != data(os.path.join(HERE, PRODUCTS[n]))]
            check('texts and figures follow from the sealed numbers', not f, '; '.join(f[:3]) or f'{len(TEXTS)} texts, {len(FIGS)} figures')
        if not all(RESULT):
            return end()

        new = os.path.join(tmp, 'new')
        from reproduce_all import main as run
        c = run(new, workers, True)
        if not check('complete new run from the raw cutouts', c == 0) or not check('texts and figures of the new run', not (e := dress(new)), e):
            return end()
        f = against(HERE, new)
        check('the new run gives the sealed products', not f, '; '.join(f[:4]) or 'all bytes the same')
        N = strict(data(os.path.join(new, 'results.json')))
        W = plain(verdict(N))
        g = tests(W)
        check('tests recomputed from the new run', not g, ', '.join(g) or '%d pass; open_path_excluded %s, so claim 2 stays at E1' % (sum(x['pass'] for x in W['gates'].values()), 'passed' if W['gates']['open_path_excluded']['pass'] else 'is not passed'))
        if not all(RESULT):
            return end()

        with ThreadPoolExecutor(3) as x:
            P = {s: x.submit(start, [sys.executable, '-B', '-W', 'error::RuntimeWarning', os.path.join(HERE, 'stages.py'), 'fault', new, s]) for s in ('y2023', 'hubble', 'path', 'y2016')}
        for s in ('hubble', 'y2016', 'y2023', 'path'):
            code, o, e = P[s].result()
            if code:
                check('planted fault ' + s, False, (o + e)[-400:])
                continue
            for x in strict(data(os.path.join(new, f'fault_{s}.json'))):
                g = tests(plain(verdict(dict(N, **x['change']))))
                check(f"planted fault: {x['fault']}, test {x['gate']} fails", x['gate'] in g, x['seen'])
        self_test(new, L)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    for c in V['claims']:
        print('claim', c['number'], c['class'].replace('\u00b7', '/'), '|', c['claim'])
    return end()


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--digest', default='')
    a.add_argument('--workers', type=int, default=4)
    a = a.parse_args()
    try:
        c = main(a.digest.strip(), a.workers)
    except MemoryError:
        print('Stopped: the computer has no free memory. This says nothing about the numbers; run the check again later')
        c = 2
    sys.exit(c)
