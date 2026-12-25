# A faint source that moves with 2015 GD59

Revision 4 (`bundle_p2_v3`), 24 December 2026, after the referee report ASTRA_R2. Every number below comes from `outputs/results.json`, `VERDICT.json` or a named file in `receipts/`. Numbers measured by the referee are marked as such.

## The two claims

1. **A · E2 · [OBJ]** A second source moves with 2015 GD59 in Hubble images of 2020 and CFHT images of 2016 and 2023, and its place relative to the primary changes along a curved path.
2. **A · E1 · [OBJ]** The two bodies are bound to each other for a long time.

Why the grades differ: E2 covers what was measured (a second source, its motion with the target, its curved path). E1 covers the step from there to a lasting orbit. A statement that needs both has the lower grade. One pair does not change the census of wide pairs or the measured completeness of the survey, and the widths of the other known pairs are listed as orbital sizes, not as projected distances. S would need a uniform comparison that this file does not have.

2015 GD59 is a cold classical object. JPL orbit solution 2 gives a = 44.654 au, e = 0.0899, i = 3.197 degrees at JD 2461200.5. Johnston's Archive gives 44.592 au, 0.091 and 3.20 degrees without an epoch. JPL is used for the places and vectors, Johnston for the Hill radius (`receipts/provenance/orbit_elements.json`).

## What was seen

| Epoch | Data | East, arcsec | North, arcsec | Flux ratio | S/N |
|---|---|---|---|---|---|
| 4 Feb to 7 Jul 2016 | CFHT MegaCam, 10 frames of 300 s on 10 nights | -3.13 | +0.66 | 0.172 +- 0.024 (gri) | search 7.1, next peak 3.5 |
| 1 Jun 2020 | Hubble WFC3/UVIS, visit idy62f, 8 frames | -2.22 | -1.01 | 0.157 +- 0.019 (F606W), 0.179 +- 0.026 (F814W) | stack 11.5 |
| 16 Apr 2023 | CFHT MegaCam, 26 frames of 298 s in 5.6 hours | -0.49 | -1.91 | 0.156 +- 0.026 (gri) | search 6.2, next peak 2.4 |

The S/N values are not of one kind. "Search" is the height of the peak in a CFHT map that was scaled by its own scatter. "Stack" is an aperture sum in the Hubble stack. The flux ratios are measured after the cosmic-ray check.

![Stacks that follow the target, the sky and the detector](figures/fig1_stacks_and_controls.png)

### Hubble, 1 June 2020

The search used no starting place. Of the six strongest peaks from 0.6 to 3.6 arcsec, one passes the rule: S/N 11.5 in the stack that follows the target, 2.2 in the one that follows the sky, 5.4 in the one that follows the detector. The target moved 29 px against the stars but only about 6 px on the detector, so some signal stays in the detector stack. The source is in all 6 frames without a cosmic ray at its place (S/N 3.9, 4.2, 6.2, 2.7, 4.4, 4.9). Artificial companions in the raw frames give a position error of 0.007 and 0.006 arcsec (145 of 150 found). The fit uses 0.02 arcsec.

The companion is 0.14 +- 0.20 mag redder than the target in F606W - F814W. This is no measured color difference.

### CFHT, 2016

The search areas for **2015 and 2016** were written down before the images of these two years were opened. For 2016: east -4.73 to -1.54, north 0.00 to 1.50 arcsec, 6.4 per cent of the search ring. The strongest peak of the whole ring lies inside it (S/N 7.2 by the rule of that day, 7.1 by the present rule). The proof for the order is our own file time (2026-12-24T13:28:52Z) and hash. No outside party stamped it. The areas came from early Hubble and 2023 positions and a weak 2018 peak. They are the central 95 per cent of an early orbit fit in east and in north, each by itself, widened by 0.2 arcsec. They are not a calibrated 95 per cent region. The result for 2015 is under "Years that are too shallow".

- Light at the same sky places on other nights: -0.007 +- 0.010 of the target (41 cutouts).
- Each night left out in turn, before the search and before the cosmic-ray check: the source is found and promoted in all 10 cases, and the flux in the night left out is positive every time (together S/N 7.2). The ten searches share nine of ten nights with each other, so they are not ten independent proofs.

### CFHT, 16 April 2023

The target moved 14.8 arcsec in 5.6 hours. A source that moves with it gains 52.8 in chi2, a source fixed on the sky 1.0. If the source may drift against the target, the fit gains 3.5 more for two more numbers, with a drift of -0.10 +- 0.03 and +0.03 +- 0.05 arcsec per hour. The target moves at 2.63. These two errors come from the shape of the peak and are too small for a test. The gain of 3.5 is the test.

- **Two halves of the night, divided before anything was measured.** The 26 raw frames were split in time. Each half got its own star alignment, static sky, PSF images and primary track. The first half alone finds and promotes the source (S/N 5.1, next peak 2.8). The second half has it as the strongest peak (S/N 4.9 against 2.4), but below 5, so it is **not** promoted. At the place given by the other half, the flux ratio is 0.19 +- 0.03 (first half, 9 frames usable there) and 0.27 +- 0.04 (second half, 12 frames). The second value contains the cosmic ray of frame 2869561p. Without that frame it is 0.18 +- 0.04. This is an internal repeat within one night, not a second observation.
- Frame 2869561p has a cosmic ray beside the source. It stays in the search and in every count of this section. It is left out of the position and the flux, where it differs from the others by 10.9 sigma. An S/N taken after that step is not used for any count.

## One search rule for the target and for the control fields

The rule is in `data/protocol_v2.json`. It is a dated, internal rule made after the fact: the target result under similar rules was known, and two trial passes had been thrown away before the fields that are kept were made. The rule: leave out map pixels with static light above 0.30 of the primary, frame by frame; clip at 3.5 sigma on both sides; mean; scale the map by its own scatter; search from 1.2 to 5 arcsec; promote a peak with S/N 5 or more and 1.5 times the next one. A field is eligible if 90 per cent of its ring can be searched. After promotion, a second rule for cosmic rays (4 sigma, near the peak) applies to the position and the flux only.

Each control field starts from the raw cutout. An artificial primary with the flux of 2015 GD59, made from a star of the same frame and with its own photon noise, is added before the sky is subtracted. Per season there are 300 such empty fields, and 300 more that also get an artificial companion. "Empty" means without an artificial companion. Real stars and galaxies stay in.

| 300 fields per season | CFHT 2016 | CFHT 2023 |
|---|---|---|
| Promoted, as strong as the target, all fields | 0 of 300 | 3 of 300 |
| The same, eligible fields only | 0 of 294 | 2 of 274 |
| The same, eligible, and with the extra condition that only the target of 2023 must meet | 0 of 208 | 0 of 172 |
| The same as line 1, only fields with as many frames as the target | 0 of 179 (10 frames) | 3 of 250 (26 frames) |
| As strong, promoted or not, all fields | 0 of 300 | 4 of 300 |
| The same as line 1, without the starlight mask | 0 of 300 | 3 of 300 |
| The same as line 1, only fields with centers 10 arcsec apart or more | 0 of 14 | 1 of 52 |
| The same as line 1, only fields with search zones that share no pixel | 0 of 3 | 1 of 17 |
| The same as line 1, only fields with no common pixel at all | 0 of 1 | 0 of 6 |
| Highest S/N of any empty field | 5.6 | 19.6 |
| Target: S/N, highest static light at its peak | 7.09, 0.122 of the primary | 6.19, 0.270 of the primary |
| Planted pairs **located** (strongest peak within 0.35 arcsec of the true place) | 283 of 300 (94 per cent) | 274 of 300 (91 per cent) |
| Planted pairs located **and promoted**, the full recovery | 226 of 300 (75 per cent) | 150 of 300 (50 per cent) |
| The same, and eligible | 226 of 300 (75 per cent) | 145 of 300 (48 per cent) |
| Position error of planted pairs per axis (median deviation; standard deviation) | 0.06; 0.08 arcsec | 0.07; 0.08 arcsec |

![The target against empty fields and artificial pairs](figures/fig3_matched_controls.png)

**What is the same and what is not.**

- *One condition is asked of the target only.* In 2023 the target must also have no frame with static light above 0.30 of the primary at its peak (it has 0.27). A control field can pass with more. So the target is judged more strictly, and the counts for the fields are on the high side. Line 3 of the table asks the same of the fields: 0 of 208 and 0 of 172. The test itself uses lines 1 and 2, with every high field kept.
- *Depth differs.* Fields lose frames when a PSF or the primary cannot be measured. The target has 10 frames in 2016 and 26 in 2023. The next table lists all depths.
- *Batch.* In 2023, 25 primaries are planted at once, and a whole batch loses the same frames. The 3 high fields lie in 3 different batches, all with 26 frames.
- *Located is not the same as recovered.* In 2023 only 150 of 300 planted pairs are found at the right place and also promoted. A pair like this one would be missed about half of the time.

| Season | Frames left | Empty fields | As strong as the target: all; eligible | Planted pairs | Located | Located and promoted |
|---|---|---|---|---|---|---|
| 2016 | 7 | 2 | 0; 0 of 2 | 3 | 2 | 1 |
| 2016 | 8 | 17 | 0; 0 of 16 | 24 | 22 | 13 |
| 2016 | 9 | 102 | 0; 0 of 99 | 97 | 88 | 69 |
| 2016 | 10 | 179 | 0; 0 of 177 | 176 | 171 | 143 |
| 2023 | 15 | 25 | 0; 0 of 20 | none |  |  |
| 2023 | 16 | none |  | 25 | 19 | 3 |
| 2023 | 22 | none |  | 25 | 22 | 15 |
| 2023 | 25 | 25 | 0; 0 of 23 | none |  |  |
| 2023 | 26 | 250 | 3; 2 of 231 | 250 | 233 | 132 |

**2023 passes exactly at the limit, and not at equal depth.** The count is 3 of 300, and the limit is 1 per cent. Among the 250 fields with 26 frames, like the target, it is 3 of 250, or 1.2 per cent. A test at equal depth with the same limit would fail. The planned test counts all fields, so its result stands, but it is a weak pass.

All 3 high fields (numbers 22, 177, 227, S/N 16.8, 19.1, 19.6) have the same cause. A bright star pulled the center of the artificial primary 5 to 9 px away, so the primary itself appears as a second source with 0.7 to 0.9 of its own flux. In the fields weaker than the companion the center is off by 0.1 px (largest 5.0). One more field (number 155) has two peaks of S/N 16.6 and 16.1 and is not promoted. The companion of 2015 GD59 has a ratio of 0.16, so it is not this effect. All these fields stay in the count.

Does it matter that 25 primaries are planted at once? Each of the four fields was made again with its primary alone:

| Field | Among 25 planted at once: S/N, center off by | Planted alone: S/N, next peak, center off by | Promoted alone |
|---|---|---|---|
| 22 | 16.8, 5.3 px | 17.0, 3.2, 5.3 px | yes |
| 155 | 16.6, 20.6 px | 3.2, 3.1, 0.2 px | no |
| 177 | 19.1, 8.9 px | 19.8, 2.0, 8.8 px | yes |
| 227 | 19.6, 6.5 px | 20.2, 2.2, 6.5 px | yes |

The three high fields stay high. Field 155 becomes a normal empty field: its primary had been mixed up with a neighbor.

**No false-alarm rate is claimed.** Revision 3 said that 14 and 52 fields share no pixels. That was wrong: their centers are 10 arcsec apart, but a search zone has a radius of 46 px (8.6 arcsec). Only 3 fields of 2016 and 17 of 2023 have search zones without a common pixel, and only 1 and 6 share no pixel at all when the noise squares are included. Even these use the same exposures, PSF stars and static model. If all 300 fields were independent, the counts would mean true rates below 1.0 per cent (2016) and 2.6 per cent (2023) at 95 per cent confidence, and for the eligible fields 1.01 and 2.28. They are not independent, so these are numbers of an ideal case and the true limits are wider by an unknown amount. For the 17 fields of 2023 with separate search zones the same formula gives 25 per cent. The limit of 1 per cent is a working limit for a count. It is not a confidence level.

No control repeats the whole chain from the choice of the survey to the third season. The steps are listed in `receipts/survey/selection_history.json`.

Field stars, measured at the same offset as the companion, show 0.000 (2016, 77 stars) and 0.008 (2023, 27 stars). The largest single values are 0.53 and 0.10, from neighbors of single stars.

## The frame of 11 March 2016

Two damaged detector columns (396 and 397) of frame 1909513p lie about 7 px from the companion place, one at value 0 and one far above the sky. Revision 2 did not mask them. Since revision 3 every damaged column of every frame is masked. The rule uses only the pixels of the frame, but it was added after the target result was known.

- The first position of 2016 moved from -3.39, +0.64 (revision 2) to -3.04, +0.79 arcsec. That is 0.38 arcsec.
- Not all of this comes from the mask. The referee masked the two columns in the code of revision 2 and got a shift of 0.35 arcsec. In the present code the columns matter much less (0.016 arcsec), because the present stack resists extreme pixels by itself. The rest comes from other weights and another way to measure the place.
- Astrometry is not the cause. Against Gaia DR3 stars the scale of all frames is right to 0.4 per cent and the rotation to 0.13 degrees, which moves a 3.2 arcsec offset by 0.012 arcsec at most. The target itself lies 0.17 arcsec from the JPL place in that frame, like in the others.
- Without the frame the result is the same (table of cases below).

## Positions and errors

| Epoch | MJD (UTC) | Frames | East, arcsec | North, arcsec | Error east | Error north | Residual to the closed orbit |
|---|---|---|---|---|---|---|---|
| CFHT, Feb and Mar 2016 | 57432.3319 | 3 | -3.040 | +0.787 | 0.145 | 0.175 | +0.034, +0.057 |
| CFHT, Apr and May 2016 | 57493.6138 | 3 | -3.086 | +0.642 | 0.131 | 0.147 | +0.036, -0.039 |
| CFHT, May to Jul 2016 | 57550.2832 | 4 | -3.171 | +0.609 | 0.132 | 0.116 | -0.066, -0.014 |
| Hubble, 1 Jun 2020 | 59001.5693 | 8 | -2.223 | -1.012 | 0.020 | 0.020 | -0.000, +0.000 |
| CFHT, 16 Apr 2023 | 60050.4211 | 25 | -0.489 | -1.906 | 0.066 | 0.069 | +0.002, -0.003 |

The errors come from artificial pairs that were about as clear as the real one: 120 pairs of 2016 with S/N 3 or more in all three groups, and 150 pairs of 2023 with S/N 5 or more and a fitted place within 0.6 arcsec of the true one. Of the 155 pairs of 2023 with S/N 5 or more, 5 lay farther away and are left out. The errors are mean squares about the true place, so mean offsets and correlations of these chosen pairs are in. They do not describe pairs that the search misses. Three terms are added: 0.012 arcsec for scale and rotation, 0.02 arcsec for Hubble, and one common term for color. If the two bodies differ in color, air refraction shifts the companion along the direction of the zenith. One sigma of 0.25 mag gives 0.041 arcsec at an airmass of 1.4, and all CFHT positions move together. The full matrix, in thousandths of a square arcsecond (`orbit/C` in `outputs/results.json` holds all digits):

| 1e-3 arcsec2 | Feb/Mar 16 E | Feb/Mar 16 N | Apr/May 16 E | Apr/May 16 N | May/Jul 16 E | May/Jul 16 N | Hubble E | Hubble N | 2023 E | 2023 N |
|---|---|---|---|---|---|---|---|---|---|---|
| Feb/Mar 16 E | 20.96 |  |  |  |  |  |  |  |  |  |
| Feb/Mar 16 N | 5.49 | 30.53 |  |  |  |  |  |  |  |  |
| Apr/May 16 E | 0.54 | -0.28 | 17.08 |  |  |  |  |  |  |  |
| Apr/May 16 N | 1.93 | 4.85 | 2.54 | 21.64 |  |  |  |  |  |  |
| May/Jul 16 E | -0.26 | 2.26 | -0.04 | 1.78 | 17.54 |  |  |  |  |  |
| May/Jul 16 N | 2.30 | 2.07 | -1.29 | 0.93 | 3.76 | 13.50 |  |  |  |  |
| Hubble E | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.40 |  |  |  |
| Hubble N | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.40 |  |  |
| 2023 E | -0.01 | -0.25 | -0.00 | -0.24 | -0.25 | -0.27 | 0.00 | 0.00 | 4.33 |  |
| 2023 N | 0.03 | 0.61 | 0.01 | 0.60 | 0.61 | 0.66 | 0.00 | 0.00 | -0.47 | 4.79 |

Times are in UTC and close to the middle of each exposure. Against start plus half the length from the archive, the stored times are early by 0.06 to 1.02 s in 2016, by up to 0.89 s in 2015, and agree within 0.001 s in 2023. One second moves the target by less than 0.001 arcsec, and not the companion against it. Vectors come from JPL Horizons at the matching TDB with light time removed. TDB is taken as UTC plus the leap seconds of the date (`gd59/times.py`), good to 2 ms. Revision 3 used one second too much for the 2015 frames; that row was asked again. It is not part of the fit. The table of all exposures is `receipts/provenance/times_and_places.json`.

## The path

| Model | chi2 for 10 numbers | Numbers fitted |
|---|---|---|
| Closed orbit inside the Hill radius, mass from brightness | 0.6 | 7 |
| Closed orbit inside the Hill radius, mass free | 0.5 | 7 |
| Straight line in three dimensions, with parallax | 41.4 | 6 |
| The same, in the tide of the Sun | 40.7 | 6 |
| Straight line at the distance of the target | 149.8 | 4 |
| Constant spatial vector, depth free | 171.2 | 3 |
| Constant spatial vector in the plane of the sky | 1493.8 | 2 |
| Constant angular offset | 1525.3 | 2 |

All fits are optimized from many starts, not read off a chain. For the closed orbit with the mass from the brightness, the mass adds 0.02 that is not in this table.

Open paths with gravity, 6 numbers fitted at each speed:

| Speed at infinity, m/s | Mass from brightness: chi2 of the positions | The same with the mass term | Mass free: chi2 |
|---|---|---|---|
| closed orbit | 0.61 | 0.63 | 0.47 |
| 0 (parabola) | 1.18 | 1.46 | 1.11 |
| 1 | 2.92 | 3.44 | 2.85 |
| 1.5 | 5.06 | 5.11 | 5.04 |
| 2 | 8.40 | 8.46 | 8.36 |
| 2.5 | 13.66 | 14.09 | 13.36 |
| 3 | 21.41 | 22.44 | 20.69 |
| 5 | 53.20 | 85.69 | 53.20 |

Revision 3 gave 85.0 at 5 m/s with the mass from the brightness. It had missed a better solution at the upper edge of the mass range. Now every solution is also used as a start for the other mass rule, for the neighboring speeds and for the other side in depth, until nothing improves. Only that one value changed. With the speed at infinity as a free number, both mass rules end at the parabola, so the lowest open path is the parabola itself.

![Measured places and the paths that fit](figures/fig2_relative_path.png)

The ellipses show one standard error along each of their axes. Such an ellipse holds about 39 per cent of a normal error in two dimensions. All dates in the figure are UTC.

**The straight line fails.** Simulated straight passages, with errors drawn from the real artificial pairs, never reach the measured chi2 (0 of 400) or the measured difference (0 of 400). Simulated closed orbits give a chi2 as high as ours in 363 of 400.

**A closed orbit and a slow open path both fit.** The best closed orbit has chi2 0.6, a parabola 1.2, an open path with 1 m/s at infinity 2.9. These differences are too small to decide.

**What the speed limit means.** For open paths, chi2 has risen by 9 at about 2.12 m/s **at infinity** (two bodies, mass from the brightness) and at about 2.13 m/s with the mass left free. The rise of 9 is a working limit. No confidence level was calibrated for it. A parabola has chi2 1.1 against 0.5 for a closed orbit if the mass is free. With the positions of revision 2 the same code gives 2.56 m/s, the number of that report. This is the speed the companion would have far away from the target, before it fell in. It is not a measurement of the present speed and not a limit on it. The path with 2 m/s at infinity, for example, had 2.19 m/s in 2020.

| Case | Straight line | Closed orbit | Difference | Parabola | Open, 1 m/s | Speed at infinity where chi2 has risen by 9, m/s |
|---|---|---|---|---|---|---|
| as used here | 41.4 | 0.6 | 40.8 | 1.2 | 2.9 | 2.12 |
| errors from the core of the artificial pairs only | 53.7 | 1.2 | 52.5 | 2.4 | 5.9 | 1.47 |
| 2023 errors doubled | 18.5 | 0.6 | 17.9 | 1.2 | 2.8 | 2.29 |
| 2016 errors doubled | 17.8 | 0.2 | 17.6 | 0.4 | 0.9 | 3.09 |
| without frame 1909513p (first group from two frames, errors times 1.25) | 39.4 | 0.6 | 38.7 | 1.1 | 2.6 | 2.24 |
| 2023 position of the search stage (one cosmic ray not removed) | 69.7 | 0.6 | 69.1 | 1.6 | 3.7 | 1.89 |
| color difference five times larger (1.25 mag) | 12.7 | 0.5 | 12.2 | 1.3 | 2.9 | 2.13 |
| positions and errors of revision 2 (damaged columns not masked) | 59.5 | 8.1 | 51.4 | 7.3 | 5.7 | 2.56 |

The difference between line and closed orbit stays above 16 with doubled errors, but falls to 12.2 if the color term is made five times larger. Hubble rules out such a color difference (measured 0.14 +- 0.20 mag). The curve needs the 2023 position: without it a straight line fits (chi2 0.6). Without any one of the 2016 groups the line still fails (chi2 34 or more).

### If the orbit is closed

| Quantity, **if the orbit is closed** | Mass from brightness: median (95 per cent) | Mass free: median (95 per cent) |
|---|---|---|
| Semimajor axis, km | 106,000 (83,000 to 194,000) | 130,000 (87,000 to 207,000) |
| Eccentricity | 0.35 (0.07 to 0.68) | 0.74 (0.15 to 0.94) |
| Period, years | 27 (15 to 72) | 15 (12 to 58) |
| Mass of the pair, 1e18 kg | 0.96 (0.46 to 2.76) | 4.67 (0.54 to 18.60) |
| Semimajor axis over Hill radius | 0.32 (0.22 to 0.62) | 0.22 (0.19 to 0.53) |
| Present speed (2020) if closed, m/s | 0.69 (0.58 to 0.92) | 0.63 (0.50 to 1.22) |
| Escape speed there, m/s | 1.05 (0.84 to 1.47) | 1.74 (0.88 to 2.77) |
| Share of retrograde solutions (ecliptic) | 0.86 | 0.80 |

"Mass from brightness" means 7.5e17 kg within a factor of 1.8 (H = 7.3, albedo 0.15, density 1 g/cm3, all assumed). The far point must stay inside the Hill radius, which sets the upper end of the orbit size. These are ranges of allowed orbits. No orbit is measured.

**Hill radius, from the mass alone.** Before any orbit fit, the distance on the sky in 2020 (84,000 km) over the Hill radius has a median of 0.28 and a 97.5th percentile of 0.4048. For the largest distance of 2016 (112,000 km) it is 0.54. Revision 2 gave 0.338, but that value came after the orbit fit had already used the Hill radius. It was circular.

**Do such orbits last?** From each family 200 closed orbits were drawn evenly from the chains and followed for 100,000 years in the tide of the Sun.

| Step | Mass from brightness: left / came close / survive | Of these wide orbits: survive | Mass free: left / came close / survive | Of these wide orbits: survive |
|---|---|---|---|---|
| 1 year | 5 / 14 / **181** | 38 of 54 | 4 / 1 / **195** | 12 of 16 |
| 0.5 years | 4 / 15 / **181** | 38 of 54 | 4 / 0 / **196** | 12 of 16 |
| 0.25 years | 5 / 13 / **182** | 39 of 54 | 4 / 0 / **196** | 12 of 16 |
| 1 year, start changed by 1 part in 10^12 | 6 / 12 / **182** | 39 of 54 | 4 / 0 / **196** | 12 of 16 |

"Left" means farther than 1.5 Hill radii. "Came close" means that the closest point of the orbit at that moment lies below 500 km, seen at one of the looks. It is not a watched collision. "Wide" means a far point beyond half the Hill radius at the start. The orbits are looked at in the same years for every step size (years 1, 11, 21 and so on).

- **The counts of revision 3 (181 and 181) are withdrawn.** Its two-body step could stop before the equation of motion was solved. In the case found by the referee, one step without any tide turned the energy from -2.770e-07 to +8.502e-07 km2/s2 and ended 1,047 km from the right place. The referee counted 16 and 806 bad steps in the two families.
- **The new step cannot do this.** The solution is always held inside a bracket, and every step must keep its energy to 1 part in 10^12, or it is divided, or the run stops. Over 304 million steps the largest change was 1.4e-13 of the energy, and no step had to be divided. On the case of the referee the energy changes by 8.7e-14, and the end lies 1.7e-9 km from an independent integration. This case is now a fixed part of `verify_offline.py`, together with 40,000 random orbits.
- **The counts are now 181 to 182 of 200 (mass from the brightness) and 195 to 196 of 200 (mass free).** The referee found 182 and 196 with other code. One or two orbits sit on the edge: their fate changes with the step, and even if the start is changed by 1 part in 10^12. 197 and 199 orbits have the same outcome at all three steps. So no single count is exact.

Every start state and every outcome is in `outputs/survival.csv`. The 200 orbits are columns of a chain, not 200 independent measurements, so the shares are not probabilities. The test leaves out planets, passing bodies, collisions and friction, and 100,000 years is short against the age of the belt. It shows that most of the fitted orbits are not torn apart at once. It does not show that the pair is old.

### Could it be a chance meeting?

| Alternative | Expected number in the whole Hubble search | Main assumption |
|---|---|---|
| Unrelated body on an open path, slower than about 2.1 m/s at infinity | 3.6e-9 | 50 bodies per cubic au, velocity spread 100 m/s per axis, 205 targets |
| Unrelated body caught for a time | at most about 3.4e-11 | no friction, so the density in place and velocity cannot rise |
| A pair that came apart recently | 4.6e-6 | one per target in 4.5 billion years, visible for 100 years |
| Unrelated body in the search zone at any speed | 1.3e-3 | same density |

The density is chosen high. CFEPS (arXiv 1108.4836) counts 8,000 main classical objects to Hg 8. Continued to the brightness of the companion with a steep slope of 1.2, this gives about 290,000; the table uses 1,000,000 in 20,000 cubic au. The velocity spread is chosen low. If the spread were only 10 m/s, one chance meeting would need 1.4e7 such bodies per cubic au. The grid of 16 cases is in `outputs/results.json` (`chance/grid`); its highest value is 3.6e-3, for 50,000 bodies per cubic au and 10 m/s.

These are expected numbers under assumptions. The densities, the spread of velocities near zero and the clock of the break-ups are assumed, not measured. They are not the odds that the pair is bound. They cannot count bodies with a common origin that drift together more slowly than assumed, or a fragment that left recently. They play no part in the grade of claim 1. This is why claim 2 stays at E1.

## Next images

| Date | Family | East: median (95 per cent) | North: median (95 per cent) | Separation | Spread east, north, correlation |
|---|---|---|---|---|---|
| 1 May 2027 | closed, mass from brightness | +1.89 (-0.74 to +2.30) | -1.63 (-2.79 to +1.46) | 2.5 (0.9 to 3.5) | 0.71, 1.17, -0.78 |
| 1 May 2027 | closed, mass free | +1.23 (-3.21 to +2.25) | -0.69 (-2.79 to +2.05) | 2.2 (0.5 to 3.9) | 1.75, 1.52, -0.89 |
| 1 May 2027 | open, mass from brightness | +2.59 (+2.01 to +3.54) | -2.56 (-3.37 to -0.13) | 3.7 (2.8 to 4.4) | 0.39, 0.84, +0.36 |
| 1 May 2027 | open, mass free | +2.58 (+1.98 to +3.64) | -2.54 (-3.37 to +1.40) | 3.7 (2.8 to 4.5) | 0.43, 1.29, +0.19 |
| 1 May 2028 | closed, mass from brightness | +2.25 (-1.72 to +2.87) | -1.23 (-2.89 to +1.88) | 2.7 (0.9 to 4.0) | 1.19, 1.42, -0.81 |
| 1 May 2028 | closed, mass free | -0.51 (-3.90 to +2.78) | +0.24 (-2.87 to +2.17) | 2.2 (0.7 to 4.3) | 2.13, 1.47, -0.84 |
| 1 May 2028 | open, mass from brightness | +3.37 (+2.66 to +4.61) | -2.69 (-3.70 to +0.40) | 4.4 (3.3 to 5.3) | 0.51, 1.06, +0.26 |
| 1 May 2028 | open, mass free | +3.35 (+2.58 to +4.71) | -2.66 (-3.70 to +2.27) | 4.4 (3.3 to 5.5) | 0.56, 1.60, +0.08 |

![Allowed places in 2027 and 2028](figures/fig4_places_2027_2028.png)

The medians of east and north do not form one orbit; use the samples `late_*` in `outputs/maps.npz`, where the same column belongs to the same orbit in both years.

**An illustration, not a forecast of success.** With 0.05 arcsec errors, 68 per cent of the open paths lie outside the places of 6,000 sampled closed orbits in 2027, and 78 per cent with 2028 added (mass from brightness; 69 and 81 per cent with the mass free). The closed test points come from the same sample as the comparison. A full new fit was not simulated. So even two seasons may not decide.

**Which tracks can a search see?** Zone from 0.5 to 7 arcsec around the target:

| Family | Tracks | Closer than 0.5 arcsec in 2027; 2028 | Beyond 7 arcsec in 2027; 2028 | Farthest track, arcsec, 2027; 2028 | Inside the zone in both years |
|---|---|---|---|---|---|
| closed, mass from brightness | 159,680 | 343; 179 | 0; 0 | 4.2; 4.8 | 99.67 per cent |
| closed, mass free | 159,680 | 3,341; 2,176 | 44; 109 | 7.2; 8.4 | 96.48 per cent |
| open, mass from brightness | 159,680 | 0; 0 | 0; 26 | 6.5; 8.1 | 99.98 per cent |
| open, mass free | 159,680 | 0; 0 | 423; 1,065 | 10.4; 12.9 | 99.33 per cent |

### Rule for the next test, fixed here

One image cannot refute the pair, and one image cannot prove it.

**Observations.** Two nights in spring 2027 and two nights in spring 2028, the two nights of a season at most 10 days apart. Follow the target or use short exposures. Cover at least 7 arcsec in every direction.

**When a season counts.** Artificial companions are added to the raw frames of both nights at the measured flux ratio of 0.16, at all angles, from 0.5 to 7 arcsec. The same detection rule and the same link between the two nights are used for them and for the target. Recovery is counted in cells of 1 arcsec by 45 degrees, not as one mean value. The cells that hold at least 1 per cent of the tracks of any family are 20 in 2027 and 25 in 2028. A season counts only if at least 90 per cent of the companions are recovered on both nights in **every** one of these cells. Recovery at a ratio of 0.10 is reported too, in case the companion has faded.

**Joint coverage.** For each of the four families, take the recovery in the cell of 2027 times the recovery in the cell of 2028 for every track, zero outside the zone, and average over the tracks. This is stricter than needed, because a real companion would have to be missed twice. A double miss counts only if this joint coverage is at least 90 per cent in all four families. The zone alone allows at most 99.67, 96.48, 99.98, 99.33 per cent, in the order of the table.

| What happens | What it means |
|---|---|
| Found on both nights of a season, and the two places agree | Detection. Its positions go into the new fit. A detection alone does not show that the orbit lasts |
| Found on none of the four nights, both seasons count, joint coverage 90 per cent or more | **Claim 1 is refuted** as a lasting association that can be detected. The images of 2016 to 2023 remain and need another explanation |
| The source of 2016 to 2023 turns out to be fixed on the sky | **Claim 1 is refuted** |
| Found on one night only, or two places that do not agree | Inconclusive |
| Not found in one season, the other season missing or not counting | Inconclusive |
| Not found, but one of the cells is below 90 per cent, or the joint coverage is below 90 per cent | Inconclusive |
| A star on the place, or the companion closer than 0.5 or beyond 7 arcsec, or fainter than the tested ratio | Inconclusive |
| Found in one counting season, missed in the other | Inconclusive. Report both; look for a change in brightness |

**Closed or open.** Old and new positions are fitted together with one full error matrix. chi2 of a family is its lowest value, plus the mass term (log mass against 7.5e17 kg, 0.25 dex) under the first mass rule and without it under the second. Closed orbits have their far point inside the Hill radius at perihelion. Open paths have any speed at infinity from zero up as a free number, the parabola included, on both sides in depth, with starts passed between the mass rules. Let D be chi2 of the best open path minus chi2 of the best closed orbit. Today D is 0.84 and 0.64.

- D is 9 or more under **both** mass rules: open paths are rejected, and claim 2 can rise to E2.
- D is -9 or less under **both** mass rules: closed orbits are rejected, and claim 2 falls.
- Anything else, also if the two rules disagree: the question stays open. Exactly 9 counts as reached.
- If even the better family has a chance below 0.1 per cent to fit so badly, the model is wrong and nothing is decided.

If the target of magnitude 24.2 (F606W, Porter and others 2024) is the primary alone, the companion has 26.2. If 24.2 is the sum of both, it has 26.4.

## Years that are too shallow

These data count for nothing in the claims or in the orbit fit.

- **CFHT 2015** (8 frames; 9 in the test of the fixed area): flux at the place given by the best closed orbit 0.122 +- 0.037 of the primary. The blind search gives S/N 2.9 against 2.7 for the next peak and promotes nothing. The rule that was written down before the images were opened covered 2015 and 2016. By its letter 2015 passes (S/N 3.4 inside the area), but the same area turned to other directions passes in 10 of 29 cases, so this proves nothing. For 2016 the same count is 0 of 29.
- **DECam 2018** (20 frames): 0.129 +- 0.059. The blind search promotes nothing.

## The search behind it

Program 15648 has 1,696 exposures under 205 names in the archive. Run 03 had searched 1,672 exposures of 202. A failed name match had dropped **2001 FL193, 2004 VA131 and 2004 VB131**. They were searched for revision 3 with the same code:

| Name | Target S/N | Motion against the sky, px | Result |
|---|---|---|---|
| 2004 VB131 | 84 | 21 | known close pair, no other source above S/N 5 |
| 2001 FL193 | 34 | 3.1 | moved too little for the rule (it needs 4 px), nothing passes |
| 2004 VA131 | 3.6 | 18 | target not found, nothing passes |

Only 2004 VB131 is a further clean null. 2001 FL193 moved too little and 2004 VA131 is too faint, so nothing can be excluded for them. The statement on the search does not change: four objects pass, and three of them are known pairs (2006 CH69, 2004 PW117, 2005 EO304). Of all 205 names, the target was found in 192, and the rule could be applied to 172. The Hubble rule alone is no proof: 11 of 804 false tracks also passed it.

| Flux ratio | Separation, arcsec | Artificial companions recovered |
|---|---|---|
| 0.00 to 0.06 | 1 to 2.5 | 4 of 143 |
| 0.00 to 0.06 | 2.5 to 4 | 2 of 119 |
| 0.00 to 0.06 | 4 to 6 | 4 of 133 |
| 0.06 to 0.10 | 1 to 2.5 | 10 of 39 |
| 0.06 to 0.10 | 2.5 to 4 | 19 of 52 |
| 0.06 to 0.10 | 4 to 6 | 10 of 43 |
| 0.10 to 0.18 | 1 to 2.5 | 14 of 49 |
| 0.10 to 0.18 | 2.5 to 4 | 33 of 48 |
| 0.10 to 0.18 | 4 to 6 | 25 of 44 |
| 0.18 to 0.30 | 1 to 2.5 | 24 of 32 |
| 0.18 to 0.30 | 2.5 to 4 | 19 of 29 |
| 0.18 to 0.30 | 4 to 6 | 20 of 31 |
| 0.30 to 0.50 | 1 to 2.5 | 48 of 59 |
| 0.30 to 0.50 | 2.5 to 4 | 41 of 51 |
| 0.30 to 0.50 | 4 to 6 | 25 of 34 |
| 0.50 to 1.00 | 1 to 2.5 | 58 of 71 |
| 0.50 to 1.00 | 2.5 to 4 | 43 of 54 |
| 0.50 to 1.00 | 4 to 6 | 39 of 60 |

The companion (ratio 0.16, 2.44 arcsec) falls in the bin with 14 of 49. Closer to it, from 2.2 to 2.7 arcsec and ratios 0.12 to 0.21, 7 of 13 were recovered. So similar pairs can still hide in these data. One object is not enough to correct the number of wide pairs in the survey, and no such correction is claimed.

## Comparison with known pairs

Johnston's Archive, combined list, edition of 22 December 2026: 223 rows of type TNO. All 5 entries of Pluto (Charon, Nix, Hydra, Kerberos and Styx) are left out here, because this is a system around a double planet. Hydra is listed at 64,738 km and Kerberos at 57,783 km. That leaves 218 rows, 189 of them with a number for the separation. The largest numbers are 2001 QW322 (103,500 km), (525462) 2005 EO304 (69,700 km), (612687) 2003 UN284 (54,000 km), 2015 QL14 (52,000 km).

The column is "sep. (km)", and the page does not define it. For pairs with a solved orbit it is an orbital size. Our number, 84,000 km, is a distance on the sky at one date. In 2016 it was up to 112,000 km, in 2023 68,000 km. The two kinds of numbers cannot be put in one order, so **no rank is claimed**. 2015 GD59 belongs in the group of very wide pairs if the orbit is closed. The frozen table is `receipts/priority/johnston_2026-12-22.json`. Later on 24 December the referee found a page dated 24 December 2026 with the same 223 rows. The comparison here uses the page of 22 December.

## Is it new?

**No earlier public report was found, in a bounded search on 24 December 2026.** This is not proof that none exists. The last round ran at 20:21 UTC (`receipts/priority/search_v0_2026-12-24.json`); older rounds are in `receipts/from_revision_2/`.

- Read, without a companion of 2015 GD59: Johnston's Archive (page of 22 December 2026), the JPL satellite list, the Minor Planet Center page, the CBET index, the data page of the SSOLS survey, and searches by name in arXiv, Zenodo, DataCite and OpenAlex. The SkyDex repository was searched in an earlier round.
- Porter and others 2024 (arXiv 2406.02808, the Hubble team) list 2015 GD59 without calling it a binary. Their row holds a weak fit of a second source at 0.6 px. That is not this source, which is 62 px away. Their widest pair, 2005 EO304, is at 43 px.

Gaps that stay open:

- Benecchi, Grundy and Parker 2026 (Icarus 457, 117165) is behind a paywall. Only the abstract could be read.
- Grundy's list of binaries: the page answers 404. The last archived copy that works is of 21 November 2025, so 13 months are not covered.
- NASA ADS answers 401 to a search without an account.
- Meeting abstracts were covered only through indexes.
- The teams of Hubble program 15648 and CFHT program 23AP34 may know the pair without having published it.

## Limits

- An open path is not excluded. "Bound" is an inference.
- The mass comes from the brightness (albedo 0.15 and 1 g/cm3 assumed, one sigma a factor 1.8).
- The upper end of the semimajor axis comes from the rule that the far point stays inside the Hill radius.
- The target was known when the uniform rule was written. Only the 2015 and 2016 search areas were fixed before those images were opened, in an internal file without an outside time stamp.
- In 2023 the empty-field test gives 3 of 300; the limit is 3. Among the fields with as many frames as the target it gives 3 of 250 (1.2 per cent), which would not pass a limit of 1 per cent.
- The control fields overlap and share the same exposures, so their counts are not independent and give no calibrated false-alarm rate.
- The 100,000-year test includes only the Sun. One or two borderline orbits in 200 change their fate with rounding alone.
- CFHT 2015 and DECam 2018 are too shallow, are reported separately and count for nothing here.
- No earlier public report was found in a bounded search on 24 December 2026. The teams of Hubble program 15648 and CFHT program 23AP34 may know the pair without having published it.
- No rank among known wide pairs is claimed.

## All tests

**Claim 1**

| Test | Result | Rule |
|---|---|---|
| hubble moves with target | pass | searched without a starting place: one source only, S/N above 7 in the stack that follows the target and 1.5 times its S/N in the stacks that follow the sky and the detector |
| hubble every clean frame | pass | S/N above 2 in every frame without a cosmic ray at the place, 5 frames or more |
| hubble both filters | pass | S/N above 3.5 in each filter |
| cfht2016 strongest in frozen box | pass | promoted by the uniform rule (strongest peak from 1.2 to 5 arcsec, S/N 5 or more, 1.5 times the next one), inside the area fixed before the images were opened |
| cfht2016 no background source | pass | light on other nights at the same sky places below 3 sigma or 20 per cent of the companion |
| cfht2016 empty fields | pass | same search and promotion for target and fields: at most 1 per cent of all 300 empty fields, and at most 1 per cent of the eligible ones, are promoted with an S/N as high as the target, and the target is eligible and promoted itself. A working limit for counts, not a confidence level |
| cfht2023 strongest | pass | promoted by the uniform rule, and no frame with static light above 0.30 of the primary at the peak. The second half of this test is asked of the target only |
| cfht2023 empty fields | pass | same search and promotion for target and fields: at most 1 per cent of all 300 empty fields, and at most 1 per cent of the eligible ones, are promoted with an S/N as high as the target, and the target is eligible and promoted itself. A working limit for counts, not a confidence level |
| cfht2023 moves with target | pass | a free motion relative to the target improves the fit by less than 11.8 in chi2 (3 sigma, 2 numbers), and a source fixed on the sky fits worse by more than 25 |
| reserved data | pass | place found without the reserved data, flux then read in them: 2016 night by night, all promoted and all positive, together above 5 sigma; 2023 raw frames divided into two halves before any step, each half above 3 sigma at the place given by the other half, the second half also without its cosmic-ray frame |
| planted pairs located | pass | artificial pairs added to the raw frames: the strongest peak lies within 0.35 arcsec of the true place in 80 per cent or more, all fields counted. This tests the place only; fewer pairs are also promoted |
| star controls | pass | flux at the companion offset from field stars below 20 per cent of the companion |
| same flux ratio | pass | F606W 2020, CFHT 2016 and CFHT 2023 agree (chi2 below 9.2 for 2 degrees of freedom) |
| unrelated neighbour rejected | pass | a body that passes in a straight line (three dimensions, parallax included, 6 numbers) fits worse than a closed orbit (7 numbers) by more than 16 in chi2, and none of 400 simulated straight passages gives such a difference or such a chi2 |

**Claim 2**

| Test | Result | Rule |
|---|---|---|
| bound orbit fits | pass | a closed orbit with its far point inside the Hill radius (tested for both mass rules): chi2 below 11.3 for 3 degrees of freedom |
| inside hill sphere | pass | projected distance over the Hill radius, from the mass prior alone and before any orbit fit: 97.5th percentile below 1 in 2020 and in 2016 |
| slow passage by chance | pass | expected number in the whole search of unrelated bodies this slow at infinity, of bodies caught for a time, and of pairs that came apart recently: each below 1 in 10,000 under the stated assumptions |
| most closed orbits last 100000 years | pass | more than half of the chosen closed orbits stay in place for 100,000 years in the tide of the Sun, under both mass priors and with steps of 1, 0.5 and 0.25 years, and every two-body step keeps its energy to 1 part in 10^12 |
| open path excluded | not passed | the best open path (any speed at infinity from zero up, both sides in depth) fits worse than the best closed orbit by 9 or more in chi2 with the mass term, under both mass assumptions. This test is not passed today, and this keeps claim 2 at E1 |

## Data

Hubble: MAST, program 15648, visit idy62f. CFHT MegaCam: CADC, programs 15AP05, 16AP05 and 23AP34. DECam: NOIRLab Astro Data Archive, program 2018A-0177. Stars: Gaia DR3. Places and vectors: JPL Horizons. All data are public. One CFHT frame of 2017 that revision 2 carried without using it was left out to save space; its table entry is `receipts/provenance/cfht2017_meta.json`. Data courtesy of the observing teams, NASA/ESA/STScI, CFHT, CADC, NSF NOIRLab, ESA/Gaia/DPAC and JPL.
