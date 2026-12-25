"""Direction and distance of 2015 GD59 as seen from the centre of the Earth, once a month, only to draw paths on the sky with the true geometry. Source and conventions as in horizons_vectors.py. Run: python horizons_track.py OUT.json"""
import json, sys, urllib.parse, urllib.request
p = dict(format='text', COMMAND="'DES=2015 GD59;'", OBJ_DATA="'NO'", EPHEM_TYPE='VECTORS', CENTER="'500@399'", START_TIME="'2015-11-01'", STOP_TIME="'2028-07-01'", STEP_SIZE="'18d'", TIME_TYPE='TDB', REF_SYSTEM='ICRF', REF_PLANE='FRAME', VEC_TABLE='3', VEC_CORR="'LT'", OUT_UNITS='AU-D', CSV_FORMAT="'YES'")
q = urllib.request.Request('https://ssd.jpl.nasa.gov/api/horizons.api', data=urllib.parse.urlencode(p).encode(), headers={'User-Agent': 'python-client'})
t = urllib.request.urlopen(q, timeout=60).read().decode()
R = [[float(x) for x in l.split(',')[:1] + l.split(',')[2:9]] for l in t.split('$$SOE')[1].split('$$EOE')[0].strip().splitlines()]
json.dump(dict(source='JPL Horizons API, 2015 GD59, orbit solution JPL#2, centre 500@399, ICRF, light time removed', columns=['mjd_tdb', 'x_au', 'y_au', 'z_au', 'light_time_day'], rows=[[round(r[0] - 2400000.5, 5), *r[1:4], r[7]] for r in R]), open(sys.argv[1], 'w', newline='\n'), indent=None, separators=(',', ':'))
print(len(R), R[0])
