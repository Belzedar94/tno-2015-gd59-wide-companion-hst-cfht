"""Second version of the crude check. Change from crude.py: (1) frames are judged by how far their centroid lies from the median offset of the epoch (3 px or less), not from the ephemeris place;
(2) in 2023 the target centre is the ephemeris place plus one median offset, and the fixed sky (plain median of the frames on sky axes, scaled per frame by least squares) is removed; (3) S/N cut 5.
Same rule for both epochs, except that 2016 has one frame per night, so no fixed sky can be made and each frame keeps its own centroid."""
import sys, os, json
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'crude.py')).read().split('res = {}')[0]
exec(src)
from scipy.ndimage import median_filter

W = 260                                               # half width of the fixed-sky map in 0.15 arcsec steps: 39 arcsec, wider than any place tested (19.5 in the first try left stars in)

def prepare(name, static):
    F = load(name); d = np.array([np.array(f['c']) - m for f, m in zip(F, XY[name])]); o = np.median(d, 0)
    for f, q, m in zip(F, d, XY[name]):
        f['dev'] = float(np.hypot(*(q - o)))
        if static: f['c'] = (m[0] + o[0], m[1] + o[1])
    F = [f for f in F if f['sn'] > 5 and f['dev'] < 3]
    if not static:
        return F
    r = F[len(F) // 2]; h = np.arange(-W, W + 1) * S; A, B = np.meshgrid(h, h); cd = np.cos(np.radians(r['dec']))
    G = []
    for f in F:                                          # sky axes fixed on the target place of the middle frame
        f['s'] = np.array([(f['ra'] - r['ra']) * 3600 * cd, (f['dec'] - r['dec']) * 3600])
        p = f['J'] @ np.array([(A - f['s'][0]).ravel(), (B - f['s'][1]).ravel()])
        G.append(map_coordinates(f['im'], [f['c'][1] + p[1], f['c'][0] + p[0]], order=1, cval=np.nan).reshape(A.shape))
    T = np.nan_to_num(np.nanmedian(np.array(G), 0))
    for f, q in zip(F, G):
        k = np.isfinite(q) & (T > 20) & (T < 3000); a = float((q[k] * T[k]).sum() / (T[k]**2).sum()); f['a'] = a
        yy, xx = np.mgrid[0:f['im'].shape[0], 0:f['im'].shape[1]]
        w = np.linalg.inv(f['J']) @ np.array([(xx - f['c'][0]).ravel(), (yy - f['c'][1]).ravel()])
        f['im'] = f['im'] - a * map_coordinates(T, [(w[1] + f['s'][1]) / S + W, (w[0] + f['s'][0]) / S + W], order=1, cval=0.).reshape(f['im'].shape)
        f['bad'] = map_coordinates(T, [(w[1] + f['s'][1]) / S + W, (w[0] + f['s'][0]) / S + W], order=1, cval=0.).reshape(f['im'].shape)
    return F

def one(f, e=0., nn=0.):
    q = cut(f, e, nn)
    if 'bad' in f:                                       # places under a bright star are left out
        t = f['im']; f['im'] = f['bad']; b = cut(f, e, nn); f['im'] = t; q = np.where(b > 150, np.nan, q)
    return q

def stack2(F, Q, e=0., nn=0.):
    return flat(np.nanmedian(np.array([one(f, e, nn) / q for f, q in zip(F, Q)]), 0))

def top(M):
    z = (R > 1.3) & (R < 5); sg = 1.4826 * np.median(abs(M[(R > 1.6) & (R < 6.5)]))
    return sorted([(round(float(M[j, i] / sg), 2), round(float(E[j, i]), 2), round(float(N[j, i]), 2)) for j, i in zip(*np.where((M == maximum_filter(M, 7)) & z))], reverse=True)[:4]

XY = {}
for name in ('cfht2016.npz', 'cfht2023.npz'):
    with np.load(os.path.join(D, name)) as z: XY[name] = [m['xy'] for m in json.loads(str(z['meta']))]
res = {}; pics = []
for name, lab, ref in (('cfht2016.npz', 2016, (-3.13, .65)), ('cfht2023.npz', 2023, (-.49, -1.89))):
    F = prepare(name, lab == 2023)
    Q = [np.nansum(np.where(R < 1.0, one(f), 0)) for f in F]
    if lab == 2023: a = np.array([f['a'] for f in F]); Q = list(a * np.median(np.array(Q) / a))
    M = stack2(F, Q); L = top(M); pics.append((M, '%d, follows the target' % lab, ref)); k = len(F) // 2
    r = dict(frames=len(F), top=L, sealed_place=ref)
    for t, s in dict(even=slice(0, None, 2), odd=slice(1, None, 2), first_half=slice(0, k), second_half=slice(k, None)).items():
        r[t] = top(stack2(F[s], Q[s]))[:3]
    ji = lambda e, m: (int(round(m / S)) + n, int(round(e / S)) + n)
    prof = [float(np.nansum(np.where(np.hypot(E - e, N - m) < .6, np.nanmedian(np.array([one(f) / q for f, q in zip(F, Q)]), 0) - 0, 0))) for e, m in (ref, (-ref[0], -ref[1]))]
    r['aperture_light_at_place_and_mirror'] = [round(v, 3) for v in prof]
    rng = np.random.default_rng(5); c = []
    for _ in range(200):
        a, d = rng.uniform(0, 2 * np.pi), rng.uniform(8 if lab == 2023 else 12, 24 if lab == 2023 else 32); X = stack2(F, Q, d * np.cos(a), d * np.sin(a)); z = (R > 1.3) & (R < 5); c.append(X[z].max())
    v = M[ji(L[0][1], L[0][2])]; r['empty_fields_as_strong'] = [int((np.array(c) >= v).sum()), 200]
    if lab == 2023:                                      # same frames, stacked on the sky at the place of the companion in the middle frame
        X = flat(np.nanmedian(np.array([cut(f, *(F[len(F) // 2]['s'] - f['s'])) / q for f, q in zip(F, Q)]), 0)); r['fixed_on_sky_at_place'] = round(float(X[ji(*ref)] / (1.4826 * np.median(abs(X[(R > 1.6) & (R < 6.5)])))), 2)
    res[lab] = r; print(lab, json.dumps(r), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(10, 5))
for a, (M, t, p) in zip(ax, pics):
    s = 1.4826 * np.median(abs(M[(R > 1.6)])); a.imshow(M, origin='lower', extent=[g[0], g[-1], g[0], g[-1]], cmap='gray', vmin=-3 * s, vmax=6 * s); a.plot(*p, 'o', mfc='none', mec='orange', ms=26); a.invert_xaxis(); a.set_title(t); a.set_xlabel('east, arcsec'); a.set_ylabel('north, arcsec')
fig.tight_layout(); fig.savefig(PNG, dpi=90)
