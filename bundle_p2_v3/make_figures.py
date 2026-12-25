"""Figures from results.json and maps.npz. Usage: python make_figures.py [--out DIR] [--fig DIR]"""
import argparse, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gd59.env
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from scipy.ndimage import map_coordinates, gaussian_filter

HERE = os.path.dirname(os.path.abspath(__file__))
BLUE, ORANGE, AQUA, INK, SOFT, GRID = '#257de0', '#f47230', '#00a383', '#191919', '#666666', '#e4e4e4'
STYLE = {'font.family': 'DejaVu Sans', 'font.size': 11, 'axes.edgecolor': '#bbbbbb', 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.titlecolor': INK, 'figure.facecolor': 'white', 'axes.titlesize': 11.5, 'axes.titlelocation': 'left', 'legend.frameon': False}
SAVE = dict(dpi=110, metadata={'Software': None})


def bare(a):
    for q in ('top', 'right'):
        a.spines[q].set_visible(False)


def stamps(R, M, p):
    h, a, b = R['hst2020'], R['cfht2016'], R['cfht2023']
    g = np.arange(-5, 5.001, .04)
    E, N = np.meshgrid(g, g)
    d = np.linalg.solve(M['hst_cd'], np.array([E.ravel(), N.ravel()]))

    def hub(k):
        m = np.nan_to_num(M[k].astype(float))
        m = m - np.median(m)
        return gaussian_filter(map_coordinates(m, [d[1] + 100, d[0] + 100], order=1, cval=0.).reshape(E.shape), 1.2)
    f, A = plt.subplots(2, 4, figsize=(16.4, 8.3))
    s = a['search'], b['search']
    q = M['sky_2023'].astype(float) - np.median(M['sky_2023'])
    here = map_coordinates(q, [[(b['epoch']['N'] + 6) / .1], [(b['epoch']['E'] + 6) / .1]], order=1)[0]
    P = [('CFHT 2016, 10 nights, follows the target', M['z_2016'], a['epoch'], 'search S/N %.1f, next peak %.1f, %d frames\nflux ratio %.2f \u00b1 %.2f, %d frames' % (s[0]['sn'], s[0]['next_sn'], s[0]['frames'], a['epoch']['ratio'], a['epoch']['err'], a['epoch']['frames'])),
         ('Hubble, 1 Jun 2020, follows the target', hub('hst_target'), h, 'stack S/N %.1f, %d frames\nF606W ratio %.2f \u00b1 %.2f, %d frames' % (h['sn']['target'], len(h['frames']), h['F606W']['ratio'], h['F606W']['err'], h['F606W']['frames'])),
         ('CFHT, 16 Apr 2023, follows the target', M['z_2023'], b['epoch'], 'search S/N %.1f, next peak %.1f, %d frames\nflux ratio %.2f \u00b1 %.2f, %d frames' % (s[1]['sn'], s[1]['next_sn'], s[1]['frames'], b['epoch']['ratio'], b['epoch']['err'], b['epoch']['frames'])), None,
         ('CFHT, same sky on other nights', M['static_2016'], a['epoch'], 'light here %.3f \u00b1 %.3f of the primary' % tuple(a['static_light_other_nights'])),
         ('Hubble, follows the sky', hub('hst_sky'), h, 'S/N here %.1f' % h['sn']['sky']), ('CFHT 2023, follows the sky', q, b['epoch'], 'stars left in, target removed\nS/N here %.1f' % here),
         ('Hubble, follows the detector', hub('hst_detector'), h, 'S/N here %.1f' % h['sn']['detector'])]
    for x, q in zip(A.ravel(), P):
        if q is None:
            x.axis('off')
            x.text(0, .98, 'How to read the numbers', fontsize=12.5, weight='bold', va='top')
            x.text(0, .87, 'Orange circle: fitted companion place in that\nseason, 0.6 arcsec radius. In 2023 the highest\npoint of the search map lies %.1f arcsec from it.\nBlue cross: 2015 GD59.\n\nCFHT S/N: one map per season, scaled by its\nown noise, target light removed. The flux ratio\n(filter gri) comes after the cosmic-ray check,\nwhich leaves out one frame in 2023.\nSky map of 2023: bright stars make their\nsurroundings negative.\nOther nights: light divided by the flux error of\nthe 2016 stack, not by the noise of that map.\n\nHubble S/N: aperture sum in the stack, both\nfilters, target not removed. The pictures are\nresampled and smoothed. The F606W ratio comes\nfrom single frames without cosmic rays there.\n\nDarker is brighter. North up, east left.' % np.hypot(s[1]['E'] - b['epoch']['E'], s[1]['N'] - b['epoch']['N']), fontsize=10, color=INK, va='top', linespacing=1.25)
            continue
        t, m, r, l = q
        hst = 'Hubble' in t
        i = x.imshow(m * (100 if hst else 1), origin='lower', extent=[-5.02, 5.02, -5.02, 5.02] if hst else [-6.05, 6.05, -6.05, 6.05], cmap='gray_r', vmin=-.15 if hst else -2, vmax=1.2 if hst else 7)
        x.set_xlim(5, -5)
        x.set_ylim(-5, 5)
        x.add_patch(plt.Circle((r['E'], r['N']), .6, fill=False, color=ORANGE, lw=2))
        x.plot(0, 0, '+', color=BLUE, ms=12, mew=2)
        x.set_title(t)
        x.set_xticks([4, 2, 0, -2, -4])
        x.set_yticks([-4, -2, 0, 2, 4])
        x.text(4.8, -4.8, l, fontsize=9, bbox=dict(fc='white', ec='none', alpha=.88, pad=2))
        c = f.colorbar(i, ax=x, fraction=.046, pad=.03)
        c.ax.tick_params(labelsize=8.5)
        c.outline.set_visible(False)
        c.set_label('smoothed light, per cent of target per pixel' if hst else 'light over the flux error of the 2016 stack' if 'other nights' in t else 'S/N of a point source', fontsize=9, color=SOFT)
    for x in A[1]:
        x.set_xlabel('east offset, arcsec')
    for x in A[:, 0]:
        x.set_ylabel('north offset, arcsec')
    f.suptitle('A faint source moves with 2015 GD59 (top). Stacks that follow the sky or the detector lose it or smear it (bottom)', x=.012, ha='left', fontsize=14.5, weight='bold')
    f.tight_layout(rect=(0, 0, 1, .97), h_pad=1.6, w_pad=.8)
    f.savefig(p, **SAVE)
    plt.close(f)


NAMES = {'2016 Feb and Mar': 'Feb and Mar 2016', '2016 Apr and May': 'Apr and May 2016', '2016 May to Jul': 'May to Jul 2016', 'Hubble 2020': '1 Jun 2020, Hubble', 'CFHT 2023': '16 Apr 2023'}


def points(a, R, small=False):
    C = np.array(R['orbit']['C'])
    for i, r in enumerate(R['orbit']['rows']):
        w, v = np.linalg.eigh(C[2 * i:2 * i + 2, 2 * i:2 * i + 2])
        a.add_patch(Ellipse((r['E'], r['N']), *(2 * np.sqrt(w)), angle=float(np.degrees(np.arctan2(v[1, 0], v[0, 0]))), fc=ORANGE, alpha=.25, ec=ORANGE, lw=1.2, zorder=5))
        a.plot(r['E'], r['N'], 'o', color=ORANGE, ms=8 if small else 7, mec='white', mew=1.2, zorder=6)


def orbit(R, M, p):
    f, a = plt.subplots(figsize=(10.6, 9.4))
    F, t = R['orbit']['families'], M['track_mjd']
    seen = R['orbit']['rows'][4]['mjd_utc']                  # the 2023 position is a point of every path: thick and thin part meet there
    if not (t == seen).any():
        raise ValueError('the paths have no point at the 2023 position')
    k, late = (t > 57410) & (t <= seen), t >= seen
    for x, y in np.moveaxis(M['tracks_mass_prior'], 2, 0):
        a.plot(x[k], y[k], color=BLUE, lw=.8, alpha=.25)
        a.plot(x[late], y[late], color=BLUE, lw=.7, alpha=.13)
    for n, c, l, s in (('best_closed', BLUE, None, '-'), ('open_1', AQUA, None, '-'), ('line', INK, None, (0, (5, 3)))):
        x, y = M['track_' + n]
        a.plot(x[k], y[k], color=c, lw=2.2, ls=s, zorder=4)
        a.plot(x[late], y[late], color=c, lw=1.3, ls=s, alpha=.7, zorder=4)
    b = R['frozen_rule_2016']['frozen_rule_static_sky_removed']['box']
    a.add_patch(plt.Rectangle((b[0], b[2]), b[1] - b[0], b[3] - b[2], fill=False, ec=SOFT, lw=1.4, ls=':'))
    a.text(-3.62, b[2] - .1, 'dotted: area fixed before\nthe 2016 images were\nopened (internal file, no\noutside time stamp)', color=INK, fontsize=9.5, ha='left', va='top')
    points(a, R)
    a.text(-2.42, -1.18, '1 Jun 2020, Hubble', ha='left', fontsize=10.5, bbox=dict(fc='white', ec='none', alpha=.8, pad=1))
    a.text(-.72, -2.5, '16 Apr 2023, CFHT', ha='left', fontsize=10.5, bbox=dict(fc='white', ec='none', alpha=.8, pad=1))
    a.text(-3.42, .68, '2016, CFHT', ha='left', fontsize=10.5, bbox=dict(fc='white', ec='none', alpha=.8, pad=1))
    a.plot(0, 0, '+', color=INK, ms=16, mew=2.2, zorder=7)
    a.text(-.14, .14, '2015 GD59', fontsize=11)
    q = [F['closed_mass_prior']['chi2'], F['open'][1]['chi2'], F['line_free']['chi2']]
    H = [plt.Line2D([], [], color=BLUE, lw=2.2), plt.Line2D([], [], color=AQUA, lw=2.2), plt.Line2D([], [], color=INK, lw=2.2, ls=(0, (5, 3))), plt.Line2D([], [], color=BLUE, lw=.9, alpha=.45), plt.Line2D([], [], color=ORANGE, marker='o', ls='', ms=8)]
    a.legend(H, ['best closed orbit, chi2 %.1f (7 numbers fitted)' % q[0], 'open path, 1 m/s at infinity, chi2 %.1f (6)' % q[1], 'straight line without gravity, chi2 %.1f (6)' % q[2], '25 closed orbits allowed by the data (mass from brightness)', 'measured places, one sigma along each axis'], loc='upper left', fontsize=10, borderaxespad=.4)
    s = R['orbit']['km_per_arcsec']
    a.plot([-2.9, -2.9 - 1e5 / s], [-4.75, -4.75], color=INK, lw=2.5)
    a.text(-2.9 - .5e5 / s, -4.63, '100,000 km at the target', ha='center', fontsize=10)
    a.text(1.75, -4.82, 'thin part of each line: from 16 Apr 2023\nto 30 Jun 2028. All dates in UTC', fontsize=10, color=INK, va='bottom')
    a.set_xlim(4.6, -6.4)
    a.set_ylim(-5.1, 5.6)
    a.set_aspect('equal')
    a.grid(color=GRID, lw=.7)
    a.set_axisbelow(True)
    a.set_xlabel('east offset from the primary, arcsec')
    a.set_ylabel('north offset, arcsec')
    a.set_title('Closed orbits and slow open paths fit the positions.\nA straight line does not', fontsize=14, weight='bold')
    z = a.inset_axes([.665, .655, .325, .325])
    for x, y in np.moveaxis(M['tracks_mass_prior'], 2, 0):
        z.plot(x[k], y[k], color=BLUE, lw=.8, alpha=.22)
    for n, c, s_ in (('best_closed', BLUE, '-'), ('open_1', AQUA, '-'), ('line', INK, (0, (5, 3)))):
        z.plot(*M['track_' + n][:, k], color=c, lw=2, ls=s_)
    points(z, R, True)
    for r, (dx, dy, ha) in zip(R['orbit']['rows'], ((.05, .20, 'right'), (.17, -.03, 'right'), (-.15, .06, 'left'))):
        z.text(r['E'] + dx, r['N'] + dy, NAMES[r['name']].replace(' 2016', ''), ha=ha, fontsize=9.5, zorder=8, bbox=dict(fc='white', ec='none', alpha=.75, pad=.6))
    z.set_xlim(-2.5, -3.62)
    z.set_ylim(.18, 1.22)
    z.set_aspect('equal')
    z.set_title('2016, enlarged', fontsize=10.5)
    z.tick_params(labelsize=8.5)
    z.grid(color=GRID, lw=.6)
    f.tight_layout()
    f.savefig(p, **SAVE)
    plt.close(f)


def controls(R, M, p):
    f = plt.figure(figsize=(14.4, 10.2))
    G = f.add_gridspec(2, 1, height_ratios=[1.12, 1], hspace=.42, left=.055, right=.985, top=.875, bottom=.105)
    U, L = G[0].subgridspec(1, 2, wspace=.13), G[1].subgridspec(1, 4, wspace=.26)
    B = np.arange(1.5, 21.1, .5)
    for i, (y, l) in enumerate(((2016, 'CFHT 2016, 10 nights'), (2023, 'CFHT 16 Apr 2023, one night'))):
        a = f.add_subplot(U[i])
        c, T, e = R[f'controls{y}'], M[f'null_sn_{y}'], M[f'null_eligible_{y}']
        a.hist([T[e], T[~e]], bins=B, stacked=True, color=[BLUE, '#a9c8ee'], ec='white', lw=1, label=['eligible: 90 per cent of the ring or more can be searched', 'not eligible: less can be searched'])
        s = c['target_sn']
        a.axvline(s, color=ORANGE, lw=2.5)
        a.text(s + .25, .97, 'companion of 2015 GD59\nS/N %.1f, static light %.2f' % (s, c['target_static_max']), transform=a.get_xaxis_transform(), fontsize=10.5, va='top')
        u, v = c['promoted_as_strong_all'], c['promoted_as_strong_eligible']
        a.set_title('%s: empty fields that pass\nas strong as the companion: %d of %d, or %d of %d eligible ones' % (l, u['count'], u['of'], v['count'], v['of']))
        if y == 2023:
            h, n = [q for q in c['high_fields'] if q['promoted']], [q for q in c['high_fields'] if not q['promoted']]
            a.annotate('Triangles: %d fields as strong as the companion.\nIn %d a bright star pulled the center of the\nartificial primary off by %.0f to %.0f px, so the\nprimary itself shows up as a second source.\n%d has two peaks of similar height\n(S/N %.1f and %.1f) and does not pass' % (len(h + n), len(h), min(q['centre_error_px'] for q in h), max(q['centre_error_px'] for q in h), len(n), n[0]['sn'], n[0]['next_sn']), (8.2, 15), fontsize=9.5)
            a.plot([q['sn'] for q in h + n], [4.5] * len(h + n), 'v', color=INK, ms=7, mec='white', mew=.8)
        a.legend(loc='upper right', fontsize=9.5, bbox_to_anchor=(1.005, .80), handlelength=1.4)
        a.set_xlabel('strongest peak from 1.2 to 5 arcsec, S/N')
        a.set_ylabel('empty fields')
        a.grid(axis='y', color=GRID, lw=.7)
        a.set_axisbelow(True)
        a.set_xlim(1.5, 21)
        bare(a)
    w = float(np.ceil(max(np.abs(M[f'pair_error_{y}']).max() for y in (2016, 2023)) + .3))
    for i, y in enumerate((2016, 2023)):
        d = M[f'pair_error_{y}']
        k = np.hypot(*d.T) < .35
        for j, (r, t) in enumerate(((1., 'close view'), (w, 'full view'))):
            a = f.add_subplot(L[2 * i + j])
            g = (np.abs(d) < r).all(1)
            a.plot(d[k, 0], d[k, 1], 'o', color=BLUE, ms=5 if j == 0 else 3.5, mec='white', mew=.6 if j == 0 else .3, alpha=.85)
            a.plot(d[~k & g, 0], d[~k & g, 1], 'x', color=ORANGE, ms=6.5, mew=1.7)
            a.add_patch(plt.Circle((0, 0), .35, fill=False, color=SOFT, lw=1.2, ls=':'))
            if j == 1 and not g.all():
                raise ValueError('a planted pair lies outside the full view')
            a.set_title('%d, %d planted pairs\n%s: %s' % (y, len(d), t, '%d located, %d of %d misses' % (k.sum(), (~k & g).sum(), (~k).sum()) if j == 0 else 'all %d misses shown' % (~k).sum()), fontsize=10.5)
            q = [r, r / 2, 0, -r / 2, -r] if j == 0 else [6, 3, 0, -3, -6]
            a.set_xticks(q)
            a.set_yticks(q)
            a.set_xlim(r, -r)
            a.set_ylim(-r, r)
            a.set_aspect('equal')
            a.grid(color=GRID, lw=.7)
            a.set_axisbelow(True)
            a.set_xlabel('east, arcsec')
            if i + j == 0:
                a.set_ylabel('north, arcsec')
            bare(a)
    f.legend([plt.Line2D([], [], color=BLUE, marker='o', ls='', ms=7), plt.Line2D([], [], color=ORANGE, marker='x', ls='', ms=7, mew=1.7), plt.Line2D([], [], color=SOFT, ls=':')], ['strongest peak within 0.35 arcsec of the true place (located)', 'miss: the strongest peak lies elsewhere', '0.35 arcsec'], loc='lower left', ncol=3, fontsize=10.5, bbox_to_anchor=(.045, .012), columnspacing=2.4)
    f.text(.055, .468, 'Place found by the search minus true place. Located does not yet mean promoted: %d of 300 pairs in 2016 and %d of 300 in 2023 are both' % tuple(R[f'controls{y}']['pairs']['recovered_and_promoted_all'] for y in (2016, 2023)), fontsize=11.5)
    f.suptitle('The same search rule for the target, for empty fields and for planted pairs', x=.012, y=.985, ha='left', fontsize=14.5, weight='bold')
    f.savefig(p, **SAVE)
    plt.close(f)


def later(R, M, p):
    f, A = plt.subplots(2, 2, figsize=(12.6, 13.0), sharex=True, sharey=True)
    S = R['orbit_summary']
    P = {(i, j): (M['late_' + k][j], M['late_open_flat' if i else 'late_open'][j]) for i, k in enumerate(('mass_prior', 'flat_log_mass')) for j in (0, 1)}
    r = float(np.ceil(max([7.] + [np.abs(z).max() for q in P.values() for z in q]) + .2))          # wide enough for every point
    for i, (k, l) in enumerate((('mass_prior', 'mass from the brightness'), ('flat_log_mass', 'mass left free'))):
        for j, y in enumerate((2027, 2028)):
            a = A[i, j]
            c, o = P[i, j]
            a.plot(*o, 's', color=AQUA, ms=3.2, mew=0, alpha=.45)
            a.plot(*c, 'o', color=BLUE, ms=3.2, mew=0, alpha=.45)
            a.plot(0, 0, '+', color=INK, ms=14, mew=2)
            a.add_patch(plt.Circle((0, 0), 7, fill=False, color=SOFT, lw=1.2, ls=':'))
            q, u = S[k]['later'][f'{y} May 1']['separation'], S['open_paths' + ('_flat_log_mass' if i else '')]['later'][f'{y} May 1']['separation']
            a.set_title('1 May %d, %s\nseparation %.1f to %.1f arcsec if closed, %.1f to %.1f if open (95 per cent)' % (y, l, q[0], q[4], u[0], u[4]))
            a.set_xlim(r, -r)
            a.set_ylim(-r, r)
            a.set_xticks([8, 4, 0, -4, -8])
            a.set_yticks([-8, -4, 0, 4, 8])
            a.set_aspect('equal')
            a.grid(color=GRID, lw=.7)
            a.set_axisbelow(True)
            bare(a)
    for a in A[1]:
        a.set_xlabel('east offset, arcsec')
    for a in A[:, 0]:
        a.set_ylabel('north offset, arcsec')
    f.suptitle('Where the companion can be in 2027 and 2028. One image cannot decide, because the clouds overlap', x=.012, ha='left', fontsize=14, weight='bold')
    n = M['late_mass_prior'].shape[2]
    f.legend([plt.Line2D([], [], color=BLUE, marker='o', ls='', ms=7), plt.Line2D([], [], color=AQUA, marker='s', ls='', ms=7), plt.Line2D([], [], color=SOFT, ls=':')], ['closed orbits', 'open paths', '7 arcsec from the target, smallest field to cover'], loc='upper left', ncol=3, fontsize=11, bbox_to_anchor=(.005, .966), columnspacing=2.2)
    f.text(.012, .008, '{:,} drawn solutions of each kind in every panel, all inside the frame. 0h UTC. North up, east left'.format(n), fontsize=10, color=SOFT)
    f.tight_layout(rect=(0, .018, 1, .945), h_pad=1.5)
    f.savefig(p, **SAVE)
    plt.close(f)


FILES = {'fig1_stacks_and_controls.png': stamps, 'fig2_relative_path.png': orbit, 'fig3_matched_controls.png': controls, 'fig4_places_2027_2028.png': later}


def main(out, fig):
    os.makedirs(fig, exist_ok=True)
    plt.rcParams.update(matplotlib.rcParamsDefault)
    matplotlib.use('Agg')
    plt.rcParams.update(STYLE)
    with open(os.path.join(out, 'results.json'), encoding='utf8') as f:
        R = json.load(f)
    with np.load(os.path.join(out, 'maps.npz')) as z:
        M = {k: z[k] for k in z.files}
    for n, g in FILES.items():
        g(R, M, os.path.join(fig, n))


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('--out', default=os.path.join(HERE, 'outputs'))
    a.add_argument('--fig', default=os.path.join(HERE, 'figures'))
    a = a.parse_args()
    main(a.out, a.fig)
