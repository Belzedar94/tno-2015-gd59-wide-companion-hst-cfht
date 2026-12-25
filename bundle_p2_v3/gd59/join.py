"""Joins the stage files into outputs/results.json, outputs/maps.npz, outputs/controls.csv and outputs/survival.csv"""
import csv, hashlib, json, os
import numpy as np
from scipy.stats import beta
from .pipe import mad
from .epochs import P_, rule
from .more import share, survival
from .times import utc

# What a field reads around its primary. Search and scaling reach 5.7 arcsec (30.5 px), the PSF filter adds 12 px and the interpolation 3 px: 46 px. The noise of a frame comes from a square of 90 px to each side, plus 12 px for the filter: 102 px
FAR = {'10_arcsec': ('centers at least 10 arcsec (53 px) apart in every frame', lambda d: np.hypot(*d.T) >= 10 / .187),
       'search_zones': ('search zones without a common pixel in any frame (centers at least 92 px apart)', lambda d: np.hypot(*d.T) >= 92),
       'all_pixels': ('no common pixel at all in any frame, noise squares included (centers more than 204 px apart in x or y)', lambda d: np.abs(d).max(1) > 204)}


def upper(k, n):
    """one-sided 95 per cent upper limit of a rate for k of n INDEPENDENT trials (Clopper and Pearson). The control fields are not independent"""
    return float(beta.ppf(.95, k + 1, n - k)) if k < n else 1.


def rate(k, n):
    return dict(count=int(k), of=int(n), upper_limit_95_if_independent=upper(int(k), int(n)))


def apart(F, far):
    """fields chosen in the order of their number so that every pair of them is far enough apart in every frame"""
    W = [np.array(f['where'], float).reshape(-1, 2) for f in F]
    O = []
    for i, w in enumerate(W):
        if all(far(w - W[j]).all() for j in O):
            O.append(i)
    return O


def controls(out, load, year, target):
    """empty fields and artificial pairs of one season against the target"""
    R = rule()
    E, P = share(out, load, f'empty_{year}'), share(out, load, f'pair_{year}')
    t = target['search']['sn']
    ok = [f for f in E if not f['lost']]
    hi = lambda f: not f['lost'] and f['promoted'] and f['sn'] >= t
    el = [f for f in E if not f['lost'] and f['eligible']]
    cut = R['static_mask_ratio']
    o = dict(fields=len(E), lost=len(E) - len(ok), eligible=len(el), target_sn=t, target_frames=target['search']['frames'], target_eligible=target['search']['eligible'], target_promoted=target['search']['promoted'], target_static_max=target['search']['static_max'],
             promoted_as_strong_all=rate(sum(map(hi, E)), len(E)), promoted_as_strong_eligible=rate(sum(map(hi, el)), len(el)), as_strong_all=rate(sum(f['sn'] >= t for f in ok), len(E)), as_strong_eligible=rate(sum(f['sn'] >= t for f in el), len(el)),
             promoted_any_strength=sum(f['promoted'] for f in ok), without_static_mask=dict(target_sn=target['search']['sn_no_mask'], promoted_as_strong=sum(f['promoted_no_mask'] and f['sn_no_mask'] >= target['search']['sn_no_mask'] for f in ok), as_strong=sum(f['sn_no_mask'] >= target['search']['sn_no_mask'] for f in ok)),
             median_sn=float(np.median([f['sn'] for f in ok])), sn_99_per_cent=float(np.percentile([f['sn'] for f in ok], 99)), highest_sn=max(f['sn'] for f in ok))
    # the target of 2023 must also have no frame with static light above the cut at its peak. The rule for the fields does not ask this. Here it is asked of them too
    q = [f for f in el if f['static_max'] <= cut]
    o['with_the_extra_test_of_the_target'] = dict(rate(sum(map(hi, q)), len(q)), rule='eligible, and static light at the strongest peak at most %g of the primary in every frame' % cut)
    o['apart'] = {}
    for k, (l, far) in FAR.items():
        I = apart(E, far)
        o['apart'][k] = dict(rate(sum(hi(E[i]) for i in I), len(I)), fields=[E[i]['no'] for i in I], rule=l)
    n = len(np.array(E[0]['where'], float).reshape(-1, 2))
    o['high_fields'] = [dict(no=f['no'], passno=f['passno'], frames=f['frames'], sn=f['sn'], next_sn=f['next_sn'], ratio=f['ratio'], E=f['E'], N=f['N'], eligible=f['eligible'], promoted=f['promoted'], static_max=f['static_max'], centre_error_px=f['centre_error_px'], where=f['where'] if n == 1 else f['where'][0]) for f in ok if f['sn'] >= t]
    c = [f['centre_error_px'] for f in ok if f['sn'] < t]
    o['centre_error_px_of_the_others'] = dict(median=float(np.median(c)), largest=float(max(c)))
    d = np.array([[f['E'] - f['truth'][1], f['N'] - f['truth'][2]] if not f['lost'] else [9, 9] for f in P])
    g = np.hypot(*d.T) < R['recovered_if_strongest_peak_within_arcsec']
    pr = np.array([not f['lost'] and f['promoted'] for f in P])
    e = np.array([not f['lost'] and f['eligible'] for f in P])
    # depth: number of frames that stay after the PSF and primary steps. In 2023 a whole pass loses the same frames
    o['by_depth'] = []
    D = np.array([f['frames'] for f in P])
    for k in sorted({f['frames'] for f in E} | {f['frames'] for f in P}):
        x, y = [f for f in E if f['frames'] == k], D == k
        z = [f for f in x if not f['lost'] and f['eligible']]
        o['by_depth'].append(dict(frames=k, empty=len(x), as_strong=sum(map(hi, x)), empty_eligible=len(z), as_strong_eligible=sum(map(hi, z)), pairs=int(y.sum()), pairs_located=int((y & g).sum()), pairs_located_and_promoted=int((y & g & pr).sum())))
    k = target['search']['frames']
    x = [f for f in E if f['frames'] == k]
    z = [f for f in x if not f['lost'] and f['eligible']]
    o['same_depth_as_target'] = dict(frames=k, all=rate(sum(map(hi, x)), len(x)), eligible=rate(sum(map(hi, z)), len(z)))
    o['by_pass'] = [dict(passno=p, fields=sum(f['passno'] == p for f in E), frames=sorted({f['frames'] for f in E if f['passno'] == p}), as_strong=sum(hi(f) for f in E if f['passno'] == p)) for p in sorted({f['passno'] for f in E})]
    q = np.array([[f['fit']['E'] - f['truth'][1], f['fit']['N'] - f['truth'][2], f['fit']['ratio'], f['fit']['sn']] for f in P if not f['lost'] and f['fit']])
    k = np.hypot(q[:, 0], q[:, 1]) < .6
    o['pairs'] = dict(planted=len(P), ratio=P[0]['truth'][0], recovered_all=int(g.sum()), recovered_and_promoted_all=int((g & pr).sum()), eligible=int(e.sum()), recovered_eligible=int((g & e).sum()), recovered_and_promoted_eligible=int((g & pr & e).sum()), largest_miss_arcsec=float(np.hypot(*d.T).max()),
                      misses_eligible=int((~g & e).sum()), position_sd=[float(q[k, i].std()) for i in (0, 1)], position_mad=[mad(q[k, i]) for i in (0, 1)], median_offset=[float(np.median(q[k, i])) for i in (0, 1)], median_ratio=float(np.median(q[k, 2])), median_sn=float(np.median([f['sn'] for f, a in zip(P, g) if a])), share_as_strong_as_target=float(np.mean([f['sn'] >= t for f, a in zip(P, g) if a])))
    if year == 2023:
        o['high_fields_planted_alone'] = sorted(load(out, 'alone_2023_0') + load(out, 'alone_2023_1'), key=lambda f: f['no'])
        h = np.array([[f['halves'][0][0] - f['halves'][1][0], f['halves'][0][1] - f['halves'][1][1]] for f in P if not f['lost'] and f['halves'][0] and f['halves'][1]])
        a = target['halves']
        s = float(np.hypot(a['first']['E'] - a['second']['E'], a['first']['N'] - a['second']['N']))
        o['pairs']['halves'] = dict(target_difference_arcsec=s, pairs_with_both_halves=len(h), share_with_larger_difference=float((np.hypot(*h.T) >= s).mean()))
    return o, E, P


def join(out, load):
    R = {k: load(out, n) for k, n in dict(hst2020='hst', cfht2016='c2016', cfht2023='c2023', gaia='gaia', orbit='fits').items()}
    rows = []
    M = {}
    for y in (2016, 2023):
        c, E, P = controls(out, load, y, R[f'cfht{y}'])
        R[f'controls{y}'] = c
        M[f'null_sn_{y}'] = np.array([0. if f['lost'] else f['sn'] for f in E], np.float32)
        M[f'null_eligible_{y}'] = np.array([not f['lost'] and f['eligible'] for f in E])
        M[f'pair_error_{y}'] = np.array([[f['E'] - f['truth'][1], f['N'] - f['truth'][2]] if not f['lost'] else [9, 9] for f in P], np.float32)
        for kind, L in (('empty', E), ('pair', P)):
            for f in L:
                g = f.get('fit') or {}
                t = f['truth'] or ['', '', '']
                rows.append([y, kind, f['no'], f['passno'], json.dumps(f['where']).replace(' ', ''), int(f['lost']), f['frames']] + ([''] * 16 if f['lost'] else [int(f['eligible']), int(f['promoted']), int(f['promoted_no_mask'])] + ['%.4f' % f[k] for k in ('sn', 'next_sn', 'E', 'N', 'ratio', 'searchable', 'static_max', 'sn_no_mask', 'centre_error_px')] + ['%.4f' % g[k] if g else '' for k in ('E', 'N', 'ratio', 'sn')]) + ['%.4f' % v if v != '' else '' for v in t])
    a = load(out, 'after')
    R['orbit_summary'] = {k: a[k] for k in ('mass_prior', 'flat_log_mass', 'open_paths', 'open_paths_flat_log_mass')}
    for k in ('hill_prior_only', 'chance', 'next_epochs', 'joint_coverage', 'bodies'):
        R[k] = a[k]
    R['simulated'] = {k: load(out, 'boot_' + k) for k in ('closed', 'line')}
    R['survival'], lines = survival(out, load)
    c = [load(out, f'cases_{i}') for i in (0, 1)]
    R['orbit']['sensitivity'] += [r for _, r in sorted(((i, r) for q in c for i, r in zip(q['places'], q['rows'])), key=lambda x: x[0])]
    R['orbit']['left_out'] = [{k: v for k, v in r.items() if k != 'place'} for r in sorted((r for q in c for r in q['left_out']), key=lambda r: r['place'])]
    del R['orbit']['near']
    R['cfht2023']['split_before_reduction'] = load(out, 'split_2023')
    R['weak_years'] = dict(cfht2015=load(out, 'weak_2015'), decam2018=load(out, 'weak_2018'))
    R['frozen_rule_2016'] = load(out, 'weak_2016')
    R['chains'] = [load(out, f'chain_{p}_{s}') for p in (1, 0, 2, 3) for s in (1, 2)]
    with open(P_('pred_2016.json')) as f:
        R['frozen_rule_2016']['made'] = json.load(f)['made']
    R['protocol_made'] = rule()['made_utc']
    with open(P_('revision2_positions.json')) as f:
        R['orbit_revision2'] = json.load(f)['positions']
    R['inputs_sha256'] = {}
    for n in sorted(os.listdir(P_(''))):
        with open(P_(n), 'rb') as f:
            R['inputs_sha256'][n] = hashlib.sha256(f.read()).hexdigest()
    for y in (2016, 2023):
        with np.load(os.path.join(out, f'c{y}_maps.npz')) as z:
            for k in z.files:
                M[f'{k}_{y}'] = z[k]
    for n in ('hst_maps', 'after_maps'):
        with np.load(os.path.join(out, n + '.npz')) as z:
            for k in z.files:
                M[k] = z[k]
    from .orbit import Arc
    A = Arc(np.array(R['orbit']['y']), np.array(R['orbit']['C']))
    M['track_mjd'], tr = tracks(A, {k: M['states_' + k].astype(float) for k in ('mass_prior', 'flat_log_mass', 'open')}, R)
    M.update(tr)
    return R, M, rows, lines


HEAD = ['season', 'kind', 'number', 'pass', 'place_px', 'lost', 'frames', 'eligible', 'promoted', 'promoted_without_static_mask', 'sn', 'next_sn', 'E', 'N', 'ratio', 'searchable', 'static_max', 'sn_without_static_mask', 'centre_error_px', 'fit_E', 'fit_N', 'fit_ratio', 'fit_sn', 'true_ratio', 'true_E', 'true_N']


HEAD_SURVIVAL = ['mass', 'number', 'chain_column', 'E_arcsec', 'N_arcsec', 'away_arcsec', 'vE_arcsec_per_yr', 'vN_arcsec_per_yr', 'v_away_arcsec_per_yr', 'log10_mass_kg', 'a_km', 'e', 'far_point_over_hill', 'retrograde'] + [f'{k}_{q}' for q in ('step_1_yr', 'step_0p5_yr', 'step_0p25_yr', 'step_1_yr_nudged') for k in ('outcome', 'year_of_loss')]


def tracks(A, S, R):
    """paths on the sky for the figures, every 18 days and at the moment of the 2023 position, each date with its own direction and distance of the target (data/ephem_track.json, data/ephem_v3.json), like in the fit. Returns the dates as MJD in UTC"""
    from .orbit import move, GN, YR, AU, AS
    with open(P_('ephem_track.json')) as f:
        Q = np.array(json.load(f)['rows'])
    with open(P_('ephem_v3.json')) as f:
        ep = {e['name']: e for e in json.load(f)['epochs']}
    h, seen = ep['Hubble 2020'], ep['CFHT 2023']
    Q = np.vstack([Q, [seen['mjd_tdb'], *seen['observer_to_target_au'], seen['light_time_day']]])
    Q = Q[np.argsort(Q[:, 0])]
    t = (Q[:, 0] - Q[:, 4] - h['mjd_tdb'] + h['light_time_day']) * 86400
    g = Q[:, 1:4] * AU
    ra, de = np.arctan2(g[:, 1], g[:, 0]), np.arcsin(g[:, 2] / np.linalg.norm(g, axis=1))

    def path(X, line=False):
        r, v = A.state(X)
        P = np.array([r + v * q if line else move(r, v, GN * 10**X[6], q) for q in t]) + g[:, :, None]
        x = (np.arctan2(P[:, 1], P[:, 0]) - ra[:, None]) * np.cos(de)[:, None] * AS
        y = (np.arcsin(P[:, 2] / np.sqrt((P**2).sum(1))) - de[:, None]) * AS
        return np.array([x, y]).astype(np.float32)
    o = {'tracks_' + k: path(X[:, ::8]) for k, X in S.items()}
    f = R['orbit']['families']
    o['track_best_closed'] = path(np.array(f['closed_mass_prior']['state'])[:, None])[:, :, 0]
    o['track_line'] = path(np.array(f['line_free']['state'])[:, None], True)[:, :, 0]
    o['track_open_1'] = path(np.array(f['open'][1]['state'])[:, None])[:, :, 0]
    return np.array([seen['mjd_utc'] if t == seen['mjd_tdb'] else utc(t) for t in Q[:, 0]]), o


def write_csv(p, rows, head=HEAD):
    with open(p, 'w', newline='', encoding='utf8') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(head)
        w.writerows(rows)
