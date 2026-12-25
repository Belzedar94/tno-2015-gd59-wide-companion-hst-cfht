"""Relative motion of the pair, fitted to five positions with their full error matrix. Families: no motion, straight lines, straight line in the tide of the Sun, closed orbits inside the Hill radius, open paths with an exact speed at infinity.
State at the Hubble date: position (arcsec at the distance of the target: east, north, away from us), velocity (arcsec per year), log10 of the system mass in kg. Vectors of the target come from data/ephem_v3.json (JPL orbit solution 2)."""
import json
import numpy as np
from .epochs import P_

GN, YR, AU, MSUN, AS = 6.674e-20, 365.25 * 86400., 1.495978707e8, 1.98841e30, 206264.806
A_HEL, E_HEL = 44.592, .091            # heliocentric a (au) and e of the primary, Johnston's Archive, edition of 22 December 2026
MASS0, SMASS = 7.5e17, .25             # from H = 7.3, albedo 0.15, 1 g/cm3 (assumed); one sigma of 0.25 dex
LOGM = 17., 19.3
FIT = ('2016 Feb and Mar', '2016 Apr and May', '2016 May to Jul', 'Hubble 2020', 'CFHT 2023')
LATER = ('2027 May 1', '2028 May 1')
WEAK = ('2015', 'DECam 2018')
REF = 3


def nrm(a):
    return np.sqrt((a**2).sum(0))


def stumpff(z):
    q = np.sqrt(np.abs(z))
    s = np.maximum(q, 1e-3)
    qh = np.minimum(s, 40.)
    C = np.where(z > 0, (1 - np.cos(s)) / s**2, (np.cosh(qh) - 1) / qh**2)
    S = np.where(z > 0, (s - np.sin(s)) / s**3, (np.sinh(qh) - qh) / qh**3)
    small = q < 1e-3
    return np.where(small, .5 - z / 24, C), np.where(small, 1 / 6 - z / 120, S)


def move(R, V, mu, dt, full=False):
    """two-body motion for closed, parabolic and open paths (universal variable). R, V: (3, n) in km and km/s, mu (n), dt seconds. Newton steps guarded by a bracket"""
    if dt == 0:
        return (R, V) if full else R
    r0, k = nrm(R), np.sqrt(mu)
    al = 2 / r0 - (V**2).sum(0) / mu
    rv = (R * V).sum(0) / k
    sg = np.sign(dt)
    n = len(mu)

    def F(x):
        c, s = stumpff(al * x * x)
        f = rv * x * x * c + (1 - al * r0) * x**3 * s + r0 * x - k * dt
        r = rv * x * (1 - al * x * x * s) + (1 - al * r0) * x * x * c + r0
        return f, r, c, s
    x = np.zeros(n) + k * dt / r0
    lo, hi = np.zeros(n), np.zeros(n)                     # the distance r is positive, so f rises steadily with x
    b = x.copy()
    for _ in range(80):                                    # bracket
        need = sg * F(b)[0] < 0
        if not need.any():
            break
        lo = np.where(need, b, lo)
        b = np.where(need, b * 1.6, b)
    hi = b
    a, h = np.minimum(lo, hi), np.maximum(lo, hi)
    x = np.clip(x, a, h)
    for _ in range(100):
        f, r, c, s = F(x)
        a, h = np.where(f < 0, x, a), np.where(f > 0, x, h)
        y = x - f / r
        y = np.where((y < a) | (y > h), (a + h) / 2, y)
        d = np.abs(y - x)
        x = y
        if (d <= 1e-11 * (1 + np.abs(x))).all():
            break
    f, r, c, s = F(x)
    g = dt - x**3 / k * s
    P = (1 - x * x / r0 * c) * R + g * V
    if not full:
        return P
    return P, k / (r * r0) * (al * x**3 * s - x) * R + (1 - x * x / r * c) * V


class Arc:
    def __init__(s, y=None, C=None, names=FIT):
        with open(P_('ephem_v3.json')) as f:
            e = json.load(f)
        s.names = list(names)
        ep = {q['name']: q for q in e['epochs']}
        s.all = s.names + [n for n in LATER + WEAK]
        Q = [ep[n] for n in s.all]
        h = ep['Hubble 2020']
        s.utc = np.array([q['mjd_utc'] for q in Q])
        s.t = np.array([(q['mjd_tdb'] - q['light_time_day'] - h['mjd_tdb'] + h['light_time_day']) * 86400 for q in Q])       # seconds, moment the light left the pair
        s.geo = np.array([q['observer_to_target_au'] for q in Q]) * AU
        s.hel = np.array([q['sun_to_target_au'] for q in Q]) * AU
        s.sun0 = np.array(h['sun_to_target_au']) * AU, np.array(h['sun_to_target_velocity_au_per_day']) * AU / 86400
        g = np.array(h['observer_to_target_au']) * AU
        d = np.linalg.norm(g)
        u = g / d
        a, b = np.arctan2(u[1], u[0]), np.arcsin(u[2])
        s.B = np.array([[-np.sin(a), np.cos(a), 0], [-np.sin(b) * np.cos(a), -np.sin(b) * np.sin(a), np.cos(b)], u])
        s.k = float(d / AS)                               # km per arcsec at the Hubble date
        s.r_sun = float(np.linalg.norm(h['sun_to_target_au']))
        s.dist = np.linalg.norm(s.geo, axis=1)
        v = s.geo / s.dist[:, None]
        s.ra, s.de = np.arctan2(v[:, 1], v[:, 0]), np.arcsin(v[:, 2])
        s.set(y, C)

    def set(s, y, C):
        s.y = None if y is None else np.asarray(y, float)
        s.C = None if C is None else np.asarray(C, float)
        s.W = None if C is None else np.linalg.inv(np.linalg.cholesky(s.C))
        return s

    @staticmethod
    def hill(m, r=A_HEL * (1 - E_HEL)):
        """Hill radius at perihelion, km"""
        return r * AU * (m / (3 * MSUN))**(1 / 3)

    def state(s, X):
        return (s.B.T @ X[:3]) * s.k, (s.B.T @ X[3:6]) * s.k / YR

    def sky(s, rel, j):
        """offset on the sky (arcsec east, north) of a relative vector (km) at date j; difference of the two directions as seen by the observer"""
        P = s.geo[j][:, None] + rel
        return np.array([(np.arctan2(P[1], P[0]) - s.ra[j]) * np.cos(s.de[j]) * AS, (np.arcsin(P[2] / nrm(P)) - s.de[j]) * AS])

    def path(s, X, js, mode='gravity'):
        """predicted offsets, shape (dates, 2, n)"""
        R, V = s.state(X)
        if mode == 'line':
            return np.array([s.sky(R + V * s.t[j], j) for j in js])
        if mode == 'tide':
            A = s.tide()
            return np.array([s.sky(A[j][0] @ R + A[j][1] @ V, j) for j in js])
        mu = GN * 10**X[6]
        return np.array([s.sky(move(R, V, mu, s.t[j]), j) for j in js])

    def tide(s, steps=400):
        """matrices of the motion in the tide of the Sun without mutual gravity, along the orbit of the target"""
        if not hasattr(s, 'A'):
            s.A = {}
            M = np.array([GN * MSUN])
            r0, v0 = s.sun0[0][:, None], s.sun0[1][:, None]
            for j in range(len(s.all)):
                Y, h = np.eye(6), s.t[j] / steps

                def f(t, Y):
                    r = move(r0, v0, M, t)[:, 0]
                    d = np.linalg.norm(r)
                    G = GN * MSUN / d**3 * (3 * np.outer(r / d, r / d) - np.eye(3))
                    return np.vstack([Y[3:], G @ Y[:3]])
                for i in range(steps if s.t[j] else 0):
                    t = i * h
                    a = f(t, Y)
                    b = f(t + h / 2, Y + h / 2 * a)
                    c = f(t + h / 2, Y + h / 2 * b)
                    Y = Y + h / 6 * (a + 2 * b + 2 * c + f(t + h, Y + h * c))
                s.A[j] = Y[:3, :3], Y[:3, 3:]
        return s.A

    def resid(s, X, mode='gravity', Y=None):
        """whitened residuals, (2 epochs, n). Y: another set of positions for every column (simulated data)"""
        p = s.path(X, range(len(s.names)), mode)
        return s.W @ (p.reshape(-1, X.shape[1]) - (s.y[:, None] if Y is None else Y))

    # ---- fits. Every family is a function from free numbers of order one to a state. All starts, or all simulated data sets, are solved together ----
    def solve(s, make, P, mode='gravity', extra=None, Y=None, wall=(1.,), rounds=60):
        """damped least squares (Levenberg-Marquardt) for every column of P at once, derivatives by central differences.
        extra(X, w): additional residual rows; w runs through wall, so that a steep wall is approached in steps. Returns free numbers, states, chi2 of the data, chi2 with the extra rows"""
        k, n = P.shape
        tile = lambda m: None if Y is None else np.tile(Y, (1, m))
        P = P.copy()
        for w in wall:
            def f(Q, m=1):
                X = make(Q)
                r = s.resid(X, mode, tile(m))
                return r if extra is None else np.vstack([r, extra(X, w)])
            lam = np.full(n, 1e-2)
            r = f(P)
            c = (r**2).sum(0)
            calm = np.zeros(n, int)
            for _ in range(rounds):
                h = 1e-6 * np.maximum(1, np.abs(P))
                E = np.concatenate([P[:, None, :] + d * np.eye(k)[:, :, None] * h[:, None, :] for d in (1, -1)], 1).reshape(k, -1)
                q = f(E, 2 * k).reshape(len(r), 2, k, n)
                J = ((q[:, 0] - q[:, 1]) / (2 * h)[None]).transpose(2, 0, 1)              # (n, m, k)
                A = J.transpose(0, 2, 1) @ J
                g = (J.transpose(0, 2, 1) @ r.T[:, :, None])[:, :, 0]
                D = np.einsum('nii->ni', A) + 1e-9
                M = A + (lam[:, None] * D)[:, :, None] * np.eye(k)
                step = -np.linalg.solve(M, g[:, :, None])[:, :, 0].T
                step *= np.minimum(1, 2 / np.maximum(np.abs(step).max(0), 1e-12))
                T = P + step
                t = f(T)
                ct = (t**2).sum(0)
                good = np.isfinite(ct) & (ct < c)
                calm = np.where(good & (c - ct > 1e-8 * (1 + c)), 0, calm + 1)
                P, r, c = np.where(good, T, P), np.where(good, t, r), np.where(good, ct, c)
                lam = np.where(good, np.maximum(lam * .2, 1e-12), np.minimum(lam * 6, 1e8))
                if (calm > 8).all():
                    break
        X = make(P)
        return P, X, (s.resid(X, mode, Y)**2).sum(0), c

    @staticmethod
    def best(R):
        """best column of a solve() result: state (7, 1), chi2 of the data, chi2 with the extra rows, free numbers"""
        i = int(np.argmin(R[3]))
        return R[1][:, i:i + 1], float(R[2][i]), float(R[3][i]), R[0][:, i]

    def fixed_angle(s):
        W = s.W.T @ s.W
        A = np.tile(np.eye(2), (len(s.names), 1))
        p = np.linalg.solve(A.T @ W @ A, A.T @ W @ s.y)
        r = s.W @ (A @ p - s.y)
        return float(r @ r)

    def anchor(s):
        i = 2 * s.names.index('Hubble 2020')
        return s.y[i:i + 2]

    def line(s, kind, Y=None, P=None):
        """kind: 'vector' (constant vector in the plane of the sky of 2020), 'vector3' (with depth), 'plane' (depth and radial speed zero), 'free' (six numbers), 'tide' (six numbers, tide of the Sun)"""
        z = lambda P: np.zeros(P.shape[1])
        a, b = s.anchor()
        M = dict(vector=lambda P: np.array([P[0], P[1], z(P), z(P), z(P), z(P), z(P)]), vector3=lambda P: np.array([P[0], P[1], 20 * P[2], z(P), z(P), z(P), z(P)]),
                 plane=lambda P: np.array([P[0], P[1], z(P), P[2], P[3], z(P), z(P)]), free=lambda P: np.array([P[0], P[1], 20 * P[2], P[3], P[4], 5 * P[5], z(P)]))
        M['tide'] = M['free']
        S = dict(vector=[[a, b]], vector3=[[a, b, q] for q in (-2, 0, 2)], plane=[[a, b, .4, -.4]], free=[[a, b, q, .4, -.4, 0] for q in (-1, 0, 1)])
        S['tide'] = S['free']
        P = np.array(S[kind], float).T if P is None else P
        return s.solve(M[kind], P, 'tide' if kind == 'tide' else 'line', Y=Y)

    @staticmethod
    def turn(a, b):
        return np.array([np.cos(b) * np.cos(a), np.cos(b) * np.sin(a), np.sin(b)])

    def starts(s, make, k, prior, seed, draws=20000, keep=12):
        """best of many random states"""
        rng = np.random.default_rng(seed)
        a, b = s.anchor()
        P = np.array([np.full(draws, a), np.full(draws, b), rng.normal(0, 1.8, draws), rng.normal(-.7, .5, draws), rng.normal(0, .6, draws)] + ([rng.normal(0, 1.2, draws)] if k == 7 else []) + [rng.normal(-.6, .8, draws)])
        X = make(P)
        c = (s.resid(X)**2).sum(0) + (((X[6] - np.log10(MASS0)) / SMASS)**2 if prior else 0)
        if k == 7:
            e = s.shape(X)
            c = c + 1e3 * np.maximum(0, e[0] * (1 + e[1]) / s.hill(10**X[6]) - 1)
        return P[:, np.argsort(c)[:keep]]

    def bound(s, prior, cap=1., seed=3, P=None, Y=None):
        """closed orbits: position 3, direction of the velocity 2, share of the escape speed 1, mass 1. cap: largest far point in Hill radii, held by a steep wall (None: no wall)"""
        def make(P):
            f = 1 / (1 + np.exp(-np.clip(P[5], -20, 16)))
            m = LOGM[0] + (LOGM[1] - LOGM[0]) / (1 + np.exp(-np.clip(P[6], -30, 30)))
            ve = np.sqrt(2 * GN * 10**m / (nrm(P[:3]) * s.k)) * YR / s.k * np.sqrt(f)
            return np.vstack([P[:3], s.turn(P[3], P[4]) * ve, m])

        def extra(X, w):
            o = [(X[6] - np.log10(MASS0)) / SMASS if prior else 0 * X[6]]
            if cap:
                a, e, _ = s.shape(X)
                o.append(w * np.maximum(0, np.minimum(a * (1 + e) / (cap * s.hill(10**X[6])), 10) - 1))
            return np.array(o)
        return s.solve(make, s.starts(make, 7, prior, seed) if P is None else P, extra=extra, Y=Y, wall=(10., 1e2, 1e3) if cap else (1.,))

    @staticmethod
    def mirror(P):
        """start points on the other side in depth: distance and speed along the line of sight with the other sign"""
        Q = np.array(P, float)
        Q[2], Q[4] = -Q[2], -Q[4]
        return Q

    def open(s, vinf, prior, seed=5, P=None, Y=None):
        """open paths with the given speed at infinity (m/s; 0 is a parabola): v2 = 2GM/r + vinf2 holds exactly. Six free numbers: position 3, direction 2, mass 1.
        vinf None: the speed at infinity is the seventh free number (the square of P[6], so that it cannot fall below the parabola)"""
        def make(P):
            m = LOGM[0] + (LOGM[1] - LOGM[0]) / (1 + np.exp(-np.clip(P[5], -30, 30)))
            u = np.minimum(P[6]**2, 30.) if vinf is None else vinf
            v = np.sqrt(2 * GN * 10**m / (nrm(P[:3]) * s.k) + (u * 1e-3)**2) * YR / s.k
            return np.vstack([P[:3], s.turn(P[3], P[4]) * v, m])
        return s.solve(make, s.starts(make, 6, prior, seed) if P is None else P, extra=(lambda X, w: ((X[6] - np.log10(MASS0)) / SMASS)[None]) if prior else None, Y=Y)

    def shape(s, X):
        """semimajor axis (km, negative when open), eccentricity, angular momentum vector"""
        R, V = s.state(X)
        mu = GN * 10**X[6]
        w = 2 / nrm(R) - (V**2).sum(0) / mu
        a = 1 / np.where(np.abs(w) < 1e-30, 1e-30, w)
        h = np.cross(R, V, axis=0)
        return a, np.sqrt(np.maximum(0, 1 - (h**2).sum(0) / (mu * a))), h

    def speed(s, X):
        """distance (km) and speed (m/s) at the Hubble date, and the speed at infinity (m/s; 0 when closed)"""
        R, V = s.state(X)
        e = (V**2).sum(0) - 2 * GN * 10**X[6] / nrm(R)
        return nrm(R), nrm(V) * 1e3, np.sqrt(np.maximum(0, e)) * 1e3

    def lnp(s, X, prior, open_paths=False):
        """closed orbits whose far point stays inside the Hill radius at perihelion; or open paths (positive energy, speed at infinity below 20 m/s)"""
        a, e, _ = s.shape(X)
        bad = (X[6] < LOGM[0]) | (X[6] > LOGM[1])
        if open_paths:
            bad |= (a > 0) | (s.speed(X)[2] > 20) | (np.abs(X[2]) > 60)
        else:
            bad |= (a <= 0) | (a * (1 + e) > s.hill(10**X[6])) | (a * (1 - e) < 500)
        L = np.full(X.shape[1], -1e30)
        k = ~bad
        if k.any():
            L[k] = -.5 * (s.resid(X[:, k])**2).sum(0) - (.5 * ((X[6, k] - np.log10(MASS0)) / SMASS)**2 if prior else 0)
        return L

    def chains(s, prior, seed, nc=160, steps=4500, open_paths=False):
        """differential-evolution chains; every tenth step uses the full jump to change modes. Uniform in position and velocity, uniform or Gaussian in log mass"""
        rng = np.random.default_rng(seed)
        X = np.zeros((7, 0))
        c = s.y[2 * REF:2 * REF + 2]
        for _ in range(400):
            N = 20000
            Y = np.array([rng.normal(c[0], .02, N), rng.normal(c[1], .02, N), rng.uniform(-5, 5, N), rng.normal(.45, .15, N), rng.normal(-.4, .15, N), rng.uniform(-.8, .8, N), rng.uniform(17.3, 19, N)])
            X = np.c_[X, Y[:, s.lnp(Y, prior, open_paths) > -40]]
            if X.shape[1] >= nc:
                break
        X = X[:, rng.permutation(X.shape[1])[:nc]]
        L, S, i, acc = s.lnp(X, prior, open_paths), [], np.arange(nc), 0
        for t in range(steps):
            a, b = rng.integers(1, nc, nc), rng.integers(1, nc, nc)
            g = 1. if t % 10 == 0 else .636 * rng.choice([1, .4])
            Y = X + g * (X[:, (i + a) % nc] - X[:, (i + b) % nc]) + rng.normal(0, 1e-4, X.shape)
            M = s.lnp(Y, prior, open_paths)
            k = np.log(1 - rng.uniform(size=nc)) < M - L
            X[:, k], L[k] = Y[:, k], M[k]
            acc += k.mean()
            if t > steps // 3 and t % 6 == 0:
                S.append(X.copy())
        return np.concatenate(S, 1), acc / steps
