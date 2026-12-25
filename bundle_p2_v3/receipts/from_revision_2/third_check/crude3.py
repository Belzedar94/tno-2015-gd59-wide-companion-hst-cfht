"""Is a strong peak in the empty 2023 fields always star residue? For the strongest place of 400 empty fields: fixed-sky light under its track (largest and mean over frames, unit = target flux inside 1 arcsec per aperture of 0.6 arcsec).
The companion is judged by the same numbers. Usage: crude3.py bundle_data out.json"""
import sys, os, json
H0 = os.path.dirname(os.path.abspath(__file__)); a1, a2 = sys.argv[1:3]
sys.argv = ['x', a1, a2, '']
src = open(os.path.join(H0, 'crude2.py')).read().split('\nXY = {}')[0].replace('os.path.abspath(__file__)', repr(os.path.join(H0, 'x')))
exec(src)
with np.load(os.path.join(D, 'cfht2023.npz')) as z: XY = {'cfht2023.npz': [m['xy'] for m in json.loads(str(z['meta']))]}
F = prepare('cfht2023.npz', True)
Q = [np.nansum(np.where(R < 1.0, one(f), 0)) for f in F]; a = np.array([f['a'] for f in F]); q0 = np.median(np.array(Q) / a); Q = list(a * q0)

def light(e, m):
    """fixed-sky light in a 0.6 arcsec circle at sky offset (e, m) from the target, per frame"""
    t = np.linspace(0, 2 * np.pi, 13)[:-1]; pe = np.concatenate([[0], .3 * np.cos(t), .6 * np.cos(t)]); pn = np.concatenate([[0], .3 * np.sin(t), .6 * np.sin(t)]); o = []
    for f, q in zip(F, Q):
        d = f['J'] @ np.array([e + pe, m + pn]); v = map_coordinates(f['bad'], [f['c'][1] + d[1], f['c'][0] + d[0]], order=1, cval=np.nan); o.append(f['a'] * np.nanmean(v) * np.pi * .6**2 / S**2 / (q) * 1.0)
    return np.array(o)

def peak(M):
    z = (R > 1.3) & (R < 5); V = np.where(z, M, -9); j, i = np.unravel_index(V.argmax(), M.shape); return float(M[j, i]), float(E[j, i]), float(N[j, i])

v, e, m = peak(stack2(F, Q)); l = light(e, m); comp = dict(place=(e, m), height=v, light_max=float(np.nanmax(abs(l))), light_mean=float(np.nanmean(l)))
print('companion', json.dumps(comp)); rng = np.random.default_rng(11); L = []
for _ in range(400):
    t, d = rng.uniform(0, 2 * np.pi), rng.uniform(8, 24); o = d * np.cos(t), d * np.sin(t)
    h, x, y = peak(stack2(F, Q, *o)); l = light(o[0] + x, o[1] + y); L.append((h / v, float(np.nanmax(abs(l))), float(np.nanmean(l))))
L = np.array(L); s = L[:, 0] >= 1
print('as strong', int(s.sum()), 'of', len(L)); print('largest star light under them, sorted', np.round(np.sort(L[s, 1]), 2).tolist())
c = L[:, 1] <= max(comp['light_max'], .3); print('fields whose strongest place is as clean as the companion:', int(c.sum()), 'as strong among them:', int((c & s).sum()), 'highest of them in units of the companion %.2f' % L[c, 0].max())
json.dump(dict(companion=comp, n=len(L), as_strong=int(s.sum()), star_light_under_strong=np.sort(L[s, 1]).tolist(), clean=int(c.sum()), clean_as_strong=int((c & s).sum()), clean_highest=float(L[c, 0].max())), open(a2, 'w'), indent=1)
