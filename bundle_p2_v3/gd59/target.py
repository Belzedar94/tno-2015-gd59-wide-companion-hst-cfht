"""Everything that is measured on the target itself in the CFHT frames, with the estimator of fields.py"""
import numpy as np
from scipy.optimize import minimize
from .pipe import *
from .epochs import rule, static_removed, night, season
from .fields import Field, ready, test, refine, SAT

BINS = {'Feb and Mar': (57420, 57470), 'Apr and May': (57470, 57520), 'May to Jul': (57520, 57580)}
LON, LAT = 204.5278, 19.8260847                     # CFHT, east longitude and latitude (Horizons site 568)


def reduce(year, log=None):
    if year == 2016:
        return static_removed(2016, log=log), {}
    return night('cfht2023.npz', SAT[2023])


def joint_value(s, k, E, N, R):
    """inverse-variance flux at a fixed place from chosen frames, static mask on, no clip"""
    V, T = s.frame_values(E, N)
    k = np.asarray(k)
    k = k[np.isfinite(V[k]) & (abs(T[k]) <= R['static_mask_ratio'])]
    w = 1 / s.S[k]**2
    return float((V[k] * w).sum() / w.sum()), float(w.sum()**-.5), len(k)


def epoch(s, r, k, R):
    """position, flux and mean time of a set of frames"""
    w = 1 / s.S[k]**2
    return dict(E=r['E'], N=r['N'], ratio=r['ratio'], err=r['err'], sn=r['sn'], frames=len(k), mjd_utc=float((w * s.t[k]).sum() / w.sum()))


def reserved(s, R):
    """reserved data: the place is searched and refined without them, then the flux is read there in the reserved frames only. The reserved values are taken away before the search and before the check for cosmic rays.
    2016: one night at a time. Each frame has its own PSF and primary; the static sky comes from exposures of other nights.
    2023: one half of the night at a time. Star alignment, static sky and primary track still come from the whole night here; split_night() separates them too"""
    n = len(s)
    G = [[j] for j in range(n)] if n <= 12 else [list(range(n // 2)), list(range(n // 2, n))]
    O = []
    for g in G:
        k = np.array([j for j in range(n) if j not in g])
        q = sub(s, k)
        z, L, c, _ = q.stack(R)
        p = refine(q, R, L[0])[0]
        v, e, m = joint_value(s, g, p['E'], p['N'], R)
        O.append(dict(reserved=[s.F[j]['img'] for j in g] if len(g) == 1 else f'{len(g)} frames from {s.F[g[0]]["img"]}', search_sn=L[0]['sn'], search_next_sn=L[1]['sn'], promoted=c['promoted'], E=p['E'], N=p['N'], reserved_ratio=v, reserved_err=e))
    w = np.array([1 / o['reserved_err']**2 for o in O])
    v = np.array([o['reserved_ratio'] for o in O])
    m = float((w * v).sum() / w.sum())
    return dict(trials=O, mean_ratio=m, err=float(w.sum()**-.5), sn=float(m * w.sum()**.5), chi2=float((w * (v - m)**2).sum()), all_positive=bool((v > 0).all()))


COSMIC_RAY = '2869561p'                             # found by the check of the whole night


def split_night(R, names):
    """2023: the raw frames are divided into two halves in time before anything is measured. Each half gets its own star alignment, static sky, PSF images, primary track and search. Then the flux is read in each half at the place that the other half gives.
    names: frames of the main reduction, in order of time. The test flux passes the cut on static light and no clip"""
    n = len(names) // 2
    S, O = [], []
    for g in (names[:n], names[n:]):
        F, info = night('cfht2023.npz', SAT[2023], only=set(g))
        s = Field(ready(F), 0).maps()
        z, L, c, _ = s.stack(R)
        p, k, out = refine(s, R, L[0])
        S.append(s)
        O.append(dict(raw_frames=len(g), frames=len(s), first=g[0], last=g[-1], search_sn=L[0]['sn'], search_next_sn=L[1]['sn'], promoted=c['promoted'], E=p['E'], N=p['N'], fit_sn=p['sn'], left_out=[s.F[j]['img'] for j, _ in out], primary_sn=info['primary_sn']))
    for i in (0, 1):
        s, p = S[i], O[1 - i]
        a = np.arange(len(s))
        v, e, m = joint_value(s, a, p['E'], p['N'], R)
        O[i].update(ratio_at_place_of_other_half=v, err=e, frames_used=m)
        b = np.array([j for j in a if s.F[j]['img'] != COSMIC_RAY])
        if len(b) < len(a):
            v, e, m = joint_value(s, b, p['E'], p['N'], R)
            O[i]['without_the_cosmic_ray_frame'] = dict(ratio=v, err=e, frames_used=m)
    return O


def altitude(mjd, ra, dec):
    """zenith distance and parallactic angle in degrees, CFHT"""
    d = mjd - 51544.5
    lst = np.radians((280.46061837 + 360.98564736629 * d + LON) % 360)
    a, b, f = np.radians(ra), np.radians(dec), np.radians(LAT)
    h = lst - a
    z = np.arccos(np.sin(f) * np.sin(b) + np.cos(f) * np.cos(b) * np.cos(h))
    q = np.arctan2(np.sin(h), np.tan(f) * np.cos(b) - np.sin(b) * np.cos(h))
    return np.degrees(z), np.degrees(q)


def refraction(lam, z):
    """atmospheric refraction in arcsec at Maunakea (616 hPa, 2 C, dry), Edlen formula as in Filippenko 1982"""
    s = 1 / lam**2
    n = 64.328 + 29498.1 / (146 - s) + 255.4 / (41 - s)
    p, t = 462., 2.
    return 206264.806 * n * 1e-6 * p * (1 + (1.049 - .0157 * t) * 1e-6 * p) / (720.883 * (1 + .003661 * t)) * np.tan(np.radians(z))


def colour_shift(slope, band=(.3976, .8144)):
    """shift towards the zenith, in arcsec for tan z = 1, of a body whose spectrum divided by that of the primary goes as wavelength**slope. Filter gri.MP9605 taken as flat between the band limits listed by CADC"""
    l = np.linspace(*band, 400)
    r = refraction(l, 45.)
    w = l**slope
    return float((r * w).sum() / w.sum() - r.mean())


def refraction_term(s, k):
    """mean (east, north) direction of the shift for tan z = 1 times tan z, over the frames of an epoch, with their weights"""
    w = 1 / s.S[k]**2
    z, q = altitude(s.t[k], np.array([s.F[j]['ra'] for j in k]), np.array([s.F[j]['dec'] for j in k]))
    t = np.tan(np.radians(z))
    g = [float((w * t * f(np.radians(q))).sum() / w.sum()) for f in (np.sin, np.cos)]          # the zenith lies at position angle q
    return dict(east=g[0], north=g[1], airmass=[round(float(v), 3) for v in 1 / np.cos(np.radians(z))], parallactic_angle_deg=[round(float(v), 1) for v in q])


def star_control(F, E, N):
    """the companion measurement repeated on field stars of the same frames: PSF removed the same way, flux at the companion offset in units of the star. One value per star (median over the frames)"""
    V = {}
    R = F[0]
    for f in F:
        P, bad = f['psf']['P'], f.get('bad')
        ny, nx = f['z'].shape
        d = f['J'] @ np.array([E, N])
        c = f['fields'][0]['c']
        for x, y in f['S']:
            if np.hypot(x - c[0], y - c[1]) < 40 or not (34 < x < nx - 35 and 34 < y < ny - 35) or f['z'][int(round(y)), int(round(x))] > 40000:
                continue
            if bad is not None and bad[int(y) - 34:int(y) + 35, int(x) - 34:int(x) + 35].any():
                continue
            fl, a, b, e = fitpsf(f['z'], f['sg'], P, x, y)
            if fl < 60 * e:
                continue
            z = f['z'][int(b) - 34:int(b) + 35, int(a) - 34:int(a) + 35]
            a, b = a - int(a) + 34, b - int(b) + 34
            q = map_coordinates(z - fl * at(P, a, b, z.shape), [PY + b + d[1], PX + a + d[0]], order=1)
            s = np.linalg.solve(f['J'], np.array([x, y]) - np.array(f['xy']))
            key = (round(((f['dec'] - R['dec']) * 3600 + s[1]) / 3), round(((f['ra'] - R['ra']) * 3600 * np.cos(np.radians(R['dec'])) + s[0]) / 3))
            V.setdefault(key, []).append(float((q * P).sum() / (P**2).sum() / fl))
    v = np.array([np.median(k) for k in V.values()])
    return dict(stars=len(v), median_ratio=float(np.median(v)), scatter=mad(v), largest=float(v.max()), values=sorted(round(float(k), 3) for k in v))


def motion(s, r, k, R):
    """motion of the companion inside the 2023 night. Score: chi2 gain of a point source after the static mask and the clip. Three cases: moving with the target, free motion, fixed on the sky"""
    t0 = r['mjd_utc']
    h = (s.t[k] - t0) * 24
    s = sub(s, k)

    def gain(E, N, vE=0., vN=0.):
        E, N = np.atleast_1d(E), np.atleast_1d(N)
        V, T = s.at([E + vE * x for x in h], [N + vN * x for x in h])
        m, e, _ = combine(V, s.S, T, R)
        return m * abs(m) / e**2
    f = lambda x: -float(gain(*x)[0]) if np.hypot(x[0] - r['E'], x[1] - r['N']) < .8 and max(abs(x[2]), abs(x[3])) < 1 else 1e3
    best = None
    for a, b in ((0, 0), (.1, 0), (-.1, 0), (0, .1), (0, -.1)):
        x0 = np.array([r['E'], r['N'], a, b])
        q = minimize(f, x0, method='Nelder-Mead', options=dict(xatol=1e-3, fatol=5e-3, maxiter=800, initial_simplex=x0 + np.array([[0, 0, 0, 0], [.1, 0, .02, 0], [0, .1, 0, .02], [.03, 0, .08, 0], [0, .03, 0, .08]])))
        if best is None or q.fun < best.fun:
            best = q
    g = lambda x: -minimize(lambda y: -float(gain(y[0], y[1], *x)[0]), best.x[:2], method='Nelder-Mead', options=dict(xatol=2e-3, fatol=.01)).fun
    er = []
    for u in ((1, 0), (0, 1)):                                       # one sigma: the gain falls by 1 when this motion is held and the place is free
        c = np.mean([-best.fun - g(best.x[2:] + d * .06 * np.array(u)) for d in (1, -1)])
        er.append(float(.06 / np.sqrt(max(c, 1e-3))))
    cd = np.cos(np.radians(s.F[0]['dec']))
    vE = float(np.polyfit(h, [(q['ra'] - s.F[0]['ra']) * 3600 * cd for q in s.F], 1)[0])
    vN = float(np.polyfit(h, [(q['dec'] - s.F[0]['dec']) * 3600 for q in s.F], 1)[0])
    a = np.arange(-.6, .61, .1)
    A, B = [q.ravel() for q in np.meshgrid(r['E'] + a, r['N'] + a)]
    com = float(gain(A, B).max())
    sky = float(gain(A, B, -vE, -vN).max())
    V, T = s.at([A - vE * x for x in h], [B - vN * x for x in h])     # same, static light put back
    m, e, _ = combine(V + T, s.S, None, R)
    span = float((s.t.max() - s.t.min()) * 24)
    al = np.round(np.arange(-.5, 1.51, .1), 2)
    curve = [float(np.sqrt(max(gain(A, B, -x * vE, -x * vN).max(), 0))) for x in al]
    return dict(unit='arcsec per hour', relative_motion=[float(best.x[2]), float(best.x[3])], relative_motion_err=er, target_motion=[vE, vN], span_h=span, path_arcsec=float(np.hypot(vE, vN) * span), gain_comoving=com, gain_free_motion=float(-best.fun), gain_sky_fixed=sky, gain_sky_fixed_with_static_light=float((m * abs(m) / e**2).max()), frames_used_sky_fixed=int(np.isfinite(V).any(1).sum()), share_of_sky_motion=al.tolist(), sn_by_share=curve)


def sub(s, k):
    o = object.__new__(Field)
    k = np.asarray(k)
    o.F, o.x, o.t, o.S, o.md = [s.F[j] for j in k], [s.x[j] for j in k], s.t[k], s.S[k], [s.md[j] for j in k]
    if hasattr(s, 'V'):
        o.V, o.T = s.V[k], s.T[k]
    return o


def cfht(year):
    """all target rows of one season, and the maps for the figures"""
    R = rule()
    log = []
    F, info = reduce(year, log)
    ready(F, keep=True)
    s = Field(F, 0)
    o = dict(search=test(s, R))
    s.maps()
    z, L, c, _ = s.stack(R)
    o['peaks'] = L[:6]
    p, k, out = refine(s, R, L[0])
    o['epoch'] = epoch(s, p, k, R)
    o['left_out'] = [dict(img=s.F[j]['img'], largest_deviation_sigma=d) for j, d in out]
    V, T = s.frame_values(p['E'], p['N'])
    o['frames'] = [dict(img=f['img'], mjd_utc=f['mjd'], ratio=float(v), err=float(e), static=float(t), primary_sn=x['psn'], fwhm_arcsec=f['psf']['fw'] * f['scale'], used_for_position=bool(j in k)) for j, (f, x, v, e, t) in enumerate(zip(s.F, s.x, V, s.S, T))]
    o['reserved'] = reserved(s, R)
    n = len(s)
    H = dict(first=np.arange(n // 2), second=np.arange(n // 2, n), odd=np.arange(1, n, 2), even=np.arange(0, n, 2))
    o['halves'] = {}
    for l, g in H.items():
        z2, L2, c2, _ = s.stack(R, g)
        q, k2, _ = refine(s, R, p, g)
        o['halves'][l] = dict(epoch(s, q, k2, R), strongest_in_field=bool(np.hypot(L2[0]['E'] - p['E'], L2[0]['N'] - p['N']) < .6)) if q else None
    if year == 2016:
        o['bins'] = {}
        for l, (a, b) in BINS.items():
            g = np.where((s.t > a) & (s.t < b))[0]
            q, k2, x2 = refine(s, R, p, g)
            o['bins'][l] = dict(epoch(s, q, k2, R), left_out=[s.F[g[j]]['img'] for j, _ in x2], refraction=refraction_term(s, k2))
        w = np.array([1 / f['static']['err']**2 * x['fl']**2 for f, x in zip(s.F, s.x)])
        o['static_light_other_nights'] = [float((w * T).sum() / w.sum()), float(w.sum()**-.5)]
        o['static_cutouts'] = sum(len(f['static']['frames']) for f in s.F)
        o['frame_log'] = log
        g = np.array([j for j in range(n) if s.F[j]['img'] != '1909513p'])
        a, b = BINS['Feb and Mar']
        q = refine(s, R, p, np.array([j for j in g if a < s.t[j] < b]))[0]
        o['without_1909513p'] = dict(season={k_: v for k_, v in refine(s, R, p, g)[0].items()}, feb_mar=q)
    else:
        o['refraction'] = refraction_term(s, k)
        o['motion'] = motion(s, o['epoch'], k, R)
        o['night'] = info
        i = {f['img']: j for j, f in enumerate(s.F)}
        w = i['2869578p']
        g = np.array([j for j in range(n) if j != w])
        z2, L2, _, _ = s.stack(R, g)
        o['without_2869578p'] = dict(sn=L2[0]['sn'], next_sn=L2[1]['sn'], E=L2[0]['E'], N=L2[0]['N'])
        q = peaks_run03(*combine_run03(s.V[k], s.S[k]))[:2]           # rule of revision 2: the cosmic-ray frame removed first, one-sided clip
        o['revision_2_map'] = dict(sn=q[0]['sn'], next_sn=q[1]['sn'], E=q[0]['E'], N=q[0]['N'], static_max=float(abs(s.frame_values(q[0]['E'], q[0]['N'])[1]).max()))
    o['star_control'] = star_control(F, p['E'], p['N'])
    M = dict(z=z.astype(np.float32))
    if year == 2016:
        S = np.array([f['static']['err'] / x['fl'] for f, x in zip(s.F, s.x)])
        m, e = combine_run03(s.T, S, clip=False)
        M['static'] = (m / o['epoch']['err']).astype(np.float32)
    else:                                                             # stack that follows the sky, static light not removed, primary removed
        t0 = o['epoch']['mjd_utc']
        h, v = (s.t - t0) * 24, o['motion']['target_motion']
        V, T = s.at([EE - v[0] * x for x in h], [NN - v[1] * x for x in h])
        m, e, fr = combine(V + T, s.S, None, R)
        M['sky'] = (m / e / c['scatter']).astype(np.float32)
    return o, M
