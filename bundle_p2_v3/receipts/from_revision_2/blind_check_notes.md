# Red team notes, 2015 GD59 (independent analysis, 24 Dec 2026)

Offsets are candidate minus TNO, arcsec, E and N. Ratio is candidate flux over TNO flux.

| Epoch | E | N | error (E, N) | ratio | S/N |
|---|---|---|---|---|---|
| 2015 CFHT R (10 frames) | -3.12 | +0.93 | 0.10, 0.10 | 0.135 +- 0.031 | 4.1 |
| 2016 CFHT (9 of 11 frames) | -3.13 | +0.64 | 0.06, 0.06 | 0.161 +- 0.027 | 6.6 |
| 2018 DECam (20 frames) | -2.98 | +0.09 | 0.16, 0.14 | 0.204 +- 0.045 | 3.9 |
| 2020 HST (F606W, F814W) | -2.22 | -1.02 | 0.015, 0.015 | 0.193 +- 0.027, 0.155 +- 0.026 | 13 |
| 2023 CFHT (26 of 27 frames) | -0.53 | -1.87 | 0.07, 0.075 | 0.135 +- 0.025 | 5.1 to 5.4 |

## Method
- HST (hst2.py to hst4.py): PSF photometry on a common offset grid, clipped mean, in TNO, sky and detector frames.
- CFHT 2016 (cf3.py to cf5.py): statics re-registered on stars, kernel matched, subtracted, stacked on the measured TNO place.
- CFHT 2023 (cf6.py to cf9.py): A = sky from the other time group; B = sky subtracted only under detected sources.
- DECam 2018 (dec1.py): each night is the sky reference for the other. CFHT 2015 (cf15.py): no sky reference, bright sources masked.
- Errors from 250 injections at empty places (pos.py). Path and orbit fits: dyn.py, dyn2.py, dyn3.py. Rates: rate23.py, final.py.
- An extra 0.03 arcsec per axis was added to every ground position in the fits.

## Limits
- The curvature (bound versus straight path) needs both the HST and the 2023 position. Without either one, a straight path with parallax fits.
- 2015 has no static sky reference and its S/N falls to 2.6 when some single frames are dropped.
- The 2015 and 2018 peaks are not significant blind; they count only because they fall at the place the other epochs predict.
- 2023 is mostly carried by the first 11 frames; the other groups alone are about 2 sigma or less.
- Mass, period and orbit size are not measured.

## Traps
- 2016 static cutouts are off by up to 7 px in their header positions; s027, s034 and s039 do not cover the TNO place.
- 1909513p is rotated 180 degrees relative to the others and has 1.4 arcsec seeing; 1925985p has the TNO on a bright star.
- HST: the TNO is 4 px from "nom"; frame 1 has a cosmic ray on the candidate and frame 8 has one 2 to 3 px away.
- HST: a galaxy at (+3.6, -1.7) and a fainter source at (-2.5, +0.9), fixed on the sky, give false peaks in the TNO stack.
- 2023 frame 2869561p has a hot event at the candidate (7 sigma), rejected.
- One 2023 fit run was moved to the background by the tool after 120 s; it was stopped and rerun in the foreground.
