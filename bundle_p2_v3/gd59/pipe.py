"""Shared image tools. Frames stay on their own pixels; each has its own sky, its own empirical PSF and its own map of PSF flux at sky offsets (east, north) from the primary, in units of the primary flux."""
import json
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter, spline_filter
from scipy.signal import fftconvolve
from scipy.optimize import least_squares

H = 12
PY, PX = np.mgrid[-H:H + 1, -H:H + 1]
PR = np.hypot(PX, PY)
G = np.round(np.arange(-6, 6.01, .1), 1)
EE, NN = np.meshgrid(G, G)
RR = np.hypot(EE, NN)


def nmed(C):
    """median along axis 0 that ignores NaN; NaN where nothing is finite"""
    S = np.sort(C, 0)
    n = np.isfinite(C).sum(0)
    a = np.take_along_axis(S, np.maximum((n - 1) // 2, 0)[None], 0)[0]
    b = np.take_along_axis(S, np.maximum(n // 2, 0)[None], 0)[0]
    return np.where(n > 0, .5 * (a + b), np.nan)


def mad(x):
    x = x[np.isfinite(x)]
    return 1.4826 * float(np.median(abs(x - np.median(x))))


def frames(path):
    """one frame at a time, to keep memory low"""
    with np.load(path) as z:
        for i, m in enumerate(json.loads(str(z['meta']))):
            m['im'] = z[f'im{i:02d}']
            m['J'] = np.array(m['J'])
            yield m


def no_data(a):
    """pixels without data: set to 0 by the archive, or more than 15 sigma below the sky, or in a column whose median is more than 5 times the pixel noise away from the sky"""
    m = np.median(a)
    s = 1.4826 * np.median(abs(a - m))
    b = ~np.isfinite(a) | (a == 0) | (a < m - 15 * s)
    b[:, abs(np.median(a, 0) - m) > 5 * s] = True
    return b


def sky(a, b=60, bad=None):
    """subtract a smooth sky (clipped medians on a 30 px mesh, bilinear); returns image and pixel noise"""
    a = np.asarray(a, np.float32)
    ny, nx = a.shape
    md = np.median(a)
    s = 1.4826 * np.median(abs(a - md))
    ys, xs = np.arange(b // 2, ny + b // 2, b // 2), np.arange(b // 2, nx + b // 2, b // 2)
    g = np.zeros((len(ys), len(xs)))
    for i, y in enumerate(ys):
        for j, x in enumerate(xs):
            q = a[max(0, y - b):y + b // 2, max(0, x - b):x + b // 2].ravel()
            if bad is not None:
                q = q[~bad[max(0, y - b):y + b // 2, max(0, x - b):x + b // 2].ravel()]
            q = q[abs(q - md) < 4 * s + 1]
            g[i, j] = np.median(q) if q.size > 50 else md
    gy, gx = np.arange(len(ys)) * b / 2 + b / 4, np.arange(len(xs)) * b / 2 + b / 4
    B = np.array([np.interp(np.clip(np.arange(nx), gx[0], gx[-1]), gx, r) for r in g])
    cy = np.clip(np.arange(ny), gy[0], gy[-1])
    k = np.clip(((cy - gy[0]) / (b / 2)).astype(int), 0, len(gy) - 2)
    t = ((cy - gy[k]) / (b / 2))[:, None]
    z = (a - (B[k] * (1 - t) + B[k + 1] * t)).astype(np.float32)
    if bad is None or not bad.any():
        z -= np.median(z)
        return z, float(1.4826 * np.median(abs(z)))
    z -= np.median(z[~bad])
    z[bad] = 0
    return z, float(1.4826 * np.median(abs(z[~bad])))


def centroid(z, x, y, s):
    """Gaussian-weighted centroid"""
    ny, nx = z.shape
    for _ in range(30):
        i, j = int(round(x)), int(round(y))
        if not (10 <= i < nx - 10 and 10 <= j < ny - 10):
            return None
        q = z[j - 8:j + 9, i - 8:i + 9]
        Y, X = np.mgrid[j - 8:j + 9, i - 8:i + 9]
        w = q * np.exp(-((X - x)**2 + (Y - y)**2) / (2 * s * s))
        W = w.sum()
        if W <= 0:
            return None
        dx, dy = 2 * (w * (X - x)).sum() / W, 2 * (w * (Y - y)).sum() / W
        x += np.clip(dx, -1, 1)
        y += np.clip(dy, -1, 1)
        if abs(dx) + abs(dy) < 1e-3:
            break
    return x, y


def stars(z, sg, sat, s=1.6, nmin=32):
    g = gaussian_filter(z, 1.2)
    pk = (g == maximum_filter(g, 21)) & (g > nmin * sg / 4) & (z < sat)
    O = []
    for y, x in zip(*np.where(pk)):
        c = centroid(z, x, y, s)
        if c and H + 2 < c[0] < z.shape[1] - H - 3 and H + 2 < c[1] < z.shape[0] - H - 3:
            O.append(c)
    return np.array(O)


def fwhm(P):
    g = np.arange(-6, 6.01, .125)
    Y, X = np.meshgrid(g, g, indexing='ij')
    q = map_coordinates(P, [Y + H, X + H], order=3)
    return float(np.sqrt((q > q.max() / 2).sum() * 4 / np.pi) * .125)


def psf(z, sg, S, avoid=None, given=False, smin=100, bad=None):
    """mean of isolated point sources, spline-centred, unit flux.
    Open selection: flux above smin times the pixel noise, no neighbour above 6 per cent of the peak, concentration within 8 per cent of the upper median.
    given=True: the star list was fixed beforehand, only gross outliers in concentration are dropped"""
    P = []
    zc = spline_filter(z, order=3, output=np.float32)
    for x, y in S:
        if avoid is not None and len(avoid) and np.hypot(*(np.atleast_2d(avoid) - (x, y)).T).min() < 25:
            continue
        if bad is not None and bad[max(0, int(y) - H):int(y) + H + 2, max(0, int(x) - H):int(x) + H + 2].any():
            continue
        q = map_coordinates(zc, [PY + y, PX + x], order=3, prefilter=False)
        q = q - np.median(q[PR > 10])
        f = q[PR < 8].sum()
        if f < smin * sg:
            continue
        P.append((f, q[PR < 2.5].sum() / f, q / f, (q[(PR > 6) & (PR < 11)].max() - 3.5 * sg) / q.max()))
    if not given:
        P = [p for p in P if p[3] < .06]
    if len(P) < 3:
        return None
    if given:
        P = [p for p in P if abs(p[1] / np.median([k[1] for k in P]) - 1) < .15]
    else:
        c = np.sort([p[1] for p in P])
        c0 = np.median(c[len(c) // 3:])
        P = [p for p in P if abs(p[1] / c0 - 1) < .08]
        if len(P) < 3:
            return None
    Q = np.average([p[2] for p in P], axis=0, weights=[min(p[0], 3e3 * sg) for p in P])
    Q = np.where(PR > H - 1, 0, Q)
    Q = Q / Q.sum()
    return dict(P=Q, fw=fwhm(Q), n=len(P))


def at(P, x, y, shape):
    """unit-flux PSF centred on (x, y) in an empty image"""
    o = np.zeros(shape)
    i0, i1, j0, j1 = max(0, int(x) - H - 1), min(shape[1], int(x) + H + 3), max(0, int(y) - H - 1), min(shape[0], int(y) + H + 3)
    Y, X = np.mgrid[j0:j1, i0:i1]
    o[j0:j1, i0:i1] = map_coordinates(P, [Y - y + H, X - x + H], order=3, mode='constant')
    return o


def cut_out(z, P, x, y, flux):
    """subtracts a PSF of the given flux at (x, y) in place"""
    i0, i1, j0, j1 = max(0, int(x) - H - 1), min(z.shape[1], int(x) + H + 3), max(0, int(y) - H - 1), min(z.shape[0], int(y) + H + 3)
    Y, X = np.mgrid[j0:j1, i0:i1]
    z[j0:j1, i0:i1] -= flux * map_coordinates(P, [Y - y + H, X - x + H], order=3, mode='constant')


def fitpsf(z, sg, P, x, y, R=6., bad=None):
    """PSF fit of one source: flux, position, flux error"""
    i, j = int(round(x)), int(round(y))
    q = z[j - 9:j + 10, i - 9:i + 10]
    Y, X = np.mgrid[j - 9:j + 10, i - 9:i + 10]
    ok = np.hypot(X - x, Y - y) < R
    if bad is not None:
        ok &= ~bad[j - 9:j + 10, i - 9:i + 10]

    def flux(c):
        m = map_coordinates(P, [Y - c[1] + H, X - c[0] + H], order=3)[ok]
        return (m * q[ok]).sum() / (m * m).sum(), m

    def r(c):
        f, m = flux(c)
        return (q[ok] - f * m) / sg
    s = least_squares(r, [x, y], bounds=([x - 1.5, y - 1.5], [x + 1.5, y + 1.5]))
    f, m = flux(s.x)
    return float(f), float(s.x[0]), float(s.x[1]), float(sg / np.sqrt((m * m).sum()))


def warp(z, T, shape):
    Y, X = np.mgrid[0:shape[0], 0:shape[1]]
    return map_coordinates(z, [T[0, 1] + T[1, 1] * X + T[2, 1] * Y, T[0, 0] + T[1, 0] * X + T[2, 0] * Y], order=3, mode='constant', cval=np.nan).astype(np.float32)


def inv(T):
    M = np.linalg.inv(T[1:].T)
    return np.r_[[-M @ T[0]], M.T]


def aps(z, c, R=7):
    return np.array([map_coordinates(z, [PY + y, PX + x], order=1, mode='nearest')[PR < R].sum() for x, y in c])


def combine_run03(V, S, clip=True):
    """the stack of run 03, kept only to evaluate the rule frozen with pred_2016.json: values more than 3 sigma above a flux ratio of 0.30, or 3 sigma below zero, are dropped"""
    V = np.array(V)
    S = np.array(S)[:, None, None]
    W = np.broadcast_to(1 / S**2, V.shape).copy()
    W[~np.isfinite(V)] = 0
    V = np.nan_to_num(V)
    if clip:
        W[(V > .30 + 3 * S) | (V < -3 * S)] = 0
    w = W.sum(0)
    return np.where(w > 0, (V * W).sum(0) / np.maximum(w, 1e-9), np.nan), 1 / np.sqrt(np.maximum(w, 1e-9))


def combine(V, S, T, rule):
    """the one stack since revision 3 (data/protocol_v2.json). V: flux ratios (frame, ...), S: error of each frame, T: static light in units of the primary, or None.
    Leaves out values with static light above the limit, then values more than clip_sigma from the median of the frames, on both sides. Returns mean, error, share of the weight that remains"""
    V = np.asarray(V)
    s = np.asarray(S).reshape((-1,) + (1,) * (V.ndim - 1))
    ok = np.isfinite(V)
    if T is not None:
        ok &= abs(np.asarray(T)) <= rule['static_mask_ratio']
    d = np.where(ok, V, np.nan)
    ok &= abs(np.nan_to_num(d) - np.nan_to_num(nmed(d))) <= rule['clip_sigma'] * s
    W = ok / s**2
    w = W.sum(0)
    return np.where(w > 0, (np.nan_to_num(V) * W).sum(0) / np.maximum(w, 1e-9), 0.), 1 / np.sqrt(np.maximum(w, 1e-9)), w / (1 / s**2).sum()


def find(m, e, fr, rule):
    """standardized S/N map and its peaks, strongest first"""
    a0, a1 = rule['standardize_annulus_arcsec']
    r0, r1 = rule['search_annulus_arcsec']
    ok = fr >= rule['min_weight_fraction']
    s = m / e
    k = ok & (RR > a0) & (RR < a1)
    c, g = float(np.median(s[k])), mad(s[k])
    s = np.where(ok, (s - c) / g, -9.)
    pk = (s == maximum_filter(s, 7)) & (RR > r0) & (RR < r1) & ok
    L = []
    for i, j in zip(*np.where(pk)):
        q = s[i - 1:i + 2, j - 1:j + 2]
        dx = (q[1, 2] - q[1, 0]) / 2 / max(2 * q[1, 1] - q[1, 2] - q[1, 0], 1e-6)
        dy = (q[2, 1] - q[0, 1]) / 2 / max(2 * q[1, 1] - q[2, 1] - q[0, 1], 1e-6)
        L.append(dict(sn=float(s[i, j]), E=float(EE[i, j] + .1 * np.clip(dx, -.7, .7)), N=float(NN[i, j] + .1 * np.clip(dy, -.7, .7)), ratio=float(m[i, j]), err=float(e[i, j] * g), weight=float(fr[i, j])))
    z = (RR > r0) & (RR < r1)
    return s, sorted(L, key=lambda p: -p['sn']), dict(centre=c, scatter=g, searchable=float(ok[z].mean()))


def promoted(L, rule):
    """the promotion rule"""
    p = rule['promotion']
    return bool(L and L[0]['sn'] >= p['min_sn'] and (len(L) < 2 or L[0]['sn'] >= p['min_ratio_to_next_peak'] * L[1]['sn']))


def peaks_run03(m, e, r0=1.2, r1=5.):
    """local maxima of an unscaled S/N map between r0 and r1 arcsec (rule of run 03), strongest first"""
    s = np.nan_to_num(m / e, nan=-9)
    pk = (s == maximum_filter(s, 7)) & (RR > r0) & (RR < r1)
    L = []
    for i, j in zip(*np.where(pk)):
        q = s[i - 1:i + 2, j - 1:j + 2]
        dx = (q[1, 2] - q[1, 0]) / 2 / max(2 * q[1, 1] - q[1, 2] - q[1, 0], 1e-6)
        dy = (q[2, 1] - q[0, 1]) / 2 / max(2 * q[1, 1] - q[2, 1] - q[0, 1], 1e-6)
        L.append(dict(sn=float(s[i, j]), E=float(EE[i, j] + .1 * np.clip(dx, -.7, .7)), N=float(NN[i, j] + .1 * np.clip(dy, -.7, .7)), ratio=float(m[i, j]), err=float(e[i, j])))
    return sorted(L, key=lambda p: -p['sn'])


def value(m, e, E, N):
    c = [[(N + 6) / .1], [(E + 6) / .1]]
    return float(map_coordinates(np.nan_to_num(m), c, order=1)[0]), float(map_coordinates(e, c, order=1)[0])
