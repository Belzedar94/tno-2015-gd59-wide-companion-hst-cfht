"""Stages after the CFHT fields: Hubble, Gaia check, orbit fits, simulated data, chains, weak years, predictions, survival"""
import json, os
import numpy as np
from .pipe import mad, combine_run03, peaks_run03
from .epochs import P_, rule, season, static_removed, night
from .fields import Field, ready, test, SAT
from .orbit import *
from . import errors, chance, survive

Q = [2.5, 16, 50, 84, 97.5]
GRID = (0., 1., 1.5, 2., 2.5, 3., 5.)                  # m/s at infinity
RISE = 9.
FIELD = .5, 7.                                          # arcsec, zone that the next images have to search
SD = [(p, k) for p in (1, 0) for k in (1, 2)]


def share(out, load, name, parts=2):
    return sorted([f for i in range(parts) for f in load(out, f'{name}_{i}')['fields']], key=lambda f: f['no'])


# ---------------------------------------------------------------- positions and fits
def positions(out, load):
    a, b, h = load(out, 'c2016'), load(out, 'c2023'), load(out, 'hst')
    rows = [dict(name='2016 ' + k, mjd_utc=v['mjd_utc'], E=v['E'], N=v['N'], sn=v['sn'], frames=v['frames']) for k, v in a['bins'].items()]
    rows += [dict(name='Hubble 2020', mjd_utc=h['mjd_utc'], E=h['E'], N=h['N'], sn=h['sn']['target'], frames=len(h['frames'])), dict(name='CFHT 2023', **{k: b['epoch'][k] for k in ('mjd_utc', 'E', 'N', 'sn', 'frames')})]
    with open(P_('ephem_v3.json')) as f:
        t = {e['name']: e['mjd_utc'] for e in json.load(f)['epochs']}
    for r in rows:
        if abs(t[r['name']] - r['mjd_utc']) > 1e-3:
            raise ValueError(f"the stored Horizons vector of {r['name']} belongs to another time")
    ref = [[v['refraction'][k] for k in ('east', 'north')] for v in a['bins'].values()] + [[b['refraction'][k] for k in ('east', 'north')]]
    p, q = share(out, load, 'pair_2016'), share(out, load, 'pair_2023')
    C, info = errors.matrix(p, q, ref)
    core, _ = errors.matrix(p, q, ref, True)
    y = np.array([v for r in rows for v in (r['E'], r['N'])])
    return dict(rows=rows, y=y, C=C, core=core, error_terms=info, refraction=ref)


def arc(P, **k):
    return Arc(np.array(P['y']), np.array(P['C']), **k)


def limit(A, floor, first, prior=1):
    """speed at infinity where chi2 (with the mass term) has risen by RISE above floor: bisection, each step started from the last solutions"""
    lo, hi, P = 0., None, first
    v = 1.
    while hi is None:
        R = A.open(v, prior, P=P)
        if R[3].min() >= floor + RISE:
            hi = v
        else:
            lo, v = v, v + .5
            P = np.c_[P, R[0][:, [int(R[3].argmin())]]][:, -12:]
        if v > 12:
            return None
    for _ in range(12):
        v = (lo + hi) / 2
        R = A.open(v, prior, P=P)
        lo, hi = (lo, v) if R[3].min() >= floor + RISE else (v, hi)
    return (lo + hi) / 2


def scan(A):
    """best open path for every speed of GRID and both mass rules. Revision 3 missed a minimum at 5 m/s, because each mass rule was fitted alone (ASTRA_R2, section 4).
    Here every solution is also a start for the neighbouring speeds, for the other mass rule and for the other side in depth, until no chi2 falls any more. Returns {(prior, place in GRID): result of Arc.best}, number of rounds"""
    B = {(p, i): A.best(A.open(v, p)) for p in (1, 0) for i, v in enumerate(GRID)}
    for turn in range(1, 9):
        old, calm = dict(B), True
        for (p, i), b in old.items():
            S = np.array([old[q, j][3] for q in (1, 0) for j in range(max(0, i - 2), min(len(GRID), i + 3))]).T
            c = A.best(A.open(GRID[i], p, P=np.c_[S, A.mirror(S)]))
            if c[2] < b[2] - 1e-7 * (1 + b[2]):
                B[p, i], calm = c, calm and c[2] > b[2] - 1e-3
        if calm:
            break
    return B, turn


def lowest_open(A, S, prior):
    """open paths with the speed at infinity as a free number, from the parabola up. S: solutions of scan()"""
    P = np.array([np.r_[S[q, i][3], np.sqrt(v)] for q in (1, 0) for i, v in enumerate(GRID) if 0 < v <= 3] + [np.r_[S[q, 0][3], .3] for q in (1, 0)]).T
    b = A.best(A.open(None, prior, P=np.c_[P, A.mirror(P)]))
    return dict(speed_at_infinity_m_s=float(A.speed(b[0])[2][0]), chi2=b[1], chi2_with_mass=b[2])


def closed_fit(A, prior, seeds=None, **k):
    """best closed orbit from random starts and from the given ones on both sides in depth"""
    b = A.best(A.bound(prior, **k))
    if seeds is not None:
        c = A.best(A.bound(prior, P=np.c_[seeds, A.mirror(seeds)], **k))
        b = c if c[2] < b[2] - 1e-4 else b
    return b


def row(A, label, near=None):
    """one line of the table of sensitivity: straight line, best closed orbit, parabola, 1 m/s, limit on the speed at infinity. near: starts from the main fit, (closed, open)"""
    B = closed_fit(A, 1, None if near is None else near[0])
    L = A.best(A.line('free'))
    o = [A.open(v, 1) for v in (0., 1.)]
    c = [A.best(r) for r in o]
    first = np.c_[np.array([q[3] for q in c]).T, o[1][0][:, np.argsort(o[1][3])[1:5]]]
    first = np.c_[first, A.mirror(first)] if near is None else np.c_[first, near[1], A.mirror(near[1])]
    for i, v in enumerate((0., 1.)):
        d = A.best(A.open(v, 1, P=first))
        c[i] = d if d[2] < c[i][2] - 1e-7 else c[i]
    m = min(B[2], *[q[2] for q in c])
    a, e, _ = A.shape(B[0])
    return dict(label=label, numbers=len(A.y), line=L[1], closed=B[1], closed_with_mass=B[2], line_minus_closed=L[1] - B[1], parabola=c[0][1], parabola_with_mass=c[0][2], open_1=c[1][1], open_1_with_mass=c[1][2],
                speed_limit_m_s=limit(A, m, first), closed_a_km=float(a[0]), closed_e=float(e[0]), far_point_over_hill=float(a[0] * (1 + e[0]) / A.hill(10**B[0][6, 0])))


def fits(out, save, load):
    P = positions(out, load)
    A = arc(P)
    R = dict(P, km_per_arcsec=A.k, heliocentric_au=A.r_sun)
    B, B0, Bf = closed_fit(A, 1), closed_fit(A, 0), closed_fit(A, 1, cap=None)
    near = np.array([B[3], B0[3]]).T
    B, B0 = closed_fit(A, 1, near), closed_fit(A, 0, near)

    def closed(b, prior):
        a, e, _ = A.shape(b[0])
        d, v, _ = A.speed(b[0])
        return dict(parameters=7, chi2=b[1], chi2_with_mass=b[2], state=b[0][:, 0], a_km=float(a[0]), e=float(e[0]), mass_kg=float(10**b[0][6, 0]), far_point_over_hill=float(a[0] * (1 + e[0]) / A.hill(10**b[0][6, 0])), distance_2020_km=float(d[0]), speed_2020_m_s=float(v[0]),
                    offsets=(A.path(b[0], range(5))[:, :, 0] - np.array(P['y']).reshape(-1, 2)).tolist(), per_epoch=[float(x) for x in np.array((A.y - A.path(b[0], range(5)).reshape(-1))**2 / np.diag(A.C)).reshape(-1, 2).sum(1)])
    F = dict(fixed_angle=dict(parameters=2, chi2=A.fixed_angle()))
    for k, n in (('vector', 2), ('vector3', 3), ('plane', 4), ('free', 6), ('tide', 6)):
        b = A.best(A.line(k))
        F['line_' + k] = dict(parameters=n, chi2=b[1], state=b[0][:, 0])
    F['closed_mass_prior'], F['closed_free_mass'], F['closed_no_hill_limit'] = closed(B, 1), closed(B0, 0), closed(Bf, 1)
    S, turns = scan(A)
    for p, k in ((1, 'open'), (0, 'open_free_mass')):
        F[k] = []
        for i, v in enumerate(GRID):
            b = S[p, i]
            d, u, w = A.speed(b[0])
            F[k].append(dict(speed_at_infinity_m_s=v, parameters=6, chi2=b[1], chi2_with_mass=b[2], mass_kg=float(10**b[0][6, 0]), depth_arcsec=float(b[0][2, 0]), distance_2020_km=float(d[0]), speed_2020_m_s=float(u[0]), state=b[0][:, 0], later=dict(zip(LATER, A.path(b[0], [5, 6])[:, :, 0].tolist()))))
        F[k + '_lowest'] = lowest_open(A, S, p)
    R['rounds_of_the_open_scan'] = turns
    start = np.array([S[p, i][3] for p in (1, 0) for i in (0, 1, 2)]).T
    start = np.c_[start, A.mirror(start)]
    R['speed_limit_free_mass_m_s'] = limit(A, min(F['closed_free_mass']['chi2'], *[q['chi2'] for q in F['open_free_mass']]), start, 0)
    R['families'] = F
    R['near'] = dict(closed=near, open=np.array([S[p, i][3] for p in (1, 0) for i in (0, 1)]).T)
    R['sensitivity'] = [row(A, 'as used here', (near, R['near']['open']))]
    save(out, 'fits', R)


W = lambda C, f: np.diag(f) @ np.array(C) @ np.diag(f)


def cases(out, save, load, part):
    """the fits repeated with other errors, other positions or one epoch less"""
    P = load(out, 'fits')
    near = np.array(P['near']['closed']), np.array(P['near']['open'])
    y, C = np.array(P['y']), np.array(P['C'])
    c, s = load(out, 'c2016')['without_1909513p']['feb_mar'], load(out, 'c2023')['search']
    z1, z2 = y.copy(), y.copy()
    z1[:2] = c['E'], c['N']
    z2[8:] = s['E'], s['N']
    g = np.array(P['error_terms']['colour_vector'])
    with open(P_('revision2_positions.json')) as f:
        q = json.load(f)['positions']
    L = [('errors from the core of the artificial pairs only', y, P['core']),
         ('2023 errors doubled', y, W(C, np.r_[np.ones(8), 2, 2])),
         ('2016 errors doubled', y, W(C, np.r_[np.full(6, 2.), np.ones(4)])),
         ('without frame 1909513p (first group from two frames, errors times 1.25)', z1, W(C, np.r_[np.full(2, 1.25), np.ones(8)])),
         ('2023 position of the search stage (one cosmic ray not removed)', z2, C),
         ('color difference five times larger (1.25 mag)', y, C + 24 * np.outer(g, g)),
         ('positions and errors of revision 2 (damaged columns not masked)', np.array([v for r in q for v in (r['E'], r['N'])]), np.diag([r['sigma']**2 for r in q for _ in (0, 1)]))]
    n = int(part)
    T = [row(Arc(b, d), a, near) for a, b, d in L[n::2]]
    D = []
    for i, m in enumerate(FIT):                         # each epoch left out
        k = [j for j in range(10) if j // 2 != i]
        if m != 'Hubble 2020' and i % 2 == n:
            a = Arc(y[k], C[np.ix_(k, k)], names=[x for x in FIT if x != m])
            D.append(dict(place=i, left_out=m, line=a.best(a.line('free'))[1], closed=closed_fit(a, 1, near[0])[1]))
    save(out, f'cases_{n}', dict(rows=T, places=list(range(len(L)))[n::2], left_out=D))


# ---------------------------------------------------------------- simulated data
def boot(out, save, load, truth, n=400, seed=11):
    """data sets made from the best closed orbit or from the best straight line, with errors drawn from the real artificial pairs (not from a Gaussian) plus the other terms; both families are fitted to each"""
    F = load(out, 'fits')
    A = arc(F)
    rng = np.random.default_rng([seed, int(truth == 'line')])
    t = F['families']['closed_mass_prior' if truth == 'closed' else 'line_free']['state']
    m = A.path(np.array(t)[:, None], range(5), 'gravity' if truth == 'closed' else 'line').reshape(-1)
    a, b, _ = errors.tables(share(out, load, 'pair_2016'), share(out, load, 'pair_2023'))
    E = np.zeros((10, n))
    E[:6], E[8:] = a[rng.integers(0, len(a), n)].T, b[rng.integers(0, len(b), n)].T
    E[6:8] = rng.normal(0, errors.HST, (2, n))
    i = [0, 1, 2, 3, 4, 5, 8, 9]
    E[i] += rng.normal(0, errors.FRAME, (8, n))
    E += np.array(F['error_terms']['colour_vector'])[:, None] * rng.normal(size=n)
    Y = m[:, None] + E
    L = np.min([A.line('free', Y=Y, P=np.tile(np.array([[-2.2], [-1.], [q], [.4], [-.4], [0.]]), n))[2] for q in (-1, 1)], 0)
    S = A.bound(1)
    k = np.argsort(S[3])
    P = [S[0][:, k[0]]]
    for j in k[1:]:
        if len(P) < 3 and min(np.abs(S[0][2:6, j] - q[2:6]).max() for q in P) > .5:
            P.append(S[0][:, j])
    B = np.min([A.bound(1, P=np.tile(p[:, None], n), Y=Y)[2:] for p in P], 0)
    o = F['families']
    ob = o['line_free']['chi2'], o['closed_mass_prior']['chi2']
    save(out, 'boot_' + truth, dict(truth=truth, data_sets=n, line_percentiles=np.percentile(L, Q).tolist(), closed_percentiles=np.percentile(B[0], Q).tolist(), difference_percentiles=np.percentile(L - B[0], Q).tolist(),
                                    line_as_high=int((L >= ob[0]).sum()), closed_as_high=int((B[0] >= ob[1]).sum()), difference_as_high=int((L - B[0] >= ob[0] - ob[1]).sum()), observed=dict(line=ob[0], closed=ob[1])))


# ---------------------------------------------------------------- chains
def chain(out, save, load, prior, seed):
    A = arc(load(out, 'fits'))
    if prior >= 2:                                       # 2: open paths, mass from the brightness; 3: open paths, flat in log mass
        S, acc = A.chains(int(prior == 2), seed, open_paths=True)
    else:
        S, acc = A.chains(prior, seed)
    np.savez(os.path.join(out, f'chain_{prior}_{seed}.npz'), S=S)
    save(out, f'chain_{prior}_{seed}', dict(prior=prior, seed=seed, states=S.shape[1], accepted=acc))


def draws(out, prior, seeds=(1, 2)):
    return [np.load(os.path.join(out, f'chain_{prior}_{k}.npz'))['S'] for k in seeds]


def pc(x):
    return [float(v) for v in np.percentile(x, Q)]


def places(A, S, mode='gravity'):
    o = {}
    for j in range(5, 9):
        x, y = A.path(S, [j], mode)[0]
        C = np.cov(np.array([x, y]))
        o[A.all[j]] = dict(mjd_utc=float(A.utc[j]), E=pc(x), N=pc(y), separation=pc(np.hypot(x, y)), position_angle=pc((np.degrees(np.arctan2(x, y)) - 270) % 360 - 90 + 0.), mean=[float(x.mean()), float(y.mean())], covariance=C.tolist())
    return o


def summary(A, S):
    R, V = A.state(S)
    m = 10**S[6]
    a, e, h = A.shape(S)
    H, u, ob = A.hill(m), h / nrm(h), np.radians(23.4393)
    ci = -np.sin(ob) * u[1] + np.cos(ob) * u[2]
    pj = float(np.hypot(*A.y[6:8]) * A.k)
    d, v, _ = A.speed(S)
    r = A.resid(S)
    return dict(percentiles=Q, states=int(S.shape[1]), lowest_chi2=float((r**2).sum(0).min()), a_km=pc(a), e=pc(e), mass_kg=pc(m), P_yr=pc(2 * np.pi * np.sqrt(a**3 / (GN * m)) / YR), hill_km=pc(H), a_over_hill=pc(a / H), far_point_over_hill=pc(a * (1 + e) / H), share_far_point_above_0p7_hill=float((a * (1 + e) > .7 * H).mean()),
                projected_2020_over_hill_after_the_fit=pc(pj / H), closest_km=pc(a * (1 - e)), inclination_to_ecliptic_deg=pc(np.degrees(np.arccos(np.clip(ci, -1, 1)))), retrograde_share=float((ci < 0).mean()), speed_2020_m_s=pc(v), escape_speed_2020_m_s=pc(np.sqrt(2 * GN * m / nrm(R)) * 1e3), share_a_above_103500_km=float((a > 103500).mean()), later=places(A, S))


def after(out, save, load):
    F = load(out, 'fits')
    A = arc(F)
    R, M = {}, {}
    for p, l in ((1, 'mass_prior'), (0, 'flat_log_mass')):
        a, b = draws(out, p)
        S = np.c_[a, b]
        R[l] = summary(A, S)
        x, y = summary(A, a), summary(A, b)
        R[l]['two_chains'] = dict(a_km=[x['a_km'][2], y['a_km'][2]], e=[x['e'][2], y['e'][2]], retrograde_share=[x['retrograde_share'], y['retrograde_share']], largest_difference_of_medians_in_sd=float(max(abs(np.median(a[i]) - np.median(b[i])) / S[i].std() for i in range(7))))
        k = np.linspace(0, S.shape[1] - 1, 1200).astype(int)
        M['late_' + l] = np.array([A.path(S[:, k], [j])[0] for j in (5, 6)]).astype(np.float32)
        M['states_' + l] = S[:, k[::6]].astype(np.float32)
    for p, l, n in ((3, 'open_paths_flat_log_mass', 'open_flat'), (2, 'open_paths', 'open')):
        a, b = draws(out, p)
        S = np.c_[a, b]
        d, v, w = A.speed(S)
        R[l] = dict(percentiles=Q, states=int(S.shape[1]), speed_at_infinity_m_s=pc(w), speed_2020_m_s=pc(v), distance_2020_km=pc(d), later=places(A, S), mass_kg=pc(10**S[6]), two_chains=dict(speed_at_infinity_m_s=[float(np.median(A.speed(a)[2])), float(np.median(A.speed(b)[2]))]))
        k = np.linspace(0, S.shape[1] - 1, 1200).astype(int)
        M['late_' + n] = np.array([A.path(S[:, k], [j])[0] for j in (5, 6)]).astype(np.float32)
        M['states_' + n] = S[:, k[::6]].astype(np.float32)
    # how well one or two more epochs would separate the families: positions with 0.05 arcsec errors drawn from open paths, tested against the closed family
    R['next_epochs'] = {}
    for m, u, w in (('mass_prior', 1, 2), ('flat_log_mass', 0, 3)):
        T = R['next_epochs'][m] = {}
        C, S = np.concatenate(draws(out, u), 1), np.concatenate(draws(out, w), 1)
        C = C[:, np.linspace(0, C.shape[1] - 1, 6000).astype(int)]
        rng = np.random.default_rng(4)
        O = S[:, rng.integers(0, S.shape[1], 1500)]
        c = np.array([A.path(C, [j])[0] for j in (5, 6)])
        o = np.array([A.path(O, [j])[0] for j in (5, 6)])
        own = c[:, :, rng.integers(0, c.shape[2], 1500)]
        for l, js in (('2027 only', [0]), ('2027 and 2028', [0, 1])):
            def dist(z):
                z = z + rng.normal(0, .05, z.shape)
                q = np.array([((z[js, :, i][:, :, None] - c[js])**2).sum((0, 1)).min() for i in range(z.shape[2])])
                return np.sqrt(q)
            a, b = dist(own), dist(o)
            cut = float(np.percentile(a, 97.5))
            T[l] = dict(cut_arcsec=cut, share_of_open_paths_outside_closed_places=float((b > cut).mean()))
    # which share of the tracks a search between 0.5 and 7 arcsec can see at all, in both years together, and the parts of the ring that matter
    R['joint_coverage'] = dict(field_arcsec=list(FIELD), cell='1 arcsec in radius by 45 degrees in position angle', families={})
    cells = [set(), set()]
    for k, l in ((1, 'mass_prior'), (0, 'flat_log_mass'), (2, 'open_paths'), (3, 'open_paths_flat_log_mass')):
        S = np.concatenate(draws(out, k), 1)
        q = np.array([A.path(S, [j])[0] for j in (5, 6)])
        r = np.hypot(q[:, 0], q[:, 1])
        g = (r >= FIELD[0]) & (r <= FIELD[1])
        for i in (0, 1):
            c = np.floor(r[i]).astype(int) * 8 + (np.degrees(np.arctan2(q[i, 0], q[i, 1])) % 360 // 45).astype(int)
            u, n = np.unique(c[g[i]], return_counts=True)
            cells[i] |= set(u[n >= .01 * S.shape[1]].tolist())
        R['joint_coverage']['families'][l] = dict(tracks=int(S.shape[1]), closer_than_field=(r < FIELD[0]).sum(1).tolist(), beyond_field=(r > FIELD[1]).sum(1).tolist(), largest_arcsec=r.max(1).tolist(), inside_2027=float(g[0].mean()), inside_2028=float(g[1].mean()), inside_both=float(g.all(0).mean()))
    R['joint_coverage']['cells_with_1_per_cent_of_a_family'] = [len(c) for c in cells]
    # Hill radius from the mass prior alone, before any orbit fit
    pj, p16 = float(np.hypot(*A.y[6:8]) * A.k), float(max(np.hypot(*(A.y[2 * i:2 * i + 2])) * A.dist[i] / AS for i in range(3)))
    m = MASS0 * 10**(SMASS * np.array([1.959963985, 1., 0., -1., -1.959963985]))
    R['hill_prior_only'] = dict(percentiles=Q, projected_2020_km=pj, projected_2020_over_hill=(pj / A.hill(m)).tolist(), largest_projected_2016_km=p16, largest_projected_2016_over_hill=(p16 / A.hill(m)).tolist(), mass_needed_for_2020_kg=float(3 * MSUN * (pj / (A_HEL * (1 - E_HEL) * AU))**3))
    v = max(F['sensitivity'][0]['speed_limit_m_s'], F['speed_limit_free_mass_m_s'])
    R['chance'] = chance.table(v)
    H, alb = 7.3, .15
    h = load(out, 'hst')
    r = h['F606W']['ratio']
    H1 = H + 2.5 * np.log10(1 + r)
    dm = -2.5 * np.log10(r)
    size = lambda h_: float(1329 / alb**.5 * 10**(-h_ / 5))
    R['bodies'] = dict(H_total=H, albedo_assumed=alb, density_assumed_g_cm3=1., H_primary=float(H1), H_companion=float(H1 + dm), primary_km=size(H1), companion_km=size(H1 + dm), magnitude_difference_F606W=float(dm), error=float(2.5 / np.log(10) * h['F606W']['err'] / r))
    save(out, 'after', R)
    np.savez(os.path.join(out, 'after_maps.npz'), **M)


CHOSEN = 200
RUNS = {'1': (1, 0.), '2': (2, 0.), '4': (4, 0.), 'nudged': (1, 1e-12)}          # steps in one year, relative change of the start


def chosen(out, prior):
    """states drawn evenly from both chains of a mass rule: their columns and the states. They are 200 columns of a chain, not 200 independent measurements"""
    S = np.concatenate(draws(out, prior), 1)
    k = np.linspace(0, S.shape[1] - 1, CHOSEN).astype(int)
    return k, S[:, k]


def last(out, save, load, which, years=1e5):
    """survival of the chosen states of both mass rules together"""
    n, nudge = RUNS[which]
    A = arc(load(out, 'fits'))
    test, ok = survive.step_test()
    if not ok:
        raise survive.StepError('the test of a single step fails: ' + json.dumps(test))
    X = np.concatenate([chosen(out, p)[1] for p in (1, 0)], 1)
    if nudge:
        X = X * (1 + nudge * np.random.default_rng(9).choice([-1, 1], X.shape))
    o, w, g = survive.run(A, X, years, n)
    save(out, f'last_{which}', dict(steps_per_year=n, nudge=nudge, years=years, outcome=o, year_of_loss=w, log=g, step_test=test))


def survival(out, load):
    """joins the runs: counts for each mass rule, and one line for each state"""
    A = arc(load(out, 'fits'))
    Q = {k: load(out, f'last_{k}') for k in RUNS}
    ob = np.radians(23.4393)
    O, L = {}, []
    for i, (p, l) in enumerate(((1, 'mass_prior'), (0, 'flat_log_mass'))):
        k, X = chosen(out, p)
        a, e, h = A.shape(X)
        retro = -np.sin(ob) * h[1] + np.cos(ob) * h[2] < 0
        f = a * (1 + e) / A.hill(10**X[6])
        Y = {q: np.array(v['outcome'][i * CHOSEN:(i + 1) * CHOSEN]) for q, v in Q.items()}
        T = {q: v['year_of_loss'][i * CHOSEN:(i + 1) * CHOSEN] for q, v in Q.items()}
        c = lambda y, g: [int(((y == 0) & g).sum()), int(g.sum())]
        steps = [Y[q] for q in ('1', '2', '4')]
        O[l] = dict(states=CHOSEN, years=Q['1']['years'], runs={q: dict(survive=int((y == 0).sum()), left=int((y == 1).sum()), close=int((y == 2).sum()), prograde=c(y, ~retro), retrograde=c(y, retro), far_point_below_half_hill=c(y, f < .5), far_point_above_half_hill=c(y, f >= .5)) for q, y in Y.items()},
                    fewest_survivors=int(min((y == 0).sum() for y in steps)), most_survivors=int(max((y == 0).sum() for y in steps)), same_outcome_at_all_steps=int(((steps[0] == steps[1]) & (steps[1] == steps[2])).sum()), survival_changes_when_nudged=int(((Y['1'] == 0) != (Y['nudged'] == 0)).sum()))
        for j in range(CHOSEN):
            L.append([l, j, int(k[j])] + [repr(float(x)) for x in X[:, j]] + ['%.1f' % a[j], '%.6f' % e[j], '%.4f' % f[j], int(retro[j])] + [x for q in RUNS for x in (survive.OUTCOME[Y[q][j]], T[q][j])])
    G = [v['log'] for v in Q.values()]
    O['steps'] = dict(two_body_steps=sum(g['steps'] for g in G), divided=sum(g['divided'] for g in G), largest_energy_change=max(g['energy'] for g in G), largest_momentum_change=max(g['momentum'] for g in G), largest_root_error=max(g['root'] for g in G), limit=survive.TOL, looked_at='years 1, 11, 21 and so on to 99,991, and year 100,000, the same for every step size')
    O['test_of_one_step'] = dict(Q['1']['step_test'], energy_after_with_the_step_of_revision_3=survive.CASE['energy_revision_3'])
    return O, L


# ---------------------------------------------------------------- weak years and the rule frozen before the 2015 and 2016 images were opened
def box(year):
    with open(P_('pred_2016.json')) as f:
        p = json.load(f)
    q = p['pred']['three_epochs']['2016.34' if year == 2016 else '2015.35']
    return [q['E'][0] - .2, q['E'][-1] + .2, q['N'][0] - .2, q['N'][-1] + .2]


def frozen(year, F):
    """the frozen rule, word for word, with the stack of run 03. The same box is also turned around the target to see how often it passes by chance"""
    s = Field(F, 0).maps()
    m, e = combine_run03(s.V, s.S)
    L = peaks_run03(m, e)
    b = box(year)

    def passes(b, turn=0.):
        c, d = np.cos(turn), np.sin(turn)
        O = []
        for i, p in enumerate(L):
            x, y = c * p['E'] - d * p['N'], d * p['E'] + c * p['N']
            if b[0] <= x <= b[1] and b[2] <= y <= b[3] and p['sn'] >= 3 and .08 <= p['ratio'] <= .3:
                O.append(dict(rank=i + 1, **{k: p[k] for k in ('sn', 'E', 'N', 'ratio')}))
        return O
    O = passes(b)
    T = [len(passes(b, t)) > 0 for t in np.radians(np.arange(40, 321, 10))]
    ring = np.pi * (5**2 - 1.2**2)
    g = np.linspace(b[0], b[1], 600)
    h = np.linspace(b[2], b[3], 600)
    X, Y = np.meshgrid(g, h)
    r = np.hypot(X, Y)
    return dict(frames=len(s), box=b, box_share_of_ring=float(((r > 1.2) & (r < 5)).mean() * (b[1] - b[0]) * (b[3] - b[2]) / ring), peaks=len(L), strongest=L[0], in_box=O[0] if O else None, passed=bool(O), turned_boxes_that_pass=[int(sum(T)), len(T)])


def weak(out, save, load, year):
    R = rule()
    F0 = load(out, 'fits')
    A = arc(F0)
    X = np.array(F0['families']['closed_mass_prior']['state'])[:, None]
    from .target import joint_value
    o = {}
    if year in (2015, 2016):
        G = ready(season(f'cfht{year}.npz'))
        o['frozen_rule_static_sky_left_in'] = frozen(year, G)
        del G
        G = ready(static_removed(year))
        o['frozen_rule_static_sky_removed'] = frozen(year, G)
    else:
        G, info = night('decam2018.npz', 30000)
        G = ready(G)
        o['primary_sn'] = info['primary_sn']
    if year != 2016:
        j = 7 if year == 2015 else 8
        E, N = A.path(X, [j])[0][:, 0]
        s = Field(G, 0)
        v, e, k = joint_value(s, np.arange(len(s)), E, N, R)
        t = test(s, R)
        o.update(predicted_place=[float(E), float(N)], ratio=v, err=e, frames=k, uniform_search={k: t[k] for k in ('sn', 'next_sn', 'E', 'N', 'ratio', 'promoted', 'eligible')})
    save(out, f'weak_{year}', o)


def run(name, out, save, load, *a):
    if name == 'hst':
        from . import hst
        v = hst.Visit()
        o = hst.measure(v)
        o['planted'] = hst.pairs({f: o[f]['ratio'] for f in ('F606W', 'F814W')})
        save(out, 'hst', o)
        v = hst.Visit()
        np.savez(os.path.join(out, 'hst_maps.npz'), hst_cd=v.CD, **{'hst_' + f: v.stack(f).astype(np.float32) for f in ('target', 'sky', 'detector')})
    elif name == 'gaia':
        from .astrom import check
        save(out, 'gaia', check())
    elif name == 'fits':
        fits(out, save, load)
    elif name == 'cases':
        cases(out, save, load, a[0])
    elif name == 'alone':
        from .fields import repeated_alone
        E, t = share(out, load, 'empty_2023'), load(out, 'c2023')['search']['sn']
        save(out, f'alone_2023_{a[0]}', repeated_alone([f for f in E if not f['lost'] and f['sn'] >= t], load(out, 'empty_2023_0')['passes'], int(a[0]), int(a[1])))
    elif name == 'split':
        from .target import split_night
        save(out, 'split_2023', split_night(rule(), [f['img'] for f in sorted(load(out, 'c2023')['frames'], key=lambda f: f['mjd_utc'])]))
    elif name == 'boot':
        boot(out, save, load, a[0])
    elif name == 'chain':
        chain(out, save, load, int(a[0]), int(a[1]))
    elif name == 'after':
        after(out, save, load)
    elif name == 'last':
        last(out, save, load, a[0])
    elif name == 'weak':
        weak(out, save, load, int(a[0]))
    else:
        raise SystemExit(f'unknown stage {name}')
