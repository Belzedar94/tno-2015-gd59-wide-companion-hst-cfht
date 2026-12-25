"""All eight sealed Hubble cutouts against the flc files served by MAST today. Usage: prov_hst.py bundle_data tmp out.json"""
import sys, os, json, urllib.request
import numpy as np
from astropy.io import fits
D, T, OUT = sys.argv[1:4]
z = np.load(os.path.join(D, 'hst2020.npz')); M = json.loads(str(z['meta'])); R = []
for i, m in enumerate(M):
    p = os.path.join(T, m['obs'] + '.fits')
    urllib.request.urlretrieve('https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HST/product/%s_flc.fits' % m['obs'], p)
    with fits.open(p) as h:
        k = 1
        y, x = m['y0'], m['x0']
        b = h['SCI', k].data[y:y + 321, x:x + 321].astype('f8'); q = h['DQ', k].data[y:y + 321, x:x + 321].astype(int)
        a = h[0].header
    s = z['sci'][i]
    d = abs(b - s) if b.shape == s.shape else np.array([np.inf])
    R.append(dict(obs=m['obs'], proposal=a['PROPOSID'], target=a['TARGNAME'], pi=a.get('PR_INV_L'), filt=a['FILTER'], shape=list(b.shape), share_within_0p051=round(float((d < .051).mean()), 5), max_diff=round(float(d.max()), 4), dq_equal=round(float((q == z['dq'][i]).mean()), 5) if q.shape == s.shape else None))
    os.remove(p); print(R[-1], flush=True)
json.dump(R, open(OUT, 'w'), indent=1)
