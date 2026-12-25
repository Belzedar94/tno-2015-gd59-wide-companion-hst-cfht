"""Crude check of the CFHT epochs: resample every frame to sky axes centred on the target, scale to the target flux, take the median, remove the ring median, smooth, list the strongest places.
No PSF model, no weights except a frame cut, no starting place. Usage: crude.py bundle_data out.json out.png"""
import sys, os, json
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, maximum_filter
D, OUT, PNG = sys.argv[1:4]
S = .15; n = 47; g = np.arange(-n, n + 1) * S            # 0.15 arcsec grid, 7 arcsec half width
E, N = np.meshgrid(g, g); R = np.hypot(E, N)

def load(name):
    F = []
    with np.load(os.path.join(D, name)) as z:
        for i, m in enumerate(json.loads(str(z['meta']))):
            im = z['im%02d' % i].astype(float); J = np.array(m['J']); x0, y0 = m['xy']
            im -= np.median(im)
            s = gaussian_filter(im, 1.2); a, b = int(round(x0)), int(round(y0)); w = 5
            q = s[b - w:b + w + 1, a - w:a + w + 1]
            if q.shape != (11, 11): continue
            k = np.unravel_index(q.argmax(), q.shape); y, x = b - w + k[0], a - w + k[1]
            yy, xx = np.mgrid[y - 3:y + 4, x - 3:x + 4]; c = np.clip(s[y - 3:y + 4, x - 3:x + 4], 0, None)
            cx, cy = (c * xx).sum() / c.sum(), (c * yy).sum() / c.sum()
            sn = s[y, x] / (1.4826 * np.median(abs(s - np.median(s))))
            F.append(dict(im=im, J=J, c=(cx, cy), off=float(np.hypot(cx - x0, cy - y0)), sn=float(sn), mjd=m['mjd'], img=m['img'], ra=m['ra'], dec=m['dec']))
    return F

def cut(f, e=0., nn=0.):
    d = f['J'] @ np.array([(E + e).ravel(), (N + nn).ravel()])
    return map_coordinates(f['im'], [f['c'][1] + d[1], f['c'][0] + d[0]], order=1, cval=np.nan).reshape(E.shape)

def flat(M):
    M = M.copy()
    for r in np.arange(0, 7.5, .3):
        k = (R >= r) & (R < r + .3)
        if k.any(): M[k] -= np.nanmedian(M[k])
    return gaussian_filter(np.nan_to_num(M), 2.0)

def run(F):
    C = []
    for f in F:
        q = cut(f); C.append(q / np.nansum(np.where(R < 1.0, q, 0)))
    M = flat(np.nanmedian(np.array(C), 0)); z = (R > 1.3) & (R < 5)
    sg = 1.4826 * np.median(abs(M[(R > 1.6) & (R < 6.5)])); L = []
    for j, i in zip(*np.where((M == maximum_filter(M, 7)) & z)):
        L.append((round(float(M[j, i] / sg), 2), round(float(E[j, i]), 2), round(float(N[j, i]), 2)))
    return M, sorted(L, reverse=True)[:4]

res = {}; pics = []
for name, lab, ref in (('cfht2016.npz', 2016, (-3.13, .65)), ('cfht2023.npz', 2023, (-.49, -1.89))):
    F = [f for f in load(name) if f['sn'] > 6 and f['off'] < 4]
    M, L = run(F); pics.append((M, '%d, follows the target' % lab, ref))
    A, La = run(F[::2]); B, Lb = run(F[1::2]); k = len(F) // 2; _, L1 = run(F[:k]); _, L2 = run(F[k:])
    r = dict(frames=len(F), top=L, even=La[:2], odd=Lb[:2], first_half=L1[:2], second_half=L2[:2], sealed_place=ref)
    # empty places: the same frames, moved together by the same sky offset, 200 random offsets, target flux scale kept
    rng = np.random.default_rng(5); c = []
    Q = [np.nansum(np.where(R < 1.0, cut(f), 0)) for f in F]
    for _ in range(200):
        a = rng.uniform(0, 2 * np.pi); d = rng.uniform(12, 32); o = d * np.cos(a), d * np.sin(a)
        X = flat(np.nanmedian(np.array([cut(f, *o) / q for f, q in zip(F, Q)]), 0)); z = (R > 1.3) & (R < 5)
        c.append(X[z].max())
    v = M[int(round(L[0][2] / S)) + n, int(round(L[0][1] / S)) + n]
    r['empty_fields_as_strong'] = [int((np.array(c) >= v).sum()), 200]; res[lab] = r; print(lab, json.dumps(r), flush=True)
json.dump(res, open(OUT, 'w'), indent=1)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(10, 5))
for a, (M, t, p) in zip(ax, pics):
    a.imshow(M, origin='lower', extent=[g[0], g[-1], g[0], g[-1]], cmap='gray', vmin=-3 * M.std(), vmax=5 * M.std()); a.plot(*p, 'o', mfc='none', mec='orange', ms=22); a.invert_xaxis(); a.set_title(t); a.set_xlabel('east, arcsec'); a.set_ylabel('north, arcsec')
fig.tight_layout(); fig.savefig(PNG, dpi=90)
