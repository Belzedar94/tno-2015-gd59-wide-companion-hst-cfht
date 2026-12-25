"""What else could put a slow body beside the target: unrelated bodies on open paths, bodies caught for a time, and pairs that came apart recently. Expected numbers in the whole Hubble search, under stated assumptions; they are not odds"""
import numpy as np
from scipy.optimize import brentq
from .orbit import GN, AU, YR, MASS0, Arc

TARGETS = 205                      # objects of programme 15648 that were searched (202 in run 03 and the 3 added in revision 3)
RADIUS_ARCSEC = 6.
KM_PER_ARCSEC = 43700.             # at 60 au, farther than the targets, so that the zone is too large rather than too small
HALF_DEPTH_KM = 1e6
DENSITY = 50.                      # bodies as large as the companion per cubic au: 1,000,000 in 20,000 cubic au. CFEPS (8,000 main classical bodies to Hg 8, Petit et al. 2011) continued to H 9.3 with a steep slope of 1.2 gives about 290,000
SIGMA = 100.                       # m/s per axis, spread of velocities. 200 m/s for an inclination spread of 2.6 deg or an eccentricity spread of 0.05
GRID_DENSITY, GRID_SIGMA = (50., 500., 5000., 50000.), (10., 30., 100., 300.)


def volume_integral(f, L=HALF_DEPTH_KM, rmin=0., rmax=None, n=400):
    """integral of f(r) over the cylinder of the search (6 arcsec, both ways in depth), in km3"""
    A = RADIUS_ARCSEC * KM_PER_ARCSEC
    x, w = np.polynomial.legendre.leggauss(n)
    p, wp = (x + 1) / 2 * A, w / 2 * A
    u, wu = (x + 1) / 2, w / 2
    d, wd = L * u**2, wu * 2 * L * u                          # closer spacing near the target
    r = np.hypot(p[:, None], d[None])
    g = f(r) * (r > rmin) * (True if rmax is None else r < rmax)
    return float(2 * 2 * np.pi * (wp[:, None] * p[:, None] * wd[None] * g).sum())


def numbers(vmax, density=DENSITY, sigma=SIGMA, mass=MASS0):
    """open: bodies from infinity with a speed at infinity below vmax (m/s), pulled together by the target (phase-space density constant along paths).
    caught: upper limit for bodies that are closed for a time inside the Hill radius; without friction their phase-space density cannot exceed that of the bodies around (Liouville)"""
    f0 = density / AU**3 / ((2 * np.pi)**1.5 * (sigma * 1e-3)**3)
    v2 = lambda r: 2 * GN * mass / r
    vm = vmax * 1e-3
    a = volume_integral(lambda r: 4 / 3 * np.pi * ((vm**2 + v2(r))**1.5 - v2(r)**1.5))
    b = volume_integral(lambda r: 4 / 3 * np.pi * v2(r)**1.5, rmax=float(Arc.hill(mass)))
    return f0 * a * TARGETS, f0 * b * TARGETS


def table(vmax):
    a, b = numbers(vmax)
    n0 = volume_integral(lambda r: np.ones_like(r)) * DENSITY / AU**3 * TARGETS
    heavy = numbers(vmax, mass=MASS0 * 10**.5)
    grid = [dict(density_per_au3=d, sigma_m_s=s, open=numbers(vmax, d, s)[0], caught=numbers(vmax, d, s)[1]) for d in GRID_DENSITY for s in GRID_SIGMA]
    even = {str(int(s)): DENSITY / sum(numbers(vmax, DENSITY, s)) for s in GRID_SIGMA}
    return dict(speed_at_infinity_below_m_s=vmax, open=a, caught_for_a_time=b, together=a + b, any_speed=n0, together_with_2_sigma_heavier_mass=sum(heavy), grid=grid, density_per_au3_for_one_expected=even,
                came_apart=dict(per_target_and_life=1., visible_years=100., life_years=4.5e9, expected=TARGETS * 100. / 4.5e9),
                assumed=dict(targets=TARGETS, radius_arcsec=RADIUS_ARCSEC, km_per_arcsec=KM_PER_ARCSEC, half_depth_km=HALF_DEPTH_KM, density_per_au3=DENSITY, sigma_m_s_per_axis=SIGMA, mass_kg=MASS0))
