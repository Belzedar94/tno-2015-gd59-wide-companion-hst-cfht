"""Shutter times of every packaged CFHT exposure from the CADC archive table (read only), one exposure per query. The frame of 2017 is not packaged any more; its entry comes from cfht2017_meta.json"""
import os, sys, json, urllib.request, urllib.parse, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np
D, OUT = sys.argv[1:3]
def table(n):
    if n == 'cfht2017' and not os.path.isfile(f'{D}/{n}.npz'):
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cfht2017_meta.json')) as f:
            return json.load(f)['meta']
    with np.load(f'{D}/{n}.npz') as z:
        return json.loads(str(z['meta']))
ids = {}
for n in ('cfht2015', 'cfht2016', 'cfht2017', 'cfht2023'):
    for m in table(n):
        ids[m['img']] = (n, m['mjd'], m['t'])
def one(i):
    q = f"SELECT p.productID, p.time_bounds_lower, p.time_bounds_upper, p.time_exposure, o.proposal_id, p.energy_bandpassName FROM caom2.Observation o JOIN caom2.Plane p ON o.obsID=p.obsID WHERE o.collection='CFHT' AND o.observationID='{i[:-1]}' AND p.productID='{i}'"
    u = 'https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/sync?' + urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q))
    for k in range(3):
        try:
            return i, urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'python-client'}), timeout=25).read().decode().strip().split('\n')[1:]
        except Exception as e:
            time.sleep(2); err = repr(e)
    return i, err
R = []; bad = []
with ThreadPoolExecutor(4) as ex:
    for i, L in ex.map(one, ids):
        if isinstance(L, str) or not L: bad.append((i, L)); continue
        c = L[0].split(','); n, m, e = ids[i]; a, b, x = float(c[1]), float(c[2]), float(c[3])
        R.append(dict(img=i, set=n, start_mjd_utc=a, end_mjd_utc=b, exposure_s=x, mid_mjd_utc=a + x / 172800, packaged_mjd=m, packaged_minus_mid_s=round((m - a - x / 172800) * 86400, 3), programme=c[4], filt=c[5]))
R.sort(key=lambda r: r['start_mjd_utc']); json.dump(R, open(OUT, 'w'), indent=1); print(len(ids), len(R), bad[:5])
for n in ('cfht2015', 'cfht2016', 'cfht2017', 'cfht2023'):
    d = [r['packaged_minus_mid_s'] for r in R if r['set'] == n]
    if d: print(n, len(d), min(d), max(d), {(r['programme'], r['filt']) for r in R if r['set'] == n})
