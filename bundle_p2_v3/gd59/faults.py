"""Planted faults in the measurement: the companion is taken away, moved or replaced, and the changed data go through the same code. Every one must make a named test fail"""
import copy
import numpy as np
from .pipe import at
from .epochs import rule


def hubble(R):
    from . import hst
    d, q = R['hst2020']['px'], R['hst2020']['F606W']['ratio']
    O = []
    for t, plant in (('Hubble companion removed', None), ('Hubble companion replaced by a star fixed on the sky', (*d, 1.5 * q, 'sky'))):
        h = hst.measure(hst.Visit(erase=(*d, q, 'target'), plant=plant))
        O.append(dict(fault=t, gate='hubble_moves_with_target', change=dict(hst2020=dict(R['hst2020'], **h)), seen='S/N %.1f target, %.1f sky, %.1f detector' % tuple(h['sn'][k] for k in ('target', 'sky', 'detector'))))
    return O


def add(f, x, y, flux):
    ny, nx = f['zs'].shape
    if 14 < x < nx - 15 and 14 < y < ny - 15:
        s = flux * at(f['psf']['P'], x, y, f['zs'].shape)
        f['z'], f['zs'] = f['z'] + s, f['zs'] + s


def y2016(R):
    from .target import reduce
    from .fields import Field, ready, test
    b, r = R['cfht2016']['epoch'], rule()
    O = []
    for t in ('CFHT 2016 companion removed', 'CFHT 2016 frames stacked on a wrong place'):
        F = reduce(2016)[0]
        for f in F:
            x = f['fields'][0]
            if 'removed' in t:
                add(f, *(x['c'] + f['J'] @ np.array([b['E'], b['N']])), -b['ratio'] * x['fl'])
            else:
                x['c'] = x['c'] + np.array([40., 25.])
        q = test(Field(ready(F), 0), r)
        O.append(dict(fault=t, gate='cfht2016_strongest_in_frozen_box', change=dict(cfht2016=dict(R['cfht2016'], search=q)), seen='strongest S/N %.1f, next %.1f, promoted: %s' % (q['sn'], q['next_sn'], 'yes' if q['promoted'] else 'no')))
    return O


def y2023(R):
    from .target import reduce, motion
    from .fields import Field, ready, test
    b, m, r = R['cfht2023']['epoch'], R['cfht2023']['motion']['target_motion'], rule()
    O = []
    for t in ('CFHT 2023 companion removed', 'CFHT 2023 companion replaced by a source fixed on the sky'):
        F = reduce(2023)[0]
        for f in F:
            x, h = f['fields'][0], (f['mjd'] - b['mjd_utc']) * 24
            add(f, *(x['c'] + f['J'] @ np.array([b['E'], b['N']])), -b['ratio'] * x['fl'])
            if 'replaced' in t:
                add(f, *(x['c'] + f['J'] @ np.array([b['E'] - m[0] * h, b['N'] - m[1] * h])), 3 * b['ratio'] * x['fl'])
        s = Field(ready(F, keep=True), 0)
        q = test(s, r)
        if 'replaced' in t:
            v = motion(s, b, np.arange(len(s)), r)
            O.append(dict(fault=t, gate='cfht2023_moves_with_target', change=dict(cfht2023=dict(R['cfht2023'], motion=v)), seen='chi2 gain %.1f co-moving, %.1f fixed on the sky' % (v['gain_comoving'], v['gain_sky_fixed'])))
        else:
            O.append(dict(fault=t, gate='cfht2023_strongest', change=dict(cfht2023=dict(R['cfht2023'], search=q)), seen='strongest S/N %.1f, next %.1f, promoted: %s' % (q['sn'], q['next_sn'], 'yes' if q['promoted'] else 'no')))
    return O


def step_of_revision_3(R, V, mu, h):
    """the faulty two-body step, word for word from revision 3 (closed orbits only): slope floored at 0.05, 12 rounds at most, no test of the result. Kept so that the test of a single step can be seen to fail"""
    r0 = np.sqrt((R**2).sum(0))
    w = 2 / r0 - (V**2).sum(0) / mu
    r, v, m, a, q = R, V, mu, 1 / w, r0
    n = np.sqrt(m / a**3)
    s0, c0 = (r * v).sum(0) / np.sqrt(m * a), 1 - q / a
    M = n * h
    x = M.copy()
    for _ in range(12):
        s, c = np.sin(x), np.cos(x)
        f = x - c0 * s + s0 * (1 - c) - M
        d = f / np.maximum(1 - c0 * c + s0 * s, .05)
        x = x - np.clip(d, -1, 1)
        if np.abs(d).max() < 1e-12:
            break
    s, c = np.sin(x), np.cos(x)
    rn = a * (1 - c0 * c + s0 * s)
    return (1 - a / q * (1 - c)) * r + (h - (x - s) / n) * v, -np.sqrt(m * a) / (rn * q) * s * r + (1 - a / rn * (1 - c)) * v


def path(R):
    from .orbit import Arc
    from .more import row
    from . import chance
    o = R['orbit']
    y, C = np.array(o['y']), np.array(o['C'])
    A = Arc(y, C)
    z = A.path(np.array(o['families']['line_free']['state'])[:, None], range(5), 'line').reshape(-1) + np.random.default_rng(7).multivariate_normal(np.zeros(10), C, method='cholesky')
    q = row(Arc(z, C), 'straight')
    F = copy.deepcopy(o)
    F['families']['line_free']['chi2'], F['families']['closed_mass_prior']['chi2'] = q['line'], q['closed']
    O = [dict(fault='positions on a straight line without gravity', gate='unrelated_neighbour_rejected', change=dict(orbit=F), seen='chi2 %.1f straight line, %.1f closed orbit' % (q['line'], q['closed']))]
    w = np.where(np.arange(10) // 2 == 3, 1., 1000.)
    v = row(Arc(y, np.diag(w) @ C @ np.diag(w)), 'Hubble only')['speed_limit_m_s']
    O.append(dict(fault='only the Hubble position is good', gate='slow_passage_by_chance', change=dict(chance=chance.table(v or 1000.)), seen='speed limit ' + ('%.1f m/s' % v if v else 'above 12 m/s')))
    return O


ALL = dict(hubble=hubble, y2016=y2016, y2023=y2023, path=path)
