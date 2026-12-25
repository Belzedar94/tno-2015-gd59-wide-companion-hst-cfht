"""One estimator for every CFHT field (data/protocol_v2.json): the target, artificial primaries on empty sky and artificial pairs all pass through Field and test()"""
import gc
import numpy as np
from .pipe import *
from .epochs import MARGIN, static_removed, night, stamp
from .patient import again

SPACING = 56                    # px between planted primaries of one pass (10.5 arcsec), more than twice the search radius
PER_PASS = {2016: 14, 2023: 25}
SAT = {2016: 40000, 2023: 60000}


def ready(F, keep=False):
    """all primaries of a frame removed, matched-filter image and static light prepared once"""
    for f in F:
        P = f['psf']['P']
        k, n2 = P[::-1, ::-1].astype(np.float32), float((P**2).sum())
        ok = np.isfinite(f['zs'])
        z = np.nan_to_num(f['zs']).astype(np.float32)
        for x in f['fields']:
            if x:
                cut_out(z, P, *x['c'], x['fl'])
        z[~ok] = 0
        m = fftconvolve(z, k, mode='same') / n2
        if not ok.all():                                # share of the PSF weight on pixels with data
            c = fftconvolve(ok.astype(np.float32), k**2, mode='same') / n2
            m /= np.maximum(c, .5)
            ok = ok & (c > .9)
        m = m.astype(np.float32)
        f['ok'], f['full'] = ok, bool(ok.all())
        f['ms'] = spline_filter(m, order=3, output=np.float32)
        f['mm'] = np.where(ok, m, np.nan)
        f['st'] = (fftconvolve(np.where(np.isfinite(f['zs']), f['z'] - np.nan_to_num(f['zs']), 0), k, mode='same') / n2).astype(np.float32)
        if not keep:
            f.pop('z'), f.pop('zs')
    gc.collect()
    return F


class Field:
    """field i of a set of frames: flux ratios V, static light T at any offsets, error S of each frame"""

    def __init__(s, F, i=0):
        s.F = [f for f in F if i < len(f['fields']) and f['fields'][i]]
        s.x = [f['fields'][i] for f in s.F]
        s.t = np.array([f['mjd'] for f in s.F])
        s.md, s.S = [], []
        for f, x in zip(s.F, s.x):
            cx, cy = x['c']
            b = f['mm'][max(0, int(cy) - 90):int(cy) + 91, max(0, int(cx) - 90):int(cx) + 91]
            b = b[np.isfinite(b)]
            md = np.median(b)
            s.md.append(float(md))
            s.S.append(float(1.4826 * np.median(abs(b - md)) / x['fl']))
        s.S = np.array(s.S)

    def __len__(s):
        return len(s.F)

    def at(s, E, N):
        """E, N: one array for all frames, or a list with one array for each frame. Values outside the cutout, or on pixels without data, are NaN"""
        V, T = [], []
        for k, (f, x) in enumerate(zip(s.F, s.x)):
            e, n = (E[k], N[k]) if isinstance(E, list) else (E, N)
            J, (cx, cy) = f['J'], x['c']
            px, py = cx + J[0, 0] * e + J[0, 1] * n, cy + J[1, 0] * e + J[1, 1] * n
            ny, nx = f['ok'].shape
            v = (map_coordinates(f['ms'], [py, px], order=3, prefilter=False, mode='constant') - s.md[k]) / x['fl']
            g = 1. if f['full'] else map_coordinates(f['ok'].astype(np.float32), [py, px], order=1, mode='constant')
            V.append(np.where((px > H) & (px < nx - H - 1) & (py > H) & (py < ny - H - 1) & (g > .99), v, np.nan))
            T.append(map_coordinates(f['st'], [py, px], order=1, mode='constant') / x['fl'])
        return np.array(V, np.float32), np.array(T, np.float32)

    def maps(s):
        s.V, s.T = s.at(EE, NN)
        return s

    def stack(s, rule, use=None, static=True):
        k = np.arange(len(s)) if use is None else np.asarray(use)
        m, e, fr = combine(s.V[k], s.S[k], s.T[k] if static else None, rule)
        z, L, c = find(m, e, fr, rule)
        return z, L, dict(c, promoted=promoted(L, rule), eligible=c['searchable'] >= rule['min_searchable_area']), (m, e, fr)

    def near(s, rule, use, p, r=.6):
        """strongest peak of a subset of the frames within r arcsec of p"""
        L = [q for q in s.stack(rule, use)[1] if np.hypot(q['E'] - p[0], q['N'] - p[1]) < r]
        return L[0] if L else None

    def frame_values(s, E, N):
        """flux ratio and static light of every frame at one place"""
        V, T = s.at(np.array([E]), np.array([N]))
        return V[:, 0], T[:, 0]


def score(V, S, T, rule):
    """chi2 gain of a point source with the sign kept, after the rule of the stack; last axes free"""
    m, e, _ = combine(V, S, T, rule)
    return m * abs(m) / e**2


def test(s, rule, bins=None, halves=False):
    """result row of one field"""
    s.maps()
    z, L, c, _ = s.stack(rule)
    _, L0, c0, _ = s.stack(rule, static=False)
    p, q = L[0], L0[0]
    o = dict(frames=len(s), sn=p['sn'], next_sn=L[1]['sn'] if len(L) > 1 else 0., E=p['E'], N=p['N'], ratio=p['ratio'], err=p['err'], searchable=c['searchable'], eligible=c['eligible'], promoted=c['promoted'],
             static_max=float(abs(s.frame_values(p['E'], p['N'])[1]).max()), sn_no_mask=q['sn'], next_sn_no_mask=L0[1]['sn'] if len(L0) > 1 else 0., static_max_no_mask=float(abs(s.frame_values(q['E'], q['N'])[1]).max()), promoted_no_mask=c0['promoted'])
    r, k, out = refine(s, rule, p)
    o['fit'] = dict(E=r['E'], N=r['N'], ratio=r['ratio'], err=r['err'], sn=r['sn'], frames=len(k), left_out=out) if r else None
    if halves:
        n = len(s)
        q = [refine(s, rule, p, g)[0] for g in (np.arange(n // 2), np.arange(n // 2, n))]
        o['halves'] = [[b['E'], b['N'], b['sn']] if b else None for b in q]
    if bins:
        B = [refine(s, rule, p, j)[0] if len(j) >= 2 else None for j in (np.where((s.t > a) & (s.t < b))[0] for a, b in bins)]
        o['bins'] = [[b['E'], b['N'], b['ratio'], b['sn']] if b else None for b in B]
    return o


def lattice(rng, x0, x1, y0, y1):
    """points on a square grid of SPACING px with a random origin"""
    X = np.arange(x0 + rng.uniform(0, SPACING), x1, SPACING)
    Y = np.arange(y0 + rng.uniform(0, SPACING), y1, SPACING)
    return np.array([(x, y) for x in X for y in Y]).reshape(-1, 2)


def base(year, rule):
    """what the planting needs from the untouched frames: place, flux, pointing error and star images of each frame; and the flux ratio of the target by the rule"""
    F = static_removed(2016) if year == 2016 else night('cfht2023.npz', SAT[2023])[0]
    o = []
    for f in F:
        t = f['fields'][0]
        b = dict(img=f['img'], c=t['c'], fl=t['fl'], xy=np.array(f['xy']), off=t['c'] - np.array(f['xy']), o0=f.get('o0', np.zeros(2)), shape=f['z'].shape, J=f['J'], sg=f['sg'], S=f['S'], bad=f.get('bad'), P=f['psf']['P'], z=f['z'])
        if year == 2016:
            b['ok'] = np.isfinite(f['zs'])
            b['bright'] = maximum_filter(fftconvolve(b['z'], b['P'][::-1, ::-1], mode='same') / np.sqrt((b['P']**2).sum()) / b['sg'], 29)
        o.append(b)
    t = test(Field(ready(F), 0), rule)['fit']['ratio']
    return o, t


def places(year, B, rng):
    """2016: for every frame, places on empty sky, 48 px from the edges, 56 px from the target, static sky known, no star brighter than S/N 1000 within 14 px (the frame rule of the target). 2023: shifts of the whole track, the same in every frame"""
    if year == 2016:
        G = []
        for b in B:
            ny, nx = b['shape']
            q = lattice(rng, MARGIN, nx - MARGIN - 1, MARGIN, ny - MARGIN - 1)
            g = [p for p in q if np.hypot(*(p - b['c'])) >= SPACING and b['ok'][int(p[1]) - 36:int(p[1]) + 37:6, int(p[0]) - 36:int(p[0]) + 37:6].mean() > .98 and b['bright'][int(p[1]), int(p[0])] < 1000]
            G.append(np.array(g).reshape(-1, 2)[rng.permutation(len(g))])
        return G, min(len(g) for g in G)
    C = np.array([b['c'] for b in B])
    n = np.array([b['shape'] for b in B])
    lo, hi = (MARGIN - C).max(0), (n[:, ::-1] - MARGIN - 1 - C).min(0)
    q = lattice(rng, lo[0], hi[0], lo[1], hi[1])
    q = q[np.hypot(*q.T) >= SPACING]
    return q[rng.permutation(len(q))], len(q)


def plan(year, B, kind, total):
    """number of fields in each pass, until the total is reached"""
    N = []
    while sum(N) < total:
        n = min(PER_PASS[year], places(year, B, np.random.default_rng([year, kind, len(N)]))[1])
        N.append(min(n, total - sum(N)))
    return N


def one_pass(year, B, rule, ratio, n, seed, bins=None, pick=None):
    """one full reduction of the season from raw cutouts with n planted primaries. ratio: flux ratio of the planted companions, or None for empty fields.
    pick (2023 only): plant this one primary alone, at the same place and from the same stars as in the full pass; its photon noise is drawn anew"""
    rng = np.random.default_rng(seed)
    K = []
    G, _ = places(year, B, rng)
    truth = []
    for j in range(n):
        r, a = rng.uniform(*rule['planted_companion']['separation_arcsec']), rng.uniform(0, 2 * np.pi)
        truth.append((ratio, r * np.sin(a), r * np.cos(a)) if ratio else None)
    if year == 2016:
        plants = {}
        for b, g in zip(B, G):
            L = []
            for j in range(n):
                x, y = g[j] + b['o0']
                L.append(dict(x=x, y=y, xy=(x - b['off'][0], y - b['off'][1]), flux=b['fl'], star=stamp(b['z'], b['sg'], b['S'], SAT[2016], rng, b['bad']) or (b['P'], 0., 0.), rng=rng, comp=(ratio, *(b['J'] @ np.array(truth[j][1:]))) if ratio else None))
            plants[b['img']] = L
        F = static_removed(2016, plants)
        where = [[[round(float(v), 1) for v in g[j]] for g in G] for j in range(n)]
    else:
        plants = []
        for j in range(n):
            plants.append(dict(d=G[j], off=np.mean([b['off'] for b in B], 0), flux={b['img']: b['fl'] for b in B}, star={b['img']: stamp(b['z'], b['sg'], b['S'], SAT[2023], rng) or (b['P'], 0., 0.) for b in B}, comp=truth[j], rng=rng))
        where = [[round(float(v), 1) for v in G[j]] for j in range(n)]
        if pick is not None:
            plants, where, truth, n = [plants[pick]], [where[pick]], [truth[pick]], 1
        F = night('cfht2023.npz', SAT[2023], plants, {b['img'] for b in B})[0]
    ready(F)
    for j in range(n):
        s = Field(F, j + 1)
        if len(s) < 6:
            K.append(dict(frames=len(s), lost=True, where=where[j], truth=truth[j]))
            continue
        e = np.array([np.array(x['c']) - (np.array(f['xy']) + plants[j]['off'] + plants[j]['d'] if year == 2023 else np.array([plants[f['img']][j]['x'], plants[f['img']][j]['y']]) - f['o0']) for f, x in zip(s.F, s.x)])
        K.append(dict(test(s, rule, bins, bool(ratio) and year == 2023), centre_error_px=float(np.median(np.hypot(*e.T))), lost=False, where=where[j], truth=truth[j]))
    return K


def controls(year, kind, part, parts):
    """kind 0: empty fields (artificial primary only), kind 1: artificial pairs. One share of the passes"""
    from .epochs import rule
    from .target import BINS
    R = rule()
    B, t = base(year, R)
    N = plan(year, B, kind, R['fields_per_season'])
    O = []
    for p in range(part, len(N), parts):
        for j, k in enumerate(again(one_pass, year, B, R, t if kind else None, N[p], [year, kind, p], list(BINS.values()) if year == 2016 and kind else None)):
            O.append(dict(k, no=sum(N[:p]) + j, passno=p))
    return dict(year=year, kind=('empty', 'pair')[kind], planted_ratio=t if kind else None, passes=N, fields=O)


def repeated_alone(high, passes, part, parts):
    """2023: the empty fields as strong as the target, each planted alone. high: their rows, passes: number of fields in each pass"""
    from .epochs import rule
    R = rule()
    B, _ = base(2023, R)
    O = []
    for f in high[part::parts]:
        p = f['passno']
        k = again(one_pass, 2023, B, R, None, passes[p], [2023, 0, p], pick=f['no'] - sum(passes[:p]))[0]
        if k['where'] != f['where']:
            raise ValueError('the repeated field lies at another place')
        O.append(dict(no=f['no'], sn_among_others=f['sn'], centre_error_among_others_px=f['centre_error_px'], **({'lost': True} if k['lost'] else {q: k[q] for q in ('lost', 'sn', 'next_sn', 'ratio', 'promoted', 'eligible', 'static_max', 'centre_error_px', 'frames')})))
    return O


def refine(s, rule, p, use=None):
    """position stage, the same for every field: a frame is left out if anywhere within 0.6 arcsec of the peak it differs by more than 4 sigma from the mean of the other frames (cosmic ray, variable star residue).
    Repeated until nothing changes; then the strongest peak within 0.6 arcsec of the first one is taken from the remaining frames. Returns (peak, frames used, frames left out with their largest deviation)"""
    k = np.arange(len(s)) if use is None else np.asarray(use)
    near = np.hypot(EE - p['E'], NN - p['N']) < rule['fit_stage']['radius_arcsec']
    V, T, S = s.V[:, near], s.T[:, near], s.S
    ok = np.isfinite(V) & (abs(T) <= rule['static_mask_ratio'])
    V = np.nan_to_num(V)
    use, D = np.ones(len(s), bool), np.zeros(len(s))
    for _ in range(4):
        for j in range(len(s)):
            v = use.copy()
            v[j] = False
            w = (ok[v] / S[v][:, None]**2)
            W = np.maximum(w.sum(0), 1e-9)
            z = np.where(ok[j], (V[j] - (V[v] * w).sum(0) / W) / np.hypot(S[j], W**-.5), 0)
            D[j] = z[abs(z).argmax()]
        new = abs(D) <= rule['fit_stage']['frame_sigma']
        if (new == use).all():
            break
        use = new
    k = k[use[k]]
    out = [(int(j), float(D[j])) for j in np.where(~use)[0]]
    return (s.near(rule, k, (p['E'], p['N'])) if len(k) >= 2 else None), k, out
