"""Where are the strong peaks of the empty 2023 fields? Lists them by place relative to the target and shows the frames behind each distinct one. Usage: crude4.py bundle_data out.json"""
import sys, os, json
H0 = os.path.dirname(os.path.abspath(__file__)); a1, a2 = sys.argv[1:3]
s = open(os.path.join(H0, 'crude3.py')).read().split("v, e, m = peak(stack2(F, Q))")[0].replace("H0 = os.path.dirname(os.path.abspath(__file__)); a1, a2 = sys.argv[1:3]", "")
exec(s)
v, e, m = peak(stack2(F, Q)); rng = np.random.default_rng(11); L = []
for _ in range(400):
    t, d = rng.uniform(0, 2 * np.pi), rng.uniform(8, 24); o = d * np.cos(t), d * np.sin(t)
    h, x, y = peak(stack2(F, Q, *o))
    if h >= v: L.append((o[0] + x, o[1] + y, h / v, x, y))
G = []
for l in sorted(L, key=lambda l: -l[2]):
    for g_ in G:
        if np.hypot(g_[0][0] - l[0], g_[0][1] - l[1]) < .8: g_.append(l); break
    else: G.append([l])
print('companion height', v, 'distinct places', len(G), 'from', len(L), 'fields'); out = []
def ap(f, q, e, m):
    c = cut(f, e, m); k = R < .6; r = (R > 1.2) & (R < 2.2); return float(np.nansum(c[k] - np.nanmedian(c[r])) / q)
for g_ in [[(e, m, 1., e, m)]] + G:
    x, y, h = g_[0][:3]; p = [ap(f, q, x, y) for f, q in zip(F, Q)]; l = light(x, y)
    px = [(round(float(f['c'][0] + (f['J'] @ np.array([x, y]))[0])), round(float(f['c'][1] + (f['J'] @ np.array([x, y]))[1]))) for f in (F[0], F[-1])]
    M = stack2(F, Q, x, y); w = R < 1.2; ww = np.clip(M, 0, None) * w; wid = float(np.sqrt((ww * R**2).sum() / ww.sum()))
    print('place E %.1f N %.1f' % (x, y), 'fields', len(g_), 'height %.2f' % h, 'in-field offset (%.1f, %.1f)' % (g_[0][3], g_[0][4]), 'star light max %.2f mean %.2f' % (np.nanmax(abs(l)), np.nanmean(l)), 'pixels first/last', px, 'shape', F[0]['im'].shape, 'light median %.3f' % np.median(p), 'per frame', np.round(p, 2).tolist(), flush=True)
    out.append(dict(E=x, N=y, fields=len(g_), height=h, star_max=float(np.nanmax(abs(l))), per_frame=p))
json.dump(out, open(a2, 'w'), indent=1)
