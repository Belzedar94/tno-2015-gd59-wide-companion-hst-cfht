A · E2 · [OBJ]

# ASTRA_R1 independent referee report on 2015 GD59

**Decision on bundle P2, revision 2, 24 December 2026. Hold for correction.** I recover a faint, widely separated source moving with 2015 GD59. It follows the target through the HST dithers and both filters. The strongest peaks in two independent CFHT seasons occur near the proposed offsets, with a coherent change in position angle and compatible flux. I would spend telescope time on this object. I would withhold the discovery certificate.

The grade on line 1 covers the measured second source, its association on the sky and the changing relative arc. A long-lived bound binary is a compelling interpretation, still **E1** as an assertion about the sign and persistence of the orbital energy. The data also admit gravitational flybys. Priority is open. If the required claim is the conjunction of first discovery, permanent binding and a reference extreme, use the weaker evidential grade. There is no independent external validation.

Three findings alone block certification.

1. With the manifest recomputed, the full verifier accepted an unreadable map, a false duplicate verdict and a substituted report together. It also accepted a changed astrometric coordinate in a separate run.
2. At the 2023 map peak the maximum static light is 0.3013700 of the primary. The target fails the strict cut used to qualify clean null peaks. A second test with the same processing for target and controls supports the source. It cannot retroactively validate the published control.
3. The 2.6 m/s figure limits speed at infinity in a particular calculation. The archive data do not measure an upper bound of that value on current speed. The single-image falsification rule and the inference of permanent binding both exceed the tests.

I read the bundle README, REPORT, RED_TEAM_AUDIT, root VERDICT, the project Discovery Classification Scale v1.0 and the pre-release forensics playbook. I separated evidence identity, reproduction, controls, physical rivals, priority and release language. I knew the proposed result. This was an independent reduction inside the project, without blinding or new observations. All copies, code, downloads, logs and trial outputs were confined to the requested disposable workspace. The persistent record is this report. Times in the archive checks are UTC unless a different scale is stated. Offsets are east and north in arcsec, position angles east of north.

## 1. Integrity and adversarial replay

I enumerated every relative path, rejected duplicate manifest names, calculated SHA-256 from the files and compared the full tree. All 76 distinct payload files matched, with no extras apart from the manifest. The manifest digest was `980dd42a265e9975c9bc9bb82b2d800857029f28d0a4d7cb9b537f221df2186c`. This pins what I examined. A self-supplied digest cannot establish the date of authorship.

Two complete copies had separate empty temporary directories, processes and Matplotlib caches on one Windows host. I ran `python -B -W error::RuntimeWarning verify_offline.py` in each, with two BLAS threads, Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0 and Matplotlib 3.10.8. The verifier blocks Python socket calls in the measurement subprocess. This was process isolation on one installation, without an OS network firewall or a second platform.

| Run | Seconds | Exit | stderr bytes | Verifier checks | Fresh byte comparison |
|---|---:|---:|---:|---:|---|
| Cold 1 | 553.0 | 0 | 0 | 15/15 | 3/3 |
| Cold 2 | 572.5 | 0 | 0 | 15/15 | 3/3 |

I captured the three fresh files from the temporary directories before verifier cleanup and compared them independently. Both copies and the sealed outputs have the following hashes.

| File | SHA-256 |
|---|---|
| `outputs/results.json` | `47acbecc15b13eec0818c304bf577ba072c6e7d1fb4ac8af6215d1e61ceafb68` |
| `outputs/VERDICT.json` and root verdict | `e73d131ef2cf5e0fdbf111ac59a1f7615086c2cced56a310c33be2b8f0b5876f` |
| `outputs/maps.npz` | `1cc7304a2fc921b4699e9ec6d1e9544011a6120d0bd1e2d2fe7dc6c62b3b2837` |
| Both verifier stdout streams | `a5c4a72dda98cc65ff25bc2d68ebe2a6cee70ec8378337eccb8ae7322cc7f91d` |

A separate regeneration from captured results using `make_report.py` and `make_figures.py` returned zero with empty stderr and no byte differences in the rendered products. The JSON parsed without nonfinite constants. The verifier's 15 operational checks are distinct from the 15 scientific gates. Text, class and several forecast and control statements are built into the presentation code. Identical regeneration can preserve an error.

### Failure tests

I used a fresh disposable tree per trial. I left measurement and verifier code unchanged. For reseals I rewrote every digest from the modified tree. The run-only option still does a full 300-field replay, omitting built-in tamper exercises. I did not use quick mode.

| Deliberate change | Seal and option | Observed outcome |
|---|---|---|
| Remove `data/pred_2016.json` | Original, `--part run` | Exit 1, missing file, then traceback, 487 bytes stderr |
| XOR bit 0 at byte 140 of that JSON | Original, run | Exit 1, hash mismatch and failed fresh run, secondary traceback, 491 bytes stderr |
| First E increased by 0.700 | Resealed, run | Exit 1, detected only in fresh comparison |
| HST sky S/N set to 28 | Resealed, run | Exit 1, verdict and fresh comparison failed |
| 2016 ratio set to 0.49 | Resealed, run | Exit 1, both failed |
| Prior orbit best chi2 set to 100 | Resealed, run | Exit 1, both failed |
| Root gate says pass with 300/300 strong 2016 nulls | Resealed, run | Exit 1, verdict failed |
| Prediction time changed to 2039-01-01 and rule changed to PASS everything | Resealed, full | Exit 1 on copied timestamp. This does not authenticate the rule |
| First E increased by 0.005 | Resealed, full | **Exit 0, 15/15, empty stderr. False acceptance** |
| Map bytes replaced by `EMPTY`, output verdict target S/N zero with pass true, REPORT replaced by `orbit 0, position 0` | Resealed, full | **Exit 0, 15/15, empty stderr. False acceptance** |

The unmodified built-in attacks were informative. Removing the HST source left S/N 2.770. Planting a sky source gave target 4.389 versus sky 14.015. Removing the 2016 companion or misaligning those frames left maxima 3.3 and 3.9. A 2023 sky replacement yielded gains 2.5 versus 134.2. A simulated line gave straight chi2 4.9 and the HST-only case lost its speed limit. These failures have the intended sign.

The full verifier checks the root verdict against sealed numbers. It compares fresh results using `0.001 max(abs(a),abs(b)) + 0.002`, about 0.00539 arcsec at the first E. By inspection this would allow about 59 days at MJD 59001 in that comparator alone. It does not byte-compare the reproduced maps and both verdicts or validate the displayed report. Quick mode is weaker. Require exact deterministic comparison on the pinned platform, field-specific tolerances elsewhere, finite typed arrays, explicit epoch and identity checks, independent evaluation of all gates on fresh results and agreement with both verdicts. Regenerate presentation files and bind the release to a digest held outside it. Fail early with a diagnostic on absent inputs. Regression-test the two false accepts. There is no evidence here of actual tampering in the delivered copy.

## 2. Independent archive and geometry checks

I retrieved fresh archive products, read the headers, located the sealed subarrays, compared aligned science data and checked WCS against full transformations. The match extends beyond the four sampled CFHT frames reported in the bundle.

| Archive | Coverage and independent result |
|---|---|
| [MAST FLC example](https://mast.stsci.edu/api/v0.1/Download/file?uri=mast:HST/product/idy62ffiq_flc.fits) | All eight `idy62ffiq` through `idy62ffpq`, 15648 WFC3/UVIS2, 2015GD59, 4 x 202 s F606W then 4 x 242 s F814W. All 824,328 SCI pixels agree within quantization, maximum 0.05000115 electron, zero unequal DQ pixels. EXPSTART 59001.55577415 to 59001.58087823, filters, target coordinates, CD and CRVAL agree. Full WCS nominal centers agree within 0.012 pixel. Mean midpoint 59001.569254895. |
| [CADC TAP](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/) and [23AP34 programme](https://www.cfht.hawaii.edu/en/science/QSO/2023A/qso_prog_MC_2023A.html) | All 11 CFHT 16AP05 exposures, 300.033 to 300.083 s, 6,934,045 pixels, and all 27 23AP34 exposures, 298.129 to 298.187 s, 10,428,429 pixels, including rejections. Both seasons use gri.MP9605. Maximum absolute difference 0.0078125 ADU. None above 0.011. Products identified as `cadc:CFHT/<exposure>p.fits.fz` and cropped via CAOM2. |
| CADC background and shallow data | All 50 other-night 2016 stamps, 9,805,290 pixels, exactly reproduced by rounding the live floats to one decimal. Maximum raw difference 0.0546875 ADU, 39 above 0.051 due to float spacing. Also checked all 14 15AP05 r.MP9602 science stamps within science tolerance and the 2017 frame 2089312p, which fails primary recovery. I did not fetch all 69 shallow 2015 background stamps. |
| [NOIRLab archive](https://astroarchive.noirlab.edu/) | All 20 DECam 2018A-0177 VR exposures, 120 s, agree with midpoint metadata to about a microsecond. Live S21 HDU 9 samples `c4d_180617_004142_ooi_VR_v1.fits.fz` and `c4d_180618_012617_ooi_VR_v1.fits.fz`, 616 x 655 and 615 x 654, agree in WCS placement and pixels within 0.0078125 ADU. The remaining 18 were checked at metadata level. |

The initial two null HST comparisons in `receipts/third_check/provenance.json` are superseded by the HST receipt and my complete live check. The literal 0.05 electron bound is marginally exceeded in floating point. The decimal seal explains it. I find no evidence of an inserted companion, moved science pixels or altered DQ plane.

**Times and pointing require a correction.** All 53 CFHT metadata positions and dates match the local SSOIS record. The packaged times are already close to mid-exposure. Relative to the TAP start plus half-duration the differences are about -1.02 to -0.058 s in 2016 and below 5 microseconds in 2023. The third-check provenance script adds another half exposure to the Horizons query. The measurement chain uses the stored MJD. The extra shift biases that check by about 0.11 arcsec in 2023. The stored positions should be attributed to their actual source.

I queried [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) anew. For the nine frozen ICRF geometric TDB dates the maximum vector discrepancies were 5.11e-8 au geocentric and 8.48e-9 au heliocentric. The 2020 and 2023 astrometric means differ numerically from the frozen 59001.5684 and 60050.42296951 by +73.86 and -166.31 s before time-scale reconciliation. Use explicit shutter times, TDB transformations and consistent light-time conventions in the final model. Observer ephemerides at the CFHT midpoints (568) differ from stored coordinates by at most 0.290 and 0.137 arcsec in 2016 and 2023. For W84 I get 0.188 arcsec and for HST headers versus geocenter 0.370 arcsec. The latter is not a spacecraft ephemeris test.

The live CFHT WCS differs from the stored nominal pixel centers by up to 2.823 and 2.174 pixels. Primary centroids transformed to sky differ from JPL by up to 0.593 and 0.677 arcsec. The local differential mapping at the measured offset agrees within 0.005153 and 0.000279 arcsec. This distinction matters for tracking, yet the relative separations survive recentering. Airmasses span 1.141 to 1.486 and 1.174 to 1.728. The proposed few hundredths of an arcsec of color refraction is plausible but unmeasured. Include a color and parallactic-angle nuisance term.

## 3. Scientific gate ledger

The literal Boolean evaluation returns 15 true values. I recalculated the inequalities from the underlying numbers. My assessments below distinguish arithmetic, measurement and inference. Gates 8 and 15 have a mismatch between implementation and scientific interpretation. The bounds in the code were generally selected after seeing the results.

| # | Key in VERDICT | Recomputed test and referee assessment |
|---|---|---|
| 1 | `hubble_moves_with_target` | 11.458940 versus 2.231331 sky and 5.411113 detector. Above 7 and 1.5 times either. Supported. |
| 2 | `hubble_every_clean_frame` | Six retained, 3.9, 4.2, 6.2, 2.7, 4.4, 4.9. Minimum exceeds 2 and count exceeds five. Supported. |
| 3 | `hubble_both_filters` | 8.277225 and 6.939233 exceed 3.5. Supported within one visit. |
| 4 | `cfht2016_strongest_in_frozen_box` | (-3.121967, +0.660885), 7.041388 versus 3.265863. Inside the box, above 5 and 1.5 times second. Prediction history qualified below. |
| 5 | `cfht2016_no_background_source` | +0.00057160 ± 0.01046846. Below both 3 sigma and 0.03469. Supports absence of comparable persistent light. |
| 6 | `cfht2016_empty_fields` | 0/300 at least as strong, maximum 6.868916. Meets the empirical 1% criterion. |
| 7 | `cfht2023_strongest` | (-0.464398, -1.915882), 7.254194 versus 2.591659. Clears 5 and the dominance test. |
| 8 | `cfht2023_empty_fields` | 4/300 unconditional, 0/300 jointly strong and clean, 0/145 conditional on clean. **Reject as matched clean control.** The target is ineligible at the map peak. |
| 9 | `cfht2023_moves_with_target` | 59.575268 versus 2.277356, difference 57.297912 above 25. Free 63.321846 adds 3.746578 below 11.8. Survives expanded support. |
| 10 | `star_controls` | Median ratios 0.00013964 and 0.00954699, 86 and 26 groups. Both below 20% of the companion, counts above ten. Median test only. |
| 11 | `same_flux_ratio` | Weighted mean 0.16537217 ± 0.01181461, chi2 0.371742565 for 2 dof below 9.2. Supported. |
| 12 | `bound_orbit_fits` | Sampled 8.27041794 below 11.3. Numerically passes. Fit quality is marginal. |
| 13 | `unrelated_neighbour_rejected` | 59.45339470 minus 8.27041794 gives 51.18297676 above 16. Supported for the specified line and nominal errors only. |
| 14 | `slow_passage_by_chance` | 2.55556492 m/s and 4.43361347e-9 below 1e-4. Conditional arithmetic passes. The probability model needs external calibration. |
| 15 | `inside_hill_sphere` | Stored 97.5th percentile 0.3382 is posterior and selected. Direct prior-only calculation gives 0.404815, also below 1. Fix the gate input. |

### 3.1 HST, 1 June 2020

I independently registered the DQ-masked cutouts on the primary, a fixed sky point transformed with the live distorted WCS, and detector coordinates. I clipped each pixel about the median at four robust noise scales, summed a soft aperture of effective radius about 2.5 pixels, estimated map noise in a broad annulus and measured single-frame errors with 1,800 random apertures per frame, seed 998. No fitted PSF or primary-wing subtraction was required. The field moved 28.6 pixels, with detector coordinate spans about 5.76 and 4.04 pixels. The report's four pixels is a characteristic dither, not the full excursion.

Local S/N maxima were 11.08, 2.07 and 5.40 in target, sky and detector coordinates. My detector vector (+61.542, -10.452) gives (-2.22163, -1.01440) with the full WCS. The sealed (+61.57803, -10.37959) gives (-2.22250694, -1.01177873), separation 2.44197324 and PA 245.522974 degrees. With 34,573.42760 km/arcsec at about 47.67 au from Earth, 48.444685 au from the Sun, this is **84,427.385 km projected**. The report's 2.44, 246 and 84,000 round correctly. This is a lower bound on three-dimensional separation conditional on association and distance.

I measure S/N 3.47, 4.30, 5.63, 2.94, 4.59, 3.53 in j through o. The first and last stamps show sharp local peaks of 1,158 and 1,040 electrons and nominal aperture S/N 84.95 and 17.26, versus about 89.2 and 27.1 in the pipeline. Both fail the 15-sigma upper cut. No companion core has a DQ flag. The contamination inference is morphological and photometric. The robust stack can use uncontaminated pixels from those exposures. The six-frame photometry excludes both. Frames k, n and o are ineligible for the primary core normalization and n needs a median offset after centroid failure.

My F606W and F814W ratios are 0.15776 ± 0.02032 and 0.18329 ± 0.02882. Sealed values are 0.1567403 ± 0.0189363 and 0.1789639 ± 0.0257902. The color difference is unresolved. A target-stack peak alone would be unsafe. I also see brighter contamination elsewhere. At (+65, +44) the reported secondary candidate has roughly 7.36 versus 7.29 in detector coordinates and lacks late-frame persistence. The proposed source survives both tests. The HST measurement starts near (+62, -11), so the local S/N is conditional on the previous search.

### 3.2 CFHT signal derived two ways

I wrote an independent raw-pixel reduction using a clipped broad background, Gaussian smoothing with sigma 1.52 pixels, primary recentering, field-star translations where applicable, median and clipped stacks and a 0.12 arcsec grid over 1.2 < radius < 5. I used the supplied geometry after the checks above. Separately I reused the bundle's calibrated frames, empirical PSFs and static estimates to independently implement map weighting, peak finding, injections, flux fitting, leave-one-out residuals, stellar controls and alternative motion fits. The latter tests share preprocessing. The scores below are empirical diagnostics with correlated pixels.

| Data and statistic | E, N at maximum | Top and next | Flux at proposed offset where measured |
|---|---|---|---|
| 2016 raw median | -3.24, +0.72 | 5.645, 3.608 | 0.1409 ± 0.0269 |
| 2016 clipped | -3.12, +0.60 | 6.595, 4.043 | 0.1585 ± 0.0240 |
| 2023 raw median | -0.36, -1.80 | 6.553, 3.443 | 0.2070 ± 0.0363 |
| 2023 sky-subtracted median | -0.36, -1.92 | 6.981, 3.599 | 0.1539 ± 0.0232 |
| 2023 clipped | -0.48, -1.92 | 6.077, 3.058 | 0.1411 ± 0.0232 |

**2016.** Ten nights, 4 February to 7 July. The primary cut removes 1925985p on 2 May. No further frame fails the companion outlier cut. All ten contribute positive forced flux, with leave-one-night-out square roots of gain 7.32 to 8.36. The sealed map gives 0.170095 ± 0.024156 with dispersion 1.00143. The joint fit gives (-3.131707, +0.645323), 0.17346249 ± 0.02100343. I get (-3.13176, +0.64532), 0.17265 with shared preprocessing. Without static subtraction the sealed top two are 7.73155 and 5.23174, ratio 1.478. That variant misses the 1.5 threshold. Peak location is more stable than the threshold decision.

The 50 other-night cutouts represent 18 exposures on 12 dates at least five days away. Only 40 enter the final ties, by night 2, 4, 2, 5, 5, 5, 4, 3, 5, 5. Five belong to the discarded exposure and five more lack accepted registrations. I recover 0.00057167 ± 0.01046846 at the companion. This strongly opposes a steady background emitter. It does not test every kind of transient.

**Prediction chronology.** The run 03 and packaged prediction digests match at `effdae085c2070629a2915941bc4923e3d304a5a162246190e9c0f3c4c532c13`. I found local creation 13:25:51, final write and embedded time 13:28:52, then the combined CFHT stamp and processed files at 13:31:50 and 13:32:26 on 24 December. The sequence is consistent with the authors' account. Local file times and a later hash cannot establish first access or an immutable preregistration. The earlier `orb.py` and final `orb2.py` preserve changes in the rule and ratio range. The three-epoch prediction used provisional HST, pre-CR 2023 and a weak DECam 2018 input near (-3.17, -0.05) with sigma 0.25. It is not a two-epoch blind prediction.

At MJD 57500 the marginal 95% limits plus 0.2 give [-4.727, -1.541] x [+0.0007, +1.497], area 4.767 square arcsec, about 6.4% of the annulus. This is a rectangle, without a calibrated joint 95% content. The frozen wording covers **both 2015 and 2016**, S/N at least 3, ratio 0.08 to 0.30 and annular rank. The released gate adds stricter 2016 strength and dominance but drops the ratio and second year. The search maps cover the annulus, while preparation and joint fitting have supplied starts. The 2016 peak satisfies the original numeric conditions at rank 1. For 2015 the box is [-5.152, +0.3271] x [+0.1945, +2.021]. The raw rank 1 peak (-3.1393, +0.9224) has 3.73585 and 0.13148. I extended the static-subtracted peak list beyond the saved top four. Its best in-box peak ranks **6 of 51** at (-3.08945, +1.06881), 3.28135 and 0.11960. The global maximum there is 4.37131 elsewhere. The numeric box conditions survive both years under these map definitions. This does not certify the historical search procedure or promote 2015 to an independent detection.

**2023.** Of 27 frames on 16 April, 2869580p fails PSF preparation. My raw reduction gives a primary correction (-3.473, -2.120) pixels against the packaged (-3.598, -2.227) and flags only 2869561p at 6.79 sigma. The reimplemented 26-frame fit gives ratio 0.19688, gain 84.81 and a largest residual of 7.74 sigma. With the offending frame omitted from the solution I get 6.63. The sealed diagnostic is 0.925901 ± 0.112010 and 6.6412 sigma above the others, clearly past 4. A narrow residual of about 693 ADU against noise near 53 lies about 0.59 arcsec from the final center. The red-team 0.4 needs a specified centroid. The event is consistent with a cosmic ray.

The remaining 25 frames give a joint position of (-0.491234, -1.892572), ratio 0.16809093 ± 0.02177766. I obtain (-0.49116, -1.89257), 0.16698 ± 0.02178. The sealed peak map instead gives 0.156432 ± 0.021564 and scatter 1.16628, bringing 7.254 to 6.22 on that scale. The halves have square roots of gain 7.020 and 3.964. My clipped split gives 4.878 and 2.777, even and odd about 4.04 and 5.66. The unequal support is real. Fourteen low-static frames below 0.1 give 0.168812 ± 0.026730, independently 0.16787 ± 0.02673.

The packaged target motion is (-2.484509, +0.870833) arcsec/hour, speed 2.632705 arcsec/hour over 5.612377 hours, or 14.775735 arcsec. Horizons gives about 14.9984 and the moving primary in the headers about 14.843. The fitted companion drift relative to the adopted track is (-0.08626 ± 0.03529, +0.02544 ± 0.02756) arcsec/hour. The primary itself drifts (-0.03689, -0.00588) against that track. Using JPL and recentering both gives (-0.47801, -1.89107), ratio 0.17087. Treat the small drift as a systematic diagnostic.

In `measure.score` the sky alternative traverses a 27 x 27 patch around the moving prediction. Only 13 to 14 of 25 frames contribute near that template, and static light was already subtracted. I enlarged support to 151 x 151, testing all 25 at offsets ±0.6 in steps of 0.15. I get gains 58.79 co-moving, 62.31 free and 0.892 sky. With primary removal but no static subtraction the co-moving gain is 52.66 and the best local sky amplitude is negative, hence gain zero under nonnegative flux. A common moving signal is strongly preferred even with equal coverage. These are local comparisons, without a search over arbitrary sky sources or a global trials correction.

### 3.3 Nulls, injection recovery and photometry

I rebuilt the 600 null maxima from the prepared frames, reproducing their S/N to within 0.0000026. I drew independent positions per 2016 frame and a common translated track in 2023, seed 5. The 2023 high tail has the following zero-based entries.

| Trial | Peak | Runner-up | Maximum static/primary | Pixel near offending star |
|---:|---:|---:|---:|---|
| 0 | 10.548 | 8.590 | 22.690 | 418,454 |
| 95 | 9.420 | 8.232 | 22.866 | 422,455 |
| 116 | 8.630 | 8.443 | 25.534 | 423,454 |
| 173 | 8.199 | 7.705 | 22.403 | 426,456 |

All four sample the same bright patch and all four fail 1.5 times the runner-up even before a star veto. At the science peak the maximum is **0.3013700246810913** in 2869578p, above the strict 0.30. At the joint solution it is 0.269545. The report's claim of never exceeding 0.30 fails at the coordinate used in the map test. Omitting that worst frame gives 7.174 versus 2.572. The original unconditional rate 4/300 exceeds 1%. A symmetric dominance requirement gives 0/300 for this statistic. It is a useful secondary test. Do not select whichever coordinate or veto passes after inspection.

I ran a separate matched test with seed 349, keeping all 26 PSF-usable 2023 frames including the CR and all ten 2016 frames. At every map pixel I clipped symmetrically at 3.5 local noise scales around the across-frame median, inverse-variance weighted survivors, centered and scaled each map by its own median and MAD at radii 1.5 to 5.7, then searched 1.2 to 5 without a static veto. For 2016 I get 6.612 versus 3.583 at (-3.122, +0.661) and 0/500 equally strong. For 2023 I get 6.142 versus 2.440 at (-0.378, -1.734), static 0.2754, **1/500** equally strong and dominant. There are 4,459 pairs of 2023 control centers less than 10 arcsec apart. Counts cannot be interpreted as independent Bernoulli draws. Even assuming independence, 0/300 and 0/145 imply one-sided 95% upper limits of 0.994% and 2.045%. Neither zero count implies a zero false-alarm probability.

I reran 300 injections per season with response templates at the measured map ratios and radii 1.5 to 4. Recovery means the strongest peak is within **0.35 arcsec radially**. Results are 290/300 and 287/300. Conditional robust scatters per axis are (0.05770, 0.05272) and (0.05229, 0.05447). Only 145 and 144, respectively, fall within 0.06 on both axes. Correct the 2016 claim about 290 individual placements. These are injections into prepared maps. They bypass some registration, subtraction and candidate selection losses.

Field-star medians from my calculation were 0.000140 and 0.009256, the latter from 238 measurements in 26 groups. Sealed robust scatters are 0.01184 and 0.03454. Nine of 86 individual 2016 controls exceed 0.173 and the maximum is 0.528. None in 2023 exceed 0.17. The data disfavor a universal PSF feature. A zero median cannot rule out every local ghost. The changing angles of about 282, 246 and 195 degrees are additional evidence.

For the three ratios in gate 11 I used inverse variance and summed squared standardized residuals to their common mean. Including F814W as a fourth value gives 0.167730 ± 0.010741 and chi2 0.601308/3. Shared HST normalization and color, rotational variability and the broad CFHT band limit this interpretation. Agreement supports identity without establishing identical spectra.

**Weak checks.** CFHT 2015 retains 9/14 after an edge failure, two PSF and two primary failures, with 36 background ties. At (-3.188, +1.018) the raw ratio is 0.118218 and the subtracted ratio 0.116146 ± 0.031145. For DECam 2018 all 20 frames at (-2.918, -0.2303) give 0.131633 ± 0.058709, about 2.24 sigma, primary 17.075. My forced refits give 0.11572 and 0.13015. Independent clipped reductions with 10 and 20 images give 0.1305 ± 0.0424 and 0.1055 ± 0.0535. These measurements stay outside the orbit fit. The earlier 2018 use in constructing the prediction prevents treating it as a wholly independent holdout.

I also reproduced the third-check JSONs exactly. The 1.3 to 5 arcsec median search gives 2016 (-3.15, +0.60), 6.04 versus 3.12, 3/200. Its 2023 selection uses 23 frames, (-0.45, -1.95), 6.55 versus 2.47, 0/200 and a separate 0/400 with 274 clean. Halves 6.75 and 4.55, even/odd 4.85 and 5.78, sky 0.39. Retain two decimals to avoid ambiguous re-rounding to 6.5 and 4.5. The separate blind-check receipt is corroborative internal evidence. I did not treat a second analyst using the same cutouts as an external replication.

## 4. Independent dynamical fit

### 4.1 Inputs and construction

I fit the following ten scalar observations from the reproduced solution. The full-season 2016 result is not an extra point. The three subsets have 3, 3 and 4 exposures. My separate fits to those subsets gave (-3.38679, +0.63771), (-3.09832, +0.63519), (-3.13461, +0.63625).

| MJD | E | N | Assigned sigma per axis | Projected km |
|---:|---:|---:|---:|---:|
| 57433.0287644 | -3.386777 | +0.637576 | 0.088357 | 119649 |
| 57493.4829541 | -3.098231 | +0.634929 | 0.077563 | 108574 |
| 57549.5534570 | -3.138015 | +0.638747 | 0.094952 | 110857 |
| 59001.5692549 | -2.222507 | -1.011779 | 0.020000 | 84427 |
| 60050.4210446 | -0.491234 | -1.892572 | 0.071102 | 67374 |

All five printed report rows follow by rounding, including 0.094952 to 0.09. The 2016 uncertainty prescription is 0.055 times sqrt(68/gain), transferred from whole-season injections to three or four images. HST's 0.02 is adopted. The 2023 code uses the larger of that prescription and the RMS of two bootstrap errors, 0.09025 and 0.04434. The scalar likelihood neglects shared reference frames, calibration, color, selection, rotational photocenter shifts and E,N covariance.

My orbit code imports no bundle dynamics functions. I formed the east, north and line-of-sight basis from the geocentric vectors at the HST epoch. I projected the physical relative vector onto each epoch's changing tangent basis, added the line-of-sight displacement to the range and differenced spherical coordinates. The position and time units were 34,573.42760 km and one Julian year. The basis has positive depth away from the observer. I used G = 6.674e-20 km^3 kg^-1 s^-2 for comparability.

I solved the rectilinear problem from weighted linear initialization followed by exact angular least squares. For gravity I used position, two velocity-direction angles, log mass and either a fitted fraction of escape speed squared or an exact asymptotic speed. I propagated elliptic and hyperbolic anomalies or Barker's parabolic equation, with multistart nonlinear optimization and numerical DOP853 checks. The retained fits checked against integration to better than 0.02 km over the tested arc. I rejected an unstable near-parabolic numerical solution that failed this check. These minima are achieved values, without a proof of global optimality.

### 4.2 Gravity and the 4% tail

| Model | Free coordinates | Independent data chi2 | Interpretation |
|---|---:|---:|---|
| Constant angular E,N | 2 | 2162.23768 | Literal fixed angular offset |
| Constant spatial vector in reference sky plane | 2 | 2117.99861 | Reproduces the reported 2118 after parallax |
| Constant spatial vector with free depth | 3 | 496.90488 | Still grossly inadequate |
| Line with reference depth and radial velocity zero | 4 | 158.04376 | Reproduces 158.0 |
| Full spatial line and parallax | 6 | 59.453395 | Reproduces 59.5, nominal p = 3.78e-12 for 4 dof |
| Differential solar tide without mutual gravity | 6 | 58.48856 | Same conclusion to first order |
| Bound with apocenter limited by the Hill radius | 7 | 7.96421 | Data optimum near an active boundary |
| Bound with mass penalty at the optimized solution | 7 | 8.01960 | Total objective 8.24325 including penalty |
| Best draw in sealed brightness-prior chain | 7 | 8.27042 | Nominal p = 0.0407414 for 3 dof |

The bundle's 8.3 is the smallest data chi2 among 159,680 retained draws. Its flat-log chain reaches 8.24584. A sampled minimum is an imperfect estimate of the best fit. My least-squares solution near the Hill boundary has mass 5.3812e17 kg, a = 183,270 km, e = 0.4839. Its reference state in the units above is approximately (-2.221709, -1.013176, -1.286479), (+0.443342, -0.356475, -0.374498). The constraint was enforced by a steep penalty, with fractional boundary residual about 1.2e-7. The prior-penalized optimum has mass 5.7126e17 kg. Removing the apocenter cap permits a near-parabolic fit at 7.134 with apocenter about 7,600 Hill radii, physically unusable as a permanent satellite.

The optimized data chi2 contributions are **4.801, 2.527, 0.572, 0.006, 0.058**. The first two 2016 E residuals, model minus observation, are +0.185 and -0.123 arcsec. The first and second observed E values differ by 0.28855, about 2.45 combined sigma. Without the first bin a prior fit gives data chi2 0.448, predicting that bin about 0.314 arcsec farther east. Removing 11 March 1909513p from that bin shifts it to (-3.0654, +0.7679), dropping gain from 26.08 to 8.35. Removing either February image keeps E near -3.39. This is leverage, without grounds to discard the March exposure.

Adding 0.055 arcsec in quadrature to 2016 alone gives bound 5.628 and line 54.335. Adding 0.03 to all gives 7.065 and 40.858. Using separate bootstrap sigmas in 2023 gives 7.998 and 82.929. These are sensitivity tests, not fitted remedies. The nominal p near 4% clears the bundle's roughly 1% rejection criterion while flagging tension at 5%. An active boundary, nonlinearity, post-selection and estimated errors invalidate a literal chi-square calibration. Forward-simulate the entire fit at the true cadences and refit the shared systematics before claiming precision.

The nominal line contributions are 1.26, 8.06, 4.72, 8.52 and 36.90. Dropping HST or 2023 reduces line chi2 to 0.897 or 0.893, using very large free line-of-sight excursions. Dropping each individual 2016 bin instead gives 54.07, 46.80 and 52.55. Doubling the 2023 error gives 23.08253 versus the bundle's 7.50181 or my 7.38876. The line remains poor in absolute terms, p about 0.000122. **The gate difference then falls below 16**, even with the refit, at 15.69. A fitted solar gradient proportional to (3nn^T - I)/r^3 along the interpolated heliocentric track leaves the no-mutual-gravity discrepancy large. For one bound fit the tide changes predicted coordinates by up to 0.0091 arcsec over this arc. That is a short-arc check only. No long-term stability result follows.

### 4.3 Open gravitational rival

The speed column is at infinity in m/s. I imposed v² = 2GM/r + v_inf² exactly and optimized six free dimensions at each speed. The bundle fits seven coordinates with a tight energy residual divided by 0.01 in squared-speed units. Counting seven freely variable quantities at fixed energy is misleading. Zero asymptotic speed is parabolic. My data column is evaluated at the prior-penalized fit. The last two columns are separations in arcsec for those individual fits.

| Speed | Bundle data chi2 | Independent data chi2 | With log-mass penalty | May 2027 | May 2028 |
|---:|---:|---:|---:|---:|---:|
| 0 | 7.24178 | 7.23256 | 7.80514 | 3.281 | 3.776 |
| 1 | 5.67280 | 5.67243 | 6.19823 | 3.587 | 4.321 |
| 1.5 | 6.14273 | 6.14293 | 6.19188 | 3.895 | 4.780 |
| 2 | 8.60028 | 8.60077 | 8.65609 | 4.226 | 5.253 |
| 2.5 | 13.77406 | 13.77385 | 14.18695 | 4.561 | 5.722 |
| 3 | 22.21565 | 22.21775 | 23.23356 | 4.898 | 6.188 |
| 5 | 95.56982 | 95.57501 | 100.84263 | 6.231 | 8.013 |

The published one-decimal model table agrees with its own grid. The small differences are consistent with the energy penalty and optimization. At 1 m/s without the mass term I reach 5.5504. Slow passages fit at least as well as closed orbits. A likelihood ratio to a straight line cannot count the set of unrelated gravitational encounters, temporarily captured systems or correlated fragments. The model families and prior volumes preclude a simple one-parameter significance for the bound claim.

The sealed grid linearly interpolates a rise of 9 above its lowest penalized value, giving 2.555565 m/s. Root finding with the same grid reference gives 2.56736. This is a model-dependent profile threshold, sensitive to the chosen prior and errors. The accepted 2.5 m/s example already has a 2020 local speed of **2.6527 m/s**. Delete the README's hard current-speed ceiling.

### 4.4 Mass, orbital distribution and the Hill test

I used an independent ensemble sampler in Cartesian position, velocity and log10 mass, two seeds 464 and 244, 144 walkers per prior per seed, 5,200 steps, 36% burn-in and thinning by eight. Split stretch and differential proposals retained 119,808 correlated states per prior. I propagated via the change in eccentric anomaly and checked the direct solution on 401 states to within 4e-12 arcsec. I matched the prior in coordinates, log mass limits 17 to 19.3, pericenter above 500 km and apocenter below the perihelion Hill radius. The bright-object prior is Gaussian in log mass about 7.5e17 kg with sigma 0.25 dex, a factor 1.778. The alternative is uniform in log mass over finite bounds. Both impose geometric and phase-space assumptions.

Medians and central 95% intervals follow. The replay columns retain the precision needed to check the report's rounding. Mass is in 1e18 kg, distances in km, speeds in m/s.

| Quantity | Replay, brightness | Independent, brightness | Replay, flat log | Independent, flat log |
|---|---|---|---|---|
| a | 116100 [86710,193500] | 117420 [86718,194731] | 152000 [90690,336900] | 153971 [91150,334984] |
| e | .3539 [.06818,.7339] | .3600 [.0692,.7426] | .7911 [.1308,.9176] | .7960 [.1357,.9179] |
| P in years | 34.75 [17.20,76.30] | 35.26 [17.19,76.25] | 23.61 [12.76,67.46] | 23.40 [12.78,66.02] |
| Mass | .7833 [.4163,2.318] | .7843 [.4186,2.3504] | 4.509 [.4456,18.59] | 4.709 [.4506,18.553] |
| Hill radius | 308200 [249700,442500] | 308335 [250106,444545] | 552400 [255400,885700] | 560415 [256337,885137] |
| a/Hill | .3789 [.2371,.6401] | .3826 [.2370,.6398] | .2928 [.1943,.5896] | .2911 [.1945,.5812] |
| Projected 2020/Hill | .2739 [.1908,.3382] | .2738 [.1899,.3376] | .1528 [.09533,.3306] | .1507 [.09538,.3294] |
| 2020 speed | .6901 [.5882,.9054] | .6927 [.5889,.9186] | .8557 [.5814,1.742] | .8708 [.5825,1.7414] |
| Median escape speed | .9717 | .9726 | 1.722 | 1.746 |
| Retrograde share, ecliptic | .77094 | .76023 | .31874 | .29581 |

The verdict's 16th and 84th percentiles also match the replayed summary, 95,300 and 155,600 km, 0.2806 and 0.5311 in Hill units. The rounded report is consistent, including 442,500 to 442,000 under ties-to-even. My two brightness runs give retrograde fractions 0.775 and 0.746. Report precision should reflect chain-to-chain variation. The alternative prior changes the preferred sense, mass, eccentricity, period and follow-up direction. No unique pole, mass or orbit is measured.

I used R_H = 44.592 x 0.909 au x (M/(3 M_sun))^(1/3). The projection 84,427.385 km fits inside R_H above 1.61005e16 kg. Under the untruncated lognormal alone the probability is 0.999999999987 and the 97.5th percentile of projected separation/R_H is 0.404815. The sampled mass floor already exceeds this mass. The five stored ratios [.1908, .2315, .2739, .3116, .3382] come from the orbit posterior after enforcing the apocenter condition. Gate 15 is circular as an independent dynamical check. About 23.35% of my brightness-prior states have apocenter above 0.7 R_H. A Hill cut by itself cannot certify survival through solar tides and planetary perturbations. Integrate both senses of orbit over relevant secular times and include temporary capture in the rival set.

### 4.5 Reconstructing the chance argument

For the stated density 1,000,000/20,000 = 50 per cubic au and cylinder depth 2,000,000 km I obtain

`N_space = 202 x 50 x pi x (6 x 34573.4276)^2 x 2000000 / 149597870.7^3 = 0.00081566604`.

Multiplying by the maximum isotropic Gaussian phase-space density times the local velocity ball,

`N_slow = N_space x (4 pi/3) x (2.555565^2 + 0.9717^2)^(3/2) / ((2 pi)^(3/2) x 100^3) = 4.43361347e-9`.

This reproduces 4e-9 and multiplying by 1,000 still leaves 4.43e-6 below 1e-4. It is an expected snapshot count under stipulated assumptions. The ball includes speeds below escape that an unbound population cannot have at this radius. A focused unbound population fills a shell, with escape speed varying across the volume. A single median escape speed and GD59 distance for all 202 targets do not give a rigorous survey-wide upper bound. The Gaussian approximation scales roughly as dispersion to the power -3. A cold correlated component, nonuniform inclination distribution, fragmentation, capture residence time and selection on repeated observations need their own models.

[CFEPS](https://arxiv.org/abs/1108.4836) gives an order of 8,000 main classical objects to Hg 8. The much fainter companion population, effective volume, depth and 100 m/s dispersion used here do not follow from that one count. The proposed density and velocity law are assumptions. This small number strongly disfavors an ordinary random field encounter under that law. False-source rates and posterior odds of binding require separate calculations.

## 5. Priority gate V0 and actual width comparisons

**Cutoff 2026-12-24. No earlier public report of this companion was located in the records I could examine. I cannot certify zero prior public reports.** A designation match, a public exposure and a binary identification are three different events. I searched spaced, unspaced, split-number and subscript variants of 2015 GD59, packed K15G59D, visit idy62f, survey and field identifiers including 23AP34 and MA1m1y, and binary, companion, satellite, KBO and TNO terms. I inspected the following sources independently of the bundled receipts.

| Source and coverage | Finding and remaining limit |
|---|---|
| [Johnston combined list](https://www.johnstonsarchive.net/astro/asteroidmoonsall.html), [binary index](https://www.johnstonsarchive.net/astro/asteroidmoons.html), [TNO catalogue](https://www.johnstonsarchive.net/astro/tnoslist.html) | 22 December edition of the companion list contains no identification for GD59. The primary is catalogued. The combined list fetched at 18:30 UTC matches the receipt digest `1227b48ccb2ea00f91cb8a6775c61a974a1625bce3d1e607daf871f55386e9d7`. |
| [Grundy status list](https://www2.lowell.edu/users/grundy/tnbs/status.html) and [nearest archived version](https://web.archive.org/web/20251121062947/http://www2.lowell.edu/users/grundy/tnbs/status.html) | Live variants failed. I read the 21 November 2025 capture and checked the nearest available snapshot to the cutoff. No GD59. This leaves over a year uncovered. |
| [Porter et al. 2024](https://arxiv.org/pdf/2406.02808#page=6) | I examined the rendered page 6 table as well as extracted text. The 2015 GD59 row has 24.2, 0.048, 0.6 pixel and 19.4 to 1 with the binary classification blank. This weak fitted close solution is entirely different from the proposed 62.45 pixel, about 6.38 to 1 source. The 198-object study counts 23 separated and 19 blended binaries. Its table supplies no positive identification here. |
| [Benecchi, Grundy and Parker 2026, Icarus 457, 117165](https://doi.org/10.1016/j.icarus.2026.117165), [OpenAlex record](https://openalex.org/W7161307221), [SSOLS data](https://www.ssols.space/data) | Abstract and metadata report 23 and 19 among 196. Equal counts cannot establish identical membership. The public data page yielded 197 rows without an exact GD59 or corresponding JD 2459002 match. Its separation labels need care, e.g. 1.724 for EO304 versus 43.1 pixels. The publisher API provided metadata. I could not inspect the full article tables and supplements. This is a material gap. |
| [CFHT programme](https://www.cfht.hawaii.edu/en/science/QSO/2023A/qso_prog_MC_2023A.html), [CLASSY overview](https://www.hou.usra.edu/meetings/acm2023/pdf/2346.pdf), [HAL contribution](https://hal.science/hal-04235052) | 23AP34 is a relevant Fraser survey search, with public pixels. I found no accessible paper or abstract naming this companion. A pipeline candidate under an internal survey identifier remains possible. |
| [DPS 2023](https://baas.aas.org/pub/2023n8i219p06), [DPS 2024](https://baas.aas.org/pub/2024n8i211p07), [EPSC-DPS 2025](https://meetingorganizer.copernicus.org/EPSC-DPS2025/EPSC-DPS2025-955.html), [EPSC 2026](https://meetingorganizer.copernicus.org/EPSC2026/session/59268), [DPS 2026](https://baas.aas.org/pub/2026n7i403p05) | Searched survey, presenter, programme and designation variants in meeting records and indexed pages across 2023 to 2026. Some BAAS endpoints returned 403. No relevant identification surfaced. Coverage is partial for proceedings, posters, slides and unindexed tables. |
| [JPL SBDB](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015%20GD59&alt-des=true&phys-par=true&full-prec=true), [small-body satellites](https://ssd-api.jpl.nasa.gov/sb_sat.api), [MPC primary](https://minorplanetcenter.net/db_search/show_object?object_id=2015+GD59), [MPC TNO list](https://minorplanetcenter.net/iau/lists/TNOs.html) | SPK 50835607, no JPL alternate designation, no entry among 537 satellite records. MPC obs retrieval gives 23 observations at 568 from 20 February 2015 through 30 March 2017, no satellite identified. An absent satellite record cannot veto a discovery in the literature. |
| [CBET index](https://www.cbat.eps.harvard.edu/cbet/RecentCBETs.html), [IAUC index](https://www.cbat.eps.harvard.edu/iauc/RecentIAUCs.html) | No matching indexed announcement in 710 CBET numbers 5088 to 5797 through 23 December or 200 IAUC numbers 9088 to 9287 ending May 2017. Title coverage only, with gaps outside the returned ranges. |
| [NASA ADS and SciX record](https://scixplorer.org/abs/2026Icar..45717165B/abstract), [arXiv](https://arxiv.org/abs/2406.02808) | ADS API returned 401. Public indexed searches and bibliographic trails were possible, exhaustive ADS full text was unavailable. Exact arXiv designation queries had zero metadata hits, illustrating the limits of metadata given the known Porter table. I screened 81 abstract records from 2023 through the cutoff for the broad binary/satellite query and targeted full papers including [mutual events](https://arxiv.org/abs/2603.05394), [missing binaries](https://arxiv.org/abs/2507.08948), [satellite search](https://arxiv.org/abs/2605.22296), [non-Keplerian fits](https://arxiv.org/abs/2403.12783), [JWST](https://arxiv.org/abs/2506.11972), [Logos-Zoe](https://arxiv.org/abs/2504.15363) and [DES](https://arxiv.org/abs/2304.03017). No identification found. |
| [Zenodo](https://zenodo.org/records/10620251), [DataCite](https://api.datacite.org/dois?query=%222015%20GD59%22), [OpenAlex](https://api.openalex.org/works?search=%222015%20GD59%22), [Crossref](https://api.crossref.org/works/10.1016/j.icarus.2026.117165) | Exact spaced, compact and packed searches on the first three returned zero records. Crossref's spaced query had unrelated matches. Programme-code hits included unrelated financial identifiers. I screened 23 Zenodo binary records and selected PDFs. [Euclid entry](https://zenodo.org/records/25174105) is unrelated. For record 10620251 I read the 14 GB orbit ZIP central directory by HTTP range, 2,147 entries and 47 distinct object-folder labels. There was no matching name. I also scanned the 96-entry software ZIP. I did not decompress all orbit chains. Unsuccessful SIMBAD and VizieR lookups add no negative evidence. |
| [SkyDex file at inspected revision](https://github.com/macrogrants/skydex/blob/5d9a2cfb6b39a91e97482b854d6d8dd9f14d772f/findings/code/decam-tno-t5b210/searches.json) | I matched 31,468/31,468 current-tree Git blobs to the snapshot, including 7,521 CSVs, then scanned bytes. Five designation occurrences in one search file are orbital cross-checks, with flag false. No companion claim. I checked public issue and PR keyword searches and the three open PR titles. The bundle's 31,082-file tree and nine open PRs refer to a different snapshot. A current tree cannot exclude deleted history or image-only prior reports. |

[JPL orbit 2](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015%20GD59&full-prec=true) at JD 2461200.5 has a = 44.65434 au, e = 0.089888 and i = 3.19685 degrees. The report's 44.6, 0.09, 3.2 follow Johnston's 44.592, 0.091, 3.20. Attribute the epoch and source. Low inclination and eccentricity are consistent with cold classical membership. I did not perform a full resonance and clone classification. The archives contain ample public evidence of the primary.

### Separation rank

I parsed 223 TNO rows in the [Johnston combined list](https://www.johnstonsarchive.net/astro/asteroidmoonsall.html) and consulted the [comparison table](https://www.johnstonsarchive.net/astro/astmoontable.html). The largest listed numbers were 103,500 km for 2001 QW322 and 69,700 for 2005 EO304, followed by Pluto's Hydra 64,738 and Kerberos 57,783, 2003 UN284 54,000 and 2015 QL14 52,000. The report's first three examples require a scope excluding Pluto's minor satellites. The [older QW322 detail page](https://www.johnstonsarchive.net/astro/astmoons/am2001qw322.html) gives 102,100 ± 700. Freeze the edition and parameter definition.

The HST projected value would sort second **as a number** in that list. Each 2016 projection would sort above 103,500 and the 2023 projection below 69,700. None supplies a true rank by mutual semimajor axis. Eccentric binaries can be observed beyond their semimajor axes. The brightness-prior median would put GD59 first against those entries, but the sealed probability of a exceeding 103,500 is only 0.68297, independently 0.69614, or 0.86932 and 0.87710 with the flat-log prior. Those are conditional on binding and a fixed comparator. The data support an exceptionally wide candidate. A precise ordinal among known Kuiper belt pairs is **undetermined**. Even the common ultrawide benchmark near 0.07 in [Campbell et al.](https://arxiv.org/abs/2411.09908) requires a consistent Hill convention for a ranking.

### Survey selection and the 18 completeness cells

My independent [MAST](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) exposure query for 15648 returned **1,696 exposures under 205 target names**, 848 in each filter. Run 03 contains 1,672 for 202. The difference is eight per name for 2001 FL193, 2004 VA131 and 2004 VB131. VB131 appears in Porter. Distinguish archive names, eligible objects, observed samples and the searched subset. Replace the unqualified assertion of complete programme coverage.

I checked the four underlying run 03 result hashes against the receipt and recomputed counts from those records. Nine stage-two entries yield four passes, 2006 CH69, 2004 PW117, 2005 EO304 and GD59. The first three have companion reports. The null result is 11/804 from 134 objects, 1.368%, naively 2.76 passes in 202 trials if exchangeable. It is not a measured whole-search error rate for a three-epoch discovery. I did not rerun every survey stamp. The injection ledger, 148 objects, 477/1,184, matches every printed cell.

| Ratio | 1 to 2.5 arcsec | 2.5 to 4 | 4 to 6 |
|---|---:|---:|---:|
| 0 to .06 | 4/143 | 2/119 | 4/133 |
| .06 to .10 | 10/39 | 19/52 | 10/43 |
| .10 to .18 | 14/49 | 33/48 | 25/44 |
| .18 to .30 | 24/32 | 19/29 | 20/31 |
| .30 to .50 | 48/59 | 41/51 | 25/34 |
| .50 to 1 | 58/71 | 43/54 | 39/60 |

The receipt uses 1.01 as the last exclusive ratio edge. The largest planted ratio is 0.99709, so the printed 1.00 edge changes no cell. The local 14/49, or 28.6%, supports incomplete recovery in the relevant bin. It cannot determine how many actual binaries remain hidden. Neither the 202 trials nor the CFHT nulls measure the full sequence of search choices, prior inspections and follow-up opportunities.

## 6. Forecast and VLT falsification test

The orbit files use MJD 61526 and 61892, **1 May 2027 and 1 May 2028** on the tabulated date scale. Change the late-April wording or compute the requested April epochs explicitly. The printed spring estimates reproduce the brightness-conditioned chain.

| Quantity | Bundle | Independent brightness prior | Independent flat log |
|---|---|---|---|
| 2027 separation, central 95% | 2.553 [1.056,3.475] | 2.550 [1.077,3.481] | 3.616 [1.037,6.746] |
| 2027 E,N marginal medians | +1.886, -1.541 | +1.881, -1.514 | -1.939, +2.045 |
| 2027 PA, central 68% in degrees | 130.6 [92.74,140.6] | 130.33 [87.80,140.70] | 303.47 [125.69,329.67] |
| 2028 separation, central 95% | 2.772 [1.081,3.983] | 2.780 [1.095,4.000] | 4.235 [1.190,7.728] |

Marginal medians do not constitute a single orbit. Angle quantiles near wrap-around conceal modes. My southeast fraction in 2027 is 77.64% versus 29.83% with flat log mass. The fraction outside 5 arcsec is 0.023% versus **23.66%**. The fraction inside 0.7 is 0.37% versus 0.94%. The rounded 2.6, 1.1 to 3.5, 131, 93 to 141, and 2.8, 1.1 to 4.0 are traceable to the first prior.

For the open forecasts `next_epoch.py` uses just 40 jitter-and-refit trials per speed and 5th to 95th percentiles. At 0, 1, 1.5, 2 and 2.5 m/s the 2027 medians and ranges are 3.31 [2.40,3.55], 3.59 [2.57,4.08], 3.87 [3.62,4.10], 4.20 [3.91,4.54], 4.58 [3.18,4.83]. The 2028 medians are 3.81, 4.32, 4.78, 5.25 and 5.76. My exact-energy fits in section 4 are consistent. The report's 3.6 to 4.8 is a rough description of selected speeds, without coverage for all speeds above 1.5. Bound and open predictions overlap. Compare two-dimensional predictions at common confidence levels, including the slowest passages.

For planning I queried [Horizons for Cerro Paranal, observatory 309](https://ssd.jpl.nasa.gov/horizons/) on 1 May 2027 at 03:00 UTC. The nominal primary is at RA 216.49198742, Dec -13.20263325 degrees, altitude 65.17 degrees, rates (-2.5690, +0.8206) arcsec/hour. Sidereal tracking would trail it by about 0.225 arcsec in 300 s. Refresh the topocentric ephemeris for acquisition. The catalogued single-body arc ends in 2017. Do not rely on subarcsecond absolute pointing from this extrapolation.

With H_total = 7.3, albedo 0.15, equal reflectance and the F606W ratio, I reproduce diameters 110.627 and 43.798 km, contrast 2.01205 mag and mass 7.529e17 kg at density 1 g/cm³. MPC lists H = 7.44. The README's 111 and 44 are conditional estimates. Porter lists 24.2 for the object. Assigning that magnitude to the separated primary needs component photometry. A 24.2 primary implies roughly 26.21 for the secondary. A 24.14 combined V from Horizons would instead imply about 26.31 assuming the same ratio. Filter, color and rotational phase matter.

**A single non-detection at a nominal depth of 26.5 and seeing 0.7 cannot refute the pair.** Freeze predictions in both coordinates, cover all quadrants to at least 7 arcsec in 2027 with a margin for the wings of the predictive distribution, use non-sidereal sequences or aligned short subexposures, interleave independent blocks and record sky and detector controls. Measure recovery of companions injected before subtraction over radius, PA and magnitude, including the core and both prior modes. Quantify the probability of missing the predicted companion under each model. Repeat on another night and in 2028. A resolved source at the predicted evolving vector is a strong prospective identity test. A sequence of accurate positions inconsistent with all credible negative-energy paths could reject binding while leaving the source real.

## 7. Visual inspection and numerical reconciliation

I examined all three native PNGs, their plotting transforms, arrays and regenerated copies. I checked the report's epoch and orbit tables, search denominators, gate thresholds, captions, README summary and both JSON verdicts against the replay. The tables above give the audit trail for the numbers. The following distinctions affect interpretation.

| Artifact | Findings |
|---|---|
| [Figure 1](bundle_p2/figures/fig1_comoving_stamps.png) | North up, east left, ±5 arcsec. The 0.6 arcsec circles mark the joint positions correctly. The faint spots are apparent at the moving coordinates. The lower panels are different controls, including other-night 2016 light. The cross in a sky stack is a reference marker. HST has resampling corners and a smoothed primary. CFHT has primary removal and a significance scale capped at 7. Labels 7.0/0.17, 11.5/0.16 and 7.3/0.17 round correctly but mix map S/N with fitted ratios and combined HST S/N with F606W flux. Label those estimators and show the detector control and corrected 2023 scale. |
| [Figure 2](bundle_p2/figures/fig2_relative_orbit.png) | All five positions and the box are correctly placed. Two late 2016 markers nearly coincide. The 100,000 km bar is 2.892 arcsec at the HST distance. The 8.3, 59.5 and spring 2.6 [1.1,3.5] labels reproduce the chosen model. Three of 9,280 vertices in two of 58 curves exceed the plot limits, reaching N = 3.7294 above 3.6. Curves use the fixed HST viewing basis and scale, whereas the fit uses changing projections. Redraw with actual sky geometry, include a 2016 inset, both open and bound examples and a less conclusive title. The historical freeze label needs its provenance caveat. |
| [Figure 3](bundle_p2/figures/fig3_empty_fields.png) | All 300 maxima per panel land in the histogram range, 2.4982 to 6.8689 and 2.1596 to 10.5483. The cap at 12 loses none. Lines at 7.0 and 7.3, 1.2 to 5 arcsec search zone and headline 0/300 and 4/300 are correct. Mark the shared stellar patch and disclose the matched selection, threshold, target value and clean denominator. |
| [REPORT](bundle_p2/REPORT.md) and [README](bundle_p2/README.md) | The epoch counts, approximate durations, joint coordinates and fluxes, printed model grid and brightness-conditioned summaries agree at their stated rounding subject to the distinctions above. Do not equate 290 radial recoveries with 290 placements within 0.06 per axis, round 0.301370 down before thresholding, identify 202 targets as the complete archive, or interpret apparent brightness as a measured component diameter. Correct the fixed-offset model name, free-parameter counts, velocity, forecast dates and single-image refutation claim. The five- and eight-minute instructions are estimates. Fresh results appeared about 373 and 377 s after startup, full verification took 9.2 and 9.5 minutes. I did not establish the advertised 1 GB minimum. |
| [VERDICT](bundle_p2/VERDICT.json) and [red team](bundle_p2/RED_TEAM_AUDIT.md) | Both JSON copies agree byte for byte in the original. The root scalar values and all 15 reported Boolean results reproduce. The string for class S and the type are assigned in `gd59/verdict.py` on passing the programmed rules. Those strings supply no evidence for impact, novelty or permanence. The red team correctly recognizes the open alternative and the 2023 weakness. Preserve those qualifications in the public lead. |

## 8. Scale v1.0 decision and requirements for another round

**Referee of record, ASTRA_R1, 2026-12-24.** I apply the [scale](../../../DISCOVERY_CLASSIFICATION_SCALE.md) to the measured object and the [forensics playbook](../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md) to the proposed release. The grade follows the project's weaker-component rule.

* **A · E2 · [OBJ] for the changing, co-moving secondary.** A reusable multi-opposition relative measurement changes follow-up decisions and justifies a dedicated study, comparable to the geometric and linkage contribution of HSC-SXDS-26917 (#1451) and 2025 OK742 (#369). E2 is supported by live pixel identity, cross-instrument recovery, independent reduction, matched empirical searches for the narrower signal, competing paths, local replay and the hash inventory. Its scope excludes a calibrated end-to-end false-discovery rate. A new matched reduction that removes the peak, or a stationary source recovered on comparable control epochs through the same procedure, would reopen identity.
* **A · E1 · [OBJ] for the stronger assertion of a lasting bound binary.** The open family survives quantitatively, and the encounter calculation lacks an empirical prior over alternatives. Under the weakest-component rule E1 governs any inseparable claim of permanence. A new resolved arc with joint astrometry and velocities that rules out the open tail under defensible mass and error choices, plus a survival analysis, could raise that grade. External recovery or a competent record explicitly validating the measured association is required for E3. The blind internal report and this review cannot provide it.
* **S · E2 · [OBJ] is arguable but unwarranted on this file.** The strongest case is a roughly 62-pixel secondary missed in a major survey, wider in that visit than the 43.1-pixel EO304 example and in the extreme projected tail. The scale permits a reference extreme without a formal first-place record. Unlike the six-opposition 11.17-year 2026 BT17 orbit (#1328), or the measured extent of J0118+1029 (#1533), the proposed reference change here still rests on heterogeneous width metrics, an uncertain association history and strong orbital prior dependence. The current result changes whom to observe next. It does not yet establish a new comparison standard or quantify a revision to the SSOLS census. I choose the lower defensible impact class. A uniform dated comparison demonstrating a reusable extreme, or a validated change to survey completeness or the accepted binary census, would reopen S. No population-level inference warrants S+.

### Release blockers and tests for Round 2

1. **Verification maintainer.** Close the two false acceptance paths and fail explicitly on malformed data. Require equality of both verdicts, a valid complete map, all independent gate evaluations and the derived publication products. Pin provenance outside the mutable tree and replay in a second installation.
2. **Imaging lead.** Freeze one estimator and coordinate rule for target and nulls, including CR selection, static-light test, search, fitting and promotion. Repeat with matched primary backgrounds, independent spatial blocks, artificial companions inserted before reduction and reserved nights. Report both the unconditional and eligible denominators and retain the high nulls. Revisit 1909513p with differential astrometry, DCR and a correlated covariance model.
3. **Dynamics lead.** Publish the explicit measurement covariance, optimized likelihoods, survival assumptions and binding alternatives. Calibrate the encounter population and count the full selection history. Provide sky-projected predictions and a prospective recovery criterion under both priors. Keep the 2015 and 2018 forced measurements separate.
4. **Priority and release owner.** Reconcile programme eligibility and freeze the original two-year prediction record. Close the outstanding Icarus, Grundy, ADS and meeting-table gaps where access permits. Record public dates and aliases for any earlier claim. A prior report would change priority even if every pixel check passes. Until then use the bounded V0 finding above. Correct the figures, dates, magnitudes, thresholds, trial denominators and class before resealing.

Retain the object and repeat the audit after the verifier, control analysis and discovery claims have been corrected.

VERDICT: ASTRA_NEEDS_FIX
