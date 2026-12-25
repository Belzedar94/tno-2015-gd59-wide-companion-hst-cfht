"""Check of the 2016 frames against Gaia DR3: scale and rotation of every cutout, and the place of 2015 GD59 itself against the JPL orbit. Asked for frame 1909513p of 11 March 2016, whose damaged columns moved the companion in revision 2"""
import json
import numpy as np
from .epochs import P_, season
from .pipe import mad, frames, no_data, sky, centroid


def frame(f, t, g):
    """f: whole raw cutout, t: the same frame with the measured primary, g: Gaia stars"""
    dt = (f['mjd'] - 57388.5) / 365.25
    cd = np.cos(np.radians(f['dec']))
    s = np.array(g['stars'])
    P = np.c_[(s[:, 0] + s[:, 2] * dt / 3.6e6 / cd - f['ra']) * 3600 * cd, (s[:, 1] + s[:, 3] * dt / 3.6e6 - f['dec']) * 3600]
    bad = no_data(f['im'])
    z, sg = sky(f['im'], bad=bad)
    A, Y = [], []
    for e, (x, y) in zip(P, np.array(f['xy']) + P @ f['J'].T):
        i, j = int(round(x)), int(round(y))
        if not (20 < i < z.shape[1] - 20 and 20 < j < z.shape[0] - 20) or z[j - 12:j + 13, i - 12:i + 13].max() > 45000 or bad[j - 12:j + 13, i - 12:i + 13].any():
            continue
        c = centroid(z, x, y, 1.8)
        if c is not None and np.hypot(c[0] - x, c[1] - y) < 5:
            A.append(e)
            Y.append(c)
    A, Y = np.array(A), np.array(Y)
    t0 = np.array(t['fields'][0]['c']) + t['o0']
    par = f['J'] / np.sqrt(abs(np.linalg.det(f['J'])))        # orientation of the detector (mirror included)
    B = A @ par.T
    for _ in range(3):                                    # shift, one scale and one rotation (4 numbers); a star further than 3 times the median is left out
        n = len(B)
        M = np.zeros((2 * n, 4))
        M[0::2] = np.c_[np.ones(n), np.zeros(n), B[:, 0], -B[:, 1]]
        M[1::2] = np.c_[np.zeros(n), np.ones(n), B[:, 1], B[:, 0]]
        q = np.linalg.lstsq(M, Y.ravel(), rcond=None)[0]
        r = np.hypot(*(M @ q - Y.ravel()).reshape(-1, 2).T)
        u = r < max(3 * np.median(r), .2)
        if u.all() or u.sum() < 4:
            break
        A, B, Y = A[u], B[u], Y[u]
    J = np.array([[q[2], -q[3]], [q[3], q[2]]]) @ par
    T = [q[:2]]
    rms = float(np.sqrt((r**2).sum() / (2 * n - 4)) / np.hypot(q[2], q[3])) if n > 2 else None        # two stars leave nothing to test
    c = np.linalg.solve(J, t0 - T[0])
    h = np.array([(g['target_jpl_orbit2'][0] - f['ra']) * 3600 * cd, (g['target_jpl_orbit2'][1] - f['dec']) * 3600])
    R = np.linalg.inv(f['J']) @ J                          # header map against fitted map
    sn, fw = t['fields'][0]['psn'], t['psf']['fw'] * f['scale']
    o = dict(img=f['img'], mjd_utc=f['mjd'], gaia_stars=int(n), rms_arcsec=rms, scale_minus_header_per_cent=float(100 * (np.sqrt(abs(np.linalg.det(R))) - 1)), rotation_minus_header_deg=float(np.degrees(np.arctan2(R[1, 0] - R[0, 1], R[0, 0] + R[1, 1]))),
             target_minus_jpl_arcsec=(c - h).tolist(), target_err_arcsec=float(np.hypot(max(rms or 0, .08) / np.sqrt(n), fw / 2.355 / sn)))
    o['largest_effect_on_a_3p2_arcsec_offset'] = float(3.2 * np.hypot(o['scale_minus_header_per_cent'] / 100, np.radians(o['rotation_minus_header_deg'])))
    if bad.any():
        o['damaged_columns'] = [dict(column=int(i), distance_from_primary_px=float(i - t0[0]), distance_from_primary_arcsec_east=float((i - t0[0]) / f['J'][0, 0])) for i in np.where(bad.mean(0) > .5)[0]]
    return o


def check():
    with open(P_('gaia_dr3.json')) as f:
        g = json.load(f)['frames']
    T = {t['img']: t for t in season('cfht2016.npz')}
    O = [frame(f, T[f['img']], g[f['img']]) for f in frames(P_('cfht2016.npz')) if f['img'] in T]
    d = np.array([o['target_minus_jpl_arcsec'] for o in O])
    m = np.median(d, 0)
    return dict(frames=O, median_target_minus_jpl=m.tolist(), scatter=[mad(d[:, 0]), mad(d[:, 1])], largest_scale_difference_per_cent=max(abs(o['scale_minus_header_per_cent']) for o in O), largest_rotation_deg=max(abs(o['rotation_minus_header_deg']) for o in O))
