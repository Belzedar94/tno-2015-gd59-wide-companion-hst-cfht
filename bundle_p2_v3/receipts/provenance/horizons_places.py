"""JPL Horizons, orbit solution JPL#2 of 2015 GD59, at explicit mid-exposure instants. Two tables:
(1) observer place (astrometric RA, Dec) from the site of each telescope at every CFHT mid-exposure, to compare with the packaged track;
(2) state vectors, one per measured epoch and forecast date, light-time corrected, ICRF, from the observing site, and the Sun, for the relative orbit."""
import os, sys, json, time, urllib.request, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import numpy as np
D, OUT = sys.argv[1:3]
def hz(**k):
    p = dict(dict(format='text', COMMAND="'DES=2015 GD59;'", OBJ_DATA="'NO'", CSV_FORMAT="'YES'"), **k)
    for i in range(4):
        try:
            t = urllib.request.urlopen(urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api', data=urllib.parse.urlencode(p).encode(), headers={'User-Agent': 'python-client'}), timeout=60).read().decode()
            if '$$SOE' in t: return [l.split(',') for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().split('\n')]
            err = t[-600:]
        except Exception as e: err = repr(e)
        time.sleep(3)
    raise RuntimeError(err)
def table(n):
    if n == 'cfht2017' and not os.path.isfile(f'{D}/{n}.npz'):          # not packaged any more
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cfht2017_meta.json')) as f:
            return json.load(f)['meta']
    with np.load(f'{D}/{n}.npz') as z:
        return json.loads(str(z['meta']))
F = []
for n in ('cfht2015', 'cfht2016', 'cfht2017', 'cfht2023', 'decam2018'):
    F += [dict(set=n, img=m['img'], mjd_utc=m['mjd'], exp=m['t'], ra=m['ra'], dec=m['dec']) for m in table(n)]
def place(b):
    c = "'W84@399'" if b[0]['set'] == 'decam2018' else "'568@399'"
    r = hz(EPHEM_TYPE='OBSERVER', CENTER=c, TLIST=' '.join("'%.9f'" % (f['mjd_utc'] + 2400000.5) for f in b), TLIST_TYPE='JD', TIME_TYPE="'UT'", QUANTITIES="'1'", EXTRA_PREC="'YES'", ANG_FORMAT="'DEG'")
    for f, l in zip(b, r):
        v = [w.strip() for w in l if w.strip()]
        k = [float(w) for w in v if w.replace('.', '').replace('-', '').isdigit() and '.' in w][-2:]
        f['horizons'] = k
        f['packaged_minus_horizons_arcsec'] = [round((f['ra'] - k[0]) * 3600 * np.cos(np.radians(k[1])), 4), round((f['dec'] - k[1]) * 3600, 4)]
B = []
for n in dict.fromkeys(f['set'] for f in F):
    L = [f for f in F if f['set'] == n]
    B += [L[i:i + 14] for i in range(0, len(L), 14)]
with ThreadPoolExecutor(3) as ex: list(ex.map(place, B))
for n in dict.fromkeys(f['set'] for f in F):
    d = np.array([f['packaged_minus_horizons_arcsec'] for f in F if f['set'] == n]); print(n, len(d), 'min', d.min(0), 'max', d.max(0), 'largest', np.hypot(*d.T).max())
json.dump(F, open(OUT, 'w'), indent=1)
