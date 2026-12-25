A · E2 · [OBJ] | A · E1 · [OBJ]

# ASTRA_R2 independent verification of 2015 GD59

**24 December 2026. Hold revision 3 for correction. Retain the source and seek resolved follow-up.** The two grades apply, in order, to the co-moving secondary with a changing, curved relative arc and to the hypothesis of lasting mutual binding. I reproduce the detections and the strong rejection of rectilinear relative motion. A slow gravitational encounter still fits the data. I would spend telescope time on the pair. I would withhold the P2 certificate for this seal.

The decisive new failure is in the 100,000 year experiment. A supposedly exact two-body step can flip the sign of the orbital energy even with the solar perturbation switched off for that step. I reproduce both counts of 181 with the supplied code. Correcting failed steps changes the free-mass count to 196. Section 5 gives a one-step numerical counterexample. There are also material differences between the control design and the claims of independent pixels and reserved data. The direct signal survives stricter tests I ran.

| R1 requirement | R2 judgement |
|---|---|
| 1. Seal, replay and corruption rejection | Closed for the pinned products and requested attacks. Two clean sequential replays, 36 separate rejection trials. |
| 2. Matched analysis and provenance | The detector fault is real. Common search and fitting code now works. The claims about matching, independence, confidence limits and held-out information need correction. |
| 3. Gravity and scope | The two grades, curved arc, slow open rival and meaning of the speed profile are defensible. Repair survival, the missed fit branch, a numerical upper bound and the prospective decision rule. |
| 4. Survey, priority and presentation | Programme accounting closes. Priority remains bounded. Some figure labels and plotted exclusions need revision. |

I compared [R1](ASTRA_R1_2015GD59_AUDIT.md), [changes](bundle_p2_v2/R2_CHANGES_VS_ASTRA_R1.md), [verdict](bundle_p2_v2/VERDICT.json), [report](bundle_p2_v2/REPORT.md), [README](bundle_p2_v2/README.md), [red team](bundle_p2_v2/RED_TEAM_AUDIT.md), [Scale v1.0](../../../DISCOVERY_CLASSIFICATION_SCALE.md) and [pre-release playbook](../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md), especially the P2, universal forensics, V0 and Solar System provisions. Measurements below use east and north in arcsec, position angle east of north, UTC unless specified. The audit was informed by R1. This is a separate internal analysis of public exposures, without a new observation, outside confirmation, publication, team contact or astrometric submission.

## 1. Custody and reproduction

I independently parsed the manifests, recomputed SHA-256 from the actual files and compared complete relative path sets, including detection of duplicates and extra files. Counts exclude the manifest itself.

| Tree | Payload files | Payload bytes | SHA-256 of SHA256SUMS.txt |
|---|---:|---:|---|
| `bundle_p2/` | 76 | 97,680,469 | `980dd42a265e9975c9bc9bb82b2d800857029f28d0a4d7cb9b537f221df2186c` |
| `bundle_p2_v2/` | 113 | 97,445,176 | `95dfa4e6087b6981f1dac3d26ca06ed92da1d60437bd72af00d09f58054aef67` |

Both inventories pass. I compared the complete inventories again after the experiments. Both match their starting SHA-256 values, sizes and file modification times, including the manifests. The second digest agrees with the supplied pin and [external record](r2_remediation/SHA256SUMS_DIGEST_V2.txt). The seven shared NPZ inputs plus the prediction file are byte-identical across releases. All 26 revision 3 JSON files parsed with duplicate-key and nonfinite-constant rejection. The verdict copies agree. R1 content is intact against its pin. Hashes cannot establish the history of earlier writes.

I made fresh full copies in `D:/tmp_astra_gd59_r2/`, with distinct empty temporary, Matplotlib and cache directories, separate processes, no inherited PYTHONPATH and no writes to the releases or `run_07/`. The latter was an active, separate search with changing files during this audit. It was never a source of replay inputs. I left it running. The requested command, with OPENBLAS_NUM_THREADS set to 1 in the environment, was

```text
python -B -W error::RuntimeWarning verify_offline.py --digest 95dfa4e6087b6981f1dac3d26ca06ed92da1d60437bd72af00d09f58054aef67
```

Windows, Ryzen 9 5950X, Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8, four verifier workers. The two requested runs were sequential, 21:23:02 to 21:32:12 and 21:32:13 to 21:42:19 UTC, to the nearest second. I independently read and hashed the fresh products during each run before its temporary directory was retired.

| Cold copy | Elapsed s | Exit | Stderr bytes | Checks | Distinct regenerated products matching the seal |
|---|---:|---:|---:|---:|---:|
| 1 | 550.30 | 0 | 0 | 49/49 | 12/12 |
| 2 | 605.33 | 0 | 0 | 49/49 | 12/12 |
| 3, additional installation | 551.58 | 0 | 0 | 49/49 | 12/12 |

The first two stdout streams are identical, 6,186 bytes, SHA-256 `edcd6ca98365968b493e31a29ee8a92631b71e18804fb060822dc03adccbcba1`. The 12 products cover results, controls, maps, verdict, four texts and four PNGs. The same fresh verdict is checked against two sealed locations. For example, the new results hash is `b75f0fa64ce86711e574824a995c245517f8470534252d245493c758eeea638d`, the maps hash is `b61bc143c429bc848704d3104e874b23784b75d6c1113ad81677667109af25c6`. The 29 arrays meet the verifier's schema. It permits masked pixels in specified images. Exact comparison to regeneration is essential.

To meet the R1 second-installation request I also made a clean virtual environment with its own interpreter copy and fresh pinned dependencies in scratch. This third replay started during the tail of run 2. Its stdout hash and all 12 individual file hashes also match. The verifier exercises Python network guards. This was process isolation on one host. It does not establish OS-level network containment, platform independence or external authenticity of self-generated receipts. Measurement and rendering regenerate the products. They do not retrieve the public archives or repeat the entire survey and literature review. A passing byte comparison can repeat a scientific error.

### Independent command-line attacks

For each case I copied the release afresh, changed only the indicated files and rewrote the complete sorted manifest from disk, except for the first missing-file case. I ran the unmodified verifier with the original external pin and again without it. I did not call its forgery helpers. Every modified manifest passed my local content inventory. I ran all 15 nonempty combinations of the synchronized E edit, invalid map, false output verdict and false report, plus the single-location E edit and both missing-file cases. All 36 processes rejected the changes with zero stderr bytes.

| Change | With pin | Without pin | Diagnostic without pin |
|---|---:|---:|---|
| First E alone, +0.005 in orbit.rows[0] | 1 | 1 | Report, changes and figure 2 disagree |
| First E in row, orbit.y[0] and Feb/Mar bin together | 1 | 1 | Same presentation failures |
| maps.npz set to the five bytes EMPTY | 1 | 1 | Invalid archive |
| Output verdict says 2016 target S/N zero and pass true | 1 | 1 | Verdict copies differ |
| REPORT.md set to `orbit 0, position 0` plus newline | 1 | 1 | Report differs |
| Map, verdict and report together | 1 | 1 | Verdict and map fail before rendering |
| All three plus the three-copy E change | 1 | 1 | Same early failures |
| Remaining six two-way and three three-way combinations | 1 each | 1 each | Invalid map, disagreeing verdict or regenerated presentation mismatch |
| Remove data/pred_2016.json, keep list | 2 | 2 | Missing input named |
| Remove it and reseal 112 entries | 2 | 2 | Same missing input named |

The E change was -3.0399225476085223 to -3.0349225476085224. The resealed manifest digests for the synchronized E and the triple attack were respectively `d30165dd0097824721d2ccb9de0962c53172edff639253dee38cf1136daa8602` and `6f8237fd324a80fe0992fec036cc4054871975c2721f6443ddc61cb544e0d2d9`. Pinned product changes fail the digest. The missing file stops both modes with the sole line `Cannot start: data/pred_2016.json is missing`. Both R1 false accepts are closed. The built-in comparison also rejects E with downstream text rebuilt. Without a trusted pin the guarantee is only internal agreement.

The README time estimate is reasonable as an order of magnitude. I did not establish the 1.1 GB memory requirement or reproduce the cross-CPU claim. The operational checks are distinct from the 19 scientific gates. In the clean replay 18 return true. Only `gates.open_path_excluded.pass` is false. Source removal gives HST 4.2, CFHT 2016 3.7 and 2023 2.6. A stationary replacement gives 4.4 versus 14.0 for HST, and gains 2.0 versus 467.6 for CFHT. Wrong alignment gives 3.8 in 2016. A simulated line reverses the preference, 3.5 versus 18.5. HST alone loses the useful speed limit. These perturbations test the intended failure directions.

## 2. Pixel evidence and the detector correction

### Hubble visit idy62f

I re-read the eight public FLC cutouts from the STScI public HST mirror, [example product](https://stpubdata.s3.us-east-1.amazonaws.com/hst/public/idy6/idy62ffiq/idy62ffiq_flc.fits). For idy62ffiq through idy62ffpq, 824,328 SCI values after the stored 0.1 electron rounding and all corresponding DQ values agree. The visit has four 202 s F606W and four 242 s F814W exposures. Mean midpoint is MJD 59001.569254895. Sky motion is 28.595 px and the two detector spans are 5.792 and 4.016 px.

I also made a separate stack from the pixels, using masked, robust Gaussian fits for the primary, per-filter median normalization, symmetric four-scale rejection, a soft 2.5 px aperture and annular scatter. In a search across the ring, the only peak over 7 beating both rivals by a factor 1.5 was (+62,-10) pixels. I get 10.884 following the target, 1.997 following the sky, 5.531 following the detector. My subpixel fit gives (-2.22086,-1.01827), within 0.007 of the release. Recomputing the aperture maps on the packaged stacks gives 11.459, 2.231 and 5.411. All four ring peaks over 7 are included among the six inspected by the code. The other conspicuous (+65,+44) has 7.36 versus 7.29 on the detector. The fallback near (+62,-10) in `hst.measure` is unused on this visit.

The released displacement (+61.57803,-10.37959) maps to (-2.222507,-1.011779), 2.441973 at PA 245.523 degrees, projected 84,427.33 km at the adopted distance. The first and last exposures have extreme positive excursions, S/N 89.22 and 27.13. Their cosmic-ray classifications are photometric (above 15), with no DQ flag at the companion core. The independent robust stack is important here. The six remaining S/N values are 3.94, 4.18, 6.18, 2.66, 4.37 and 4.89. The two filter measurements use three frames each, 0.15674 ± 0.01894 and 0.17896 ± 0.02579, S/N 8.28 and 6.94. The color difference is 0.144 ± 0.204 mag. HST injection recovery is 145/150 with axis errors 0.00674 and 0.00612. The adopted 0.020 per axis is defensible. This closes the HST motion, frame and filter checks.

### 1909513p, 11 March 2016

I requested a new [CADC cutout](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc%3ACFHT%2F1909513p.fits.fz&CIRCLE=206.506404%20-9.070381%200.029) of the processed 16AP05 gri.MP9605 product, CCD00. This is the archived science image used as raw input to the reduction. WCS followed by a local pixel alignment places the 841 by 482 packaged array at zero-based (x,y) = (154,146) in the 1,136 by 668 live array. All 405,362 pixels agree exactly. The live FITS WCS reader warns about legacy RADECSYS and DATE-OBS versus MJD-OBS. I used the archive timing table independently.

The packaged sky median is 2,959 ADU and 1.4826 MAD is 47.4432 ADU. A whole-column five-scale rule, with no companion coordinates or orbit input, selects **28, 29, 396 and 397**. The first two are remote. The relevant pair has medians 0 and 4,474, deviations -62.37 and +31.93 scales. Column 396 is zero in every row. Even the minimum on 397 is 4,331. The same pattern persists over the full live cutout at x = 550,551. These indices depend on the crop. The companion falls near x = 403.9 in the packaged frame. The general mask is justified by the pixels alone.

I held R1's own primary, static reduction and joint estimator fixed, changed the suspect columns to missing in the sky-subtracted array before the fit and repeated the same three-frame bin. This isolates most of the effect from the change of estimator.

| Test | E | N |
|---|---:|---:|
| R1 baseline | -3.38678 | +0.63758 |
| R1 mask 396 and 397 only | -3.05662 | +0.76273 |
| R1 widen to 395 through 398 | -3.05669 | +0.76349 |
| R1 mask comparison columns 393 and 394 | -3.38678 | +0.63758 |
| R1 mask 399 and 400 | -3.38772 | +0.65867 |
| R1 omit the frame from the bin | -3.08780 | +0.77117 |
| R2 with both nearby columns restored to the input of the estimator | -3.02490 | +0.79155 |
| R2 as sealed | -3.03992 | +0.78706 |
| R2 omit the frame | -3.03892 | +0.81026 |

The **release-to-release displacement is 0.37770**. The two-column intervention under R1 gives **0.35308**. Under R2 the effect is **0.01567** because the new stack already resists extreme pixels. Masking 396 alone leaves the bright column and pulls the R1 fit to (-3.931,+0.614). Masking 397 alone recovers the two-column position. Thus the R1 bias is real. The mask alone cannot explain the entire 0.38 shift and chi-square change. Weights, epoch estimates, errors and estimator changed too. The detector rule is transferable. Its adoption was retrospective.

The Gaia receipt for this frame uses four stars, rms 0.08155, scale +0.2096%, rotation -0.1188 degrees, differential effect 0.00943 at 3.2 and target minus JPL (+0.0858,+0.1446). The largest listed differential effect in the set is 0.01179. This cannot explain the R1 shift. I used the sealed Gaia matches and their replay, without remeasuring a fresh Gaia field.


## 3. CFHT estimator, controls and tests on withheld frames

### Which rules are common

I traced [the protocol](bundle_p2_v2/data/protocol_v2.json) through `epochs.py`, `fields.py`, `pipe.py`, `target.py`, `join.py` and `verdict.py`. I checked the intermediate results saved in scratch during regeneration against [all 1,200 rows](bundle_p2_v2/outputs/controls.csv). There is no missing trial. I recalculated the count conditions at full precision including the distance of each strongest peak from the planted position.

* There are 11 science frames in 2016, with 1925985p failing primary recovery, leaving 10 nights from 4 February to 7 July. The static check links 41 of 50 references. In 2023 there are 27 frames, 2869580p fails the PSF step and 26 enter the search.
* `plant` adds a same-frame star or PSF model, scaled to the measured primary, with Gaussian photon noise of variance signal/gain, to a copy of the input after the fixed invalid-pixel determination. This precedes sky subtraction, registration, static removal, PSF and primary measurement. The supplied offsets include the target pointing error, averaged for the 2023 track. A pass has up to 14 or 25 artificial primaries. The 2016 locations vary by frame. In 2023 the track is translated. Empty means no artificial secondary. Real field sources remain. The positive trials add ratios 0.172002 and 0.156424 at random angles and radii 1.5 to 4.0. The fitter does not start from the injected answer.
* I find the same path via `ready`, `Field`, `test`, `combine`, `find`, `promoted` and `refine` for field 0 and artificial fields j+1. The map grid is 0.1. Reject absolute static light above 0.30 of the primary per frame and pixel, clip both sides at 3.5 frame errors around the median, inverse-variance stack, require at least half the weight. Standardize by median and 1.4826 MAD at radii 1.5 to 5.7. Find 7 by 7 local maxima between 1.2 and 5.0. Eligibility requires 90% searchable area. Promotion requires S/N at least 5 and at least 1.5 times the runner-up. The peak is interpolated by local parabolas.
* The fitting stage follows promotion. Reject a frame if it disagrees with the others by over 4 sigma anywhere within 0.6 of the peak, iterate up to four times. This second rejection should be mentioned alongside the protocol's “only cosmic-ray rule”. Frame 2869561p is retained for discovery and removed at 10.883 sigma for the position, leaving 25. An S/N recalculated after that removal cannot be used for the search count.
* The verdict adds a separate maximum-static-light condition at the 2023 **target** peak. This is absent from the control promotion predicate. The map treatment is identical. The full acceptance logic is stricter for the target. Keeping the contaminated highs makes the operational control count conservative on that dimension. Calling the entire end-to-end decision identical is too strong.

| Result | 2016 | 2023 |
|---|---:|---:|
| Target strongest / next | 7.086076 / 3.539449 | 6.194256 / 2.439085 |
| E, N at search peak | -3.131461, +0.660097 | -0.383337, -1.733780 |
| Searchable fraction / maximum static at peak | 1 / 0.122387 | 1 / 0.270474 |
| Strongest without static mask | 6.753084 | 6.143360 |
| Empty raw at least as high | 0/300 | 4/300 |
| Empty promoted at least as high | 0/300 | 3/300 |
| Same among eligible | 0/294 | 2/274 |
| Valid empty fits after search | 293 | 297 |
| Pair peak within 0.35 | 283/300 | 274/300 |
| Also promoted | 226/300 | 150/300 |
| Also eligible and promoted | 226/300 | 145/300 |

Both targets pass. At the refined 2023 position (-0.488990,-1.906278) I get S/N 6.330 and maximum static 0.27726. The old 0.301 problem has gone. Removing the static mask gives the same 0 and 3 promoted highs. If I additionally impose the target's peak veto on all eligible nulls I find 0/208 and 0/172. I retain the original denominators for adjudication. The quoted 94.3% and 91.3% are localization fractions. End-to-end recovery is appreciably lower, particularly in 2023.

The 2016 static ratio is -0.00655 ± 0.01012. Star controls give median ratios 0.000101 and 0.007644 for 77 and 27 stars. The HST F606W and two CFHT ratios give chi-square 0.297 for two degrees of freedom. In 2023 the primary moves (-2.48451,+0.87083) per hour, 14.776 over 5.6124 hours. Free relative drift (-0.10309,+0.03253) per hour gains 56.282 versus 52.803 co-moving. The difference 3.479 passes 11.8. The fixed-sky gain is 1.049. Restoring static light gives signed gain -15.85. The common-motion inference has support well beyond just the standardized high pixel.

### Failure modes in the controls

The three promoted 2023 highs are IDs 22, 177 and 227. S/N values are 16.824, 19.067 and 19.612. ID 177 fails eligibility. Maximum static ratios are 1.125, 1.608 and 2.217 and primary centering errors about 5.31, 8.86 and 6.53 px. ID 155 has 16.634 against 16.130 and fails contrast. These are serious primary confusions. I repeated these fields with one artificial primary at a time, keeping the random placement. The three highs persist at 16.97, 19.83 and 20.20. ID 155 changes from 20.59 px centering error to 0.185 and S/N 3.23. Inspect the effect of simultaneous planting and primary association.

Matching the input flux does not match all final depths. In 2016 the numbers of empty fields with 7, 8, 9 and 10 frames are 2, 17, 102 and 179. In 2023 the numbers with 15, 25 and 26 are 25, 25 and 250. Pair trials there use 16, 22 and 26 frames in the same proportions. Losses cluster by pass. Requiring 26 empty frames gives 3/250 (1.20%) and eligible 2/231. This sensitivity check would miss the all-field threshold. The declared test still passes exactly at 1%. Publish depth strata and recheck with matched retention. I would not discard any of the three high cases.

**The claimed independent blocks are unverified and the statement that they share no pixels is false.** I repeated the greedy selection at 10/0.187 = 53.476 px using the recorded placements. I get 0/14 and 1/52, the latter ID 22, with minimum distances 56.00 and 55.64 px. The relaxed 2016 selection allowing overlap in up to half the frames gives 0/299. The radius of the search alone is about 27 px. The PSF convolution extends another approximately 11 px, with interpolation, normalization to 5.7 and the frame noise estimate over a window up to 181 by 181. Static templates and calibration are shared. Of the nominally selected pairs, 54/91 and 65/1,326 get closer than 78 px in at least one frame. The recorded centers establish overlap risk. The correlation strength remains unknown. An illustrative 78 px cut leaves 0/4 and 1/30 and still shares calibration.

For independent Bernoulli draws the one-sided 95% exact upper endpoints would be 19.26% and 8.80% on those 14 and 52, 0.994% and 2.564% on all 300, 1.014% and 2.280% on the eligible sets. The arithmetic works to the displayed rounding, but even in the ideal model the eligible 2016 endpoint exceeds 1%. The experiment has not established those coverage probabilities. Use disjoint effective footprints or account for dependence at the exposure, batch and sky-region levels. None of these counts is a survey-wide false-alarm probability.

### Were the measurements held out?

The complement supplies the discovery map. In `refine` the fitting rejection sees the full stack before the use-mask restriction. Registration, primary track and static subtraction can also use information across the split. I restricted the actual field to training frames before refinement. All 12 reported training positions survive this change. All ten 2016 complements promote, with S/N 6.048 to 7.449. All reserved fluxes are positive, nominal combined S/N 7.152. These leave-one-out predictions have overlapping training sets.

For 2023 I recover the two forced ratios 0.16399 ± 0.02649 and 0.17029 ± 0.03556, S/N 6.190 and 4.789. The complementary searches give 3.998 versus 3.973 and 6.061 versus 2.522. The first half promotes when used for the search. The second half alone fails. In an additional test I split the 26 retained raw images into separate groups of 13 **before** reducing each half, rebuilding templates, PSFs and primary tracks separately. The two search maxima are 5.116 and 4.922. Cross-forcing at the other half's location, keeping the static cut without clipping the test flux, gives 0.18884 ± 0.03483 (9 retained) and 0.27384 ± 0.04027 (12). Both are positive. The latter is vulnerable to the known cosmic ray. This supports repeatability. Describe this as an internal split test and isolate training completely in the released procedure.

The protocol is dated 19:34:32 UTC. Its change log records target inspection before adding the fit at 19:38:08, discarded timing passes before the 19:41:35 data-mask change and a 19:43:15 column amendment. The [local freeze](r2_remediation/protocol_v2_freeze.txt) at 19:43:16 records SHA-256 `06e8b8073a5a6d4bf4b5f5ff7b73fc6e1d858fcd05cd1b5c3fed264f07ce3b99`. Say “before the retained trials”. This is a retrospective, internally dated rule. The record and my pixel tests give no basis for alleging selective removal of inconvenient retained fields.


## 4. Timing, error budget and independent short-arc dynamics

### Receipts and clocks

* I queried the [CADC archive](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/) for the 53 CFHT shutter starts and exposure lengths, including the 2017 list. All match the new table at the reported precision. Start plus half-duration agrees with the printed archive midpoints to within 43 microseconds. The actual metadata minus those midpoints spans about -1.018 to -0.058 s in 2016, under 5 microseconds in 2023 and -0.894 to -0.109 s in 2015. The 1942441p case needs “about one second” in the report. The retained metadata are close approximations to midpoints.
* [The new receipt](bundle_p2_v2/receipts/provenance/times_and_places.json) supersedes [the old check](bundle_p2_v2/receipts/from_revision_2/third_check/provenance.json), which remains historical. I queried [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) anew at all 73 stored UT epochs, including 20 DECam. The calculated places agree to returned precision. The maximum differences from recorded CFHT positions are about 0.290 in 2016 and 0.137 in 2023. Adding a second half exposure to the first two 2023 queries moves them by 0.110315 and 0.110344. The operative double addition is fixed. The archive helper scripts still expect the omitted 2017 NPZ for a full rebuild. Retain the original release or supply the metadata separately.
* I also checked all ten Horizons vectors, light times and heliocentric states at the listed reception and emission epochs. The sites are 568@399, 500@-48 and W84@399, with 500@399 for forecasts. The returned digits agree. The epoch conversion uses integer leap offsets and 32.184 s. A separate Astropy UTC to TDB conversion finds a residual of at most 1.621 ms over the five fitted epochs and two forecasts, consistent with omitting the periodic TDB minus TT. For the auxiliary 23 April 2015 epoch I get **+0.99846 s**, from using 68.184 instead of 67.184 s before the June leap second. The track conversion also uses a fixed 69.184 s. Use a dated time scale conversion for every row. The 2015 error does not enter the five-point fit.
* The [JPL small-body record](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015%20GD59&alt-des=true&phys-par=true&full-prec=true) gives orbit 2, SPK 50835607, epoch JD 2461200.5, a = 44.654342 au, e = 0.0898882 and i = 3.196847 degrees. Johnston's rounded 44.592, 0.091 and 3.20 lack a specified osculation epoch. Use the first solution for sight lines and the explicit second convention for the Hill calculation. The difference is immaterial here. These elements alone do not classify a resonance.

### Rebuilding the likelihood

I took the five positions directly from [results](bundle_p2_v2/outputs/results.json), checked the CFHT weighted epochs from the frame measurements, and rebuilt the error matrix in interleaved E,N order.

| MJD UTC | Frames | E | N | sigma E | sigma N |
|---:|---:|---:|---:|---:|---:|
| 57432.331875 | 3 | -3.039923 | +0.787064 | 0.14477 | 0.17472 |
| 57493.613811 | 3 | -3.085682 | +0.642215 | 0.13069 | 0.14711 |
| 57550.283216 | 4 | -3.171046 | +0.609163 | 0.13243 | 0.11620 |
| 59001.569255 | 8 | -2.222507 | -1.011779 | 0.02000 | 0.02000 |
| 60050.421130 | 25 | -0.488990 | -1.906278 | 0.06584 | 0.06921 |

In 2016 I get 120 planted pairs with all three positional bins fitted at S/N at least 3. In 2023 I get 155 fitted at S/N at least 5, of which 150 are within 0.6. I used the six- and two-component errors about truth in blocks A transpose A divided by sample size, with no mean subtraction. This retains bias and correlations within the selected recoveries. “Tails left in” needs the conditioning specified, especially the five excluded 2023 fits and nonrecoveries. Add independent diagonal variances 0.012 squared for CFHT and 0.020 squared for HST.

I recomputed refraction with the stated air density, refractivity law and wavelength approximation 0.3976 to 0.8144 microns, tilting the spectrum for 0.25 mag. The displacement is -0.040534 at unit tangent of zenith distance. Projecting on the weighted zenith directions gives

```text
g = (-0.000955,-0.022762, -0.000224,-0.022251, -0.022509,-0.024626,
      0,0, +0.010912,-0.026909)
```

Adding the single outer product g times g transpose recovers all 100 entries of C to 3.5e-18 square arcsec. The eigenvalues run from 0.000400 to 0.036001. The matrix is positive definite. The chromatic term is a model of a shared color error. A two-filter color alone cannot validate a precise broad-band dispersion curve.

### Fitting the five positions

I wrote an independent solver using the time of emission (TDB less light time), changing sight lines, exact spherical angle differences and full Cholesky whitening. The reference triad is east, north, away at HST, scaled by 34,573.403512 km per arcsec. The relative times in Julian years are -4.296341, -4.128552, -3.973406, 0 and +2.871602. I optimized the six rectilinear components. For gravitating paths I used multistart least squares, velocity direction, a fraction of escape speed for closed paths, or speed squared equal to escape speed squared plus asymptotic speed squared for open paths. I solved the elliptic and hyperbolic anomaly equations by bracketed roots and used the parabolic cubic at zero excess energy. Direct DOP853 integration of the fitted states agrees in chi-square to better than 1e-8. Both mass fits allow log10(M/kg) from 17 to 19.3. The brightness fit also charges the squared deviation from log10(7.5e17) in units of 0.25 dex.

| Family or speed at infinity in m/s | Brightness fit, data | Including mass cost | Flat log mass |
|---|---:|---:|---:|
| Closed | 0.609684 | 0.626157 | 0.474102 |
| 0, parabolic | 1.183735 | 1.461785 | 1.111009 |
| 1 | 2.918441 | 3.437557 | 2.846679 |
| 1.5 | 5.060618 | 5.111543 | 5.036167 |
| 2 | 8.400262 | 8.456256 | 8.363183 |
| 2.5 | 13.664597 | 14.085907 | 13.361501 |
| 3 | 21.409173 | 22.436389 | 20.688158 |
| 5, lower minimum found in R2 | 53.202337 | 85.689543 | 53.202337 |

The three-dimensional line with parallax gives **41.44543058** and the data-only improvement is 40.83575. The other reproduced comparisons are 40.7 for a line subject to solar tide, 149.8 at fixed target distance, 171.2 for a fixed spatial vector, 1,493.8 for one in the sky plane and 1,525.3 for a fixed angular offset. Dropping successive 2016 bins and refitting the line with the corresponding submatrices gives 34.220, 34.706 and 34.781. Dropping 2023 gives **0.563**. In the released sensitivity reruns the improvement remains 17.6 or 17.9 when the respective CFHT errors are doubled but falls to 12.2 at five times the color uncertainty. The curvature depends particularly on 2023.

The best brightness-constrained ellipse has a = 110,644 km, e = 0.01098, apocenter/Hill = 0.35927 and 2020 speed 0.70554 m/s. Its mass penalty is 0.01647. The conditional chain medians for brightness and flat log mass differ markedly, respectively a about 106,354 and 130,284 km, e about 0.346 and 0.737, mass about 0.958 and 4.671 times 10^18 kg. The allowed upper end depends on the imposed apocenter cut. A best fit is far from a uniquely measured orbit.

**Independent line experiment.** I redrew the 400 cases from the recovered 2016 error sextuples and 2023 pairs with NumPy seed [11,1], fresh Gaussian frame and HST terms and a scalar normal multiplying g. I refitted the perspective line for each simulated data set centered on the fitted line. The 2.5, 50 and 97.5 percentiles are 0.392, 2.810 and 13.240. The maximum 18.46309 is below even the observed difference. Since the closed residual sum of squares is nonnegative, **0/400** can exceed either statistic, independently of any optimizer for the alternative. The nominal one-sided 95% upper frequency is 0.746% under independent simulation from this generator. No survey trials correction or probability of binding follows. The replay gives 363/400 simulated closed fits at least as high as observed.

**A missed minimum.** The published 5 m/s brightness result is 84.95685 on the data, 89.81034 including the prior. One admissible competing state in the release convention is

```text
(E, N, away in arcsec equivalents, their rates per Julian year, log10 mass in kg)
(-2.211292668, -1.032875075, 12.858258523, 1.123335619, -0.461398565, 4.925217591, 19.300000000)
```

This reaches the better value in the table at the upper mass edge. The improvement persists just inside the boundary. The free-mass fit already finds that branch. Seed each prior from the other and trace both depth signs. The discrepancy changes an advertised optimized row but has no material effect on the low-speed crossing.

**Meaning of the speed profile.** I checked 22 speeds through 20 m/s under each mass rule and refined the crossing at a cost increase of 9 above the corresponding closed minimum. I obtain **2.124507 and 2.129794 m/s**, agreeing with 2.124451 and 2.129822 to the scan precision. Write “about 2.12 and 2.13 m/s at infinity”. A literal strict inequality at the rounded 2.12 in REPORT or 2.1 in README is too strong. These are model-dependent profile crossings, with no calibrated confidence level or proof of a global optimum. README, REPORT and VERDICT now distinguish asymptotic speed from the instantaneous speed. For example, 2 m/s at infinity gives 2.19356 m/s at HST. The quoted conditional present speed of a closed solution is a different quantity.

The best open minus closed costs on the tested grid are **0.835628 and 0.636907**. The weaker difference is far below 9. I confirm `gates.open_path_excluded.pass = false`, `comoving_secondary_found = true` and `permanent_binding_shown = false`. Rectilinear passage is rejected. Gravitational flyby remains viable.

### Hill test and encounter prior

R1 gate 15 is now named `inside_hill_sphere` and comes sixteenth in the generated order, after 14 Claim 1 gates and `bound_orbit_fits`. I used 44.592 times 0.909 au times the cube root of M/(3 solar masses). The median Hill radius is 303,778.9 km. Dividing 84,427.33 km by this gives 0.277924. Using the **lower 2.5% quantile of mass alone** gives **0.4048142**. The three 2016 projections are 109,046, 108,202 and 111,803 km, with maximum upper ratio 0.536078. In 2023 the projection is 67,812 km. Both tested ratios pass 1 without orbit conditioning. This closes the circularity. A projected separation inside the radius is necessary for the proposed configuration and cannot establish the true depth or energy.

I integrated the accessible fraction of spherical shells in a cylinder of radius 6 times 43,700 km and half-depth one million km. With 205 targets, 50 bodies per cubic au and 100 m/s dispersion per axis, the velocity-shell volume including focusing gives 3.63656e-9 expected slow passages. Filling the bound velocity sphere within the Hill radius at the assumed phase density gives 3.36428e-11, consistent with the released 3.36439e-11. **“Below 3e-11” is numerically false.** Use about 3.4e-11. The geometric expectation at any speed is 0.00132249. One disruption per target per 4.5 billion years with 100 years of visibility gives 4.56e-6.

The [CFEPS estimate](https://arxiv.org/pdf/1108.4836#page=2) supports the starting count of about 8,000 main classical objects to Hg 8. The extrapolated counts, velocity law near zero, capture occupancy and disruption clock are assumptions. The high corner of the supplied density and dispersion grid reaches about 0.004. The R1 request for an empirically calibrated encounter population remains open. These conditional calculations do not supply odds against a correlated fragment, recent separation or a common-origin population.

## 5. Blocking defect in the 100,000 year experiment

**I reproduce the numbers as program output. I reject them as verified survival counts.** The problem is in [survive.py](bundle_p2_v2/gd59/survive.py), inside the mutual two-body drift, before applying another tidal kick. It does not enter the short-arc optimizer.

I recovered the exact inputs used by [more.last](bundle_p2_v2/gd59/more.py) during replay. For each prior concatenate the 79,840 columns from seed 1 and 79,840 from seed 2 and select `np.linspace(0,159679,200).astype(int)`. The 200 states in the published map archive are a different subsample, every sixth of a 1,200-point grid. They are unsuitable for reproducing these particular counts directly.

The model follows a prescribed eccentric heliocentric ellipse and applies the linear solar tide by kicks. The default drift is one Julian year. The code checks at the ends of steps 1, 11, ..., 99,991, using a post-kick velocity. The far loss criterion uses distance exceeding 1.5 Hill radii computed at heliocentric semimajor axis. The near flag uses a **bound osculating pericenter** below 500 km. It is a proxy sampled at intervals. It cannot certify uninterrupted avoidance of close approaches, a physical collision, stability against planets or survival over Solar System age.

| Method over 100,000 yr | Brightness, far / near / survive | Flat log mass, far / near / survive |
|---|---:|---:|
| Sealed solver, 1 yr | 7 / 12 / 181 | 14 / 5 / 181 |
| Replace only drifts failing the invariant below | 5 / 14 / 181 | 4 / 0 / 196 |
| Independent C++ solver, 1 yr | 6 / 12 / 182 | 4 / 0 / 196 |
| Independent C++ solver, 0.5 yr | 4 / 14 / 182 | 4 / 0 / 196 |
| Independent C++ solver, 0.25 yr | 5 / 13 / 182 | 4 / 0 / 196 |

I kept the same 200 starting states per prior and the same physical inspection years in the independent rows. I used the HST triad as an inertial basis, a separate f,g propagator with the actual anomaly derivative, up to 60 iterations and explicit failure on residual or drift energy error. No such check failed. Running inspection every ten **steps** instead also gives 182 and 196 survivors for these three step sizes. Some individual outcomes and loss types are sensitive. I use these counts as numerical diagnostics only. The original shorter 10,000 year test gives 182 versus 183 and 196 versus 196, with only 199 and 198 outcomes agreeing. A close aggregate count there misses the error.

### Isolation and one-step reproducer

For each Kepler drift I compared w = 2/|r| - |v|²/mu before and after the step. I flagged |r0| times the absolute change in w above 1e-8. I instrumented the two original 200-state batches separately, with the original numerical environment. There were **16 and 806 failing state-steps**, respectively. The largest differences from the universal-variable calculation were **1,047.43 and 7,923.82 km**. In the second row of the table I substituted `orbit.move(..., True)` only when this check failed, leaving the kicks and decisions intact.

In `kepler_step` the eccentric-anomaly derivative is floored at 0.05, updates are clipped to ±1 and iteration stops after at most 12 passes. There is no final convergence test or fallback for an unconverged ellipse. Near periapsis the true derivative can be much smaller than the floor. In brightness sample 148, zero-based concatenated column 118756, drift 2304, I find a residual of -0.00059225647 and true derivative 0.01037585. The free-mass sample 184, drift 1566, gives another error of 106.81 km.

Run this example with `python -B` in a scratch copy of the release. Positions are km, velocities km/s, mu km³/s². There is no tide inside this test.

```python
import gd59.env
import numpy as np
from gd59.survive import kepler_step
from scipy.integrate import solve_ivp

r = np.array([-27176.52603303486, 24765.138096542527, 52122.41638671752])
v = np.array([0.00040592224156146936, -0.0005529860972098119, -0.001107556791898234])
mu, dt = 0.07179930823702675, 31557600.
norm = np.linalg.norm
def energy(p, u):
    return u @ u / 2 - mu / norm(p)
def rhs(t, y):
    return np.r_[y[3:], -mu * y[:3] / norm(y[:3])**3]
a, b = kepler_step(r[:, None], v[:, None], np.array([mu]), dt)
q = solve_ivp(rhs, (0, dt), np.r_[r, v], method="DOP853",
              rtol=3e-14, atol=1e-16)
assert q.success
p, u = q.y[:3, -1], q.y[3:, -1]
print(energy(r, v), energy(a[:, 0], b[:, 0]), energy(p, u))
print(a[:, 0], p, norm(a[:, 0] - p))
```

I get initial specific energy -2.77008150e-7 km²/s², released final **+8.50152772e-7**, independent final -2.77008150e-7. The respective endpoints are (1359.105,198.059,-24.882) and (1744.662,716.801,799.354), separated by 1047.431 km. The universal-variable result agrees with DOP853 to 1.5e-9 km. This isolated sign reversal is sufficient to block certification even if an aggregate count happens to stay fixed.

Retain the qualitative finding that a majority survives this simplified experiment. Recompute the published counts, including the 38/54 brightness-prior wide subset, after requiring a safeguarded root solve, residual and conserved-quantity tests, failure logging and a synchronized event check with step refinement. Export the exact initial states and outcomes. Do not equate 200 selected chain columns to 200 independent measurements. Also reconcile the code's “at least half” with the rule “more than half” and check apocenter explicitly in the bound-fit gate, which currently tests the chi-square alone. Neither boundary issue changes this object's gate today.

## 6. Forecasts and prospective falsification

I propagated each of the four regenerated 159,680-state families using orbital elements and bisection of the anomaly equation, with geocentric directions at 00:00 UTC on 1 May 2027 and 1 May 2028 (MJD 61526 and 61892). The five marginal percentiles of E, N and separation agree within 7.1e-11 arcsec and the two-dimensional covariances within 3.5e-13 square arcsec. The 1,200 stored plotted points per family agree within 4.24e-7 arcsec after float storage. The long-term drift defect is separate from this calculation.

| 1 May | Family | Median E (central 95%) | Median N (central 95%) | Median radius (central 95%) | E,N correlation |
|---|---|---|---|---|---:|
| 2027 | Closed, brightness | +1.89 (-0.74 to +2.30) | -1.63 (-2.79 to +1.46) | 2.54 (0.85 to 3.50) | -0.780 |
| 2027 | Closed, flat log mass | +1.23 (-3.21 to +2.25) | -0.69 (-2.79 to +2.05) | 2.16 (0.54 to 3.88) | -0.886 |
| 2027 | Open, brightness | +2.59 (+2.01 to +3.54) | -2.56 (-3.37 to -0.13) | 3.68 (2.77 to 4.39) | +0.358 |
| 2027 | Open, flat log mass | +2.58 (+1.98 to +3.64) | -2.54 (-3.37 to +1.40) | 3.67 (2.79 to 4.47) | +0.189 |
| 2028 | Closed, brightness | +2.25 (-1.72 to +2.87) | -1.23 (-2.89 to +1.88) | 2.65 (0.90 to 3.97) | -0.812 |
| 2028 | Closed, flat log mass | -0.51 (-3.90 to +2.78) | +0.24 (-2.87 to +2.17) | 2.22 (0.68 to 4.34) | -0.840 |
| 2028 | Open, brightness | +3.37 (+2.66 to +4.61) | -2.69 (-3.70 to +0.40) | 4.37 (3.29 to 5.33) | +0.257 |
| 2028 | Open, flat log mass | +3.35 (+2.58 to +4.71) | -2.66 (-3.70 to +2.27) | 4.37 (3.30 to 5.50) | +0.082 |

Marginal medians cannot be joined as a physical path. Use matched columns across dates. I rebuilt the nearest-neighbor test with a 6,000-member closed library, 1,500 draws, seed 4 and 0.05 arcsec Gaussian errors per coordinate. The 97.5% distance thresholds for one and two seasons are 0.06448 and 0.13607 for brightness, 0.07207 and 0.14089 for flat log mass. The open draws outside are 1,026/1,500 and 1,166/1,500 (68.4% and 77.7%), then 1,042/1,500 and 1,216/1,500 (69.5% and 81.1%). Closed test points are sampled from the library itself. This is a conditional illustration. It does not estimate the power of a continuous refit or of the three-visit observing plan.

The [prospective rule](bundle_p2_v2/REPORT.md) correctly abandons single-image refutation. It specifies two nights in spring 2027 plus another season in spring 2028, tracking or short exposures, at least 7 arcsec in all directions, raw injections at the measured ratio over all angles from 0.5 to 7, and 95% recovery over allowed places. It requires nondetection on both nights and again in 2028 in qualifying searches, or demonstration that the historical source is fixed on the sky. With new astrometry it rejects the worse family at a difference of at least 9 under **both** mass assumptions, restricting closed fits to the Hill domain.

Three clarifications are needed before observations.

1. State the 2028 cadence and how to count a partially successful set. Score recovery per visited region, brightness and epoch with the actual detection and linkage rule. A single aggregate 95% localization fraction can hide an entire missed direction.
2. Under flat log mass the closed family has 3,341/159,680 inside 0.5 and 44 beyond 7 in 2027, then 2,176 inside and 109 beyond in 2028. The open family has 423 and 1,065 beyond 7, reaching 12.92. A missed source in an uncovered, blended or faded configuration is inconclusive. A repeated adequate null challenges the persistent detectable association. It cannot erase past pixels. Quantify joint coverage over tracks.
3. Predefine the signed difference on a joint refit using old and new correlated errors, how the mass penalty enters, and equality at 9. The current gate uses **greater than** 9 and discrete open speeds. The proposed rule says **9 or more**. Optimize continuously including the parabolic boundary and alternative branches. If the priors disagree, leave the question open. A confirmed detection alone cannot prove permanence.

## 7. Archive reconciliation, selection history and V0

### HST 15648

I made a fresh [MAST](https://mast.stsci.edu/portal/Mashup/Clients/Mast/Portal.html) `Mast.Caom.Filtered` query for HST proposal 15648. It yields 1,696 distinct public observation IDs, 205 target strings and 848 exposures in each filter. I differenced those IDs against the 1,672 original run 03 stamps. The only omissions are the following 24 exposures. I retrieved their FLC science and quality pixels independently, checked target and filter, hashed hwide, hfast, hload and stage2 against run 03 and ran the supplied three-target search in scratch. The resulting records equal the [coverage receipt](bundle_p2_v2/receipts/survey/hst15648_coverage.json) including the listed competing peaks.

| Target | Visit | Exposures | Primary S/N | Motion statistic in px | Peaks above 5 | Pass stage 1 | Eligible |
|---|---|---:|---:|---:|---:|---:|---|
| 2001 FL193 | idy60w | 8 | 33.513 | 3.070 | 51 | 0 | No, too little motion |
| 2004 VA131 | idy667 | 8 | 3.641 | 18.306 | 50 | 0 | No, primary too faint |
| 2004 VB131 | idy60m | 8 | 83.568 | 21.360 | 0 | 0 | Yes |

The statistic is the maximum displacement from the mean. The cuts are S/N at least 8 and motion greater than 4 px. Target recoveries go from 190 to **192** and testable names from 171 to **172**. No new wide candidate goes to stage 2. Only VB131 supplies an additional eligible null. FL193 and VA131 cannot be treated as clean exclusions. The known close pair at VB131 is a different search problem.

I recounted the [selection history](bundle_p2_v2/receipts/survey/selection_history.json) against the original results. Nine stage-two targets yield four positives, 2006 CH69, 2004 PW117, 2005 EO304 and GD59. The first three are known. I checked the earlier records without rerunning all 1,672 images. The 11/804 false tracks come from 134 objects. The 18 injection cells total 477/1,184 across 148 objects, with unequal recovery including cells at 14/49 and 7/13. The ten initial approaches, added detector veto after hot pixels, one object taken to other archives and later field experiments have different trial units. This is a useful ledger. No single global significance or survey completeness follows.

### Internal file and weak years

[The prediction](bundle_p2_v2/data/pred_2016.json) has SHA-256 `effdae085c2070629a2915941bc4923e3d304a5a162246190e9c0f3c4c532c13` and agrees with run 03. The internal time is 13:28:52 UTC, before the 13:31:50 cutout record. That ordering is consistent with the account. Neither timestamp proves first access. The three-epoch prediction used preliminary HST, 2023 and a weak 2018 feature. The original numerical rule covered **2015 and 2016** and included S/N at least 3, ratio 0.08 to 0.30 and peak ranking. Replace “only the 2016 search area” in the limitations with both years.

The 2016 rectangle after the 0.2 margins is [-4.727,-1.541] by [+0.0007,+1.497], 6.4408% of the annulus. It is not a calibrated joint 95% region. With static sky removed, the historical statistic yields rank 1, S/N 7.1851, ratio 0.1720 and 0/29 turned boxes passing. Leaving sky in gives 7.8036 and 10/29. The separate uniform search also succeeds. For 2015 the corresponding results are 3.3974 with 10/29 and 3.7357 with 17/29. These rotated boxes share data. Nine frames enter the 2015 box test, eight the forced value 0.122 ± 0.037. The uniform peak is 2.912. In 2018 it is 2.919, with forced ratio 0.129 ± 0.059 in 20 frames. Neither promotes. Both years have zero weight in the five-epoch likelihood. Selection history still matters.

### Priority and scale of the separation

The [frozen Johnston table](bundle_p2_v2/receipts/priority/johnston_2026-12-22.json) is dated **22 December 2026**. The cited HTML digest `1227b48ccb2ea00f91cb8a6775c61a974a1625bce3d1e607daf871f55386e9d7` agrees with the prior evidence and the [20:21 UTC priority record](bundle_p2_v2/receipts/priority/search_v0_2026-12-24.json). My later [live combined listing](https://johnstonsarchive.net/astro/asteroidmoonsall.html) already said **24 December**, SHA-256 `8e6be44093fc4a213e6fe1dd7db0f64723b174e6095e2e1ee9d03c603f01f03d`. I checked the TNO names, separations and dates with a tolerant parse including the malformed Logos cell and compared the extracted tables. All 223 TNO entries agree. Keep the dated snapshot and distinguish the later fetch.

The actual exclusion is **all five Pluto entries**, including Charon as well as Nix, Hydra, Kerberos and Styx. Hydra and Kerberos would otherwise enter at 64,738 and 57,783 km. Of 218 remaining rows, 189 have numeric separations. The large tabulated examples are 2001 QW322 at 103,500 km, 2005 EO304 at 69,700, 2003 UN284 at 54,000 and 2015 QL14 at 52,000. These mix orbital sizes and estimates. The GD59 values of 84,427, up to 111,803 and 67,812 km are projections at specific epochs. **No ordinal rank follows.** The current withdrawal of rank and class S is warranted.

I checked [Porter et al., Table 1](https://arxiv.org/pdf/2406.02808#page=6). The GD59 row has F606W 24.2, relative binary probability 0.048, a weak 0.6 px fit with ratio 19.4 to 1 and no binary flag. The present feature is at 62.45 px, about 6.38 to 1. The EO304 comparison is about 43 px. The contrast is 2.012 ± 0.131 mag. The implied companion is about 26.2 if 24.2 is the primary, or 26.4 if blended. Sizes 111 and 44 km depend on adopted total H, albedo and density.

My repeated V0 checks on 24 December included the [JPL satellite list](https://ssd-api.jpl.nasa.gov/sb_sat.api), [MPC](https://minorplanetcenter.net/db_search/show_object?object_id=2015+GD59), [CBET index](https://www.cbat.eps.harvard.edu/cbet/RecentCBETs.html), [SSOLS](https://www.ssols.space/data), Johnston and searches of arXiv, Zenodo, DataCite and OpenAlex for 2015 GD59, 2015GD59 and K15G59D. No earlier public claim to this wide source emerged. The metadata searches returned zero for those forms even though a full table mentions the object. No further alias appeared in the JPL record. The earlier SkyDex search remains prior evidence.

This is a **bounded negative V0 finding**. [Icarus 457, 117165](https://doi.org/10.1016/j.icarus.2026.117165) was available to me as metadata only. ADS returned 401, the live Grundy page 404 and the archive lookup identified 21 November 2025 as the closest snapshot. Conference tables, unindexed supplements and the HST and 23AP34 teams' unpublished knowledge remain open. No team was contacted. Priority cannot be guaranteed.

## 8. Visual inspection and numerical reconciliation

I opened all four sealed PNGs at their native resolution, inspected the plotted data, orientation, markers, clipping and text, and checked the annotations against the regenerated arrays and calculations. The four images regenerate byte for byte. The label and visibility findings below prevent blanket figure approval.

**[Figure 1, stacks](bundle_p2_v2/figures/fig1_stacks_and_controls.png).** North up, east left, axes out to 5, cross at the origin and circles of radius 0.6 checked. The circles mark the epoch fits. The CFHT annotations correctly give 10 nights and frames, 7.1 versus 3.5 and 0.17 ± 0.02 in 2016, then 6.2 versus 2.4 and 0.16 ± 0.03 with 25 fit frames on 16 April 2023. Add that the latter search used 26. The Hubble panel gives 1 June 2020, 11.5 in eight, F606W 0.16 ± 0.02 in three. The two comparison stacks correctly show 2.2 and 5.4. The 2016 static light rounds to -0.007 ± 0.010 and I get -3.06589, printed -3.1, by median subtraction and interpolation in the 2023 sky panel. The HST images are resampled, Gaussian-smoothed and multiplied by 100. Their displayed percentages are smoothed intensities. The other-night 2016 static array is scaled by the target epoch error. Its color bar should identify those units instead of implying a locally normalized independent S/N. The 2023 search peak and fitted circle center differ by about 0.20.

**[Figure 2, motion](bundle_p2_v2/figures/fig2_relative_path.png).** The values 0.6, 2.9 at 1 m/s at infinity and 41.4, with 7, 6 and 6 fitted numbers, are the appropriate data costs. The three 2016 bins, HST and 2023, prediction rectangle, inset and 25 conditional tracks agree. I integrated the displayed states separately and reprojected at the tabulated directions. The plotted paths agree within about 2.2e-7 arcsec. The 100,000 km bar is 2.8924 at the reference distance. The ellipses use axes of one marginal standard deviation in each principal direction, about 39% joint coverage for a bivariate normal. There is no material clipping of the main trajectories, though labels obscure parts of faint curves. The line-weight boundary is inaccurate. The thick path continues through MJD 60116.9992 (21 June 2023 UTC), the thin one begins at 60134.9992 (9 July), and the intervening 18-day segment is missing. The last sample 61952.9992 is 30 June 2028 UTC, effectively 1 July TDB. Join the pieces at the April observation and label the time scale.

**[Figure 3, controls](bundle_p2_v2/figures/fig3_matched_controls.png).** I counted all 300 histogram inputs each season, S/N ranges 2.396 to 5.627 and 2.282 to 19.612. The target lines 7.1 and 6.2, static fractions 0.12 and 0.27, annulus 1.2 to 5, counts 0/300, 0/294, 3/300, 2/274 and annotation on three offsets of 5 to 9 px plus one 16.6 versus 16.1 double peak agree. Those peaks have similar heights and differ by 0.50 in S/N. The lower labels give ratios 0.17 and 0.16, tolerance 0.35, 283 and 274 hits and 17 and 26 misses. Of the latter, **11 and 23 are outside the axes**, leaving only 6 and 3 visible. The printed exclusions are correct. To satisfy playbook section 6.1, show the full failures separately. “2016 artificial pairs” and “2023 artificial pairs” read as counts. Use “2016, 300 planted pairs” and likewise for 2023. A miss can be an offset peak. “Other peak stronger” overstates the diagnosis. Eligibility measures usable area, so attributing every failure to starlight is unjustified.

**[Figure 4, forecasts](bundle_p2_v2/figures/fig4_places_2027_2028.png).** Both dates and both mass conventions agree with section 6. At one decimal the 2027 closed/open radial intervals are 0.9 to 3.5 / 2.8 to 4.4 and 0.5 to 3.9 / 2.8 to 4.5. In 2028 they are 0.9 to 4.0 / 3.3 to 5.3 and 0.7 to 4.3 / 3.3 to 5.5. The 7 arcsec ring is a radius. The ±7.4 plotting square loses zero closed and one then two open points in the flat-log samples, as labeled. The brightness samples fit. These are counts in the displayed subsamples. The legend covers part of a reference circle. Move it outside the axes and provide a full-range view. The families visibly overlap.

## 9. Scale v1.0 ruling and disposition

**A · E2 · [OBJ] for the co-moving source and curved relative arc.** The combination of a resolved HST peak, six clean individual measurements, two filters, dated CFHT recoveries, separate instrumental motion tests, empirical controls, a surviving internal split and independent rejection of a perspective line supports a reusable object-level measurement. The follow-up value is comparable to the linkage and orbital contributions of 2025 OK742 (#369) and HSC-SXDS-26917 (#1451). The grade does not encompass a calibrated probability for the entire search. A convincing fixed-sky reconstruction, failed linkage under properly matched reductions or strong contradictory follow-up would reopen the inference.

**A · E1 · [OBJ] for lasting binding.** A very wide binary remains physically credible. The parabolic and slow hyperbolic fits, mass and depth degeneracies, conditional population assumptions and defective long-term test preclude stronger evidence for permanence. The weaker grade governs a combined assertion that depends on binding. New joint astrometry excluding the open family under both mass assumptions and a validated stability calculation would justify reconsideration. An outside confirmation must address the specific claim for which it is invoked. This internal audit cannot confer E3.

I agree with withdrawal of S. This is worth a dedicated study. The heterogeneous widths and unknown survey completeness do not establish a reference extreme comparable in evidential scope to the multi-opposition 2026 BT17 case (#1328). A uniform dated comparison or verified change to a population census could change the impact assessment. No first-discovery, ordinal, unique orbital solution or population claim is certified.

### Required before a new P2 seal

1. **Dynamics maintainer.** Add the one-step regression, protect nonconvergent drifts, publish per-state outcomes and repeat both long integrations with matched event times. Refit the open branches and correct the capture number. Keep model-dependent odds and the two evidence grades separate.
2. **Imaging maintainer.** Document the target-only predicate, depth and batch sensitivity. Supply actual disjoint footprints or account for correlation and qualify all rate bounds. Isolate withheld data before fitting or calibration and distinguish localization from promoted recovery. Retain all high nulls.
3. **Release owner.** Correct the clock approximations, freeze history, figures and threshold language. Specify joint coverage and inconclusive outcomes for the two-season test. Preserve the bounded V0 dates and access gaps. Preserve both existing bundles, publish any repaired release under a new external digest and repeat cold and adversarial tests.

The object merits follow-up. The numerical and control claims in this specific seal require correction before certification.

VERDICT: ASTRA_NEEDS_FIX
