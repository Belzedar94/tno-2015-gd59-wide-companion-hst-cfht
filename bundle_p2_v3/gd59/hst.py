"""Hubble visit idy62f (WFC3/UVIS, programme 15648, 1 Jun 2020 in TDB and UTC): aperture photometry on stacks that follow the target, the sky or the detector. No PSF model is needed for the target.
Artificial companions, made from the image of the target itself, are added to the calibrated frames to measure the position error"""
import json
import numpy as np
from scipy.ndimage import map_coordinates, maximum_filter
from scipy.signal import fftconvolve
from .epochs import P_
from .pipe import nmed, mad

BAD = 4 | 16 | 32 | 256 | 512 | 4096 | 8192
h, R0 = 100, 2.5
gy, gx = np.mgrid[-h:h + 1, -h:h + 1]
rr = np.hypot(gx, gy)
SOFT = np.clip(R0 + .5 - rr, 0, 1)
KER = np.clip(R0 + .5 - np.hypot(*np.mgrid[-4:5, -4:5]), 0, 1)
MIN_SN, DOMINANCE = 7., 1.5                          # rule of revision 2 for a source that moves with the target


def cen(z, x, y, s=1.5):
    for _ in range(40):
        i, j = int(round(x)), int(round(y))
        q = np.nan_to_num(z[j - 5:j + 6, i - 5:i + 6])
        Y, X = np.mgrid[j - 5:j + 6, i - 5:i + 6]
        w = q * np.exp(-((X - x)**2 + (Y - y)**2) / (2 * s * s))
        W = w.sum()
        x += np.clip(2 * (w * (X - x)).sum() / W, -1, 1)
        y += np.clip(2 * (w * (Y - y)).sum() / W, -1, 1)
    return float(x), float(y)


def res(z, x, y):
    """image resampled (bilinear) so that (x, y) is the centre; pixels touching flagged data become NaN"""
    bad = ~np.isfinite(z)
    a = map_coordinates(np.where(bad, 0, z), [gy + y, gx + x], order=1, cval=0.)
    b = map_coordinates(bad.astype(float), [gy + y, gx + x], order=1, cval=1.)
    return np.where(b > .25, np.nan, a)


def apmap(m):
    return fftconvolve(np.nan_to_num(m), KER, mode='same')


class Visit:
    def __init__(s, erase=None, plant=None):
        """erase / plant: (dx, dy, ratio, frame) removes or adds a source of that flux ratio at a fixed offset; frame is 'target', 'sky' or 'detector' (fault tests)"""
        with np.load(P_('hst2020.npz')) as Z:
            s.M = json.loads(str(Z['meta']))
            A, D = Z['sci'].astype(float), Z['dq']
        s.I, s.SG = [], []
        for a, d in zip(A, D):
            k = (d & BAD) == 0
            z = np.where(k, a - np.median(a[k]), np.nan)
            s.I.append(z)
            s.SG.append(mad(z))
        s.CD = np.array(s.M[0]['cd']).reshape(2, 2) * 3600
        s.filt = np.array([m['filt'] for m in s.M])
        P0 = np.array([m['nom'] for m in s.M])
        a = np.where(rr < 20, apmap(nmed(np.array([res(z, *p) for z, p in zip(s.I, P0)]))), 0)
        j, i = np.unravel_index(a.argmax(), a.shape)
        T = np.array([cen(z, p[0] + i - h, p[1] + j - h) for z, p in zip(s.I, P0)])
        off = T - P0
        md = np.median(off, 0)
        s.recentred = [bool(np.hypot(*(o - md)) > 1) for o in off]      # a cosmic ray pulled the centroid: use the median offset
        s.T = np.where(np.array(s.recentred)[:, None], P0 + md, T)
        s.fl = np.array([s.ap(z, *t) for z, t in zip(s.I, s.T)])
        s.whole = np.array([s.clean(z, *t) for z, t in zip(s.I, s.T)])          # no flagged pixel on the core of the target
        s.FL = np.array([np.mean(s.fl[(s.filt == f) & s.whole]) for f in s.filt])
        ref = s.M[0]['ra'], s.M[0]['dec']

        def pix(m):
            v = np.array([(ref[0] - m['crv'][0]) * np.cos(np.radians(m['dec'])), ref[1] - m['crv'][1]])
            return np.array(m['crp']) - 1 + np.linalg.solve(np.array(m['cd']).reshape(2, 2), v) - np.array([m['x0'], m['y0']])
        sk = np.array([pix(m) for m in s.M]) - s.T
        dt = -s.T - np.array([[m['x0'], m['y0']] for m in s.M])
        s.mv = dict(target=0 * sk, sky=sk - sk.mean(0), detector=dt - dt.mean(0))
        for sign, q in ((-1, erase), (1, plant)):
            if q:
                for k, z in enumerate(s.I):
                    x, y = s.T[k] + s.mv[q[3]][k] + np.array(q[:2])
                    Y, X = np.mgrid[0:z.shape[0], 0:z.shape[1]]
                    g = np.exp(-((X - x)**2 + (Y - y)**2) / (2 * .95**2))
                    z += sign * q[2] * s.FL[k] * 1.03 * g / g.sum()

    @staticmethod
    def clean(z, x, y):
        return bool(np.isfinite(res(z, x, y)[rr < 1.6]).all())

    def ap(s, z, x, y):
        return float((np.nan_to_num(np.where(rr < 20, res(z, x, y), 0)) * SOFT).sum())

    def stack(s, frame):
        """inverse-variance mean in units of the target, one-sided 3.5 sigma clip against the median (cosmic rays, stars)"""
        C = np.array([res(z, *(t + v)) / f for z, t, v, f in zip(s.I, s.T, s.mv[frame], s.FL)])
        e = np.array(s.SG) / s.FL
        md = np.nan_to_num(nmed(C))
        ok = np.isfinite(C) & ((np.nan_to_num(C) - md) / e[:, None, None] <= 3.5)
        w = np.where(ok, (1 / e**2)[:, None, None], 0)
        W = w.sum(0)
        return np.where(W > 0, (np.nan_to_num(C) * w).sum(0) / np.maximum(W, 1e-9), np.nan)

    def snmap(s, frame):
        m = s.stack(frame)
        A = apmap(m - np.nanmedian(m[rr > 25]))
        k = (rr > 16) & (rr < 92)
        return m, (A - np.median(A[k])) / mad(A[k])

    def maps(s):
        s.S = {f: s.snmap(f) for f in ('target', 'sky', 'detector')}
        return s

    def look(s, dx, dy, frame):
        i, j = int(round(dx)), int(round(dy))
        return float(s.S[frame][1][h + j - 2:h + j + 3, h + i - 2:h + i + 3].max())

    def peaks(s, n):
        """strongest local maxima 0.6 to 3.6 arcsec from the target, each with its S/N in the stacks that follow the sky and the detector"""
        S = s.S['target'][1]
        pk = (S == maximum_filter(S, 7)) & (rr > 16) & (rr < 92)
        L = sorted([(float(S[j, i]), int(i - h), int(j - h)) for j, i in zip(*np.where(pk))], reverse=True)[:n]
        O = [dict(sn=a, dx=x, dy=y, sn_sky=s.look(x, y, 'sky'), sn_detector=s.look(x, y, 'detector')) for a, x, y in L]
        for o in O:
            o['moves_with_target'] = bool(o['sn'] > MIN_SN and o['sn'] > DOMINANCE * max(o['sn_sky'], o['sn_detector']))
        return O


def measure(v):
    """the strongest source that passes the rule, found without a starting place, then its photometry frame by frame"""
    v.maps()
    m = v.S['target'][0]
    L = v.peaks(6)
    good = [p for p in L if p['moves_with_target']]
    g = good[0] if good else max(L, key=lambda p: -np.hypot(p['dx'] - 62, p['dy'] + 10))
    c = cen(np.nan_to_num(m), h + g['dx'], h + g['dy'])
    d = np.array(c) - h
    E, N = v.CD @ d
    out = dict(found=bool(good), sources_passing=len(good), px=d.tolist(), E=float(E), N=float(N), sep=float(np.hypot(E, N)), PA=float(np.degrees(np.arctan2(E, N)) % 360), mjd_utc=float(np.mean([q['mjd'] + q['exp'] / 172800 for q in v.M])), target_recentred=v.recentred)
    out['sn'] = {f: v.look(*d, f) for f in ('target', 'sky', 'detector')}
    out['peaks'] = L
    out['sky_motion_px'] = float(np.hypot(*np.ptp(v.mv['sky'], 0)))
    out['detector_motion_px'] = np.ptp(v.mv['detector'], 0).tolist()
    rng = np.random.default_rng(1)
    ring = (rr > 8) & (rr < 20)

    def one(z, x, y):
        b = res(z, x, y)
        return float((np.nan_to_num(np.where(rr < 20, b - np.nanmedian(b[ring]), 0)) * SOFT).sum())
    fl = np.array([one(z, *(t + d)) for z, t in zip(v.I, v.T)])
    er = []
    for z, t in zip(v.I, v.T):
        a, r = rng.uniform(0, 2 * np.pi, 150), rng.uniform(20, 90, 150)
        er.append(mad(np.array([one(z, t[0] + q * np.cos(b), t[1] + q * np.sin(b)) for q, b in zip(r, a)])))
    er = np.array(er)
    for p in L:
        p['frame_sn'] = [round(one(z, *(t + np.array([p['dx'], p['dy']]))) / e, 1) for z, t, e in zip(v.I, v.T, er)]
    out['frames'] = [dict(obs=m_['obs'], filt=m_['filt'], start_mjd_utc=m_['mjd'], exposure_s=m_['exp'], flux=float(f), err=float(e), sn=float(f / e), cosmic_ray=bool(f / e > 15), flagged_pixel_on_companion_core=not v.clean(z, *(t + d)), target_flux=float(q), target_core_clean=bool(w)) for m_, f, e, z, t, q, w in zip(v.M, fl, er, v.I, v.T, v.fl, v.whole)]
    for f in ('F606W', 'F814W'):
        k = (v.filt == f) & (fl / er < 15)
        k &= abs(fl - np.median(fl[k])) < 4 * er
        w = 1 / er[k]**2
        p = v.FL[v.filt == f][0]
        out[f] = dict(frames=int(k.sum()), ratio=float((fl[k] * w).sum() / w.sum() / p), err=float(w.sum()**-.5 / p), sn=float((fl[k] * w).sum() / w.sum()**.5))
    a, b = out['F814W'], out['F606W']
    out['colour_companion_minus_target'] = dict(filters='F606W - F814W', mag=float(2.5 * np.log10(a['ratio'] / b['ratio'])), err=float(1.0857 * np.hypot(a['err'] / a['ratio'], b['err'] / b['ratio']))) if min(a['ratio'], b['ratio']) > 0 else None
    return out


def pairs(ratio, passes=25, each=6, seed=2020):
    """artificial companions of the measured flux ratios in the calibrated frames, 1.5 to 3.4 arcsec from the target, found and centred like the real one"""
    v = Visit()
    base = [z.copy() for z in v.I]
    v.maps()
    known = [(p['dx'], p['dy']) for p in v.peaks(6)] + [(0, 0)]
    C = np.array([res(z, *t) / f for z, t, f in zip(v.I, v.T, v.FL)])
    tpl = {}
    for f in ('F606W', 'F814W'):                       # image of the target itself, median of its four frames, unit aperture flux
        q = np.nan_to_num(nmed(C[v.filt == f]))[h - 14:h + 15, h - 14:h + 15]
        r = np.hypot(*np.mgrid[-14:15, -14:15])
        q = np.where(r < 12, q - np.median(q[(r > 11)]), 0)
        tpl[f] = q / (q * SOFT[h - 14:h + 15, h - 14:h + 15]).sum()
    rng = np.random.default_rng(seed)
    O = []
    for _ in range(passes):
        P = []
        for _ in range(4000):
            r, a = rng.uniform(38, 86), rng.uniform(0, 2 * np.pi)
            q = (r * np.cos(a), r * np.sin(a))
            if all(np.hypot(q[0] - x, q[1] - y) > 24 for x, y in known + P):
                P.append(q)
            if len(P) == each:
                break
        for k, z in enumerate(v.I):
            z[:] = base[k]
            f = v.filt[k]
            for q in P:
                x, y = v.T[k] + np.array(q)
                i, j = int(round(x)), int(round(y))
                if not (13 <= i < z.shape[1] - 13 and 13 <= j < z.shape[0] - 13):
                    continue
                Y, X = np.mgrid[-12:13, -12:13]
                g = np.maximum(map_coordinates(tpl[f], [Y - (y - j) + 14, X - (x - i) + 14], order=1), 0) * ratio[f] * v.FL[k]
                z[j - 12:j + 13, i - 12:i + 13] += g + rng.normal(size=g.shape) * np.sqrt(g)
        v.maps()
        L = v.peaks(30)
        m = np.nan_to_num(v.S['target'][0])
        for q in P:
            c = [p for p in L if p['moves_with_target'] and np.hypot(p['dx'] - q[0], p['dy'] - q[1]) < 3.5]
            if c:
                x, y = cen(m, h + c[0]['dx'], h + c[0]['dy'])
                d = v.CD @ np.array([x - h - q[0], y - h - q[1]])
                O.append([float(d[0]), float(d[1]), c[0]['sn']])
            else:
                O.append(None)
    k = np.array([o for o in O if o])
    return dict(planted=len(O), found=len(k), error_E=mad(k[:, 0]), error_N=mad(k[:, 1]), sd_E=float(k[:, 0].std()), sd_N=float(k[:, 1].std()), median_offset=[float(v) for v in np.median(k[:, :2], 0)], median_sn=float(np.median(k[:, 2])))
