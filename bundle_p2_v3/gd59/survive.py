"""Do closed orbits like the fitted ones last? Pair in the tide of the Sun along the eccentric orbit of the target, split-step integration (exact two-body step, tide kicks). Only the Sun; no planets, no passing bodies, no friction.

The two-body step of revision 3 could stop before Kepler's equation was solved and then change the sign of the orbital energy (referee report ASTRA_R2, section 5). Here the root is always bracketed, and every step must keep energy and angular momentum. A step that does not is divided; if that does not help, the run stops with an error."""
import numpy as np
from .orbit import GN, AU, YR, MSUN, move, nrm

TOL = 1e-12                 # largest change of the energy in one two-body step, as a share of the energy
TOL_ROOT = 1e-13            # largest error of Kepler's equation, radians
NEAR_KM, FAR_HILL = 500., 1.5
LOOK = 10.                  # years between two looks at the orbits
OUTCOME = 'survives', 'left', 'close'


class StepError(ArithmeticError):
    pass


def root(M, e, q):
    """E - e sin E = M for 0 <= e < 1 with q = 1 - e. The root lies between M - e and M + e, and the left side rises steadily. Steps of third order; one that leaves the bracket is replaced by the middle of the bracket.
    A root counts as found when the equation holds to the last digits. Returns E and the error that remains"""
    lo, hi = M - e, M + e
    E = np.clip(M + .85 * e * np.sign(M), lo, hi)        # M lies between -pi and pi
    fine = 4e-16 * (1 + np.abs(M))
    for _ in range(80):
        z = e * np.sin(E)
        f = E - z - M
        g = np.abs(f)
        if (g <= fine).all():
            return E, g
        lo, hi = np.where(f < 0, E, lo), np.where(f > 0, E, hi)
        t = q + 2 * e * np.sin(E / 2)**2                  # slope, 1 - e cos E without loss of digits
        n = E - f / (t - .5 * f * z / t)
        E = np.where(g <= fine, E, np.where((n > lo) & (n < hi), n, (lo + hi) / 2))
    return E, np.abs(E - e * np.sin(E) - M)


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def cross(a, b):
    return np.array([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]])


def basics(r, v, mu):
    """distance, 1/a, angular momentum, distance times speed"""
    d, u = np.sqrt(dot(r, r)), dot(v, v)
    return d, 2 / d - u / mu, cross(r, v), d * np.sqrt(u)


def ellipse(r, v, mu, h, B):
    """closed orbits. Orbit axes from the state, then the new state from the eccentric anomaly. 1 - e comes from the angular momentum, so that no digits are lost near the closest point"""
    d, w, H, _ = B
    a = 1 / w
    H2 = dot(H, H)
    k = H2 * w / mu                                      # 1 - e2
    f = np.sqrt(mu * a)
    c0, s0 = 1 - d * w, dot(r, v) / f
    e = np.sqrt(c0 * c0 + s0 * s0)
    q = k / (1 + e)
    E0 = np.arctan2(s0, c0)
    P = np.cos(E0) / d * r - a / f * np.sin(E0) * v
    P = P / np.sqrt(dot(P, P))
    Q = cross(H / np.sqrt(H2), P)
    M = np.remainder(E0 - e * np.sin(E0) + f / (a * a) * h + np.pi, 2 * np.pi) - np.pi
    E, bad = root(M, e, q)
    s, c, u, b = np.sin(E), np.cos(E), 2 * np.sin(E / 2)**2, np.sqrt(k)
    g = f / (a * (q + e * u))
    return a * (q - u) * P + a * b * s * Q, g * b * c * Q - g * s * P, bad


def change(mu, B, C):
    """change of energy and of angular momentum in a step, from basics() before and after. Energy as a share of itself; near a parabola, where it is close to zero, as a share of GM over the larger distance"""
    K = C[2] - B[2]
    return np.abs(C[1] - B[1]) / np.maximum(np.abs(B[1]), 1 / np.maximum(B[0], C[0])), np.sqrt(dot(K, K)) / np.maximum(B[3], C[3])


def drift(r, v, mu, h, log=None, depth=0):
    """guarded two-body step for any state. r, v: (3, n) in km and km/s, mu (n), h in seconds. log: dict that collects the largest errors and the number of divided steps"""
    B = basics(r, v, mu)
    ok = B[0] * B[1] > 1e-5                              # every closed orbit but those as good as a parabola
    if ok.all():
        R, V, bad = ellipse(r, v, mu, h, B)
    else:
        R, V, bad = np.empty_like(r), np.empty_like(v), np.zeros(len(mu))
        if ok.any():
            R[:, ok], V[:, ok], bad[ok] = ellipse(r[:, ok], v[:, ok], mu[ok], h, [x[..., ok] for x in B])
        R[:, ~ok], V[:, ~ok] = move(r[:, ~ok], v[:, ~ok], mu[~ok], h, True)
    E, L = change(mu, B, basics(R, V, mu))
    k = ~((E < TOL) & (L < TOL) & (bad < TOL_ROOT))       # also true for NaN
    if k.any():
        if depth >= 12:
            raise StepError('a two-body step does not keep its energy: change %.1e, error of the root %.1e' % (np.nanmax(E[k]), bad[k].max()))
        if log is not None:
            log['divided'] += int(k.sum())
        x, y = drift(r[:, k], v[:, k], mu[k], h / 2, None, depth + 1)
        R[:, k], V[:, k] = drift(x, y, mu[k], h / 2, None, depth + 1)
    if log is not None:
        g = ~k
        if g.any():
            log['energy'], log['momentum'], log['root'] = (max(log[n], float(x[g].max())) for n, x in (('energy', E), ('momentum', L), ('root', bad)))
        log['steps'] += len(mu)
    return R, V


class Sun:
    """heliocentric place of the target on its osculating orbit"""

    def __init__(s, r, v):
        mu = GN * MSUN
        s.a = 1 / (2 / np.linalg.norm(r) - v @ v / mu)
        h = np.cross(r, v)
        e = np.cross(v, h) / mu - r / np.linalg.norm(r)
        s.e = float(np.linalg.norm(e))
        s.p = e / s.e
        s.q = np.cross(h / np.linalg.norm(h), s.p)
        s.b = s.a * np.sqrt(1 - s.e**2)
        s.n = np.sqrt(mu / s.a**3)
        E = np.arctan2(r @ s.q / s.b, r @ s.p / s.a + s.e)
        s.M0 = E - s.e * np.sin(E)

    def at(s, t):
        M = s.M0 + s.n * t
        E = M + s.e * np.sin(M)
        for _ in range(6):
            E -= (E - s.e * np.sin(E) - M) / (1 - s.e * np.cos(E))
        return s.p * s.a * (np.cos(E) - s.e) + s.q * s.b * np.sin(E)


def run(arc, X, years, per_year=1):
    """per_year: steps in one year. The orbits are looked at in the same years for every step size: 1, 11, 21 and so on, and at the end; place and speed belong to the same moment.
    An orbit has left beyond 1.5 Hill radii (at the semimajor axis). It has come close if it is closed and its closest point lies below 500 km (a number of the orbit at that moment, not a watched collision).
    Returns outcome (0 survives, 1 left, 2 close), year of the loss (-1: none) for every state, and the log of the steps"""
    R, V = arc.state(X)
    mu = GN * 10**X[6]
    S = Sun(*arc.sun0)
    lim = FAR_HILL * arc.hill(10**X[6], S.a / AU)
    h = YR / per_year
    n = X.shape[1]
    live, out, when, log = np.arange(n), np.zeros(n, int), np.full(n, -1), dict(steps=0, divided=0, energy=0., momentum=0., root=0.)

    def pull(R, t, h):
        r = S.at(t)
        d = np.sqrt(r @ r)
        u = r / d
        return h * GN * MSUN / d**3 * (3 * u[:, None] * (u @ R) - R)
    V = V + pull(R, 0., h / 2)
    end = int(round(years))
    for y in range(1, end + 1):
        for i in range((y - 1) * per_year + 1, y * per_year + 1):
            R, V = drift(R, V, mu, h, log)
            K = pull(R, i * h, h)
            V = V + K
        if y % LOOK == 1 or y == end:
            U = V - K / 2                                  # speed at the same moment as the place
            r, w, H, _ = basics(R, U, mu)
            q = dot(H, H) / mu                             # semilatus rectum
            far = r > lim
            near = ~far & (w > 0) & (q < NEAR_KM * (1 + np.sqrt(np.maximum(0, 1 - q * w))))
            g = far | near
            if g.any():
                out[live[far]], out[live[near]], when[live[g]] = 1, 2, y
                k = ~g
                R, V, mu, lim, live = R[:, k], V[:, k], mu[k], lim[k], live[k]
                if not len(live):
                    break
    return out, when, log


# ---------------------------------------------------------------- test of a single step
# State found by the referee (ASTRA_R2, section 5): mass from brightness, chain column 118756, step 2304. The step of revision 3 turned its energy from -2.770e-7 to +8.502e-7 km2/s2. End state from an independent integration (DOP853, relative tolerance 3e-14)
CASE = dict(r=(-27176.52603303486, 24765.138096542527, 52122.41638671752), v=(.00040592224156146936, -.0005529860972098119, -.001107556791898234), mu=.07179930823702675, h=31557600.,
            r_end=(1744.6616405638433, 716.801218880288, 799.3535565021875), v_end=(.003104378223037222, .004127300460284147, .0065476270014229844), energy=-2.77008150383e-7, energy_revision_3=8.50152771669e-7)


def energy(r, v, mu):
    return (v**2).sum(0) / 2 - mu / nrm(r)


def step_test(step=drift, random=True):
    """the case of the referee and 40,000 random closed orbits (e up to 0.9995, steps from 0.001 to 30 periods) through one step of 1 year. Returns the numbers and True if all is well. random=False: only the case of the referee"""
    r, v, mu = np.array(CASE['r'])[:, None], np.array(CASE['v'])[:, None], np.array([CASE['mu']])
    R, V = step(r, v, mu, CASE['h'])[:2]
    a, b = float(energy(r, v, mu)[0]), float(energy(R, V, mu)[0])
    o = dict(energy_before=a, energy_after=b, relative_change=abs(b / a - 1), distance_from_independent_end_km=float(nrm(R[:, 0] - np.array(CASE['r_end']))), speed_from_independent_end_km_s=float(nrm(V[:, 0] - np.array(CASE['v_end']))))
    ok = b < 0 and o['relative_change'] < TOL and o['distance_from_independent_end_km'] < 1e-6
    if not random:
        return o, ok
    g = np.random.default_rng(5)
    n = 40000
    mu = GN * 10**g.uniform(17, 19.3, n)
    e = np.where(np.arange(n) % 2, 1 - 10**g.uniform(-3.3, 0, n), g.uniform(0, 1, n))
    P = YR * 10**g.uniform(np.log10(1 / 30), 3, n)
    a = np.cbrt(mu * (P / 2 / np.pi)**2)
    E = np.where(np.arange(n) % 3, g.uniform(-np.pi, np.pi, n), g.normal(0, .05, n))
    N = g.normal(size=(3, 3, n))
    p = N[0] / nrm(N[0])
    q = N[1] - (N[1] * p).sum(0) * p
    q = q / nrm(q)
    f = 1 - e * np.cos(E)
    r = a * (np.cos(E) - e) * p + a * np.sqrt(1 - e**2) * np.sin(E) * q
    v = np.sqrt(mu / a) / f * (-np.sin(E) * p + np.sqrt(1 - e**2) * np.cos(E) * q)
    R, V = step(r, v, mu, YR)[:2]
    x, y = change(mu, basics(r, v, mu), basics(R, V, mu))
    B, C = step(R, V, mu, -YR)[:2]
    M = move(r, v, mu, YR)                                # the other solver of this folder (universal variable, used by the fits)
    t = 1e-9 * a / np.minimum(nrm(R) / a, 1)              # a tiny error in time moves a body near its closest point further
    o.update(random_orbits=n, largest_energy_change=float(np.max(x)), largest_momentum_change=float(np.max(y)), farthest_from_other_solver=float((nrm(R - M) / t).max() * 1e-9), farthest_after_step_back=float((nrm(B - r) / (1e-9 * a / np.minimum(nrm(r) / a, 1))).max() * 1e-9))
    ok = ok and o['largest_energy_change'] < TOL and o['largest_momentum_change'] < TOL and o['farthest_from_other_solver'] < 1e-9 and o['farthest_after_step_back'] < 1e-9
    return o, bool(ok)
