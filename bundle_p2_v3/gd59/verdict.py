"""The two claims and their tests, computed from results.json. The program decides whether each test passes. The classes (A, E2, E1) are a human reading of DISCOVERY_CLASSIFICATION_SCALE.md; a claim whose tests fail gets no class.
When the limits were set: those of the CFHT searches and control fields in data/protocol_v2.json, before the control fields that are kept but with the target already known; the 2015 and 2016 search areas on 24 December 2026 before those images were opened; all others after the first measurements. Revision 4 changed four tests after the report ASTRA_R2: reserved_data (halves of 2023 divided before the reduction), bound_orbit_fits (far point tested by name), most_closed_orbits_last_100000_years (more than half, at every step size) and open_path_excluded (9 or more, speed at infinity also as a free number)."""

CLASS = {1: 'A · E2 · [OBJ]', 2: 'A · E1 · [OBJ]'}
KEYS = ('hst2020', 'cfht2016', 'cfht2023', 'controls2016', 'controls2023', 'orbit', 'orbit_summary', 'hill_prior_only', 'chance', 'simulated', 'survival', 'frozen_rule_2016', 'gaia', 'weak_years')


def gates(R):
    h, a, b, ca, cb, o = (R[k] for k in KEYS[:6])
    F, G = o['families'], {}

    def gate(k, claim, ok, value, rule):
        G[k] = {'claim': claim, 'pass': bool(ok), 'value': value, 'rule': rule}
    clean = [f['sn'] for f in h['frames'] if not f['cosmic_ray']]
    gate('hubble_moves_with_target', 1, h['found'] and h['sources_passing'] == 1 and h['sn']['target'] > 7 and h['sn']['target'] > 1.5 * max(h['sn']['sky'], h['sn']['detector']), h['sn'], 'searched without a starting place: one source only, S/N above 7 in the stack that follows the target and 1.5 times its S/N in the stacks that follow the sky and the detector')
    gate('hubble_every_clean_frame', 1, len(clean) >= 5 and min(clean) > 2, clean, 'S/N above 2 in every frame without a cosmic ray at the place, 5 frames or more')
    gate('hubble_both_filters', 1, all(h[f]['sn'] > 3.5 for f in ('F606W', 'F814W')), {f: h[f]['sn'] for f in ('F606W', 'F814W')}, 'S/N above 3.5 in each filter')
    s, f = a['search'], R['frozen_rule_2016']['frozen_rule_static_sky_removed']
    x = f['box']
    gate('cfht2016_strongest_in_frozen_box', 1, s['promoted'] and s['eligible'] and x[0] <= s['E'] <= x[1] and x[2] <= s['N'] <= x[3] and f['passed'] and f['in_box']['rank'] == 1, dict(E=s['E'], N=s['N'], sn=s['sn'], next_sn=s['next_sn'], box=x), 'promoted by the uniform rule (strongest peak from 1.2 to 5 arcsec, S/N 5 or more, 1.5 times the next one), inside the area fixed before the images were opened')
    v = a['static_light_other_nights']
    gate('cfht2016_no_background_source', 1, abs(v[0]) < max(3 * v[1], .2 * a['epoch']['ratio']), v, 'light on other nights at the same sky places below 3 sigma or 20 per cent of the companion')

    def field(k, c, r):
        p, e = c['promoted_as_strong_all'], c['promoted_as_strong_eligible']
        gate(k, 1, c['fields'] >= 300 and p['count'] <= .01 * p['of'] and e['count'] <= .01 * e['of'] and c['target_eligible'] and c['target_promoted'], dict(all_fields=[p['count'], p['of']], eligible_fields=[e['count'], e['of']], same_number_of_frames_as_target=[c['same_depth_as_target']['all'][q] for q in ('count', 'of')], target_sn=c['target_sn'], target_static_max=c['target_static_max']), 'same search and promotion for target and fields: at most 1 per cent of all 300 empty fields, and at most 1 per cent of the eligible ones, are promoted with an S/N as high as the target, and the target is eligible and promoted itself. A working limit for counts, not a confidence level')
    field('cfht2016_empty_fields', ca, a)
    s = b['search']
    gate('cfht2023_strongest', 1, s['promoted'] and s['eligible'] and s['static_max'] <= .3, dict(E=s['E'], N=s['N'], sn=s['sn'], next_sn=s['next_sn'], static_max=s['static_max']), 'promoted by the uniform rule, and no frame with static light above 0.30 of the primary at the peak. The second half of this test is asked of the target only')
    field('cfht2023_empty_fields', cb, b)
    m = b['motion']
    d = m['gain_free_motion'] - m['gain_comoving']
    gate('cfht2023_moves_with_target', 1, d < 11.8 and m['gain_comoving'] > 25 + max(m['gain_sky_fixed'], m['gain_sky_fixed_with_static_light']), dict(chi2_gain_of_free_motion=d, relative=m['relative_motion'], err=m['relative_motion_err'], target=m['target_motion'], gain_comoving=m['gain_comoving'], gain_sky_fixed=m['gain_sky_fixed']), 'a free motion relative to the target improves the fit by less than 11.8 in chi2 (3 sigma, 2 numbers), and a source fixed on the sky fits worse by more than 25')
    r, q = a['reserved'], b['split_before_reduction']
    q = [(k['ratio_at_place_of_other_half'], k['err']) for k in q] + [(k['without_the_cosmic_ray_frame']['ratio'], k['without_the_cosmic_ray_frame']['err']) for k in q if 'without_the_cosmic_ray_frame' in k]
    gate('reserved_data', 1, all(t['promoted'] and t['reserved_ratio'] > 0 for t in r['trials']) and r['sn'] > 5 and len(q) == 3 and all(v > 3 * e for v, e in q), dict(nights_2016=len(r['trials']), sn_2016=r['sn'], halves_2023=[list(k) for k in q]), 'place found without the reserved data, flux then read in them: 2016 night by night, all promoted and all positive, together above 5 sigma; 2023 raw frames divided into two halves before any step, each half above 3 sigma at the place given by the other half, the second half also without its cosmic-ray frame')
    gate('planted_pairs_located', 1, all(c['pairs']['recovered_all'] >= .8 * c['pairs']['planted'] for c in (ca, cb)), {str(y): dict(located=c['pairs']['recovered_all'], located_and_promoted=c['pairs']['recovered_and_promoted_all'], planted=c['pairs']['planted']) for y, c in ((2016, ca), (2023, cb))}, 'artificial pairs added to the raw frames: the strongest peak lies within 0.35 arcsec of the true place in 80 per cent or more, all fields counted. This tests the place only; fewer pairs are also promoted')
    gate('star_controls', 1, all(abs(c['star_control']['median_ratio']) < .2 * c['epoch']['ratio'] and c['star_control']['stars'] >= 10 for c in (a, b)), {'2016': a['star_control']['median_ratio'], '2023': b['star_control']['median_ratio']}, 'flux at the companion offset from field stars below 20 per cent of the companion')
    f = [(h['F606W']['ratio'], h['F606W']['err']), (a['epoch']['ratio'], a['epoch']['err']), (b['epoch']['ratio'], b['epoch']['err'])]
    w = sum(x / e**2 for x, e in f) / sum(1 / e**2 for _, e in f)
    c = sum(((x - w) / e)**2 for x, e in f)
    gate('same_flux_ratio', 1, c < 9.2, dict(ratios=f, chi2=c, dof=2), 'F606W 2020, CFHT 2016 and CFHT 2023 agree (chi2 below 9.2 for 2 degrees of freedom)')
    l, k = F['line_free']['chi2'], F['closed_mass_prior']['chi2']
    S = R['simulated']['line']
    gate('unrelated_neighbour_rejected', 1, l - k > 16 and S['difference_as_high'] == 0 and S['line_as_high'] == 0, dict(straight_line=l, closed_orbit=k, simulated_straight_lines=S['data_sets'], as_high=S['difference_as_high']), 'a body that passes in a straight line (three dimensions, parallax included, 6 numbers) fits worse than a closed orbit (7 numbers) by more than 16 in chi2, and none of 400 simulated straight passages gives such a difference or such a chi2')
    # claim 2
    gate('bound_orbit_fits', 2, k < 11.3 and F['closed_mass_prior']['far_point_over_hill'] < 1 and F['closed_free_mass']['far_point_over_hill'] < 1, dict(chi2=k, dof=3, mass_term=F['closed_mass_prior']['chi2_with_mass'] - k, far_point_over_hill=F['closed_mass_prior']['far_point_over_hill'], simulated_closed_as_high=R['simulated']['closed']['closed_as_high']), 'a closed orbit with its far point inside the Hill radius (tested for both mass rules): chi2 below 11.3 for 3 degrees of freedom')
    i = R['hill_prior_only']
    gate('inside_hill_sphere', 2, i['projected_2020_over_hill'][4] < 1 and i['largest_projected_2016_over_hill'][4] < 1, {k: i[k] for k in ('projected_2020_over_hill', 'largest_projected_2016_over_hill')}, 'projected distance over the Hill radius, from the mass prior alone and before any orbit fit: 97.5th percentile below 1 in 2020 and in 2016')
    c = R['chance']
    gate('slow_passage_by_chance', 2, c['together'] < 1e-4 and c['came_apart']['expected'] < 1e-4, dict(speed_at_infinity_below_m_s=c['speed_at_infinity_below_m_s'], open=c['open'], caught_for_a_time=c['caught_for_a_time'], came_apart=c['came_apart']['expected']), 'expected number in the whole search of unrelated bodies this slow at infinity, of bodies caught for a time, and of pairs that came apart recently: each below 1 in 10,000 under the stated assumptions')
    V = R['survival']
    u = V['steps']
    gate('most_closed_orbits_last_100000_years', 2, all(v['fewest_survivors'] > .5 * v['states'] for v in (V['mass_prior'], V['flat_log_mass'])) and u['largest_energy_change'] < u['limit'], dict({k: dict(fewest=V[k]['fewest_survivors'], most=V[k]['most_survivors'], states=V[k]['states']) for k in ('mass_prior', 'flat_log_mass')}, largest_energy_change_in_a_step=u['largest_energy_change']), 'more than half of the chosen closed orbits stay in place for 100,000 years in the tide of the Sun, under both mass priors and with steps of 1, 0.5 and 0.25 years, and every two-body step keeps its energy to 1 part in 10^12')
    e = {k: min([x['chi2_with_mass'] for x in F[o]] + [F[o + '_lowest']['chi2_with_mass']]) - F[c]['chi2_with_mass'] for k, o, c in (('mass_from_brightness', 'open', 'closed_mass_prior'), ('mass_free', 'open_free_mass', 'closed_free_mass'))}
    G['open_path_excluded'] = {'claim': 2, 'pass': bool(min(e.values()) >= 9), 'needed_for': 'E2', 'value': dict(best_open_minus_closed=e, open_paths=[[x['speed_at_infinity_m_s'], x['chi2']] for x in F['open']]), 'rule': 'the best open path (any speed at infinity from zero up, both sides in depth) fits worse than the best closed orbit by 9 or more in chi2 with the mass term, under both mass assumptions. This test is not passed today, and this keeps claim 2 at E1'}
    return G


def verdict(R):
    if any(k not in R for k in KEYS):
        raise ValueError('results without ' + ', '.join(k for k in KEYS if k not in R))
    G = gates(R)
    h, o, S, cb = R['hst2020'], R['orbit'], R['orbit_summary'], R['controls2023']
    ok = {n: all(g['pass'] for g in G.values() if g['claim'] == n and 'needed_for' not in g) for n in (1, 2)}
    shown = G['open_path_excluded']['pass'] and ok[1] and ok[2]
    sep = {'Hubble 1 Jun 2020': dict(arcsec=h['sep'], position_angle_deg=h['PA'], projected_km=h['sep'] * o['km_per_arcsec'])}
    for k, r in (('CFHT 2016', R['cfht2016']['epoch']), ('CFHT 16 Apr 2023', R['cfht2023']['epoch'])):
        sep[k] = dict(arcsec=(r['E']**2 + r['N']**2)**.5, E=r['E'], N=r['N'], frames=r['frames'])
    m = S['mass_prior']
    return dict(object='2015 GD59', revision='bundle_p2_v3 (revision 4), remediation after referee report ASTRA_R2',
                comoving_secondary_found=ok[1], permanent_binding_shown=shown,
                claims=[
                    {'number': 1, 'claim': 'A second source moves with 2015 GD59 in Hubble images of 2020 and CFHT images of 2016 and 2023, and its place relative to the primary changes along a curved path.', 'class': CLASS[1] if ok[1] else 'not claimed',
                     'evidence': 'E2: seen with two telescopes and in three seasons, control fields and artificial pairs under the same search rule, reserved data, simulated straight passages, a blind check inside the project. No confirmation from outside.',
                     'why_A_and_not_S': 'One pair does not change the census of wide pairs or the measured completeness of the survey, and the widths of the other known pairs are listed as orbital sizes, not as projected distances. S would need a uniform comparison that this file does not have.'},
                    {'number': 2, 'claim': 'The two bodies are bound to each other for a long time.', 'class': CLASS[2] if ok[1] and ok[2] else 'not claimed',
                     'evidence': 'E1: closed orbits inside the Hill radius fit, and chance meetings this slow are very rare under the stated assumptions. An open path with gravity fits almost as well, so the positions alone do not show that the orbit is closed.',
                     'what_would_raise_it': 'Positions in two more seasons that rule out open paths under both mass priors, or an outside confirmation of the binding itself.'}],
                separations=sep, speed_at_infinity_limit_m_s=o['sensitivity'][0]['speed_limit_m_s'], the_same_with_the_mass_left_free_m_s=o['speed_limit_free_mass_m_s'],
                meaning_of_the_speed_limit='Largest speed at infinity of an open two-body path that the positions allow (chi2 up by 9, mass from the brightness). It is a number of this model. It is not a measured present speed and not a limit on it.',
                semimajor_axis_km_if_closed={'percentiles': m['percentiles'], 'mass_from_brightness': m['a_km'], 'flat_log_mass': S['flat_log_mass']['a_km']}, flux_ratio_F606W=[h['F606W']['ratio'], h['F606W']['err']],
                limits=['An open path is not excluded. "Bound" is an inference.',
                        'The mass comes from the brightness (albedo 0.15 and 1 g/cm3 assumed, one sigma a factor 1.8).',
                        'The upper end of the semimajor axis comes from the rule that the far point stays inside the Hill radius.',
                        'The target was known when the uniform rule was written. Only the 2015 and 2016 search areas were fixed before those images were opened, in an internal file without an outside time stamp.',
                        'In 2023 the empty-field test gives %d of %d; the limit is 3. Among the fields with as many frames as the target it gives %d of %d (%.1f per cent), which would not pass a limit of 1 per cent.' % (cb['promoted_as_strong_all']['count'], cb['fields'], cb['same_depth_as_target']['all']['count'], cb['same_depth_as_target']['all']['of'], 100 * cb['same_depth_as_target']['all']['count'] / cb['same_depth_as_target']['all']['of']),
                        'The control fields overlap and share the same exposures, so their counts are not independent and give no calibrated false-alarm rate.',
                        'The 100,000-year test includes only the Sun. One or two borderline orbits in 200 change their fate with rounding alone.',
                        'CFHT 2015 and DECam 2018 are too shallow, are reported separately and count for nothing here.',
                        'No earlier public report was found in a bounded search on 24 December 2026. The teams of Hubble program 15648 and CFHT program 23AP34 may know the pair without having published it.',
                        'No rank among known wide pairs is claimed.'],
                gates=G)
