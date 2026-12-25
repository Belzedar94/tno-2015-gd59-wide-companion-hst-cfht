"""Compare sealed cutouts with files served today by MAST and CADC, and target places with JPL Horizons. Usage: provenance.py bundle_data tmp out.json"""
import sys, os, json, time, urllib.request, urllib.parse
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
D, T, OUT = sys.argv[1:4]
UA = {'User-Agent': 'python-client'}

def get(u, p, n=4):
    for i in range(n):
        try:
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=150) as r, open(p, 'wb') as f:
                while b := r.read(1 << 20):
                    f.write(b)
            return
        except Exception as e:
            err = e; time.sleep(5 * (i + 1))
    raise err

def locate(big, small):
    """offset of a sealed cutout inside an archive image. Star peaks give trial offsets; accepted if most pixels agree within 0.02 (cutouts were rounded to 0.01).
    Returns offset, share of pixels within 0.02, largest and median absolute difference, number compared"""
    s = small[12:-12, 12:-12]
    if min(s.shape) < 20:
        return None
    best = None
    j = np.unravel_index(np.argsort(s, axis=None)[::-1][:4000:100], s.shape)
    for y, x in zip(j[0] + 12, j[1] + 12):
        for Y, X in zip(*np.where(abs(big - small[y, x]) < .02)):
            oy, ox = int(Y - y), int(X - x)
            if not (0 <= Y - 3 and Y + 4 <= big.shape[0] and 0 <= X - 3 and X + 4 <= big.shape[1]):
                continue
            if (abs(big[Y - 3:Y + 4, X - 3:X + 4] - small[y - 3:y + 4, x - 3:x + 4]) < .02).mean() < .9:
                continue
            y0, x0 = max(0, -oy), max(0, -ox)
            y1, x1 = min(small.shape[0], big.shape[0] - oy), min(small.shape[1], big.shape[1] - ox)
            d = abs(big[y0 + oy:y1 + oy, x0 + ox:x1 + ox] - small[y0:y1, x0:x1])
            r = dict(oy=oy, ox=ox, share_equal=round(float((d < .02).mean()), 5), max_diff=float(d.max()), median_diff=float(np.median(d)), n=int(d.size), n_sealed=int(small.size))
            if best is None or r['share_equal'] > best['share_equal']:
                best = r
        if best:
            return best
    return best

R = {'hst': [], 'cfht': [], 'horizons': []}
z = np.load(os.path.join(D, 'hst2020.npz')); M = json.loads(str(z['meta']))
for i in (2, 5):
    m = M[i]; p = os.path.join(T, m['obs'] + '.fits')
    get('https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HST/product/%s_flc.fits' % m['obs'], p)
    with fits.open(p) as h:
        b = h['SCI', 1].data.astype('f4'); r = locate(b, z['sci'][i]); print('recorded offset', m['y0'], m['x0'], 'medians', np.median(b), np.median(z['sci'][i]))
        a = dict(obs=m['obs'], proposal=h[0].header.get('PROPOSID'), target=h[0].header.get('TARGNAME'), filt=h[0].header.get('FILTER'), expstart=h[0].header.get('EXPSTART'), match=r)
    os.remove(p); R['hst'].append(a); print(a, flush=True)
for f, L in (('cfht2016.npz', (3, 8)), ('cfht2023.npz', (4, 18))):
    with np.load(os.path.join(D, f)) as z:
        M = json.loads(str(z['meta']))
        for i in L:
            m, im = M[i], z['im%02d' % i]
            p = os.path.join(T, m['img'] + '.fits')
            q = urllib.parse.urlencode({'ID': 'cadc:CFHT/%s.fits.fz' % m['img'], 'CIRCLE': '%.6f %.6f 0.03' % (m['ra'], m['dec'])})
            get('https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?' + q, p)
            a = dict(img=m['img'])
            with fits.open(p) as h:
                for e in h:
                    if e.data is not None and e.data.ndim == 2:
                        g = e.header
                        x, y = WCS(g).all_world2pix(m['ra'], m['dec'], 0)
                        r = locate(e.data.astype('f4'), im)
                        a.update(match=r, date=g.get('DATE-OBS') or h[0].header.get('DATE-OBS'), utc=g.get('UTC-OBS') or h[0].header.get('UTC-OBS'), run=g.get('RUNID') or h[0].header.get('RUNID'), pi=g.get('PI_NAME'), filt=g.get('FILTER'), ext=g.get('EXTNAME'), target_px_in_sealed=None if r is None else [round(float(x) - r['ox'], 2), round(float(y) - r['oy'], 2)], sealed_xy=m['xy'])
            os.remove(p); R['cfht'].append(a); print(a, flush=True)
            u = 'https://ssd.jpl.nasa.gov/api/horizons.api?' + urllib.parse.urlencode(dict(format='text', COMMAND="'DES=2015 GD59;'", EPHEM_TYPE='OBSERVER', CENTER="'568@399'", TLIST="'%.7f'" % (m['mjd'] + m['t'] / 172800 + 2400000.5), QUANTITIES="'1'", EXTRA_PREC='YES', ANG_FORMAT='DEG', CSV_FORMAT='YES'))
            t = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read().decode()
            l = [w for w in t.split('$$SOE')[1].split('$$EOE')[0].split('\n') if w.strip()][0].split(',')
            v = [float(w) for w in l if w.strip().replace('.', '').replace('-', '').isdigit() and '.' in w][:2]
            b = dict(img=m['img'], horizons=v, sealed=[m['ra'], m['dec']], d_arcsec=[round(float((v[0] - m['ra']) * np.cos(np.radians(m['dec'])) * 3600), 3), round((v[1] - m['dec']) * 3600, 3)])
            R['horizons'].append(b); print(b, flush=True)
            time.sleep(1)
json.dump(R, open(OUT, 'w'), indent=1)
