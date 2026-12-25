"""One stage of the run: python -B stages.py NAME OUTDIR [part parts]. reproduce_all.py starts these as separate processes and joins the parts. Every stage reads only data/ and earlier parts, sets its own seeds and uses one thread"""
import json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gd59.env
import numpy as np


def plain(x):
    if isinstance(x, dict):
        return {str(k): plain(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [plain(v) for v in x]
    if isinstance(x, np.ndarray):
        return plain(x.tolist())
    if isinstance(x, np.generic):
        return x.item()
    return x


def save(out, name, o):
    with open(os.path.join(out, name + '.json'), 'w', newline='\n') as f:
        json.dump(plain(o), f, allow_nan=False)


def load(out, name):
    with open(os.path.join(out, name + '.json')) as f:
        return json.load(f)


def main(name, out, *a):
    from gd59.guard import guard
    guard(os.path.dirname(os.path.abspath(__file__)))
    if name == 'fault':
        from gd59.faults import ALL
        save(out, f'fault_{a[0]}', ALL[a[0]](load(out, 'results')))
    elif name in ('c2016', 'c2023'):
        from gd59.target import cfht
        o, M = cfht(int(name[1:]))
        save(out, name, o)
        np.savez(os.path.join(out, name + '_maps.npz'), **M)
    elif name.split('_')[0] in ('empty', 'pair'):
        from gd59.fields import controls
        k, y = name.split('_')
        save(out, f'{name}_{a[0]}', controls(int(y), int(k == 'pair'), int(a[0]), int(a[1])))
    else:
        from gd59 import more
        more.run(name.split('_')[0], out, save, load, *a)


if __name__ == '__main__':
    main(*sys.argv[1:])
