"""Error matrix of the ten numbers in the orbit fit, from artificial pairs that went through the whole reduction, plus three terms that the artificial pairs cannot show"""
import numpy as np
from .pipe import mad
from .target import colour_shift

MIN_SN = 3.                 # artificial pairs are used if every 2016 group has at least this S/N (the target: 3.2, 5.8, 4.1)
MIN_SN_2023 = 5.            # the target: 6.3
HST = .02                   # arcsec per axis; the artificial companions give about 0.006, the rest covers distortion, charge transfer and photocentre
FRAME = .012                # arcsec per axis and epoch: scale and rotation of the CFHT cutouts, largest value of the Gaia check
COLOUR = .25                # mag, one sigma of the F606W - F814W difference of the two bodies (measured 0.14 +- 0.20)
PIVOTS = .5888, .8029       # um, F606W and F814W


def tables(pairs16, pairs23):
    A = np.array([[v - t for b in f['bins'] for v, t in zip(b[:2], f['truth'][1:])] + [b[3] for b in f['bins']] for f in pairs16 if not f['lost'] and f['fit'] and all(f['bins'])])
    k = (A[:, 6:] >= MIN_SN).all(1)
    B = np.array([[f['fit']['E'] - f['truth'][1], f['fit']['N'] - f['truth'][2], f['fit']['sn']] for f in pairs23 if not f['lost'] and f['fit']])
    j = (B[:, 2] >= MIN_SN_2023) & (np.hypot(B[:, 0], B[:, 1]) < .6)
    return A[k, :6], B[j, :2], dict(fitted_2016=len(A), strong_enough_2016=int(k.sum()), fitted_2023=len(B), strong_enough_2023=int((B[:, 2] >= MIN_SN_2023).sum()), of_these_beyond_0p6_arcsec=int(((B[:, 2] >= MIN_SN_2023) & ~j).sum()))


def matrix(pairs16, pairs23, refr, core=False):
    """refr: list of four (east, north) mean refraction directions times tan z, 2016 groups then 2023"""
    A, B, chosen = tables(pairs16, pairs23)
    slope = COLOUR * np.log(10) / 2.5 / np.log(PIVOTS[1] / PIVOTS[0])
    shift = colour_shift(slope)                       # arcsec towards the zenith at tan z = 1, one sigma
    C = np.zeros((10, 10))
    if core:                                          # sensitivity: widths of the core (median absolute deviation) with the same correlations
        f = lambda q: np.corrcoef(q.T) * np.outer(*[[mad(x) for x in q.T]] * 2)
    else:
        f = lambda q: q.T @ q / len(q)                # about the true place, no mean subtracted: mean offsets and correlations of the chosen pairs stay in
    C[:6, :6], C[8:, 8:] = f(A), f(B)
    C[6, 6] = C[7, 7] = HST**2
    i = [0, 1, 2, 3, 4, 5, 8, 9]
    C[i, i] += FRAME**2
    g = np.zeros(10)
    g[i] = shift * np.array(refr).ravel()
    C += np.outer(g, g)                               # the same colour acts on all CFHT epochs together
    return C, dict(choice=chosen, pairs_2016=len(A), pairs_2023=len(B), shift_towards_zenith_arcsec=float(shift), colour_vector=g.tolist(), sigma=np.sqrt(np.diag(C)).tolist(), beyond_half_arcsec=int((abs(A) > .5).any(1).sum()))
