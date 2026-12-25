"""Straight relative path without gravity between the bodies, in three dimensions, seen from the moving Earth, against a bound two-body orbit. Written from scratch.
Usage: line.py bundle out.json"""
import sys, os, json
import numpy as np
from scipy.optimize import least_squares
B, OUT = sys.argv[1:3]
e = json.load(open(os.path.join(B, 'data', 'ephem.json'))); P = json.load(open(os.path.join(B, 'outputs', 'results.json')))['positions']
X = np.array(e['geo'])[:5]; t = np.array([p['mjd'] for p in P]); assert np.allclose(t, e['mjd'][:5], atol=.02)
AS, AU, GM = 206264.806, 1.495978707e8, 6.6743e-20           # km, s, kg
d = np.linalg.norm(X, axis=1); u = X / d[:, None]; ra, de = np.arctan2(u[:, 1], u[:, 0]), np.arcsin(u[:, 2])
Eh = np.c_[-np.sin(ra), np.cos(ra), 0 * ra]; Nh = np.c_[-np.sin(de) * np.cos(ra), -np.sin(de) * np.sin(ra), np.cos(de)]
T = (t - t[3]) * 86400

def seen(r):                                                    # r in km, n x 3, equatorial axes
    q = X * AU + r; w = (q * u).sum(1); return np.c_[(q * Eh).sum(1) / w, (q * Nh).sum(1) / w] * AS

def kepler(r0, v0, mu, T):
    """universal variables, any orbit"""
    r = np.linalg.norm(r0); a = 2 / r - v0 @ v0 / mu; s = np.sqrt(mu); o = []
    for h in T:
        def st(z):
            if z > 1e-8: q = np.sqrt(z); return (1 - np.cos(q)) / z, (q - np.sin(q)) / q**3
            if z < -1e-8: q = np.sqrt(-z); return (1 - np.cosh(q)) / z, (np.sinh(q) - q) / q**3
            return .5, 1 / 6
        x = s * h / r
        for _ in range(80):
            c, S = st(a * x * x); f = r0 @ v0 / s * x * x * c + (1 - a * r) * x**3 * S + r * x - s * h
            g = r0 @ v0 / s * x * (1 - a * x * x * S) + (1 - a * r) * x * x * c + r; dx = f / g; x -= dx
            if abs(dx) < 1e-7: break
        c, S = st(a * x * x); o.append((1 - x * x / r * c) * r0 + (h - x**3 / s * S) * v0)
    return np.array(o)

def fit(O, sg, rng):
    s = np.repeat(sg, 2); D = O.ravel(); L0 = O[3] / AS * d[3] * AU
    line = lambda p: ((seen(p[:3] * 1e5 + np.outer(T, p[3:] * 1e-3)) - O).ravel()) / s
    b = min((least_squares(line, np.r_[(Eh[3] * L0[0] + Nh[3] * L0[1] + u[3] * rng.normal(0, 3e5)) / 1e5, rng.normal(0, .7, 3)], x_scale='jac') for _ in range(30)), key=lambda r: r.cost)
    def orb(p):
        mu = GM * np.exp(p[6]) * 7.5e17; return np.r_[((seen(kepler(p[:3] * 1e5, p[3:6] * 1e-3, mu, T)) - O).ravel()) / s, p[6] / np.log(1.8)]
    k = []
    for _ in range(40):
        try: k.append(least_squares(orb, np.r_[(Eh[3] * L0[0] + Nh[3] * L0[1] + u[3] * rng.normal(0, 5e4)) / 1e5, rng.normal(0, .4, 3), rng.normal(0, .3)], x_scale='jac', max_nfev=300))
        except Exception: pass
    k = min(k, key=lambda r: r.cost); p = k.x; mu = GM * np.exp(p[6]) * 7.5e17; r, v = p[:3] * 1e5, p[3:6] * 1e-3
    a = 1 / (2 / np.linalg.norm(r) - v @ v / mu)
    return dict(straight_chi2=round(2 * b.cost, 1), orbit_chi2=round(2 * k.cost - (p[6] / np.log(1.8))**2, 1), orbit_a_km=round(float(a)), bound=bool(a > 0), mass_1e18kg=round(.75 * float(np.exp(p[6])), 2), rel_speed_m_s=round(float(np.linalg.norm(v)) * 1e3, 2))

O = np.array([[p['E'], p['N']] for p in P]); sg = np.array([p['sigma'] for p in P]); rng = np.random.default_rng(3); R = {}
R['sealed positions'] = fit(O, sg, rng)
Q = O.copy(); Q[4] = -.45, -1.95; R['2023 place from the crude stack'] = fit(Q, sg, rng)
g = sg.copy(); g[4] *= 2; R['2023 error doubled'] = fit(O, g, rng)
g = sg * 1.5; R['all errors 1.5 times larger'] = fit(O, g, rng)
Q = O.copy(); Q[4] = -.53, -1.87; R['2023 place from the blind check'] = fit(Q, sg, rng)
for k, v in R.items(): print(k, v)
json.dump(R, open(OUT, 'w'), indent=1)
