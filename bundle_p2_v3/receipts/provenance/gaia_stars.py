"""Gaia DR3 stars around each packaged CFHT frame (read only, ESA archive)"""
import sys, json, urllib.request, urllib.parse, time, csv, io
import numpy as np
from concurrent.futures import ThreadPoolExecutor
D, OUT = sys.argv[1:3]; P = []
for n in ('cfht2016', 'cfht2023'):
    with np.load(f'{D}/{n}.npz') as z:
        M = json.loads(str(z['meta'])); P += [(n, m['img'], m['ra'], m['dec']) for m in (M if n == 'cfht2016' else M[13:14])]
def one(p):
    n, i, ra, de = p
    q = f"SELECT source_id,ra,dec,ra_error,dec_error,pmra,pmdec,phot_g_mean_mag,bp_rp,ruwe FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{ra:.6f},{de:.6f},0.032))"
    for k in range(3):
        try:
            t = urllib.request.urlopen(urllib.request.Request('https://gea.esac.esa.int/tap-server/tap/sync?' + urllib.parse.urlencode(dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', QUERY=q)), headers={'User-Agent': 'python-client'}), timeout=45).read().decode()
            return i, [dict(r) for r in csv.DictReader(io.StringIO(t))]
        except Exception as e: err = repr(e); time.sleep(2)
    return i, err
O = json.load(open(OUT))
P = [p for p in P if not isinstance(O.get(p[1]), list)]
with ThreadPoolExecutor(2) as ex:
    for i, r in ex.map(one, P): O[i] = r; print(i, r if isinstance(r, str) else len(r), flush=True)
json.dump(O, open(OUT, 'w'))
