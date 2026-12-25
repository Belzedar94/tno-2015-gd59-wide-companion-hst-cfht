"""State of 2015 GD59 (JPL orbit solution 2) from JPL Horizons at the exact mean times of the measurements and at two forecast dates.
Times are given in UTC, converted to TDB with the leap seconds of the date (gd59/times.py: 67.184 s until June 2015, 68.184 s until the end of 2016, 69.184 s since 2017) and sent as TDB. Until revision 3 the row of April 2015 used 68.184 s, one second too much; it was asked again for revision 4. Vectors are ICRF, corrected for light time only (astrometric), so they point to the target at the moment the light left it.
Centres: 568 (Maunakea) for CFHT, -48 (Hubble) for the visit, 500 for the forecast dates; the Sun is centre 10 at the emission time. Run once with network access: python horizons_vectors.py OUT.json. The verifier only reads the stored result."""
import json, os, sys, time, urllib.parse, urllib.request

EPOCHS = [('2016 Feb and Mar', 57432.33187546098, '568@399'), ('2016 Apr and May', 57493.61381069596, '568@399'), ('2016 May to Jul', 57550.28321579218, '568@399'), ('Hubble 2020', 59001.569254894726, '500@-48'), ('CFHT 2023', None, '568@399'),
          ('2015', None, '568@399'), ('DECam 2018', None, 'W84@399'), ('2027 May 1', 61526., '500@399'), ('2028 May 1', 61892., '500@399'), ('CFHT 2016 season', None, '568@399')]


sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
from gd59.times import tdb


def ask(centre, jd_tdb, corr):
    p = dict(format='text', COMMAND="'DES=2015 GD59;'", OBJ_DATA="'YES'", EPHEM_TYPE='VECTORS', CENTER=f"'{centre}'", TLIST="'%.9f'" % jd_tdb, TLIST_TYPE='JD', TIME_TYPE='TDB', REF_SYSTEM='ICRF', REF_PLANE='FRAME', VEC_TABLE='3', VEC_CORR=f"'{corr}'", OUT_UNITS='AU-D', CSV_FORMAT="'YES'")
    for _ in range(4):
        try:
            q = urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api', data=urllib.parse.urlencode(p).encode(), headers={'User-Agent': 'python-client'})
            t = urllib.request.urlopen(q, timeout=60).read().decode()
            v = [x.strip() for x in t.split('$$SOE')[1].split('$$EOE')[0].strip().split(',')]
            soln = [l.strip() for l in t.splitlines() if 'soln' in l.lower() or 'JPL#' in l][:2]
            return [float(x) for x in v[2:11]], soln, [l.strip() for l in t.splitlines() if l.startswith(('Center body', 'Center-site', 'Output type'))]
        except Exception as e:
            err = repr(e)
            time.sleep(3)
    raise RuntimeError(err)


if __name__ == '__main__':
    out, times = [], json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
    for name, t, c in EPOCHS:
        t = t or times[name]
        jd = tdb(t) + 2400000.5
        a, s, h = ask(c, jd, 'LT')
        lt = a[6]
        b, _, h2 = ask('500@10', jd - lt, 'NONE')
        out.append(dict(name=name, mjd_utc=t, mjd_tdb=jd - 2400000.5, centre=c, observer_to_target_au=a[:3], relative_velocity_au_per_day=a[3:6], light_time_day=lt, range_au=a[7], sun_to_target_au=b[:3], sun_to_target_velocity_au_per_day=b[3:6], header=h + h2, solution=s))
        print(name, t, a[7], h, s)
    with open(sys.argv[1], 'w', newline='\n') as f:
        json.dump(dict(source='JPL Horizons API, 2015 GD59, orbit solution JPL#2, DE441', fetched='2026-12-24', utc_to_tdb='leap seconds of the date (gd59/times.py)', epochs=out), f, indent=1)
