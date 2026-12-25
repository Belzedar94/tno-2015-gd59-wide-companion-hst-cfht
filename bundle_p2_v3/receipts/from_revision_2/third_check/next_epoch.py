"""Where would the companion be in 2027 and 2028 on an open path, against bound orbits? Usage: next_epoch.py bundle"""
import sys, json; sys.dont_write_bytecode = True; sys.path.insert(0, sys.argv[1])
import numpy as np
from scipy.optimize import least_squares
from gd59.orbit import Orbit, GN, MASS0, SMASS
from gd59.passage import path
R = json.load(open(sys.argv[1] + '/outputs/results.json')); D = [(p['mjd'], p['E'], p['N'], p['sigma']) for p in R['positions']]; o = Orbit(D, 3)
T = np.array([o.dt(j) for j in range(9)]); O = np.array([d[1:3] for d in D]); s = np.array([d[3] for d in D])[:, None]; rng = np.random.default_rng(2)
def pos(p):
    V = o.state(p)[1]; q = path(o.state(p)[0], V, GN * 10**p[6], T); return np.array([o.project(q[j][:, None], j) for j in range(9)])[:, :, 0]
def res(p, w2, Q):
    r, V = o.state(p); return np.r_[((pos(p)[:5] - Q) / s).ravel(), (p[6] - np.log10(MASS0)) / SMASS, ((V @ V - 2 * GN * 10**p[6] / np.linalg.norm(r)) * 1e6 - w2) / .01]
for v in (0., 1., 1.5, 2., 2.5):
    L = []
    for _ in range(40):                                   # scattered positions give the spread of the prediction
        Q = O + rng.normal(0, 1, O.shape) * s
        b = min((least_squares(res, np.r_[O[3], rng.normal(0, 1.5), .4, -.4, rng.normal(0, .4), np.log10(MASS0)], args=(v * v, Q), x_scale='jac', max_nfev=100) for _ in range(3)), key=lambda r: r.cost)
        L.append(pos(b.x)[7:].ravel())
    L = np.array(L); sep = np.hypot(L[:, [0, 2]], L[:, [1, 3]]); print('open path %.1f m/s: 2027 separation %.2f (%.2f to %.2f), E %.2f N %.2f ; 2028 separation %.2f (%.2f to %.2f)' % (v, *np.percentile(sep[:, 0], [50, 5, 95]), *np.median(L[:, :2], 0), *np.percentile(sep[:, 1], [50, 5, 95])))
print('bound 2027', R['orbit_mass_prior']['at']['2027.33']); print('bound 2028', R['orbit_mass_prior']['at']['2028.33'])
