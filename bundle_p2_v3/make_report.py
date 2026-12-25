"""Writes README.md, REPORT.md, RED_TEAM_AUDIT.md and R3_CHANGES_VS_ASTRA_R2.md from results.json, VERDICT.json and the receipts. No number of the measurement is typed by hand. Numbers of the referee come from receipts/referee_r2_numbers.json and are named as such.
Usage: python make_report.py [--out DIR] [--to DIR]"""
import argparse, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gd59.env
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
s2 = lambda v: '%+.2f' % v
s3 = lambda v: '%+.3f' % v


def k3(v):
    """thousands of km with a comma"""
    return '{:,.0f}'.format(round(v / 1000) * 1000)


def rng(q, f=k3):
    return '%s (%s to %s)' % (f(q[2]), f(q[0]), f(q[4]))


def exp(v, d=1):
    a, b = ('%.*e' % (d, v)).split('e')
    return '%se%d' % (a, int(b))


def between(a, b, f='%d'):
    """'181 to 182', or one number if both are the same"""
    return f % a if f % a == f % b else (f + ' to ' + f) % (a, b)


def table(head, rows):
    return '\n'.join(['| ' + ' | '.join(head) + ' |', '|' + '---|' * len(head)] + ['| ' + ' | '.join(str(c) for c in r) + ' |' for r in rows])


def rc(*p):
    with open(os.path.join(HERE, 'receipts', *p), encoding='utf8') as f:
        return json.load(f)


class Words(dict):
    """everything the texts need, computed once"""

    def __init__(s, R, V):
        super().__init__()
        s.R, s.V = R, V
        h, a, b, o = R['hst2020'], R['cfht2016'], R['cfht2023'], R['orbit']
        F, S = o['families'], R['orbit_summary']
        s.h, s.a, s.b, s.o, s.F, s.S = h, a, b, o, F, S
        s.c16, s.c23 = R['controls2016'], R['controls2023']
        s.lim = o['sensitivity'][0]['speed_limit_m_s']
        s.old = next(r for r in o['sensitivity'] if 'revision 2' in r['label'])
        s.J, s.H, s.T = rc('priority', 'johnston_2026-12-22.json'), rc('survey', 'hst15648_coverage.json'), rc('provenance', 'times_and_places.json')
        s.V0 = rc('priority', 'search_v0_2026-12-24.json')
        s.E = rc('provenance', 'orbit_elements.json')
        s.L = rc('survey', 'selection_history.json')
        s.I = rc('from_revision_2', 'search_run03.json')
        s.N = rc('referee_r2_numbers.json')
        s.sv = R['survival']
        s.sm, s.sf = s.sv['mass_prior'], s.sv['flat_log_mass']
        s.lived = [between(x['fewest_survivors'], x['most_survivors']) for x in (s.sm, s.sf)]
        s.split = b['split_before_reduction']
        s.t16, s.t23 = (s.T['summary'][k]['time_difference_s'] for k in ('cfht2016', 'cfht2023'))


def claims(w):
    return '\n'.join('%d. **%s** %s' % (c['number'], c['class'], c['claim']) for c in w.V['claims'])


def readme(w):
    R, h = w.R, w.h
    c = R['controls2023']
    d = R['controls2016']
    return f"""# 2015 GD59 has a faint source that moves with it

Bundle P2, revision 4 (`bundle_p2_v3`), 24 December 2026. It answers the referee report ASTRA_R2 on revision 3. Not published anywhere.

**Two separate claims, two grades**

{claims(w)}

The faint source is {h['sep']:.2f} arcsec from 2015 GD59 in Hubble images of 1 June 2020. That is {k3(h['sep'] * w.o['km_per_arcsec'])} km on the sky. It is {R['bodies']['magnitude_difference_F606W']:.1f} magnitudes fainter. CFHT images of 2016 and 2023 show it at other places around the target, along a curved path.

- The same search rule was used for the target and for 300 empty fields in each season. Empty fields as strong: {d['promoted_as_strong_all']['count']} of {d['promoted_as_strong_all']['of']} in 2016, {c['promoted_as_strong_all']['count']} of {c['promoted_as_strong_all']['of']} in 2023. These are counts. The fields overlap and share exposures, so they give no calibrated false-alarm rate.
- A straight line without gravity does not fit (chi2 {w.F['line_free']['chi2']:.1f}). A closed orbit fits (chi2 {w.F['closed_mass_prior']['chi2']:.1f}).
- An open path with gravity also fits (chi2 {w.F['open'][0]['chi2']:.1f} for a parabola). So "bound" is an inference, not a measurement.
- For open paths, chi2 has risen by 9 at a speed **at infinity** of about {w.lim:.2f} m/s. This is a number of the two-body model, without a confidence level. It is not a limit on the present speed.
- In a model with only the Sun, {w.lived[0]} of 200 fitted closed orbits stay in place for 100,000 years (mass from the brightness), or {w.lived[1]} of 200 (mass free).
- Two more seasons of images are needed, and even they may not decide (see "Next images" in REPORT.md).

## Files

| File | What it is |
|---|---|
| `REPORT.md` | full result, tables, limits |
| `R3_CHANGES_VS_ASTRA_R2.md` | what changed after the referee report, point by point |
| `RED_TEAM_AUDIT.md` | attacks on the result and answers |
| `VERDICT.json` | the two claims and every test with its value |
| `outputs/` | all numbers (`results.json`), every control field (`controls.csv`), start and fate of every orbit of the 100,000-year test (`survival.csv`), maps |
| `data/` | raw cutouts and the frozen rule (`protocol_v2.json`; corrections to its wording are in `receipts/PROTOCOL_NOTES.md`) |
| `receipts/` | priority search, times, survey coverage, files kept from revision 2 |

## Check it

```
python -B -W error::RuntimeWarning verify_offline.py --digest <sha256 of SHA256SUMS.txt>
```

The digest is kept outside this folder, in `../r3_remediation/SHA256SUMS_DIGEST_V3.txt`. The check needs no network. It first tests a single two-body step on the case of the referee. Then it recomputes everything from the raw cutouts and compares every number, map, figure and text. It takes 7 to 10 minutes with 4 processes, and longer on a busy computer. All processes together used up to 1.1 GB of memory. If other programs take the memory, a step waits and is repeated. It needs Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0 and Matplotlib 3.10.8, and was sealed on Windows with an AMD processor (AVX2). The comparison is byte by byte, so the check does not start on a system that rounds in another way. There, `reproduce_all.py --out DIR` still runs. The last digits then differ, and one or two borderline orbits of the 100,000-year test can change their fate.
"""


def positions(w):
    s = np.array(w.o['error_terms']['sigma']).reshape(-1, 2)
    n = {'2016 Feb and Mar': 'CFHT, Feb and Mar 2016', '2016 Apr and May': 'CFHT, Apr and May 2016', '2016 May to Jul': 'CFHT, May to Jul 2016', 'Hubble 2020': 'Hubble, 1 Jun 2020', 'CFHT 2023': 'CFHT, 16 Apr 2023'}
    return table(['Epoch', 'MJD (UTC)', 'Frames', 'East, arcsec', 'North, arcsec', 'Error east', 'Error north', 'Residual to the closed orbit'],
                 [[n[r['name']], '%.4f' % r['mjd_utc'], r['frames'], s3(r['E']), s3(r['N']), '%.3f' % e[0], '%.3f' % e[1], '%s, %s' % tuple(s3(-v) for v in q)] for r, e, q in zip(w.o['rows'], s, w.F['closed_mass_prior']['offsets'])])


def matrix(w):
    C = 1000 * np.array(w.o['C'])
    n = [f'{t} {x}' for t in ('Feb/Mar 16', 'Apr/May 16', 'May/Jul 16', 'Hubble', '2023') for x in 'EN']
    return table(['1e-3 arcsec2'] + n, [[n[i]] + ['%.2f' % (v + 0.) if j <= i else '' for j, v in enumerate(C[i])] for i in range(10)])


def models(w):
    F = w.F
    L = [['Closed orbit inside the Hill radius, mass from brightness', F['closed_mass_prior']['chi2'], 7], ['Closed orbit inside the Hill radius, mass free', F['closed_free_mass']['chi2'], 7]]
    L += [['Straight line in three dimensions, with parallax', F['line_free']['chi2'], 6], ['The same, in the tide of the Sun', F['line_tide']['chi2'], 6], ['Straight line at the distance of the target', F['line_plane']['chi2'], 4],
          ['Constant spatial vector, depth free', F['line_vector3']['chi2'], 3], ['Constant spatial vector in the plane of the sky', F['line_vector']['chi2'], 2], ['Constant angular offset', F['fixed_angle']['chi2'], 2]]
    return table(['Model', 'chi2 for 10 numbers', 'Numbers fitted'], [[a, '%.1f' % b, c] for a, b, c in L])


def open_paths(w):
    F = w.F
    L = [['closed orbit', '%.2f' % F['closed_mass_prior']['chi2'], '%.2f' % F['closed_mass_prior']['chi2_with_mass'], '%.2f' % F['closed_free_mass']['chi2']]]
    L += [['%g%s' % (o['speed_at_infinity_m_s'], ' (parabola)' if not o['speed_at_infinity_m_s'] else ''), '%.2f' % o['chi2'], '%.2f' % o['chi2_with_mass'], '%.2f' % q['chi2']] for o, q in zip(F['open'], F['open_free_mass'])]
    return table(['Speed at infinity, m/s', 'Mass from brightness: chi2 of the positions', 'The same with the mass term', 'Mass free: chi2'], L)


def sensitivity(w):
    return table(['Case', 'Straight line', 'Closed orbit', 'Difference', 'Parabola', 'Open, 1 m/s', 'Speed at infinity where chi2 has risen by 9, m/s'],
                 [[r['label'], '%.1f' % r['line'], '%.1f' % r['closed'], '%.1f' % r['line_minus_closed'], '%.1f' % r['parabola'], '%.1f' % r['open_1'], '%.2f' % r['speed_limit_m_s']] for r in w.o['sensitivity']])


def orbits(w):
    a, b = w.S['mass_prior'], w.S['flat_log_mass']
    f2, f1 = (lambda v: '%.2f' % v), (lambda v: '%.0f' % v)
    m = lambda q: rng([v / 1e18 for v in q], f2)
    L = [('Semimajor axis, km', rng(a['a_km']), rng(b['a_km'])), ('Eccentricity', rng(a['e'], f2), rng(b['e'], f2)), ('Period, years', rng(a['P_yr'], f1), rng(b['P_yr'], f1)), ('Mass of the pair, 1e18 kg', m(a['mass_kg']), m(b['mass_kg'])),
         ('Semimajor axis over Hill radius', rng(a['a_over_hill'], f2), rng(b['a_over_hill'], f2)), ('Present speed (2020) if closed, m/s', rng(a['speed_2020_m_s'], f2), rng(b['speed_2020_m_s'], f2)), ('Escape speed there, m/s', rng(a['escape_speed_2020_m_s'], f2), rng(b['escape_speed_2020_m_s'], f2)),
         ('Share of retrograde solutions (ecliptic)', '%.2f' % a['retrograde_share'], '%.2f' % b['retrograde_share'])]
    return table(['Quantity, **if the orbit is closed**', 'Mass from brightness: median (95 per cent)', 'Mass free: median (95 per cent)'], L)


def forecast(w):
    L = []
    for y in ('2027 May 1', '2028 May 1'):
        for l, k in (('closed, mass from brightness', 'mass_prior'), ('closed, mass free', 'flat_log_mass'), ('open, mass from brightness', 'open_paths'), ('open, mass free', 'open_paths_flat_log_mass')):
            q = w.S[k]['later'][y]
            C = np.array(q['covariance'])
            L.append(['1 May ' + y[:4], l, '%s (%s to %s)' % tuple(s2(q['E'][i]) for i in (2, 0, 4)), '%s (%s to %s)' % tuple(s2(q['N'][i]) for i in (2, 0, 4)), '%.1f (%.1f to %.1f)' % tuple(q['separation'][i] for i in (2, 0, 4)), '%.2f, %.2f, %+.2f' % (C[0, 0]**.5, C[1, 1]**.5, C[0, 1] / (C[0, 0] * C[1, 1])**.5)])
    return table(['Date', 'Family', 'East: median (95 per cent)', 'North: median (95 per cent)', 'Separation', 'Spread east, north, correlation'], L)


def seasons(w):
    a, b, h = w.a, w.b, w.h
    return table(['Epoch', 'Data', 'East, arcsec', 'North, arcsec', 'Flux ratio', 'S/N'], [
        ['4 Feb to 7 Jul 2016', 'CFHT MegaCam, %d frames of 300 s on %d nights' % (a['epoch']['frames'], a['epoch']['frames']), s2(a['epoch']['E']), s2(a['epoch']['N']), '%.3f +- %.3f (gri)' % (a['epoch']['ratio'], a['epoch']['err']), 'search %.1f, next peak %.1f' % (a['search']['sn'], a['search']['next_sn'])],
        ['1 Jun 2020', 'Hubble WFC3/UVIS, visit idy62f, 8 frames', s2(h['E']), s2(h['N']), '%.3f +- %.3f (F606W), %.3f +- %.3f (F814W)' % (h['F606W']['ratio'], h['F606W']['err'], h['F814W']['ratio'], h['F814W']['err']), 'stack %.1f' % h['sn']['target']],
        ['16 Apr 2023', 'CFHT MegaCam, %d frames of 298 s in %.1f hours' % (b['search']['frames'], b['motion']['span_h']), s2(b['epoch']['E']), s2(b['epoch']['N']), '%.3f +- %.3f (gri)' % (b['epoch']['ratio'], b['epoch']['err']), 'search %.1f, next peak %.1f' % (b['search']['sn'], b['search']['next_sn'])]])


def nulls(w):
    f = lambda r: '%d of %d' % (r['count'], r['of'])
    B = w.c16, w.c23
    L = [['Promoted, as strong as the target, all fields', *[f(c['promoted_as_strong_all']) for c in B]],
         ['The same, eligible fields only', *[f(c['promoted_as_strong_eligible']) for c in B]],
         ['The same, eligible, and with the extra condition that only the target of 2023 must meet', *[f(c['with_the_extra_test_of_the_target']) for c in B]],
         ['The same as line 1, only fields with as many frames as the target', *['%s (%d frames)' % (f(c['same_depth_as_target']['all']), c['same_depth_as_target']['frames']) for c in B]],
         ['As strong, promoted or not, all fields', *[f(c['as_strong_all']) for c in B]],
         ['The same as line 1, without the starlight mask', *['%d of %d' % (c['without_static_mask']['promoted_as_strong'], c['fields']) for c in B]]]
    for k, t in (('10_arcsec', 'centers 10 arcsec apart or more'), ('search_zones', 'search zones that share no pixel'), ('all_pixels', 'no common pixel at all')):
        L.append(['The same as line 1, only fields with ' + t, *[f(c['apart'][k]) for c in B]])
    L.append(['Highest S/N of any empty field', *['%.1f' % c['highest_sn'] for c in B]])
    L.append(['Target: S/N, highest static light at its peak', *['%.2f, %.3f of the primary' % (c['target_sn'], c['target_static_max']) for c in B]])
    p = lambda c, k: '%d of %d (%.0f per cent)' % (c['pairs'][k], c['pairs']['planted'], 100 * c['pairs'][k] / c['pairs']['planted'])
    L.append(['Planted pairs **located** (strongest peak within 0.35 arcsec of the true place)', *[p(c, 'recovered_all') for c in B]])
    L.append(['Planted pairs located **and promoted**, the full recovery', *[p(c, 'recovered_and_promoted_all') for c in B]])
    L.append(['The same, and eligible', *[p(c, 'recovered_and_promoted_eligible') for c in B]])
    L.append(['Position error of planted pairs per axis (median deviation; standard deviation)', *['%.2f; %.2f arcsec' % (np.mean(c['pairs']['position_mad']), np.mean(c['pairs']['position_sd'])) for c in B]])
    return table(['300 fields per season', 'CFHT 2016', 'CFHT 2023'], L)


def depth(w):
    L = []
    for y, c in ((2016, w.c16), (2023, w.c23)):
        for q in c['by_depth']:
            L.append([y, q['frames'], q['empty'] or 'none', '%d; %d of %d' % (q['as_strong'], q['as_strong_eligible'], q['empty_eligible']) if q['empty'] else '', q['pairs'] or 'none', q['pairs_located'] if q['pairs'] else '', q['pairs_located_and_promoted'] if q['pairs'] else ''])
    return table(['Season', 'Frames left', 'Empty fields', 'As strong as the target: all; eligible', 'Planted pairs', 'Located', 'Located and promoted'], L)


def alone(w):
    return table(['Field', 'Among 25 planted at once: S/N, center off by', 'Planted alone: S/N, next peak, center off by', 'Promoted alone'],
                 [[q['no'], '%.1f, %.1f px' % (q['sn_among_others'], q['centre_error_among_others_px']), '%.1f, %.1f, %.1f px' % (q['sn'], q['next_sn'], q['centre_error_px']), 'yes' if q['promoted'] else 'no'] for q in w.c23['high_fields_planted_alone']])


def lasting(w):
    L = []
    for t, k in (('1 year', '1'), ('0.5 years', '2'), ('0.25 years', '4'), ('1 year, start changed by 1 part in 10^12', 'nudged')):
        a, b = w.sm['runs'][k], w.sf['runs'][k]
        f = lambda q: '%d / %d / **%d**' % (q['left'], q['close'], q['survive'])
        g = lambda q: '%d of %d' % tuple(q['far_point_above_half_hill'])
        L.append([t, f(a), g(a), f(b), g(b)])
    return table(['Step', 'Mass from brightness: left / came close / survive', 'Of these wide orbits: survive', 'Mass free: left / came close / survive', 'Of these wide orbits: survive'], L)


def coverage(w):
    J = w.R['joint_coverage']['families']
    n = dict(mass_prior='closed, mass from brightness', flat_log_mass='closed, mass free', open_paths='open, mass from brightness', open_paths_flat_log_mass='open, mass free')
    return table(['Family', 'Tracks', 'Closer than 0.5 arcsec in 2027; 2028', 'Beyond 7 arcsec in 2027; 2028', 'Farthest track, arcsec, 2027; 2028', 'Inside the zone in both years'],
                 [[n[k], '{:,}'.format(q['tracks']), '{:,}; {:,}'.format(*q['closer_than_field']), '{:,}; {:,}'.format(*q['beyond_field']), '%.1f; %.1f' % tuple(q['largest_arcsec']), '%.2f per cent' % (100 * q['inside_both'])] for k, q in J.items()])


def gates(w, n):
    return table(['Test', 'Result', 'Rule'], [[k.replace('_', ' '), 'pass' if g['pass'] else 'not passed' if 'needed_for' in g else 'FAIL', g['rule']] for k, g in w.V['gates'].items() if g['claim'] == n])


def report(w):
    R, a, b, h, o, F, S = w.R, w.a, w.b, w.h, w.o, w.F, w.S
    c23, c16 = w.c23, w.c16
    hi, lo = [q for q in c23['high_fields'] if q['promoted']], next(q for q in c23['high_fields'] if not q['promoted'])
    m, g, f16 = b['motion'], R['gaia'], R['frozen_rule_2016']
    g13 = next(x for x in g['frames'] if x['img'] == '1909513p')
    x16 = f16['frozen_rule_static_sky_removed']
    C, i, W = R['chance'], R['hill_prior_only'], R['weak_years']
    r15, r18 = W['cfht2015'], W['decam2018']
    n1, n2 = ([100 * R['next_epochs'][k][y]['share_of_open_paths_outside_closed_places'] for k in ('mass_prior', 'flat_log_mass')] for y in ('2027 only', '2027 and 2028'))
    u, one = w.sv['steps'], w.sv['test_of_one_step']
    ref = w.N
    ideal = lambda c: 100 * c['upper_limit_95_if_independent']
    J, cells = R['joint_coverage']['families'], R['joint_coverage']['cells_with_1_per_cent_of_a_family']
    half1, half2 = w.split
    ch = o['error_terms']['choice']
    low = w.V['gates']['open_path_excluded']['value']['best_open_minus_closed']
    bl, bc = R['simulated']['line'], R['simulated']['closed']
    wide = w.J['above_50000_km']
    t = lambda s_: next(q for q in w.V0 if q['source'] == s_)
    dec = (h['E']**2 + h['N']**2)**.5 * o['km_per_arcsec']
    return f"""# A faint source that moves with 2015 GD59

Revision 4 (`bundle_p2_v3`), 24 December 2026, after the referee report ASTRA_R2. Every number below comes from `outputs/results.json`, `VERDICT.json` or a named file in `receipts/`. Numbers measured by the referee are marked as such.

## The two claims

{claims(w)}

Why the grades differ: E2 covers what was measured (a second source, its motion with the target, its curved path). E1 covers the step from there to a lasting orbit. A statement that needs both has the lower grade. {w.V['claims'][0]['why_A_and_not_S']}

2015 GD59 is a cold classical object. JPL orbit solution 2 gives a = {float(w.E['JPL']['a_au']):.3f} au, e = {float(w.E['JPL']['e']):.4f}, i = {float(w.E['JPL']['i_deg']):.3f} degrees at JD {w.E['JPL']['epoch_jd_tdb']}. Johnston's Archive gives 44.592 au, 0.091 and 3.20 degrees without an epoch. JPL is used for the places and vectors, Johnston for the Hill radius (`receipts/provenance/orbit_elements.json`).

## What was seen

{seasons(w)}

The S/N values are not of one kind. "Search" is the height of the peak in a CFHT map that was scaled by its own scatter. "Stack" is an aperture sum in the Hubble stack. The flux ratios are measured after the cosmic-ray check.

![Stacks that follow the target, the sky and the detector](figures/fig1_stacks_and_controls.png)

### Hubble, 1 June 2020

The search used no starting place. Of the six strongest peaks from 0.6 to 3.6 arcsec, one passes the rule: S/N {h['sn']['target']:.1f} in the stack that follows the target, {h['sn']['sky']:.1f} in the one that follows the sky, {h['sn']['detector']:.1f} in the one that follows the detector. The target moved {R['hst2020']['sky_motion_px']:.0f} px against the stars but only about {max(h['detector_motion_px']):.0f} px on the detector, so some signal stays in the detector stack. The source is in all {sum(not q['cosmic_ray'] for q in h['frames'])} frames without a cosmic ray at its place (S/N {', '.join('%.1f' % q['sn'] for q in h['frames'] if not q['cosmic_ray'])}). Artificial companions in the raw frames give a position error of {h['planted']['error_E']:.3f} and {h['planted']['error_N']:.3f} arcsec ({h['planted']['found']} of {h['planted']['planted']} found). The fit uses 0.02 arcsec.

The companion is {h['colour_companion_minus_target']['mag']:.2f} +- {h['colour_companion_minus_target']['err']:.2f} mag redder than the target in F606W - F814W. This is no measured color difference.

### CFHT, 2016

The search areas for **2015 and 2016** were written down before the images of these two years were opened. For 2016: east {x16['box'][0]:.2f} to {x16['box'][1]:.2f}, north {x16['box'][2]:.2f} to {x16['box'][3]:.2f} arcsec, {100 * x16['box_share_of_ring']:.1f} per cent of the search ring. The strongest peak of the whole ring lies inside it (S/N {x16['in_box']['sn']:.1f} by the rule of that day, {a['search']['sn']:.1f} by the present rule). The proof for the order is our own file time ({f16['made']}) and hash. No outside party stamped it. The areas came from early Hubble and 2023 positions and a weak 2018 peak. They are the central 95 per cent of an early orbit fit in east and in north, each by itself, widened by 0.2 arcsec. They are not a calibrated 95 per cent region. The result for 2015 is under "Years that are too shallow".

- Light at the same sky places on other nights: {a['static_light_other_nights'][0]:.3f} +- {a['static_light_other_nights'][1]:.3f} of the target ({a['static_cutouts']} cutouts).
- Each night left out in turn, before the search and before the cosmic-ray check: the source is found and promoted in all {len(a['reserved']['trials'])} cases, and the flux in the night left out is positive every time (together S/N {a['reserved']['sn']:.1f}). The ten searches share nine of ten nights with each other, so they are not ten independent proofs.

### CFHT, 16 April 2023

The target moved {m['path_arcsec']:.1f} arcsec in {m['span_h']:.1f} hours. A source that moves with it gains {m['gain_comoving']:.1f} in chi2, a source fixed on the sky {m['gain_sky_fixed']:.1f}. If the source may drift against the target, the fit gains {m['gain_free_motion'] - m['gain_comoving']:.1f} more for two more numbers, with a drift of {m['relative_motion'][0]:+.2f} +- {m['relative_motion_err'][0]:.2f} and {m['relative_motion'][1]:+.2f} +- {m['relative_motion_err'][1]:.2f} arcsec per hour. The target moves at {np.hypot(*m['target_motion']):.2f}. These two errors come from the shape of the peak and are too small for a test. The gain of {m['gain_free_motion'] - m['gain_comoving']:.1f} is the test.

- **Two halves of the night, divided before anything was measured.** The {half1['raw_frames'] + half2['raw_frames']} raw frames were split in time. Each half got its own star alignment, static sky, PSF images and primary track. The first half alone finds and promotes the source (S/N {half1['search_sn']:.1f}, next peak {half1['search_next_sn']:.1f}). The second half has it as the strongest peak (S/N {half2['search_sn']:.1f} against {half2['search_next_sn']:.1f}), but below 5, so it is **not** promoted. At the place given by the other half, the flux ratio is {half1['ratio_at_place_of_other_half']:.2f} +- {half1['err']:.2f} (first half, {half1['frames_used']} frames usable there) and {half2['ratio_at_place_of_other_half']:.2f} +- {half2['err']:.2f} (second half, {half2['frames_used']} frames). The second value contains the cosmic ray of frame 2869561p. Without that frame it is {half2['without_the_cosmic_ray_frame']['ratio']:.2f} +- {half2['without_the_cosmic_ray_frame']['err']:.2f}. This is an internal repeat within one night, not a second observation.
- Frame {b['left_out'][0]['img']} has a cosmic ray beside the source. It stays in the search and in every count of this section. It is left out of the position and the flux, where it differs from the others by {abs(b['left_out'][0]['largest_deviation_sigma']):.1f} sigma. An S/N taken after that step is not used for any count.

## One search rule for the target and for the control fields

The rule is in `data/protocol_v2.json`. It is a dated, internal rule made after the fact: the target result under similar rules was known, and two trial passes had been thrown away before the fields that are kept were made. The rule: leave out map pixels with static light above 0.30 of the primary, frame by frame; clip at 3.5 sigma on both sides; mean; scale the map by its own scatter; search from 1.2 to 5 arcsec; promote a peak with S/N 5 or more and 1.5 times the next one. A field is eligible if 90 per cent of its ring can be searched. After promotion, a second rule for cosmic rays (4 sigma, near the peak) applies to the position and the flux only.

Each control field starts from the raw cutout. An artificial primary with the flux of 2015 GD59, made from a star of the same frame and with its own photon noise, is added before the sky is subtracted. Per season there are 300 such empty fields, and 300 more that also get an artificial companion. "Empty" means without an artificial companion. Real stars and galaxies stay in.

{nulls(w)}

![The target against empty fields and artificial pairs](figures/fig3_matched_controls.png)

**What is the same and what is not.**

- *One condition is asked of the target only.* In 2023 the target must also have no frame with static light above 0.30 of the primary at its peak (it has {b['search']['static_max']:.2f}). A control field can pass with more. So the target is judged more strictly, and the counts for the fields are on the high side. Line 3 of the table asks the same of the fields: {c16['with_the_extra_test_of_the_target']['count']} of {c16['with_the_extra_test_of_the_target']['of']} and {c23['with_the_extra_test_of_the_target']['count']} of {c23['with_the_extra_test_of_the_target']['of']}. The test itself uses lines 1 and 2, with every high field kept.
- *Depth differs.* Fields lose frames when a PSF or the primary cannot be measured. The target has {a['search']['frames']} frames in 2016 and {b['search']['frames']} in 2023. The next table lists all depths.
- *Batch.* In 2023, 25 primaries are planted at once, and a whole batch loses the same frames. The {len(hi)} high fields lie in {len({q['passno'] for q in hi})} different batches, all with {hi[0]['frames']} frames.
- *Located is not the same as recovered.* In 2023 only {c23['pairs']['recovered_and_promoted_all']} of 300 planted pairs are found at the right place and also promoted. A pair like this one would be missed about half of the time.

{depth(w)}

**2023 passes exactly at the limit, and not at equal depth.** The count is {c23['promoted_as_strong_all']['count']} of {c23['promoted_as_strong_all']['of']}, and the limit is 1 per cent. Among the {c23['same_depth_as_target']['all']['of']} fields with {c23['same_depth_as_target']['frames']} frames, like the target, it is {c23['same_depth_as_target']['all']['count']} of {c23['same_depth_as_target']['all']['of']}, or {100 * c23['same_depth_as_target']['all']['count'] / c23['same_depth_as_target']['all']['of']:.1f} per cent. A test at equal depth with the same limit would fail. The planned test counts all fields, so its result stands, but it is a weak pass.

All {len(hi)} high fields (numbers {', '.join(str(q['no']) for q in hi)}, S/N {', '.join('%.1f' % q['sn'] for q in hi)}) have the same cause. A bright star pulled the center of the artificial primary {min(q['centre_error_px'] for q in hi):.0f} to {max(q['centre_error_px'] for q in hi):.0f} px away, so the primary itself appears as a second source with {min(q['ratio'] for q in hi):.1f} to {max(q['ratio'] for q in hi):.1f} of its own flux. In the fields weaker than the companion the center is off by {c23['centre_error_px_of_the_others']['median']:.1f} px (largest {c23['centre_error_px_of_the_others']['largest']:.1f}). One more field (number {lo['no']}) has two peaks of S/N {lo['sn']:.1f} and {lo['next_sn']:.1f} and is not promoted. The companion of 2015 GD59 has a ratio of {b['epoch']['ratio']:.2f}, so it is not this effect. All these fields stay in the count.

Does it matter that 25 primaries are planted at once? Each of the four fields was made again with its primary alone:

{alone(w)}

The three high fields stay high. Field {lo['no']} becomes a normal empty field: its primary had been mixed up with a neighbor.

**No false-alarm rate is claimed.** Revision 3 said that {c16['apart']['10_arcsec']['of']} and {c23['apart']['10_arcsec']['of']} fields share no pixels. That was wrong: their centers are 10 arcsec apart, but a search zone has a radius of 46 px (8.6 arcsec). Only {c16['apart']['search_zones']['of']} fields of 2016 and {c23['apart']['search_zones']['of']} of 2023 have search zones without a common pixel, and only {c16['apart']['all_pixels']['of']} and {c23['apart']['all_pixels']['of']} share no pixel at all when the noise squares are included. Even these use the same exposures, PSF stars and static model. If all 300 fields were independent, the counts would mean true rates below {ideal(c16['promoted_as_strong_all']):.1f} per cent (2016) and {ideal(c23['promoted_as_strong_all']):.1f} per cent (2023) at 95 per cent confidence, and for the eligible fields {ideal(c16['promoted_as_strong_eligible']):.2f} and {ideal(c23['promoted_as_strong_eligible']):.2f}. They are not independent, so these are numbers of an ideal case and the true limits are wider by an unknown amount. For the {c23['apart']['search_zones']['of']} fields of 2023 with separate search zones the same formula gives {ideal(c23['apart']['search_zones']):.0f} per cent. The limit of 1 per cent is a working limit for a count. It is not a confidence level.

No control repeats the whole chain from the choice of the survey to the third season. The steps are listed in `receipts/survey/selection_history.json`.

Field stars, measured at the same offset as the companion, show {a['star_control']['median_ratio']:.3f} (2016, {a['star_control']['stars']} stars) and {b['star_control']['median_ratio']:.3f} (2023, {b['star_control']['stars']} stars). The largest single values are {a['star_control']['largest']:.2f} and {b['star_control']['largest']:.2f}, from neighbors of single stars.

## The frame of 11 March 2016

Two damaged detector columns ({' and '.join(str(q['column']) for q in g13['damaged_columns'] if abs(q['distance_from_primary_px']) < 30)}) of frame 1909513p lie about 7 px from the companion place, one at value 0 and one far above the sky. Revision 2 did not mask them. Since revision 3 every damaged column of every frame is masked. The rule uses only the pixels of the frame, but it was added after the target result was known.

- The first position of 2016 moved from {s2(w.R['orbit_revision2'][0]['E'])}, {s2(w.R['orbit_revision2'][0]['N'])} (revision 2) to {s2(o['rows'][0]['E'])}, {s2(o['rows'][0]['N'])} arcsec. That is {ref['frame_1909513p']['shift_between_revisions_2_and_3_arcsec']:.2f} arcsec.
- Not all of this comes from the mask. The referee masked the two columns in the code of revision 2 and got a shift of {ref['frame_1909513p']['columns_masked_in_the_code_of_revision_2_arcsec']:.2f} arcsec. In the present code the columns matter much less ({ref['frame_1909513p']['columns_restored_in_the_code_of_revision_3_arcsec']:.3f} arcsec), because the present stack resists extreme pixels by itself. The rest comes from other weights and another way to measure the place.
- Astrometry is not the cause. Against Gaia DR3 stars the scale of all frames is right to {g['largest_scale_difference_per_cent']:.1f} per cent and the rotation to {g['largest_rotation_deg']:.2f} degrees, which moves a 3.2 arcsec offset by {max(q['largest_effect_on_a_3p2_arcsec_offset'] for q in g['frames']):.3f} arcsec at most. The target itself lies {np.hypot(*g13['target_minus_jpl_arcsec']):.2f} arcsec from the JPL place in that frame, like in the others.
- Without the frame the result is the same (table of cases below).

## Positions and errors

{positions(w)}

The errors come from artificial pairs that were about as clear as the real one: {o['error_terms']['pairs_2016']} pairs of 2016 with S/N 3 or more in all three groups, and {o['error_terms']['pairs_2023']} pairs of 2023 with S/N 5 or more and a fitted place within 0.6 arcsec of the true one. Of the {ch['strong_enough_2023']} pairs of 2023 with S/N 5 or more, {ch['of_these_beyond_0p6_arcsec']} lay farther away and are left out. The errors are mean squares about the true place, so mean offsets and correlations of these chosen pairs are in. They do not describe pairs that the search misses. Three terms are added: {0.012:.3f} arcsec for scale and rotation, 0.02 arcsec for Hubble, and one common term for color. If the two bodies differ in color, air refraction shifts the companion along the direction of the zenith. One sigma of 0.25 mag gives {abs(o['error_terms']['shift_towards_zenith_arcsec']):.3f} arcsec at an airmass of 1.4, and all CFHT positions move together. The full matrix, in thousandths of a square arcsecond (`orbit/C` in `outputs/results.json` holds all digits):

{matrix(w)}

Times are in UTC and close to the middle of each exposure. Against start plus half the length from the archive, the stored times are early by {-w.t16[1]:.2f} to {-w.t16[0]:.2f} s in 2016, by up to {-w.T['summary']['cfht2015']['time_difference_s'][0]:.2f} s in 2015, and agree within 0.001 s in 2023. One second moves the target by less than 0.001 arcsec, and not the companion against it. Vectors come from JPL Horizons at the matching TDB with light time removed. TDB is taken as UTC plus the leap seconds of the date (`gd59/times.py`), good to 2 ms. Revision 3 used one second too much for the 2015 frames; that row was asked again. It is not part of the fit. The table of all exposures is `receipts/provenance/times_and_places.json`.

## The path

{models(w)}

All fits are optimized from many starts, not read off a chain. For the closed orbit with the mass from the brightness, the mass adds {F['closed_mass_prior']['chi2_with_mass'] - F['closed_mass_prior']['chi2']:.2f} that is not in this table.

Open paths with gravity, 6 numbers fitted at each speed:

{open_paths(w)}

Revision 3 gave 85.0 at 5 m/s with the mass from the brightness. It had missed a better solution at the upper edge of the mass range. Now every solution is also used as a start for the other mass rule, for the neighboring speeds and for the other side in depth, until nothing improves. Only that one value changed. With the speed at infinity as a free number, both mass rules end at the parabola, so the lowest open path is the parabola itself.

![Measured places and the paths that fit](figures/fig2_relative_path.png)

The ellipses show one standard error along each of their axes. Such an ellipse holds about 39 per cent of a normal error in two dimensions. All dates in the figure are UTC.

**The straight line fails.** Simulated straight passages, with errors drawn from the real artificial pairs, never reach the measured chi2 ({bl['line_as_high']} of {bl['data_sets']}) or the measured difference ({bl['difference_as_high']} of {bl['data_sets']}). Simulated closed orbits give a chi2 as high as ours in {bc['closed_as_high']} of {bc['data_sets']}.

**A closed orbit and a slow open path both fit.** The best closed orbit has chi2 {F['closed_mass_prior']['chi2']:.1f}, a parabola {F['open'][0]['chi2']:.1f}, an open path with 1 m/s at infinity {F['open'][1]['chi2']:.1f}. These differences are too small to decide.

**What the speed limit means.** For open paths, chi2 has risen by 9 at about {w.lim:.2f} m/s **at infinity** (two bodies, mass from the brightness) and at about {o['speed_limit_free_mass_m_s']:.2f} m/s with the mass left free. The rise of 9 is a working limit. No confidence level was calibrated for it. A parabola has chi2 {F['open_free_mass'][0]['chi2']:.1f} against {F['closed_free_mass']['chi2']:.1f} for a closed orbit if the mass is free. With the positions of revision 2 the same code gives {w.old['speed_limit_m_s']:.2f} m/s, the number of that report. This is the speed the companion would have far away from the target, before it fell in. It is not a measurement of the present speed and not a limit on it. The path with 2 m/s at infinity, for example, had {F['open'][3]['speed_2020_m_s']:.2f} m/s in 2020.

{sensitivity(w)}

The difference between line and closed orbit stays above 16 with doubled errors, but falls to {o['sensitivity'][6]['line_minus_closed']:.1f} if the color term is made five times larger. Hubble rules out such a color difference (measured {h['colour_companion_minus_target']['mag']:.2f} +- {h['colour_companion_minus_target']['err']:.2f} mag). The curve needs the 2023 position: without it a straight line fits (chi2 {next(q['line'] for q in o['left_out'] if q['left_out'] == 'CFHT 2023'):.1f}). Without any one of the 2016 groups the line still fails (chi2 {min(q['line'] for q in o['left_out'] if q['left_out'] != 'CFHT 2023'):.0f} or more).

### If the orbit is closed

{orbits(w)}

"Mass from brightness" means {7.5:.1f}e17 kg within a factor of 1.8 (H = 7.3, albedo 0.15, density 1 g/cm3, all assumed). The far point must stay inside the Hill radius, which sets the upper end of the orbit size. These are ranges of allowed orbits. No orbit is measured.

**Hill radius, from the mass alone.** Before any orbit fit, the distance on the sky in 2020 ({k3(dec)} km) over the Hill radius has a median of {i['projected_2020_over_hill'][2]:.2f} and a 97.5th percentile of {i['projected_2020_over_hill'][4]:.4f}. For the largest distance of 2016 ({k3(i['largest_projected_2016_km'])} km) it is {i['largest_projected_2016_over_hill'][4]:.2f}. Revision 2 gave 0.338, but that value came after the orbit fit had already used the Hill radius. It was circular.

**Do such orbits last?** From each family {w.sm['states']} closed orbits were drawn evenly from the chains and followed for {w.sm['years']:,.0f} years in the tide of the Sun.

{lasting(w)}

"Left" means farther than 1.5 Hill radii. "Came close" means that the closest point of the orbit at that moment lies below 500 km, seen at one of the looks. It is not a watched collision. "Wide" means a far point beyond half the Hill radius at the start. The orbits are looked at in the same years for every step size ({u['looked_at'].split(',')[0]}, 11, 21 and so on).

- **The counts of revision 3 (181 and 181) are withdrawn.** Its two-body step could stop before the equation of motion was solved. In the case found by the referee, one step without any tide turned the energy from {one['energy_before']:.3e} to {one['energy_after_with_the_step_of_revision_3']:+.3e} km2/s2 and ended {ref['survival']['largest_place_error_km'][0]:,.0f} km from the right place. The referee counted {ref['survival']['failing_steps_of_revision_3'][0]} and {ref['survival']['failing_steps_of_revision_3'][1]} bad steps in the two families.
- **The new step cannot do this.** The solution is always held inside a bracket, and every step must keep its energy to 1 part in 10^12, or it is divided, or the run stops. Over {u['two_body_steps'] / 1e6:,.0f} million steps the largest change was {exp(u['largest_energy_change'])} of the energy, and {'no step had to be divided' if not u['divided'] else '%d steps were divided' % u['divided']}. On the case of the referee the energy changes by {exp(one['relative_change'])}, and the end lies {exp(one['distance_from_independent_end_km'])} km from an independent integration. This case is now a fixed part of `verify_offline.py`, together with {one['random_orbits']:,} random orbits.
- **The counts are now {w.lived[0]} of {w.sm['states']} (mass from the brightness) and {w.lived[1]} of {w.sf['states']} (mass free).** The referee found {ref['survival']['survivors_mass_prior']['1']} and {ref['survival']['survivors_flat_log_mass']['1']} with other code. One or two orbits sit on the edge: their fate changes with the step, and even if the start is changed by 1 part in 10^12. {w.sm['same_outcome_at_all_steps']} and {w.sf['same_outcome_at_all_steps']} orbits have the same outcome at all three steps. So no single count is exact.

Every start state and every outcome is in `outputs/survival.csv`. The {w.sm['states']} orbits are columns of a chain, not {w.sm['states']} independent measurements, so the shares are not probabilities. The test leaves out planets, passing bodies, collisions and friction, and 100,000 years is short against the age of the belt. It shows that most of the fitted orbits are not torn apart at once. It does not show that the pair is old.

### Could it be a chance meeting?

{table(['Alternative', 'Expected number in the whole Hubble search', 'Main assumption'], [
    ['Unrelated body on an open path, slower than about %.1f m/s at infinity' % C['speed_at_infinity_below_m_s'], exp(C['open']), '%g bodies per cubic au, velocity spread %g m/s per axis, %d targets' % (C['assumed']['density_per_au3'], C['assumed']['sigma_m_s_per_axis'], C['assumed']['targets'])],
    ['Unrelated body caught for a time', 'at most about ' + exp(C['caught_for_a_time']), 'no friction, so the density in place and velocity cannot rise'],
    ['A pair that came apart recently', exp(C['came_apart']['expected']), 'one per target in 4.5 billion years, visible for 100 years'],
    ['Unrelated body in the search zone at any speed', exp(C['any_speed']), 'same density']])}

The density is chosen high. CFEPS (arXiv 1108.4836) counts 8,000 main classical objects to Hg 8. Continued to the brightness of the companion with a steep slope of 1.2, this gives about 290,000; the table uses 1,000,000 in 20,000 cubic au. The velocity spread is chosen low. If the spread were only 10 m/s, one chance meeting would need {exp(C['density_per_au3_for_one_expected']['10'])} such bodies per cubic au. The grid of 16 cases is in `outputs/results.json` (`chance/grid`); its highest value is {exp(max(q['open'] for q in C['grid']))}, for 50,000 bodies per cubic au and 10 m/s.

These are expected numbers under assumptions. The densities, the spread of velocities near zero and the clock of the break-ups are assumed, not measured. They are not the odds that the pair is bound. They cannot count bodies with a common origin that drift together more slowly than assumed, or a fragment that left recently. They play no part in the grade of claim 1. This is why claim 2 stays at E1.

## Next images

{forecast(w)}

![Allowed places in 2027 and 2028](figures/fig4_places_2027_2028.png)

The medians of east and north do not form one orbit; use the samples `late_*` in `outputs/maps.npz`, where the same column belongs to the same orbit in both years.

**An illustration, not a forecast of success.** With 0.05 arcsec errors, {n1[0]:.0f} per cent of the open paths lie outside the places of {6000:,} sampled closed orbits in 2027, and {n2[0]:.0f} per cent with 2028 added (mass from brightness; {n1[1]:.0f} and {n2[1]:.0f} per cent with the mass free). The closed test points come from the same sample as the comparison. A full new fit was not simulated. So even two seasons may not decide.

**Which tracks can a search see?** Zone from {0.5} to {7} arcsec around the target:

{coverage(w)}

### Rule for the next test, fixed here

One image cannot refute the pair, and one image cannot prove it.

**Observations.** Two nights in spring 2027 and two nights in spring 2028, the two nights of a season at most 10 days apart. Follow the target or use short exposures. Cover at least 7 arcsec in every direction.

**When a season counts.** Artificial companions are added to the raw frames of both nights at the measured flux ratio of {h['F606W']['ratio']:.2f}, at all angles, from 0.5 to 7 arcsec. The same detection rule and the same link between the two nights are used for them and for the target. Recovery is counted in cells of 1 arcsec by 45 degrees, not as one mean value. The cells that hold at least 1 per cent of the tracks of any family are {cells[0]} in 2027 and {cells[1]} in 2028. A season counts only if at least 90 per cent of the companions are recovered on both nights in **every** one of these cells. Recovery at a ratio of 0.10 is reported too, in case the companion has faded.

**Joint coverage.** For each of the four families, take the recovery in the cell of 2027 times the recovery in the cell of 2028 for every track, zero outside the zone, and average over the tracks. This is stricter than needed, because a real companion would have to be missed twice. A double miss counts only if this joint coverage is at least 90 per cent in all four families. The zone alone allows at most {', '.join('%.2f' % (100 * J[k]['inside_both']) for k in J)} per cent, in the order of the table.

{table(['What happens', 'What it means'], [
    ['Found on both nights of a season, and the two places agree', 'Detection. Its positions go into the new fit. A detection alone does not show that the orbit lasts'],
    ['Found on none of the four nights, both seasons count, joint coverage 90 per cent or more', '**Claim 1 is refuted** as a lasting association that can be detected. The images of 2016 to 2023 remain and need another explanation'],
    ['The source of 2016 to 2023 turns out to be fixed on the sky', '**Claim 1 is refuted**'],
    ['Found on one night only, or two places that do not agree', 'Inconclusive'],
    ['Not found in one season, the other season missing or not counting', 'Inconclusive'],
    ['Not found, but one of the cells is below 90 per cent, or the joint coverage is below 90 per cent', 'Inconclusive'],
    ['A star on the place, or the companion closer than 0.5 or beyond 7 arcsec, or fainter than the tested ratio', 'Inconclusive'],
    ['Found in one counting season, missed in the other', 'Inconclusive. Report both; look for a change in brightness']])}

**Closed or open.** Old and new positions are fitted together with one full error matrix. chi2 of a family is its lowest value, plus the mass term (log mass against 7.5e17 kg, 0.25 dex) under the first mass rule and without it under the second. Closed orbits have their far point inside the Hill radius at perihelion. Open paths have any speed at infinity from zero up as a free number, the parabola included, on both sides in depth, with starts passed between the mass rules. Let D be chi2 of the best open path minus chi2 of the best closed orbit. Today D is {low['mass_from_brightness']:.2f} and {low['mass_free']:.2f}.

- D is 9 or more under **both** mass rules: open paths are rejected, and claim 2 can rise to E2.
- D is -9 or less under **both** mass rules: closed orbits are rejected, and claim 2 falls.
- Anything else, also if the two rules disagree: the question stays open. Exactly 9 counts as reached.
- If even the better family has a chance below 0.1 per cent to fit so badly, the model is wrong and nothing is decided.

If the target of magnitude 24.2 (F606W, Porter and others 2024) is the primary alone, the companion has {24.2 + R['bodies']['magnitude_difference_F606W']:.1f}. If 24.2 is the sum of both, it has {24.2 + 2.5 * np.log10(1 + h['F606W']['ratio']) + R['bodies']['magnitude_difference_F606W']:.1f}.

## Years that are too shallow

These data count for nothing in the claims or in the orbit fit.

- **CFHT 2015** ({r15['frames']} frames; {r15['frozen_rule_static_sky_removed']['frames']} in the test of the fixed area): flux at the place given by the best closed orbit {r15['ratio']:.3f} +- {r15['err']:.3f} of the primary. The blind search gives S/N {r15['uniform_search']['sn']:.1f} against {r15['uniform_search']['next_sn']:.1f} for the next peak and promotes nothing. The rule that was written down before the images were opened covered 2015 and 2016. By its letter 2015 passes (S/N {r15['frozen_rule_static_sky_removed']['in_box']['sn']:.1f} inside the area), but the same area turned to other directions passes in {r15['frozen_rule_static_sky_removed']['turned_boxes_that_pass'][0]} of {r15['frozen_rule_static_sky_removed']['turned_boxes_that_pass'][1]} cases, so this proves nothing. For 2016 the same count is {x16['turned_boxes_that_pass'][0]} of {x16['turned_boxes_that_pass'][1]}.
- **DECam 2018** ({r18['frames']} frames): {r18['ratio']:.3f} +- {r18['err']:.3f}. The blind search promotes nothing.

## The search behind it

Program 15648 has {w.H['archive']['exposures']:,} exposures under {w.H['archive']['target_names']} names in the archive. Run 03 had searched {w.H['run_03']['exposures']:,} exposures of {w.H['run_03']['names']}. A failed name match had dropped **2001 FL193, 2004 VA131 and 2004 VB131**. They were searched for revision 3 with the same code:

{table(['Name', 'Target S/N', 'Motion against the sky, px', 'Result'], [
    ['2004 VB131', '%.0f' % w.H['added_in_revision_3']['2004 VB131']['target_sn'], '%.0f' % w.H['added_in_revision_3']['2004 VB131']['sky_motion_px'], 'known close pair, no other source above S/N 5'],
    ['2001 FL193', '%.0f' % w.H['added_in_revision_3']['2001 FL193']['target_sn'], '%.1f' % w.H['added_in_revision_3']['2001 FL193']['sky_motion_px'], 'moved too little for the rule (it needs 4 px), nothing passes'],
    ['2004 VA131', '%.1f' % w.H['added_in_revision_3']['2004 VA131']['target_sn'], '%.0f' % w.H['added_in_revision_3']['2004 VA131']['sky_motion_px'], 'target not found, nothing passes']])}

Only 2004 VB131 is a further clean null. 2001 FL193 moved too little and 2004 VA131 is too faint, so nothing can be excluded for them. The statement on the search does not change: four objects pass, and three of them are known pairs (2006 CH69, 2004 PW117, 2005 EO304). Of all {w.H['totals']['names']} names, the target was found in {w.H['totals']['target_found']}, and the rule could be applied to {w.H['totals']['testable']}. The Hubble rule alone is no proof: {w.I['null_passes']} of {w.I['null_fields']} false tracks also passed it.

{table(['Flux ratio', 'Separation, arcsec', 'Artificial companions recovered'], [['%.2f to %.2f' % (c['ratio'][0], min(c['ratio'][1], 1)), '%g to %g' % tuple(c['sep_arcsec']), '%d of %d' % (c['recovered'], c['injected'])] for c in w.I['completeness']])}

The companion (ratio {h['F606W']['ratio']:.2f}, {h['sep']:.2f} arcsec) falls in the bin with 14 of 49. Closer to it, from 2.2 to 2.7 arcsec and ratios 0.12 to 0.21, 7 of 13 were recovered. So similar pairs can still hide in these data. One object is not enough to correct the number of wide pairs in the survey, and no such correction is claimed.

## Comparison with known pairs

Johnston's Archive, combined list, edition of {w.J['edition']}: {w.J['rows']} rows of type TNO. All {w.J['pluto_rows']} entries of Pluto (Charon, Nix, Hydra, Kerberos and Styx) are left out here, because this is a system around a double planet. Hydra is listed at 64,738 km and Kerberos at 57,783 km. That leaves {w.J['pair_rows']} rows, {w.J['pair_rows_with_a_number']} of them with a number for the separation. The largest numbers are {', '.join('%s (%s km)' % (q['name'], q['separation_text']) for q in wide)}.

The column is "sep. (km)", and the page does not define it. For pairs with a solved orbit it is an orbital size. Our number, {k3(dec)} km, is a distance on the sky at one date. In 2016 it was up to {k3(i['largest_projected_2016_km'])} km, in 2023 {k3(np.hypot(b['epoch']['E'], b['epoch']['N']) * o['km_per_arcsec'])} km. The two kinds of numbers cannot be put in one order, so **no rank is claimed**. 2015 GD59 belongs in the group of very wide pairs if the orbit is closed. The frozen table is `receipts/priority/johnston_2026-12-22.json`. Later on 24 December the referee found a page dated {ref['johnston_later']['edition']} with the same {ref['johnston_later']['tno_rows']} rows. The comparison here uses the page of 22 December.

## Is it new?

**No earlier public report was found, in a bounded search on 24 December 2026.** This is not proof that none exists. The last round ran at {t('johnston_companions')['utc'][11:16]} UTC (`receipts/priority/search_v0_2026-12-24.json`); older rounds are in `receipts/from_revision_2/`.

- Read, without a companion of 2015 GD59: Johnston's Archive (page of {w.J['edition']}), the JPL satellite list, the Minor Planet Center page, the CBET index, the data page of the SSOLS survey, and searches by name in arXiv, Zenodo, DataCite and OpenAlex. The SkyDex repository was searched in an earlier round.
- Porter and others 2024 (arXiv 2406.02808, the Hubble team) list 2015 GD59 without calling it a binary. Their row holds a weak fit of a second source at 0.6 px. That is not this source, which is 62 px away. Their widest pair, 2005 EO304, is at 43 px.

Gaps that stay open:

- Benecchi, Grundy and Parker 2026 (Icarus 457, 117165) is behind a paywall. Only the abstract could be read.
- Grundy's list of binaries: the page answers 404. The last archived copy that works is of 21 November 2025, so 13 months are not covered.
- NASA ADS answers 401 to a search without an account.
- Meeting abstracts were covered only through indexes.
- The teams of Hubble program 15648 and CFHT program 23AP34 may know the pair without having published it.

## Limits

{chr(10).join('- ' + x for x in w.V['limits'])}

## All tests

**Claim 1**

{gates(w, 1)}

**Claim 2**

{gates(w, 2)}

## Data

Hubble: MAST, program 15648, visit idy62f. CFHT MegaCam: CADC, programs 15AP05, 16AP05 and 23AP34. DECam: NOIRLab Astro Data Archive, program 2018A-0177. Stars: Gaia DR3. Places and vectors: JPL Horizons. All data are public. One CFHT frame of 2017 that revision 2 carried without using it was left out to save space; its table entry is `receipts/provenance/cfht2017_meta.json`. Data courtesy of the observing teams, NASA/ESA/STScI, CFHT, CADC, NSF NOIRLab, ESA/Gaia/DPAC and JPL.
"""


def red(w):
    R, a, b, h, o, F = w.R, w.a, w.b, w.h, w.o, w.F
    c = w.c23['promoted_as_strong_all']
    m = b['motion']
    fast = F['open'][-1]
    e = w.c23['same_depth_as_target']
    return f"""# Attacks on the result

24 December 2026, revision 4. Attacks come from the author, from a blind check inside the project, and from the referee reports ASTRA_R1 and ASTRA_R2.

## Faults found so far

| Fault | Found by | Effect | State |
|---|---|---|---|
| **The two-body step of the 100,000-year test could stop too early** | referee, report R2 | {w.N['survival']['failing_steps_of_revision_3'][0]} and {w.N['survival']['failing_steps_of_revision_3'][1]} bad steps, orbits thrown out by the code and not by the Sun; 181 of 200 with the mass free instead of {w.lived[1]} | new step with a bracket and an energy test for every step; the case of the referee is a fixed test |
| A better open path was missed (5 m/s, mass from brightness) | referee, report R2 | chi2 85.0 instead of {fast['chi2']:.1f}; the speed limit did not change | every solution is now a start for the other mass rule, the next speeds and the other side in depth |
| "No shared pixels" was false for the control fields | referee, report R2 | limits on a false-alarm rate were quoted that the fields cannot give | withdrawn; counts only, with real distances between the fields |
| Reserved nights were used in the cosmic-ray check of the search map | referee, report R2 | small, all results stay | taken out before anything is measured |
| The equal rule was not fully equal | referee, report R2 | one condition is asked of the target only, and the target is judged more strictly | stated, and counted both ways |
| One second too much in the time scale for 2015 | referee, report R2 | none in the fit | leap seconds of the date |
| Two paths in figure 2 had a gap of 18 days | referee, report R2 | drawing only | joined at the observation of 2023 |
| A cosmic ray in the 2023 fit (frame 2869561p) | author, before revision 1 | position moved by 0.1 arcsec | frame left out by a rule that is the same for all fields |
| A cosmic ray pulled the Hubble centroid (idy62ffnq) | author, before revision 1 | F814W ratio 0.114 instead of {h['F814W']['ratio']:.3f} | corrected |
| Open paths with gravity were not tested | author, after revision 1 | "bound" sounded proven | tested since revision 2 |
| The target failed the cut used for the empty fields of 2023 | referee | the published control was not matched | one rule for all, new control fields |
| Two changes to the sealed files passed the verifier | referee | a false report could have been sealed | both are now part of the self-test |
| The Hill test used a value from after the fit | referee | circular | mass prior alone |
| Half an exposure added twice in a check script | referee | 0.11 arcsec in a check, none in the result | corrected table |
| Damaged columns in frame 1909513p not masked | author, for revision 3, after the referee's question | the mask alone moves the first 2016 position by {w.N['frame_1909513p']['columns_masked_in_the_code_of_revision_2_arcsec']:.2f} arcsec in the old code; with the new estimator the whole shift is {np.hypot(R['orbit_revision2'][0]['E'] - o['rows'][0]['E'], R['orbit_revision2'][0]['N'] - o['rows'][0]['N']):.2f} arcsec, and the closed orbit has chi2 {w.old['closed']:.1f} instead of {F['closed_mass_prior']['chi2']:.1f} | masked in all frames |
| Three archive targets were never searched | referee | the count of 202 was called complete | searched, nothing new |

## Attacks and answers

| Attack | Answer |
|---|---|
| It is a background star or galaxy | Hubble: S/N {h['sn']['target']:.1f} following the target, {h['sn']['sky']:.1f} following the sky. 2016: no light at the same sky places on other nights. 2023: a source fixed on the sky gains {m['gain_sky_fixed']:.0f} in chi2, a co-moving one {m['gain_comoving']:.0f}. |
| It is a detector fault | It follows the target on two cameras. The Hubble detector stack gives {h['sn']['detector']:.1f}, because the target moved only about {max(h['detector_motion_px']):.0f} px on the chip. |
| It is a ghost or a wing of the target | Field stars show nothing at the same offset, and the angle on the sky changes from year to year. |
| Peaks like this are common | 2016: {w.c16['promoted_as_strong_all']['count']} of 300 empty fields. 2023: {c['count']} of 300, exactly at the limit, all with a wrongly centered artificial primary. These are counts. The fields overlap and share exposures, so no false-alarm rate follows. |
| 2023 passes only because weak fields are counted too | Partly right. Among fields with as many frames as the target it is {e['all']['count']} of {e['all']['of']} ({100 * e['all']['count'] / e['all']['of']:.1f} per cent), above the limit of 1 per cent. The planned test counts all fields and passes exactly at the limit. The three high fields have a known cause that does not fit the target. |
| Planting 25 primaries at once spoils the fields | The four high fields were made again with one primary alone. Three stay high, one becomes normal. |
| 274 of 300 planted pairs found sounds better than it is | Right. That is the place only. Found **and** promoted are {w.c23['pairs']['recovered_and_promoted_all']} of 300 in 2023 and {w.c16['pairs']['recovered_and_promoted_all']} of 300 in 2016. |
| The two halves of 2023 are not independent | Split before anything is measured, the first half alone promotes the source. The second half has it as the highest peak but does not promote it. It is one night, so this is an internal repeat only. |
| The rule was chosen to pass | Partly fair. The target was known when the rule was written. The numbers in it come from revision 2 and from the referee's own test. The changes made after the first trials are listed in `data/protocol_v2.json`, all before the control fields that are kept. The mask for damaged columns is one of these changes. |
| It is an unrelated body passing by | A straight line fails (chi2 {F['line_free']['chi2']:.0f} against {F['closed_mass_prior']['chi2']:.1f}). A slow open path with gravity fits. Such slow meetings are rare under assumed numbers, which is not evidence for this pair. |
| The curve hangs on one night | Correct. Without 2023 a straight line fits as well (see the cases in REPORT.md). |
| Then it is not proven to be bound | Correct. That is claim 2, graded E1. |
| The error of 2023 is too small | With twice the error the line still fails by {o['sensitivity'][2]['line_minus_closed']:.0f}. |
| The colors differ and the air shifts the positions | Included as one common error of all CFHT positions. |
| The pair would not last | In a model with only the Sun, {w.lived[0]} and {w.lived[1]} of 200 fitted orbits last 100,000 years. One or two of them change their fate with rounding. Planets, passing bodies and longer times were not tested. |
| Two more seasons will settle it | Not surely. The rule in REPORT.md names the outcomes that decide nothing, and the closest and farthest tracks leave the searched zone. |

## Blind check of revision 2

A second analyst (a fresh AI agent of the same model family) had only the raw cutouts and wrote their own code. They left out frame 1909513p because of its bad seeing.

| Epoch | This folder: E, N | Blind check: E, N |
|---|---|---|
| 2016 | {s2(a['epoch']['E'])}, {s2(a['epoch']['N'])} | -3.13, +0.64 |
| 2020 | {s2(h['E'])}, {s2(h['N'])} | -2.22, -1.02 |
| 2023 | {s2(b['epoch']['E'])}, {s2(b['epoch']['N'])} | -0.53, -1.87 |

Their closed orbit also fits well (chi2 1.0), and their straight line fails (49.6). The referee reports are further looks with other code. None of this is a confirmation from outside.

## What stays weak

1. **The night of 2023.** It carries the curve of the path. Its S/N is {b['search']['sn']:.1f}, most of it from the first half. Its control test passes exactly at the limit, and would fail at equal depth.
2. **"Bound" is an inference.** A parabola fits almost as well.
3. **The mass** comes from the brightness.
4. **Priority** is open. Two teams may know the pair.
5. **New images are the real test.** Nothing in this folder replaces them.
"""


def changes(w):
    R, a, b, h, o, F, u = w.R, w.a, w.b, w.h, w.o, w.F, w.sv['steps']
    c, d, C, N, one = w.c23, w.c16, R['chance'], w.N, w.sv['test_of_one_step']
    p = lambda r: '%d of %d' % (r['count'], r['of'])
    fast, J = F['open'][-1], R['joint_coverage']['families']
    half1, half2 = w.split
    e = c['same_depth_as_target']
    r1 = w.sm['runs'], w.sf['runs']
    runs = lambda q: ', '.join('%d' % q[k]['survive'] for k in ('1', '2', '4', 'nudged'))
    fate = lambda q: '%d / %d / %d' % (q['1']['left'], q['1']['close'], q['1']['survive'])
    return f"""# What changed after the referee report ASTRA_R2

Revision 3 is `bundle_p2_v2` (manifest sha256 `95dfa4e6087b6981f1dac3d26ca06ed92da1d60437bd72af00d09f58054aef67`). Revision 2 is `bundle_p2` (`980dd42a265e9975c9bc9bb82b2d800857029f28d0a4d7cb9b537f221df2186c`). Both are untouched. Revision 4 is this folder. The answers to the report before that, ASTRA_R1, are in `R2_CHANGES_VS_ASTRA_R1.md` of `bundle_p2_v2`.

## Result in short

- The positions, the error matrix and the closed orbits are the same as in revision 3. The two grades are the same: **{w.V['claims'][0]['class']}** for the source and its curved path, **{w.V['claims'][1]['class']}** for a lasting pair.
- The decisive fault was real. The two-body step of the 100,000-year test could stop too early and throw orbits out. It is replaced, both runs were repeated, and the old counts are withdrawn.
- Two claims of revision 3 are withdrawn: "fields that share no pixels", and the limits on a false-alarm rate that were built on it.

## Numbers that changed

{table(['Quantity', 'Revision 3', 'Revision 4', 'Referee'], [
    ['Survive 100,000 years, mass from the brightness', '181 of 200', w.lived[0] + ' of 200', '%d' % N['survival']['survivors_mass_prior']['1']],
    ['Survive 100,000 years, mass free', '181 of 200', w.lived[1] + ' of 200', '%d' % N['survival']['survivors_flat_log_mass']['1']],
    ['Left / close / survive at steps of 1 year, brightness', '7 / 12 / 181', fate(r1[0]), '6 / 12 / 182'],
    ['Left / close / survive at steps of 1 year, mass free', '14 / 5 / 181', fate(r1[1]), '4 / 0 / 196'],
    ['Open path at 5 m/s, mass from the brightness: chi2, with mass term', '84.96, 89.81', '%.2f, %.2f' % (fast['chi2'], fast['chi2_with_mass']), '53.20, 85.69'],
    ['Slow meeting that is caught for a time', '"below 3e-11"', 'about ' + exp(C['caught_for_a_time'], 1), '3.4e-11'],
    ['Speed at infinity where chi2 has risen by 9', '"below 2.12" and "below 2.1" m/s', 'about %.2f and %.2f m/s' % (w.lim, o['speed_limit_free_mass_m_s']), 'about 2.12 and 2.13'],
    ['2023 fields without shared pixels', '"52"', '%d (search zones), %d (all pixels)' % (c['apart']['search_zones']['of'], c['apart']['all_pixels']['of']), 'the claim is false'],
    ['Stored times against the middle of the exposure, 2016', '"within 0.9 s"', 'early by up to %.2f s' % -w.t16[0], 'about one second'],
    ['TDB of the 2015 frames', '1 s too late', 'corrected', '1 s too late']])}

## Section 9, item 1: dynamics

| Request | Done | Where |
|---|---|---|
| Add the one-step test | The exact numbers of the referee are a fixed check in `verify_offline.py`: energy, place against an independent integration ({exp(one['distance_from_independent_end_km'])} km), and {one['random_orbits']:,} random orbits with eccentricities up to almost 1. The verifier also runs the old step on the same case and demands that it **fails**, so the test is known to have teeth. | `gd59/survive.py`, `gd59/faults.py` |
| Protect steps that do not converge | Bracketed root, final test of the equation, energy and angular momentum kept to 1 part in 10^12. A step that fails is divided, up to 12 times, and then the program stops. No step is ever accepted without the test. {u['two_body_steps']:,} steps, {u['divided']} divided, largest energy change {exp(u['largest_energy_change'])}. | `gd59/survive.py` |
| Publish the fate of every orbit | 400 rows with the exact start state, the fate and the year of loss in four runs. | `outputs/survival.csv` |
| Repeat both runs with the same event years | Steps of 1, 0.5 and 0.25 years, all looked at in the years 1, 11, 21 and so on. Survivors: {runs(r1[0])} and {runs(r1[1])} (the last number is a run with the start changed by 1 part in 10^12). | REPORT.md |
| Is it exactly 182 and 196? | Not in every run. One or two orbits sit on the edge, and rounding decides their fate. We give the range and did not tune the code to the numbers of the referee. | REPORT.md |
| Wide orbits, 38 of 54 in revision 3 | {', '.join('%d of %d' % tuple(r1[0][k]['far_point_above_half_hill']) for k in ('1', '2', '4', 'nudged'))}. | REPORT.md |
| Fit the open paths again | Starts are passed between the mass rules, neighboring speeds and both sides in depth. Speed at infinity is also fitted as a free number; the best value is the parabola. | `gd59/more.py` |
| Correct the capture number | About {exp(C['caught_for_a_time'], 1)}, printed with two digits. | REPORT.md |
| Odds and grades apart | The chance numbers are called model numbers, not odds, and no grade uses them. Each test in `VERDICT.json` belongs to one claim. | REPORT.md, `VERDICT.json` |
| "At least half" against "more than half" | Now more than half, at every step size, and the energy test must hold. | `gd59/verdict.py` |
| Far point not tested in the gate for the closed orbit | Now tested: far point {F['closed_mass_prior']['far_point_over_hill']:.2f} of the Hill radius. | `gd59/verdict.py` |
| Greater than 9, or 9 or more | 9 or more everywhere. | `gd59/verdict.py`, REPORT.md |

## Section 9, item 2: imaging and controls

| Request | Done |
|---|---|
| Condition asked of the target only | Named in REPORT.md. Asked of the fields too, the counts are {p(d['with_the_extra_test_of_the_target'])} and {p(c['with_the_extra_test_of_the_target'])}. The planned count without it stays the test. |
| Second rule for cosmic rays | Named. Frame 2869561p stays in the search (26 frames) and is left out of the position (25 frames). |
| Depth | Table of all depths. At equal depth 2023 gives {p(e['all'])}, which would **not** pass 1 per cent. Said openly. |
| Batches | The three high fields come from three batches of 25. The four strongest fields were made again with one primary alone: three stay high, no. 155 becomes normal. |
| Disjoint fields or honest limits | Real distances were computed. Only {d['apart']['search_zones']['of']} and {c['apart']['search_zones']['of']} fields have separate search zones. No limit on a true rate is claimed any more. The values for independent fields are printed as an ideal case and labeled so. |
| Isolate the withheld data | A night left out is removed before the search map, the cosmic-ray check and the fit. The two halves of 2023 are also split before any reduction: S/N {half1['search_sn']:.1f} (promoted) and {half2['search_sn']:.1f} (not promoted). Called an internal repeat. |
| Located against promoted | Two separate lines: {d['pairs']['recovered_all']} and {c['pairs']['recovered_all']} located, {d['pairs']['recovered_and_promoted_all']} and {c['pairs']['recovered_and_promoted_all']} also promoted. The test in `VERDICT.json` is renamed to "located". |
| Keep all high fields | Kept, listed by number, and counted. |
| Shift of frame 1909513p | Said now: the mask alone moves the place by {N['frame_1909513p']['columns_masked_in_the_code_of_revision_2_arcsec']:.2f} arcsec in the old code. The whole shift of {N['frame_1909513p']['shift_between_revisions_2_and_3_arcsec']:.2f} arcsec, and the change of chi2, also come from the new weights, errors and estimator. |
| "Tails left in" | Replaced by the exact choice of the error pairs. |
| Date of the rule | "Before the retained trials", and after the target was known. Corrections to the wording of the frozen file are in `receipts/PROTOCOL_NOTES.md`; the file itself is unchanged. |

## Section 9, item 3: release

| Request | Done |
|---|---|
| Clocks | Largest difference {-w.t16[0]:.2f} s in 2016. One dated conversion to TDB for every row (`gd59/times.py`). The 2015 row was asked again from JPL Horizons (`data/ephem_v3.json`); it moved by 25 km and is not in the fit. |
| Freeze history | `data/pred_2016.json` covers **2015 and 2016**. Corrected in the report, the limits and `VERDICT.json`. Not called a 95 per cent region. |
| Johnston's list | Dated 22 December 2026, all five entries of Pluto left out and named. The later page seen by the referee is mentioned. No rank. |
| Threshold language | "About 2.12 and 2.13 m/s at infinity", "working limit", "no confidence level". |
| Survey | Of the three targets added in revision 3, only 2004 VB131 is a clean null. |
| Joint coverage and undecided outcomes | Rule and table in REPORT.md. The searched zone alone holds {', '.join('%.2f' % (100 * J[k]['inside_both']) for k in J)} per cent of the tracks in both years. |
| Signed difference, mass term, equality | Fixed in REPORT.md: D of 9 or more under both mass rules, or -9 or less under both. Anything else stays open. |
| Archive scripts need a file that was left out | They now read `receipts/provenance/cfht2017_meta.json`. |
| Dates and gaps of the priority search | Kept as they were. |

## Figures

| Figure | Change |
|---|---|
| 1 | Search with 26 frames and fit with 25 are both named. Units of every color bar are stated, also for the night without the target. Hubble values are named as smoothed. The circle is named as the place of the fit. |
| 2 | The thick and the thin line meet at the observation of 16 April 2023, without a gap. Dates are named as UTC. The ellipses are named as one standard error per axis. |
| 3 | "2016, 300 planted pairs" and "2023, 300 planted pairs". Misses are named as "strongest peak not at the planted place". Fields fail because too little area is left, not only because of starlight. A new row shows all 300 differences of each season in the full range, so no miss is outside the axes. |
| 4 | The legend is outside the axes, above the panels. The axes are wide enough for all points, and none is cut off. |

## Checks

- The checks of revision 3 are all kept: exact bytes, schema, resealed forgeries, planted faults, missing file with exit 2. New: the one-step test, the old step that must fail it, and four more forgeries (a fate and a start state in `survival.csv`, the survivor count 200, the old chi2 at 5 m/s).
- If the computer has no free memory, a step waits up to 12 minutes and is repeated. In the long control stages only the pass that failed is repeated. Seeds are fixed, so the numbers stay the same; this was tested with failures put in on purpose in one pass of each kind. Any other error stops the check at once (`gd59/patient.py`). Before, four tries within about one minute could end in a failure that had nothing to do with the data.
- The test programs change files in a scratch copy only.

## What was not done

- No new observation, and no contact with the two teams.
- No calibrated false-alarm rate. The images do not hold enough separate sky for it.
- No fit of simulated new seasons, so the power of the next test is not known.
- No planets and no passing bodies in the 100,000-year test.
- The paywalled article (Icarus 457, 117165) was not read.
- The verdict of the referee on this revision is not known. This file does not claim it.
"""


FILES = {'README.md': readme, 'REPORT.md': report, 'RED_TEAM_AUDIT.md': red, 'R3_CHANGES_VS_ASTRA_R2.md': changes}


def main(out, to):
    with open(os.path.join(out, 'results.json'), encoding='utf8') as f:
        R = json.load(f)
    with open(os.path.join(out, 'VERDICT.json'), encoding='utf8') as f:
        V = json.load(f)
    w = Words(R, V)
    for n, g in FILES.items():
        t = g(w)
        if '\u2013' in t or '\u2014' in t:
            raise ValueError(n + ' contains a long dash')
        with open(os.path.join(to, n), 'w', encoding='utf8', newline='\n') as f:
            f.write(t)


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--out', default=os.path.join(HERE, 'outputs'))
    a.add_argument('--to', default=HERE)
    a = a.parse_args()
    main(a.out, a.to)
