"""From the frozen raw cutouts to frames ready for measurement. A frame can hold several fields: field 0 is the target; planted fields are artificial primaries, with or without a companion,
added to the raw cutout before anything else is done. All fields of a frame go through the same steps.
season(): single CFHT frames on separate nights (2015, 2016), static sky from cutouts of the same patch on other nights. night(): long sequences (CFHT 2023, DECam 2018), static sky from the sequence itself."""
import json, os
import numpy as np
from scipy.ndimage import shift
from scipy.optimize import minimize
from .pipe import *

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data')
P_ = lambda n: os.path.join(DATA, n)
MARGIN = 48          # px between a planted primary and the edge of a cutout
CACHE = {}


def rule():
    with open(P_('protocol_v2.json'), encoding='utf8') as f:
        return json.load(f)


def stamp(z, sg, S, sat, rng, bad=None):
    """bright isolated star of the frame, unit flux, centred on its own pixel grid: (image, offset of its centroid from the central pixel)"""
    O = []
    for x, y in S:
        i, j = int(round(x)), int(round(y))
        if not (H + 1 <= i < z.shape[1] - H - 1 and H + 1 <= j < z.shape[0] - H - 1):
            continue
        if bad is not None and bad[j - H:j + H + 1, i - H:i + H + 1].any():
            continue
        q = z[j - H:j + H + 1, i - H:i + H + 1]
        q = q - np.median(q[PR > 10])
        f = q[PR < 8].sum()
        if f > 100 * sg and q.max() < sat and q[(PR > 6) & (PR < 11)].max() < 3.5 * sg + .06 * q.max():
            O.append((np.where(PR > H - 1, 0, q / f), x - i, y - j))
    return O[rng.integers(len(O))] if O else None


def plant(im, st, x, y, flux, gain, rng):
    """adds a star image of the given flux centred on (x, y), with its photon noise"""
    q, ox, oy = st
    i, j = int(round(x)), int(round(y))
    s = np.maximum(shift(q, (y - j - oy, x - i - ox), order=3, mode='constant'), 0)
    s = flux * s / s[PR < 8].sum()
    im[j - H:j + H + 1, i - H:i + H + 1] += (s + rng.normal(size=s.shape) * np.sqrt(s / gain)).astype(im.dtype)


def primary(z, sg, P, xy, bad=None):
    """rule of run 03 for single frames: the primary is a peak within 2.5 px of its expected place at S/N 4 or more, and nothing brighter than S/N 1000 lies within 14 px"""
    x, y = xy
    i, j, w = int(round(x)), int(round(y)), 14
    if not (w < i < z.shape[1] - w and w < j < z.shape[0] - w):
        return 'too close to the chip edge'
    b = 40
    x0, y0 = max(0, i - b), max(0, j - b)
    m = fftconvolve(z[y0:j + b + 1, x0:i + b + 1], P[::-1, ::-1], mode='same') / (P**2).sum()
    sf = sg / np.sqrt((P**2).sum())
    q = m[j - w - y0:j + w + 1 - y0, i - w - x0:i + w + 1 - x0]
    pk = (q == maximum_filter(q, 5)) & (q > 4 * sf)
    L = sorted([(float(q[a, c] / sf), int(c - w + i), int(a - w + j)) for a, c in zip(*np.where(pk))], reverse=True)
    N = [l for l in L if abs(l[1] - x) <= 2.5 and abs(l[2] - y) <= 2.5]
    if not N:
        return 'no peak at the expected place'
    if L[0][0] > 1000:
        return 'star brighter than S/N 1000 within 14 px'
    fl, cx, cy, e = fitpsf(z, sg, P, N[0][1], N[0][2], bad=bad)
    return dict(c=np.array([cx, cy]), fl=fl, psn=fl / e)


def season(name, plants=None, sat=40000, w2=262, log=None):
    """plants: {frame: list of dict(x, y, flux, xy, comp)} in raw cutout pixels; comp = (ratio, dx, dy) or None"""
    O = []
    for f in frames(P_(name)):
        im = f.pop('im')
        bad = no_data(im)
        G = (plants or {}).get(f['img'], [])
        if plants is not None and not G:
            continue
        if G:
            im = im.copy()
            for g in G:
                plant(im, g['star'], g['x'], g['y'], g['flux'], f['gain'], g['rng'])
                if g['comp']:
                    r, dx, dy = g['comp']
                    plant(im, g['star'], g['x'] + dx, g['y'] + dy, r * g['flux'], f['gain'], g['rng'])
        f['z'], f['sg'] = sky(im, bad=bad)
        f['S'] = stars(f['z'], f['sg'], sat)
        f['psf'] = psf(f['z'], f['sg'], f['S'], [f['xy']] + [(g['x'], g['y']) for g in G], bad=bad) if len(f['S']) else None
        note = dict(img=f['img'], mjd=f['mjd'])
        if f['psf'] is None:
            if log is not None:
                log.append(dict(note, used=False, why='fewer than 3 PSF stars'))
            continue
        P = f['psf']['P']
        X = [primary(f['z'], f['sg'], P, xy, bad) for xy in [f['xy']] + [g['xy'] for g in G]]
        t = X[0]
        if isinstance(t, str):
            if log is not None:
                log.append(dict(note, used=False, why=t))
            continue
        if log is not None:
            log.append(dict(note, used=True, primary_sn=t['psn'], fwhm_arcsec=f['psf']['fw'] * f['scale'], psf_stars=f['psf']['n'], offset_from_ephemeris_px=(t['c'] - f['xy']).tolist()))
        cx, cy = t['c']
        x0, y0 = max(0, int(cx) - w2), max(0, int(cy) - w2)
        o0 = np.array([x0, y0])
        f['z'] = f['z'][y0:int(cy) + w2 + 1, x0:int(cx) + w2 + 1].copy()
        f['o0'] = o0
        f['bad'] = bad[y0:int(cy) + w2 + 1, x0:int(cx) + w2 + 1].copy()
        f['xy'] = np.array(f['xy']) - o0
        for x in X:
            if not isinstance(x, str):
                x['c'] = x['c'] - o0
        f['fields'] = [None if isinstance(x, str) else x for x in X]
        S = f['S'] - o0
        ny, nx = f['z'].shape
        f['S'] = S[(S[:, 0] > 14) & (S[:, 1] > 14) & (S[:, 0] < nx - 15) & (S[:, 1] < ny - 15)]
        f['zs'] = np.where(f['bad'], np.nan, f['z']).astype(np.float32)
        O.append(f)
    return O


def other(d, Z):
    """sky-subtracted cutout of another night and its stars, kept in memory because planting does not change it"""
    k = d['k']
    if k not in CACHE:
        a = Z[k]
        b = no_data(a)
        z, sg = sky(a, bad=b)
        S = stars(z, sg, 1e9)
        CACHE[k] = (spline_filter(z, order=3, output=np.float32), aps(z, S) if len(S) else None, sg, S, b if b.any() else None)
    return CACHE[k]


def tie(f, d, Z):
    """map from pixels of frame f to pixels of cutout d (header scale and rotation, shift from common stars) and the flux scale"""
    zc, fl, sg, S, b = other(d, Z)
    Sf = f['S']
    if len(S) < 3 or len(Sf) < 3:
        return None
    J, Ji = np.array(d['J']), np.linalg.inv(f['J'])
    pr = np.array(d['xy']) + ((Sf - np.array(f['xy'])) @ Ji.T) @ J.T
    df = (S[:, None] - pr[None]).reshape(-1, 2)
    df = df[np.hypot(*df.T) < 8]
    n = [(np.hypot(*(df - q).T) < 1.2).sum() for q in df]
    if not n or max(n) < 3:
        return None
    q = df[int(np.argmax(n))]
    s0 = np.median(df[np.hypot(*(df - q).T) < 1.2], 0)
    M = J @ Ji
    T = np.array([np.array(d['xy']) - M @ np.array(f['xy']) + s0, M[:, 0], M[:, 1]])
    A = np.c_[np.ones(len(Sf)), Sf]
    p2 = A @ T
    R = np.hypot(*(S[:, None] - p2[None]).transpose(2, 0, 1))
    k = R.argmin(0)
    m = R[k, np.arange(len(p2))] < 1.2
    if m.sum() < 3:
        return None
    T[0] += np.median(S[k[m]] - p2[m], 0)
    u, v = aps(f['z'], Sf[m]), fl[k[m]]
    g = u > 150 * f['sg']
    if g.sum() < 2:
        return None
    sc = float(np.median((v / u)[g]))
    return dict(zc=zc, sg=sg, T=T, scale=sc, bad=b) if sc > .2 else None


def pre_warp(zc, T, shape, bad=None):
    """image on the grid of another frame; NaN outside and where the nearest pixels carry no data"""
    Y, X = np.mgrid[0:shape[0], 0:shape[1]]
    c = [T[0, 1] + T[1, 1] * X + T[2, 1] * Y, T[0, 0] + T[1, 0] * X + T[2, 0] * Y]
    o = map_coordinates(zc, c, order=3, mode='constant', cval=np.nan, prefilter=False).astype(np.float32)
    if bad is not None:
        o[map_coordinates(bad.astype(np.float32), c, order=1, mode='constant') > .01] = np.nan
    return o


def static_removed(year, plants=None, log=None):
    """season() minus a static-sky model built from other nights"""
    F, O = season(f'cfht{year}.npz', plants, log=log), []
    with np.load(P_(f'static{year}.npz')) as Z:
        Q = json.loads(str(Z['meta']))
        for f in F:
            C = [dict(r, o=d['o'], mjd=d['mjd']) for d in Q if d['img'] == f['img'] for r in [tie(f, d, Z)] if r]
            if len(C) < 2:
                continue
            W = np.array([pre_warp(c['zc'], c['T'], f['z'].shape, c['bad']) / c['scale'] for c in C], np.float32)
            w = np.array([(c['scale'] / c['sg'])**2 for c in C])
            md = nmed(W)
            s = np.array([c['sg'] / c['scale'] for c in C])[:, None, None]
            fin = np.isfinite(W)
            ok = fin & (abs(np.where(fin, W, 0) - np.nan_to_num(md)) < 4 * s + .1 * abs(np.nan_to_num(md)))
            ww = ok * w[:, None, None]
            t = ww.sum(0)
            M = np.where(t > 0, (np.nan_to_num(W) * ww).sum(0) / np.maximum(t, 1e-12), 0)
            f['zs'] = np.where((fin.sum(0) >= 2) & ~f['bad'], f['z'] - M, np.nan).astype(np.float32)
            f['static'] = dict(err=float(1 / np.sqrt(w.sum()) / np.sqrt((f['psf']['P']**2).sum())), frames=[c['o'] for c in C], mjd=[c['mjd'] for c in C])
            O.append(f)
    return O


def register(F, ref):
    """affine maps from the reference frame to every frame from common sources, and flux scales"""
    A, S0 = [], F[ref]['S']
    for f in F:
        d0 = np.array(f['xy']) - np.array(F[ref]['xy']) - (f['J'] @ np.array([(f['ra'] - F[ref]['ra']) * 3600 * np.cos(np.radians(f['dec'])), (f['dec'] - F[ref]['dec']) * 3600]))
        best = None
        for tol in (6, 2.5, 1.):
            B0 = np.c_[np.ones(len(S0)), S0]
            pr = S0 + d0 if best is None else B0 @ best
            D = np.hypot(*(pr[:, None] - f['S'][None]).transpose(2, 0, 1))
            k = D.argmin(1)
            m = D[np.arange(len(k)), k] < tol
            if best is None:
                best = np.array([d0 + np.median((f['S'][k] - pr)[m], 0), [1, 0], [0, 1]], float)
                continue
            B, Y = B0[m], f['S'][k][m]
            best = np.linalg.lstsq(B, Y, rcond=None)[0]
            e = np.hypot(*(B @ best - Y).T)
            g = e < 3 * np.median(e) + .02
            best = np.linalg.lstsq(B[g], Y[g], rcond=None)[0]
            rms = float(np.sqrt(((B[g] @ best - Y[g])**2).mean()))
        A.append(dict(T=best, rms=rms, n=int(g.sum()), scale=float(np.median(aps(f['z'], Y[g]) / aps(F[ref]['z'], S0[m][g])))))
    return A


def pointlike(M, sg, S, sat, tol=.05, fmin=60):
    """fixed list of point sources chosen on the deep static image"""
    O = []
    for x, y in S:
        c = centroid(M, x, y, 1.8)
        if c is None or not (16 < c[0] < M.shape[1] - 17 and 16 < c[1] < M.shape[0] - 17):
            continue
        q = map_coordinates(M, [PY + c[1], PX + c[0]], order=3)
        q = q - np.median(q[PR > 10])
        f = q[PR < 8].sum()
        O.append((c[0], c[1], f, q[PR < 2.5].sum() / f, (q[(PR > 6) & (PR < 11)].max() - 3.5 * sg) / q.max(), q.max()))
    O = np.array(O)
    k = (O[:, 2] > fmin * sg) & (O[:, 4] < .05) & (O[:, 5] < sat)
    c = np.sort(O[k, 3])
    return O[k & (abs(O[:, 3] / np.median(c[len(c) // 2:]) - 1) < tol)]


def night(name, sat, plants=None, keep=None, only=None):
    """sequence with the static sky removed. Each primary follows its expected track plus one common offset; its flux is common up to the star scale.
    plants: list of dict(d, off, flux, comp, star, rng) with d the shift from the target track in px, off the pointing error, comp = (ratio, E, N) or None; keep: frames that get plants (frames without a usable PSF are dropped later in any case). only: names of the raw frames to read at all"""
    F = []
    for f in frames(P_(name)):
        if only is not None and f['img'] not in only:
            continue
        im = f.pop('im')
        if no_data(im).any():
            raise ValueError('sequence frames are expected to have no flagged pixels')
        if plants and (keep is None or f['img'] in keep):
            im = im.copy()
            for g in plants:
                x, y = np.array(f['xy']) + g['off'] + g['d']
                plant(im, g['star'][f['img']], x, y, g['flux'][f['img']], f['gain'], g['rng'])
                if g['comp']:
                    dx, dy = f['J'] @ np.array(g['comp'][1:])
                    plant(im, g['star'][f['img']], x + dx, y + dy, g['comp'][0] * g['flux'][f['img']], f['gain'], g['rng'])
        f['z'], f['sg'] = sky(im)
        f['S'] = stars(f['z'], f['sg'], 1e9)
        F.append(f)
    n0 = len(F)
    ref = int(np.argmax([len(f['S']) for f in F]))
    A = register(F, ref)
    sh = F[ref]['z'].shape
    M = np.nan_to_num(nmed(np.array([warp(f['z'], a['T'], sh) / a['scale'] for f, a in zip(F, A)], np.float32)))
    R = F[ref]
    Q = pointlike(M, mad(M), R['S'], sat)
    Mc = spline_filter(M, order=3, output=np.float32)
    shifts = [np.zeros(2)] + [np.array(g['d']) for g in (plants or [])]
    for f, a in zip(F, A):
        f['zs'] = (f['z'] - a['scale'] * np.nan_to_num(pre_warp(Mc, inv(a['T']), f['z'].shape), nan=0.)).astype(np.float32)
        q = a['T'][0] + Q[:, :1] * a['T'][1] + Q[:, 1:2] * a['T'][2]
        C = [centroid(f['z'], x, y, 1.6) for x, y in q]
        ny, nx = f['z'].shape
        f['a'] = a
        f['psf'] = psf(f['z'], f['sg'], [c for c, p in zip(C, q) if c is not None and np.hypot(c[0] - p[0], c[1] - p[1]) < 1.5 and H + 2 < c[0] < nx - H - 3 and H + 2 < c[1] < ny - H - 3], [np.array(f['xy']) + d for d in shifts], given=True, smin=20)
    F = [f for f in F if f['psf'] is not None]
    cd = np.cos(np.radians(R['dec']))
    for f in F:
        P = f['psf']['P']
        f['mf'] = spline_filter(fftconvolve(f['zs'], P[::-1, ::-1], mode='same') / (P**2).sum(), order=3, output=np.float32)
        f['w'] = (P**2).sum() * f['a']['scale'] / f['sg']**2
        f['fields'] = []
    sc = np.array([f['a']['scale'] for f in F])
    w = np.array([(f['a']['scale'] / f['sg'])**2 * (f['psf']['P']**2).sum() for f in F])
    info = []
    for d in shifts:
        pred = []
        for f in F:
            p0 = np.array(R['xy']) + d + R['J'] @ np.array([(f['ra'] - R['ra']) * 3600 * cd, (f['dec'] - R['dec']) * 3600])
            T = f['a']['T']
            pred.append(T[0] + T[1] * p0[0] + T[2] * p0[1])
        pred = np.array(pred)
        get = lambda o: np.array([map_coordinates(f['mf'], [[p[1] + o[1]], [p[0] + o[0]]], order=3, prefilter=False)[0] for f, p in zip(F, pred)])
        fw = np.array([f['w'] for f in F])
        tot = lambda o: -float((fw * get(o)).sum())
        U, V = [q.ravel() for q in np.meshgrid(np.arange(-8, 8.1, 1), np.arange(-8, 8.1, 1), indexing='ij')]
        k = int(sum(a * map_coordinates(f['mf'], [p[1] + V, p[0] + U], order=3, prefilter=False) for a, f, p in zip(fw, F, pred)).argmax())
        g = (0, U[k], V[k])
        o = minimize(tot, g[1:], method='Nelder-Mead', options=dict(xatol=1e-3, fatol=1e-6)).x
        n = get(o)
        F0 = float((w * n / sc).sum() / w.sum())
        for f, p in zip(F, pred):
            f['fields'].append(dict(c=p + o, fl=F0 * f['a']['scale'], psn=float(F0 * f['a']['scale'] * np.sqrt((f['psf']['P']**2).sum()) / f['sg'])))
        info.append(dict(primary_sn=float(F0 * np.sqrt(w.sum())), offset_from_ephemeris_px=[float(v) for v in o]))
    for f in F:
        f.pop('mf')
    return F, dict(info[0], frames_total=n0, frames_used=len(F), frames=[f['img'] for f in F], psf_stars=len(Q), registration_rms_px=[a['rms'] for a in A], fwhm_arcsec=[f['psf']['fw'] * f['scale'] for f in F])
