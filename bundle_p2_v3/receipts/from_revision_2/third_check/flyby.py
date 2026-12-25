"""Rival not tested in the sealed bundle: an unbound passage with gravity. Best chi2 (positions plus mass prior) for bound and unbound paths, as a function of the speed left at infinity.
Usage: flyby.py bundle out.json"""
import sys, os, json
H0 = os.path.dirname(os.path.abspath(__file__)); a1, a2 = sys.argv[1:3]
exec(open(os.path.join(H0, 'line.py')).read().split("O = np.array([[p['E']")[0])
from scipy.integrate import solve_ivp
O = np.array([[p['E'], p['N']] for p in P]); sg = np.array([p['sigma'] for p in P]); s = np.repeat(sg, 2); rng = np.random.default_rng(8)
# solver against direct integration, one closed and one open path
for v in (np.array([2e-4, -5e-4, 1e-4]), np.array([1.2e-3, -9e-4, 5e-4])):
    r0 = np.array([5e4, -6e4, 3e4]); mu = GM * 7.5e17
    k = kepler(r0, v, mu, T); n = []
    for h in T:
        n.append(r0 if h == 0 else solve_ivp(lambda _, y: np.r_[y[3:], -mu * y[:3] / np.linalg.norm(y[:3])**3], (0, h), np.r_[r0, v], rtol=1e-11, atol=1e-9).y[:3, -1])
    print('solver check, largest error km %.4f' % abs(k - np.array(n)).max(), 'energy sign', np.sign(v @ v / 2 - mu / np.linalg.norm(r0)))
L0 = O[3] / AS * d[3] * AU
def orb(p, w2=None):
    mu = GM * np.exp(p[6]) * 7.5e17; r, v = p[:3] * 1e5, p[3:6] * 1e-3
    out = np.r_[(seen(kepler(r, v, mu, T)) - O).ravel() / s, p[6] / np.log(1.8)]
    if w2 is not None: out = np.r_[out, ((v @ v - 2 * mu / np.linalg.norm(r)) * 1e6 - w2) / .01]      # energy held at a chosen value, (m/s)^2
    return out
def best(w2, seeds):
    k = []
    for x in seeds:
        try: k.append(least_squares(orb, x, args=(w2,), x_scale='jac', max_nfev=400))
        except Exception: pass
    return min(k, key=lambda r: r.cost)
R = []; seeds = [np.r_[(Eh[3] * L0[0] + Nh[3] * L0[1] + u[3] * rng.normal(0, 5e4)) / 1e5, rng.normal(0, .4, 3), rng.normal(0, .3)] for _ in range(30)]
last = []
for w2 in (-1.6, -1.2, -.9, -.7, -.5, -.3, -.1, 0., .3, 1., 1.5, 2., 4., 9., 25., 100.):
    b = best(w2, seeds[:14] + last); p = b.x; last = [p]; mu = GM * np.exp(p[6]) * 7.5e17; r, v = p[:3] * 1e5, p[3:6] * 1e-3
    a = -mu / (w2 * 1e-6) if w2 else np.inf; c = orb(p, w2); h = np.cross(r, v); ec = np.linalg.norm(np.cross(v, h) / mu - r / np.linalg.norm(r)); path = np.linalg.norm(kepler(r, v, mu, np.linspace(T[0], T[4], 60)), axis=1)
    R.append(dict(v2_inf=w2, chi2_positions=float((c[:10]**2).sum()), chi2_with_mass=float((c[:11]**2).sum()), a_km=None if not w2 else float(a), e=float(ec), apocentre_km=float(a * (1 + ec)) if w2 < 0 else None, mass_1e18=.75 * float(np.exp(p[6])), nearest_2016_2023_km=float(path.min()), farthest_km=float(path.max())))
    print({k: (round(x, 2) if isinstance(x, float) else x) for k, x in R[-1].items()}, flush=True)
json.dump(R, open(a2, 'w'), indent=1)
