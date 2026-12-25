A · E2 · [OBJ] | A · E1 · [OBJ]

# ASTRA_R3 independent verification of 2015 GD59

**25 December 2026 UTC. I certify the internal P2 measurement of the co-moving secondary and curved relative arc in revision 4, `bundle_p2_v3/`. I retain long-lived mutual binding as a candidate.** The two grades on line 1 apply in that order. A claim requiring both takes E1. The source warrants resolved follow-up. This ruling grants no priority, ordinal rank, external validation or authority to publish or submit astrometry.

The R2 energy reversal is gone. I recovered it in the archived solver, checked the replacement against a fresh integration, monitored all 303,876,110 drifts, and repeated the stability experiment with a separate solver. The largest fractional energy change in those drifts was 3.83e-13 in extended precision. The 1e-12 bound does fail on some synthetic stress cases outside those runs. The best line has chi2 41.4454. Both a closed orbit and a very slow gravitational encounter fit. The penalized differences between those last two families are just 0.836 and 0.637.

The weak link is the single CFHT night in 2023. It passes the declared empty-field cut at equality, fails the same cut at equal depth, and loses blind promotion in its second half. It survives tests of light at the position supplied by the opposite half, motion against the stars and consistency with HST and 2016. I attach no survey-wide significance to that conjunction.

I used [R2, especially section 9](ASTRA_R2_2015GD59_AUDIT.md), [the changes](bundle_p2_v3/R3_CHANGES_VS_ASTRA_R2.md), [VERDICT](bundle_p2_v3/VERDICT.json), [REPORT](bundle_p2_v3/REPORT.md), [README](bundle_p2_v3/README.md), [the red team record](bundle_p2_v3/RED_TEAM_AUDIT.md), [Scale v1.0, sections 1, 2 and 4](../../../DISCOVERY_CLASSIFICATION_SCALE.md) and [the playbook, layers 4 and 5, sections 6.1, 6.2, 6.7 and 6.8 and checklist](../../../PLAYBOOK_PRE_RELEASE_FORENSICS.md). I knew R2 and the proposed grades. This review is independent in calculation, internal in provenance and retrospective in selection.

| R2 section 9 | R3 disposition | Limits on the finding |
|---|---|---|
| 1. Dynamics | Closed for the reported counts, tested drifts, refits and conditional encounter estimates | The energy log uses a scale floor. The strict relative check passes on the science drifts. Synthetic stress tests expose the limit of that statement. Individual loss times can change. |
| 2. Imaging | Closed for source recovery and the stated descriptive counts | The geometric subsets are nominal. The six clean HST frames alone miss the detector contrast cut. Night isolation is qualified below. I tested stricter splits. No rate calibration or independent replication follows. |
| 3. Release | Closed for this seal, timing, figures, prediction record and two-season working rule | The older remediation directory has limited historical attestation. V0 stays bounded. Future test power is unknown. |

## 1. Custody and cold reproduction

I made the initial inventory before running any release code. I hashed the raw manifest bytes independently of the verifier, required unique safe relative names and exact agreement of the recursively enumerated file sets, checked each SHA-256, and checked for links. The [external record](r3_remediation/SHA256SUMS_DIGEST_V3.txt) and the independently supplied string agree. Counts exclude the manifest.

| Directory | Files | Payload bytes | SHA-256 of SHA256SUMS.txt |
|---|---:|---:|---|
| `bundle_p2` | 76 | 97,680,469 | `980dd42a265e9975c9bc9bb82b2d800857029f28d0a4d7cb9b537f221df2186c` |
| `bundle_p2_v2` | 113 | 97,445,176 | `95dfa4e6087b6981f1dac3d26ca06ed92da1d60437bd72af00d09f58054aef67` |
| `bundle_p2_v3` | 119 | 97,630,756 | `98964b6e4bf3f555c63781c421d4bd966f306601ffe6eaa85acc30feb8057bd8` |

The 11,786-byte manifest brings the third directory to 97,642,542 bytes, explaining 97.64 MB. Both earlier manifests match R2. The two copies of the v3 verdict agree. All 28 JSON files passed separate parsing with duplicate keys and nonfinite numbers forbidden. All 14 input hashes in results agree. Thirteen data files are identical to revision 3, including the seven image archives. The changed ephemeris is discussed in section 6. The five rows, observation vector and covariance matrix agree exactly across revisions 3 and 4. The 1,200 control rows agree on every common column. Revision 4 adds frame counts.

**Immutability scope.** I rehashed all five protected trees after both processes exited. Zero paths added, removed or changed in content, length or last-write time at nanosecond representation. This covers 77, 114 and 120 files including the manifests, all 7 prior remediation files and all 3,665 files of `run_07/` (821,846,242 bytes). The latter was inventoried only. For `r2_remediation/` my content fingerprint is `b2668f216f280c4d5caec79966543d52c9335a506c67e18f56795014f147b649` over 7 files and 13,209,434 bytes. Hash the UTF-8 concatenation, sorted by relative name, of each lowercase SHA-256, two spaces, relative name and LF. The [earlier pin](r2_remediation/SHA256SUMS_DIGEST_V2.txt) and [protocol log](r2_remediation/protocol_v2_freeze.txt) agree with R2. The [author's check](r3_remediation/verification_log.txt) records 7/7 unchanged across remediation. I found no independently retained pre-remediation inventory of all seven to verify that entire interval. The 100% match for those seven applies to my audit interval. I found no evidence of alteration.

I ran the following command twice, sequentially, from fresh copies in `D:/tmp_astra_gd59_r3/`. Each had empty, separate temporary, configuration and cache directories, no inherited PYTHONPATH, and OPENBLAS_NUM_THREADS set to 1. Windows, Ryzen 9 5950X, Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0, Matplotlib 3.10.8, default four workers.

~~~text
python -B -W error::RuntimeWarning verify_offline.py --digest 98964b6e4bf3f555c63781c421d4bd966f306601ffe6eaa85acc30feb8057bd8
~~~

| Copy | UTC start to finish | Elapsed s | Exit | Stderr bytes | Checks | Regenerated products |
|---|---|---:|---:|---:|---:|---:|
| 1 | 00:45:16.779 to 00:55:31.892 | 615.110 | 0 | 0 | 55/55 | 13/13 |
| 2 | 00:55:33.075 to 01:05:12.535 | 579.453 | 0 | 0 | 55/55 | 13/13 |

Both copies were unchanged at exit. Stdout was identical byte for byte, 7,258 bytes with SHA-256 `6a843194d54b080dd36615cf3d0f7a66b9a55824fcf89ddae89872e2b9aef654`. I independently watched the temporary `new/` directory and hashed results, verdict, maps, both CSVs, all four Markdown files and all four PNGs before cleanup. The single new verdict serves two sealed paths. Sample hashes are `e5297a039c34a551c5c340b7291689a4054d5db7624bc4fc8d4ef41a1535b02c` for results and `d96e1d8bf989f2704eeadb0739d6e8ab7a226bedf0eff3050ef8682700cd35fe` for maps. The 29 arrays pass the schema checks.

Measurement stages deny network access and reading sealed products via Python audit hooks. My separate archive queries ran outside the replays. These are fresh process and directory tests on one machine. They establish byte reproducibility on this numerical platform. They do not prove OS network isolation, cold physical disk caches, bit identity on other processors, or independent authenticity of receipts. The regeneration begins at cutouts. The original survey and priority search are separate.

### Independent corruption tests

I edited data and products only in scratch, restored clean bytes between cases and invoked the unchanged verifier as a process with the external pin and without it. I rebuilt sorted manifests independently where indicated. These trials exercise the command line in addition to the 28 resealed product changes built into each clean verification.

**32/32 rejected, zero stderr bytes in every trial.** Four exits were 2 for missing input, 28 were 1 for failed checks. Each entry below was run in both modes. For resealed changes the external digest fails unless the missing input already prevents startup.

| Changes and number of distinct cases | Pinned exit | Unpinned exit | Independent diagnostic without pin |
|---|---:|---:|---|
| Remove `pred_2016.json`, keep list or reseal without it (2) | 2 | 2 | Input named as missing in both |
| Flip one bit in CFHT 2016, duplicate a manifest line, add a file (3) | 1 | 1 | Wrong hash, duplicate, extra file respectively |
| Reseal invalid map, false output verdict or false report singly (3) | 1 | 1 | Invalid archive, unequal copies, regenerated report mismatch |
| Reseal those three together, then with synchronized E change (2) | 1 | 1 | Both verdict and map checks fail |
| Synchronized +0.005 arcsec E edit by itself, resealed (1) | 1 | 1 | Report and figure 2 disagree |
| Raise both binding grades, plant NaN, swap figure 2, restore old 5 m/s cost separately, resealed (4) | 1 | 1 | Derived verdict, finite JSON, rendering, derived verdict respectively |
| Change a last digit in each of survival and controls, reseal both together (1) | 1 | 1 | Complete regeneration names both CSV files |

The synchronized edit changes the first E in the row, the flat observation vector and the February/March bin from -3.0399225476 to -3.0349225476 arcsec. The triple changes the map to `EMPTY`, leaves a zero target S/N marked passing in the output verdict and substitutes `orbit 0, position 0` for the report. The strongest comparison is the last row, which can get past a self-consistent manifest and rendering. With no trusted pin even a successful replay would establish internal consistency only.

The planted scientific failures also fire. Removing the source leaves search S/N 4.2, 3.7 and 2.6 for HST, CFHT 2016 and CFHT 2023. Wrong alignment gives 3.8 in 2016. A stationary substitute gives 4.4 versus 14.0 for HST and gains 2.0 versus 467.6 for CFHT. A straight synthetic track gives 3.5 versus 18.5 in favor of a line. HST alone loses the speed constraint. Of the 19 science gates, all 14 for claim 1 and four of five for claim 2 pass. Only `open_path_excluded` fails, as it should.

## 2. The R2 counterexample and the 100,000-year experiment

### One step

I used R2 section 5 directly, brightness sample 148, concatenated column 118756, drift 2304. I checked every input against `CASE` in [survive.py](bundle_p2_v3/gd59/survive.py). In km, km/s and seconds these are

~~~text
r = (-27176.52603303486, 24765.138096542527, 52122.41638671752)
v = (0.00040592224156146936, -0.0005529860972098119, -0.001107556791898234)
mu = 0.07179930823702675 km^3/s^2
dt = 31557600
~~~

I integrated dr/dt = v and dv/dt = -mu r / |r|^3 without the Sun using SciPy DOP853, rtol 3e-14 and atol 1e-16. The reference endpoint in km is (1744.66164056, 716.80121888, 799.35355650). The initial specific energy v²/2 - mu/|r| is -2.77008150383058e-7 km²/s².

| Drift | Final energy, km²/s² | Position error, km | Built-in single-case result |
|---|---:|---:|---|
| Archived [revision 3](bundle_p2_v2/gd59/survive.py) `kepler_step` | +8.50152771668925e-7 | 1047.431084 | fail |
| [Injected old drift](bundle_p2_v3/gd59/faults.py) | +8.50152771668925e-7 | 1047.431084 | fail |
| Revision 4 `drift` | -2.77008150383083e-7 | 1.69804e-9 | pass |
| Independent DOP853 | -2.77008150382879e-7 | reference | separate integration |

The new velocity misses by 3.47e-15 km/s. The binary64 single-case routine measures a fractional energy change of 8.7486e-14. Evaluating the same returned coordinates with 60 decimal digits gives 1.28465e-13. Both pass. The angular momentum vector change relative to its norm is 7.31e-16. One negative step returns within 4.64e-10 km and 1.41e-17 km/s. I passed the actual archived function to `step_test` separately. This rules out a regression that fails only a caricature of the old function. The 40,000 random forward trials give maxima 1.9735e-13 and 1.7911e-15 on the two logged scales.

The elliptic root starts in [M - e, M + e], uses a stable derivative and bisects when the next iterate leaves the bracket. The drift checks the residual below 1e-13 and both scaled invariants below 1e-12. I made the returned residual stay at 1e-6 in an isolated process. It divided until `StepError` on call 13. Divided substeps would run with logging disabled, so the top-level counters would need care in a run with retries. The nearly parabolic and unbound branch calls the separate universal solver and supplies zero in the elliptic residual slot. Its invariants are checked. The logged root maximum describes the elliptic solves.

### Every production drift, including escaping states

I reconstructed the input matrix from [survival.csv](bundle_p2_v3/outputs/survival.csv) and checked all 400 seven-component states bit for bit against the fresh chains. For each prior, concatenate seeds 1 and 2, each 79,840 columns, and select `linspace(0,159679,200).astype(int)`. The 200 figure states use a different grid. I ran each step size and the seed 9 perturbation again, instrumenting the actual before and after states. I compared all 1,600 outcomes and loss years to the CSV. Zero discrepancies.

**A numerical wording correction matters here.** Write w = 2/r - v²/mu. The code reports abs(delta w) divided by max(abs(w0), 1/max(r0,r1)). That denominator exceeds abs(w0) on 90,601,592 drifts. For the literal relative energy test I used abs(delta w / w0) without a floor. The distinction applies even to some ellipses well away from parabolic. The solar kicks change osculating energy physically and are outside both tests.

| Step, yr | State drifts | Maximum logged | Maximum fractional change in w, binary64 | Universal branch |
|---|---:|---:|---:|---:|
| 1 | 37,880,104 | 1.28342e-13 | 2.25776e-13 | 2 |
| 0.5 | 75,803,506 | 9.11911e-14 | 3.51938e-13 | 26 |
| 0.25 | 152,119,928 | 1.33974e-13 | 5.20079e-13 | 64 |
| 1, perturbed | 38,072,572 | 1.43788e-13 | 1.61042e-13 | 15 |

I found no subdivisions, nonfinite relative errors, sign flips or drifts reaching 1e-12. Largest relative angular momentum error using the initial momentum norm was 4.63e-15 or less. Maximum logged equation residual was 1.333e-15 rad or less. Thus the literal requirement holds on these runs. Quote 1.44e-13 as the maximum scaled statistic. The maximum measured fractional change in w rounds to 5.20e-13. The implementation alone cannot promise that fractional bound for arbitrary nearly zero energy.

**Independent arithmetic check on every production drift.** I also intercepted the raw vectors at entry and return from `drift`, evaluated v²/2 - mu/|r| directly in compiled code and checked that all classifications and years were unchanged. With 53-bit arithmetic the largest fractional change was 5.75843e-13. Evaluating the same binary64 states in extended precision with a 64-bit significand gives the following maxima, in the same row order as the table. I rechecked the four extremal pairs with 60 decimal digits.

| Step, yr | Extended precision maximum | Decimal check on selected extremum |
|---|---:|---:|
| 1 | 2.44111e-13 | 2.44122e-13 |
| 0.5 | 3.44731e-13 | 3.44728e-13 |
| 0.25 | 3.82742e-13 | 3.82743e-13 |
| 1, perturbed | 1.70505e-13 | 1.70513e-13 |

The differences between diagnostics arise from rounding and cancellation. The extended check has **0/303,876,110 violations** and no energy reversals. The production conclusion is robust to the choice of arithmetic.

### Limits of the random regression

I additionally evaluated both endpoints of all 40,000 random trials in each direction using `Decimal.from_float`, precision 60, and direct kinetic minus potential energy. There are **7 forward and 57 reverse intervals above 1e-12** in strict fractional change, maxima 2.27782e-12 and 5.10837e-12. Neither direction shows a sign flip. In the reverse test 64 top-level steps requested subdivision. The returned full interval can accumulate substep error. The random regression uses the forward scaled invariants and separately checks return position. A passing regression cannot guarantee 1e-12 fractional energy for every synthetic input.

For reproduction use seed 5 in `step_test`, zero-based trial 19386, one Julian year. The maximum in both directions comes from this state.

~~~text
mu = 0.01550250511858352
r = (-21.721671786680197, -18.886773472097474, 2.1364491245102553)
v = (-0.0172113008904282, 0.0009738334421019188, 0.027873742083241046)
~~~

The initial separation is just 28.86 km and the semimajor axis about 224,392 km. Subtracting nearly equal kinetic and potential terms in ordinary precision conceals the difference. All seven forward exceptions have pericenters below 95 km. Seventeen reverse exceptions have pericenters above 500 km. This is worth fixing in general-purpose solver documentation and tests. The production trajectories are evaluated separately above. The synthetic examples neither reproduce a spurious escape nor change a reported classification.

### Survival and refinement

Each triplet is **left / close / survived**. Wide means initial apocenter at least half the perihelion Hill radius. I checked every loss against years 1, 11, ..., 99,991 and 100,000, with the terminal half kick removed from the stored staggered velocity for inspection.

| Step, yr | Brightness | Wide survivors | Flat log mass | Wide survivors |
|---|---|---:|---|---:|
| 1 | 5 / 14 / 181 | 38/54 | 4 / 1 / 195 | 12/16 |
| 0.5 | 4 / 15 / 181 | 38/54 | 4 / 0 / 196 | 12/16 |
| 0.25 | 5 / 13 / 182 | 39/54 | 4 / 0 / 196 | 12/16 |
| 1, start perturbed by factors 1 ± 1e-12 in parameter coordinates | 6 / 12 / 182 | 39/54 | 4 / 0 / 196 | 12/16 |

I also wrote and ran a separate C++17 propagation in the HST east, north, away basis. I used dimensionless universal anomaly x, A = 2 - r v²/mu, B = r dot v / sqrt(mu r), with r denoting magnitude in scalars. I solved U1 + B U2 + U3 = dt sqrt(mu/r³) by safeguarded Newton iteration, using trigonometric or hyperbolic functions and small-argument series. The f,g update and two explicit half kicks use a solar position propagated from its initial state. The independent solver tested the time equation and a 1e-8 tolerance on r0 abs(delta w), the R2 diagnostic. Its measured maxima were 1.50e-15 on the scaled equation and 1.22e-11 on that drift diagnostic. The stricter 1e-12 result above is for the released drift.

| Independent step | Brightness | Flat log mass |
|---|---|---|
| 1 | 5 / 14 / 181 | 4 / 0 / 196 |
| 0.5 | 4 / 14 / 182 | 4 / 0 / 196 |
| 0.25 | 5 / 13 / 182 | 4 / 0 / 196 |

I recover the R2 182 and 196 at both finer steps. Only two of 1,200 classifications differ from the unperturbed release, brightness 148 at half a year and flat 135 at one year. Both change from close to surviving. Twelve loss-year fields differ including those two. Within the release, 197 and 199 states keep their classification across the three step sizes. Brightness 19, 148, 158 and 165 and flat 135 account for all classification changes including the perturbation. Exact event times for these samples have little authority.

The far flag means distance above 1.5 Hill radii computed at heliocentric semimajor axis. Close means a sampled bound osculating pericenter below 500 km. This is a linear solar tide experiment with a prescribed eccentric heliocentric orbit. It can miss excursions between inspections, includes neither planets nor passing bodies and gives no age or collision probability. The samples are selected chain columns. The fractions are diagnostics conditional on having chosen closed orbits. I verified that modifying the minimum to exactly 100/200 or the energy statistic to exactly 1e-12 fails the corresponding gate.

## 3. What the arc constrains

### Independent fit

I used the five epochs in [results](bundle_p2_v3/outputs/results.json), interleaved E,N, in arcsec. The 2016 groups of 3, 3 and 4 exposures give (-3.039923, +0.787064), (-3.085682, +0.642215) and (-3.171046, +0.609163). The HST and 2023 positions are below. I reconstructed the full covariance from the recovered pairs and the stated common color vector. My marginal errors are (0.14477, 0.17472), (0.13069, 0.14711), (0.13243, 0.11620), (0.02000, 0.02000) and (0.06584, 0.06921). Minimum eigenvalue 0.000400 arcsec².

I wrote a separate forward model in the orthonormal HST frame, scale 34,573.4035 km per arcsec. I propagated from the light-time corrected HST epoch, rotated into each observer's local basis, differenced spherical directions with atan2, used delta RA times cos Dec and delta Dec, and whitened by the Cholesky factor. I used Brent's method on the universal time equation and nonlinear least squares from multiple depths of both signs. The six-dimensional straight line includes perspective, distance and parallax. It gives **41.445431**. The sealed solar tide version gives 40.7344. A fixed angular offset costs 1525.29.

For an open trajectory I fitted three coordinates, two velocity angles and log10 mass, setting v² = 2 GM/r + u². Here u is speed at infinity. For closed fits I freed the velocity vector and checked the resulting energy and apocenter. Both mass fits restrict log10(M/kg) to [17, 19.3]. Brightness adds the squared logarithmic deviation from 7.5e17 kg in units of 0.25 dex. Flat log mass drops this term. All entries below are my fits.

| u, m/s | Brightness, position chi2 | Brightness, total | Flat log mass |
|---|---:|---:|---:|
| Closed | 0.609684 | 0.626157 | 0.474102 |
| 0 | 1.183735 | 1.461785 | 1.111009 |
| 1 | 2.918440 | 3.437557 | 2.846679 |
| 1.5 | 5.060618 | 5.111543 | 5.036167 |
| 2 | 8.400262 | 8.456256 | 8.363183 |
| 2.5 | 13.664600 | 14.085907 | 13.361501 |
| 3 | 21.409176 | 22.436389 | 20.688158 |
| 5 | 53.202337 | 85.689543 | 53.202337 |

**The 5 m/s correction is real.** Revision 3 found 84.956853 for the positions, 89.810342 with mass. I found that local minimum too. At depth +12.85826 arcsec and the mass ceiling 1.99526e19 kg I get 53.202336737 and 85.689543186. The seal has 53.202336772 and 85.689543196. The improvement in the objective actually minimized is 4.12. This high-mass branch is a poor fit and a warning about boundary solutions.

[The new search](bundle_p2_v3/gd59/more.py) exchanges starts between adjacent speeds, mass assumptions and depth signs. The grid settled in two passes. The free-speed optimizer caps u at 30 m/s, starts at speeds through 3 m/s and returns 0.0000019 and 0.0000151 m/s. I separately let u run from zero without an upper bound, starting on all seven branches. Both fits went effectively to zero. This corroborates the parabolic minimum within the search, with no global guarantee. My best open total minus best closed total is **+0.835628 and +0.636907**. Profiling to closed total plus 9 gives 2.124507 and 2.129794 m/s. The sealed 2.124451 and 2.129822 agree to the final bisection spacing. Use about 2.12 and 2.13 m/s at infinity. There is no calibrated confidence interval or present-speed limit here.

The two best closed apocenters are 0.35927 and 0.35988 of the perihelion Hill radius. Before imposing the orbital cutoff the projection of 84,427 km gives median 0.27792 and upper 97.5th percentile 0.40481 for projected distance divided by Hill radius. The largest 2016 projection, about 111,803 km, gives upper 0.53608. This removes the earlier circular argument. A projected distance supplies only a lower bound on three-dimensional separation. The conditional fitted medians themselves move from about 106,000 to 130,000 km in semimajor axis and 0.35 to 0.74 in eccentricity when the mass assumption changes.

The replay gives 0/400 simulated lines as bad in chi2 or in the line versus closed difference, and 363/400 simulated closed fits as bad in closed chi2. These are finite simulations conditional on correct identification. Doubling 2023 or 2016 errors leaves excess line costs 17.9 or 17.6, above the working 16. Five times the color uncertainty gives 12.2. Removing 2023 gives a line cost near 0.6. Rejecting that line depends on linking the last point. Gravity permits an excellent unbound fit.

### Conditional chance estimates

I integrated in spherical shells intersecting the cylinder of radius a = 262,200 km and half-length L = 1,000,000 km. My shell fraction is max(0, min(1,L/r) - sqrt(max(0,1-(a/r)²))). At each radius I integrated the velocity shell between escape speed and sqrt(escape speed² + u²) for the open case, and the velocity ball below escape speed out to the perihelion Hill radius for temporary capture. I used the Gaussian peak phase density, 205 targets, 50 objects per au³, 100 m/s dispersion per axis, the reference mass and u = 2.129822 m/s.

| Quantity across the survey | Independent expectation |
|---|---:|
| Geometric coincidence at any speed | 1.32249e-3 |
| Slow open passage | 3.63656e-9 |
| Temporary capture, upper occupancy in this model | 3.36428e-11 |
| Recently separated, 100 years per 4.5 billion | 4.55556e-6 |

The sealed capture integral is 3.36439e-11, a relative difference of 0.0032%. **About 3.4e-11** is correct. The old inequality below 3e-11 was false. This quantity is an instantaneous expected number. A rate per year would need a residence model. The extreme grid reaches about 0.0036 for slow passages at 50,000 per au³ and 10 m/s. Correlated fragments, local density and the slow tail remain serious assumptions.

Read the change log's statement about grades narrowly. [The code](bundle_p2_v3/gd59/verdict.py) explicitly uses the sum of open and capture expectations and the breakup expectation, each below 1e-4, as a prerequisite for classifying claim 2. The sum test is slightly stricter than testing its two components separately. None enters claim 1 or supplies posterior odds. The D test separately controls the binding flag. A future upgrade would also require updating the fixed class strings and explanatory text.

## 4. Pixels, photometry and astrometric identification

### HST WFC3/UVIS, 1 June 2020

I fetched all eight calibrated FLC exposures of program 15648, visit idy62f, from the STScI public collection, [idy62ffiq](https://stpubdata.s3.us-east-1.amazonaws.com/hst/public/idy6/idy62ffiq/idy62ffiq_flc.fits) through idy62ffpq. I compared the 321 by 321 cutouts at the recorded origins against SCI,1 and DQ,1. All 824,328 science values agree after the stored rounding to 0.1 electron. All DQ words, filters, exposure lengths and starts agree. Four exposures are 202 s in F606W, four are 242 s in F814W.

I built a separate stack from those checked cutouts. I used the DQ mask, median backgrounds, soft L1 Gaussian centroids of the primary, per-filter median normalization, bilinear sampling, symmetric four-noise clipping and inverse variance weights. No primary fallback was needed. I used a soft 2.5 px aperture, scatter in a 16 to 92 px annulus, and the strongest comparison value within a 5 by 5 neighborhood in each of the sky and detector stacks. I searched without a companion starting coordinate.

| Extraction | Target S/N | Sky | Detector | E, N in arcsec |
|---|---:|---:|---:|---|
| Separate extraction | 11.2487 | 2.5544 | 6.0795 | -2.22194, -1.01366 |
| Remeasured release stacks and release fit | 11.4589 | 2.2313 | 5.4111 | -2.22251, -1.01178 |

Only one peak cleared 7 and 1.5 times each comparison in the separate search, at (+62, -10) px. The two positions differ by 0.002 arcsec. The sealed subpixel displacement (+61.57803, -10.37959) px maps to separation **2.441973 arcsec**, PA 245.523 degrees east of north, 84,427.3 km projected. The packaged search examined six peaks. The rival at (+65,+44) has 7.36 versus 7.29 on the detector. The positional fallback near (+62,-10) was unused. Residual signal in the detector stack is expected given spans 5.79 and 4.02 px on the detector versus 28.60 px on the sky.

The first and last exposures have apparent companion S/N 89.22 and 27.13. The photometric outlier cut catches both even though DQ does not flag the companion core. They belong in the stack audit and are excluded from clean photometry. The other six have S/N 3.944, 4.183, 6.185, 2.665, 4.368, 4.894. The clean designation here refers to the companion. Three primary cores carry flags. I recover the release ratios 0.15674 ± 0.01894 and 0.17896 ± 0.02579. The difference in color, about +0.14 ± 0.20 mag, is weak. Injections recover 145/150 with axis errors 0.00674 and 0.00612 arcsec. The 0.020 arcsec allowance is reasonable.

**Removing both photometric outliers weakens the HST motion screen.** I repeated the aperture search after removing the first exposure, the last, and both, recomputing filter normalizations and centering the comparison tracks on the retained frames. The two seven-frame tests pass, 9.84 versus 5.82 and 10.93 versus 6.59 on the detector. With six, target 9.238, sky 2.174 and detector 6.766 give a contrast of only 1.365, below 1.5. The position (-2.21885, -1.01850) is within 0.008 arcsec of the main result. My independent six-frame stack also misses contrast, 8.99 versus 6.74. The stated gate is on all eight, followed by photometry on the six. Do not claim that the six alone repeat that gate.

I tested a fixed detector blemish more directly in the six retained images. In identical 45 by 45 native pixel patches around the candidate I profiled a constant per frame, one positive Gaussian amplitude per filter and a common position within ±5 px of the reference. I used frame scatter weights, the same masks for all three motion models, and a grid followed by local refinement. At width 1 px and a symmetric ten-noise cut, weighted residual reductions are 164.73 for target, 36.39 for detector and 28.23 for sky. At widths 0.85, 1 and 1.15 px and cuts of six and ten noise scales the target always gains at least 159 and neither rival exceeds 41. This local diagnostic uses the detected neighborhood. It supports the motion despite the contrast sensitivity. The simplified PSF, correlated pixels and prior selection preclude interpreting these gains as tail probabilities.

### CFHT MegaCam

I fetched the [CADC cutout of 1909513p](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/caom2ops/sync?ID=cadc%3ACFHT%2F1909513p.fits.fz&CIRCLE=206.506404%20-9.070381%200.029). All 405,362 pixels of the archived 841 by 482 array match the corresponding CCD00 subarray starting at zero-based (154,146). Column medians for 396 and 397 are 0 and 4474 against sky 2959. These defects lie only about 7 px from the source. I accept the distinction between the 0.35 arcsec mask-only shift measured by R2 in the old estimator, the overall 0.38 arcsec change including the other revisions, and the 0.016 arcsec effect in the robust estimator. Discarding that exposure entirely gives line 39.4, closed 0.6. For this frame the four Gaia stars give scale +0.2096%, rotation -0.1188 degrees and differential effect 0.00943 arcsec at 3.2 arcsec. The maximum over the ten 2016 frames is 0.01179. I used the supplied Gaia matches and the sealed pixels for the rest of the CFHT reductions.

| Target | Available / searched / fitted | Peak / next S/N | Peak static fraction | Fitted E, N in arcsec | Ratio |
|---|---|---|---:|---|---|
| 2016, ten nights used | 11 / 10 / 10 | 7.0861 / 3.5394 | 0.12239 | -3.13146, +0.66010 | 0.17200 ± 0.02375 |
| 16 April 2023 | 27 / 26 / 25 | 6.1943 / 2.4391 | 0.27047 | -0.48899, -1.90628 | 0.15642 ± 0.02552 |

The full reductions lose 1925985p and 2869580p before search. In 2023 the 26-frame search maximum is at (-0.38334, -1.73378). Frame 2869561p stays in that search. The second, four-sigma check within 0.6 arcsec finds a 10.883 sigma excursion and drops it only for the fit. The shift is 0.202 arcsec. Using the resulting S/N 6.330 for control counts would be wrong. The combined flux consistency test with HST F606W gives chi2 0.2973 for two degrees of freedom.

At the 2016 sky positions other nights give -0.00655 ± 0.01011 of primary light on 41 cutouts. The median same-offset signals around 77 and 27 stars round to 0.000 and 0.008. Individual outliers exist. Over 5.612 hours in 2023 the primary moves 14.776 arcsec. The co-moving gain of 52.803 exceeds the better fixed-sky gain 1.049 by 51.754. Allowing relative drift improves it by only 3.479 for two extra parameters, below 11.8. Small local curvature errors on the fitted drift are unreliable. The sky alternative fails on the actual gain.

## 5. Control honesty, isolation and linkage risk

I matched all 1,200 [control rows](bundle_p2_v3/outputs/controls.csv) including four-decimal rounding to full-precision reduction records. I independently classified the fields, rebuilt the masks for counts and checked the null and injection arrays against [maps](bundle_p2_v3/outputs/maps.npz). The common search masks absolute static fraction above 0.30 per frame and pixel, clips both tails at 3.5 sigma, requires at least half the weight, and normalizes by median and scaled MAD in 1.5 to 5.7 arcsec. The search covers 1.2 to 5 arcsec. Eligibility means at least 90% searchable. Promotion requires S/N at least 5 and at least 1.5 times the runner-up. The additional all-frame static veto at the peak applies only to the 2023 target. The two targets have fully searchable rings.

| Empty fields meeting or exceeding target S/N | 2016 | 2023 |
|---|---:|---:|
| Before promotion | 0/300 | 4/300 |
| Promoted, all | 0/300 | **3/300** |
| Promoted, eligible | 0/294 | 2/274 |
| Promoted, target depth | 0/179 | **3/250** |
| Promoted, eligible and target depth | 0/177 | 2/231 |
| Promoted among eligible passing the extra static cut | 0/208 | 0/172 |

The declared all-field cut is inclusive, so 2023 passes exactly at 1%. At equal depth it fails at 1.2%. The eligible subset passes at both depths. Removing the static mask gives 0 and 3 promoted highs again. The 2016 empty fields have 7, 8, 9 and 10 frames in counts 2, 17, 102, 179. In 2023 the 15, 25 and 26 frame counts are 25, 25, 250. Shared loss of whole batches matters. The extra veto changes the denominators and cannot be substituted after looking.

The promoted high fields 22, 177 and 227 are at full depth in separate batches 0, 7 and 9 of 25, S/N 16.824, 19.067 and 19.612. Field 177 is ineligible. Primary centroid errors 5.31, 8.86 and 6.53 px support confusion with the planted primary. The three remain high individually, about 16.97, 19.83 and 20.20. Field 155 has 16.63 versus 16.13, fails contrast, and falls to 3.23 alone. None was removed. A ratio near 0.16 makes these particular gross failures poor descriptions of GD59. It cannot exclude every blend.

| Planted companions, denominator 300 per season | 2016 | 2023 |
|---|---:|---:|
| Strongest peak within 0.35 arcsec | 283 | 274 |
| Also promoted | **226** | **150** |
| Also eligible | 226 | 145 |

At full depth 2016 has 171 located and 143 also promoted out of 176. For 2023 the counts are 233 and 132 out of 250. Requiring location, promotion, eligibility and the extra target veto gives 115/300 in 2023. The 80% gate concerns location alone. The code still uses `recovered_all` internally for location. The label and arithmetic in the verdict are correct. A 91% completeness claim would be false.

### What the spacing test actually measures

I reproduced the greedy subsets in field number order from the recorded planting offsets. The entries are promoted at least as high as the target divided by subset size.

| Nominal exclusion distance checked over frames | 2016 | 2023 |
|---|---:|---:|
| Center distance at least 10 / 0.187 px, nominally 10 arcsec | 0/14 | 1/52 |
| At least 92 px center to center | 0/3 | 1/17 |
| More than 204 px along at least one axis | 0/1 | 0/6 |

**The old use of 14 and 52 as independent pixel sets and the resulting limits is withdrawn.** [Protocol notes](bundle_p2_v3/receipts/PROTOCOL_NOTES.md) supersede the erroneous frozen sentence. I get one-sided 95% binomial upper limits of 0.994% and 2.564% for the whole sets, 1.014% and 2.280% for eligible fields and 25.01% for 1/17, only in the hypothetical independent trial model. Shared exposures, templates, noise estimates and primary fits rule out interpreting these numbers as calibrated bounds. Neither the sign nor size of the dependence correction was estimated. There is no justified survey false-alarm probability.

**Residual wording defect.** The new labels about no common pixel still exceed what the spacing algorithm establishes. I repeated both empty-field reductions, recorded fitted centers in every exposure and verified unchanged field records. The 2016 three stay at least 92.06 px apart. In the 2023 set of 17, fields 22 and 80 fall below 92 in all 26 common exposures, minimum 87.7748 px in 2869581p. Applying the same greedy rule to fitted centers gives **1/18**, dropping 80 and 134 and adding 109, 279, 295. The six larger squares retain minimum integer separation 208 along at least one axis.

Across 28 and 3,520 pair and frame comparisons, a conservative circular bound on the local footprints cleared all except those 26. I checked the suspect pair directly on each detector grid, mapping the 5.7 arcsec region through the actual Jacobian, including the 4 by 4 interpolation stencil and the radius 11 px PSF. There were zero intersections of those local footprints in 26 frames. The y distance is at least 87.748 px against at most 43.497 px reach per side. Spline prefiltering and shared reductions still preclude a literal independence inference. Call these **nominal spacing subsets**. They serve as sensitivity examples only. Neither the declared counts nor either grade depends on their disjointness.

### Withheld data

- **2016.** The released subsets withhold the science map before search, outlier choice and position fitting. Other sky patches from the same dates can already have entered the static references. I removed the whole UTC date from the input list and from reference ties before calibration, then reran each training search. With 7 to 9 training frames all ten promoted, S/N 5.742 to 7.390. The held flux was positive ten times, combined S/N 7.15129 versus 7.15186 in the release. The training sets overlap heavily.
- **2023.** Conditional on the 26 accepted filenames, the 13 plus 13 split precedes the separate alignments, static templates, PSFs and primary tracks. First half 5.11579 versus 2.82275 passes. Second half **4.92167 versus 2.39264 fails promotion**. Forced at the other half's position the ratios are 0.18884 ± 0.03483 (9 frames) and 0.27384 ± 0.04027 (12). Removing 2869561p gives 0.18433 ± 0.04252 (11). All exceed the stated three-sigma forced criterion. I also split all 27 original images 13 plus 14 before the full-night rejection. Peaks were 5.116 and 4.605, with second-half clean forced light 0.17475 ± 0.04123. Thus the literal earlier split preserves the conclusion. This is one night and one blind half-night promotion.

### What the error matrix leaves out

I used 120 injections meeting S/N 3 in all three 2016 groups and 150 of the 155 fitted 2023 injections at S/N at least 5, selecting errors under 0.6 arcsec. Only 143 of these 150 are among the 150 search recoveries. Using second moments about truth, including inter-bin products, 0.012 arcsec CFHT floors, 0.020 for HST and one common color outer product reproduces C. The matrix conditions on a correct match.

As a stress test I retained all five wrong 2023 identifications, 55, 88, 142, 149, 177. The axis errors become about 0.588 and 0.608 arcsec and the independent line and closed costs drop to 1.56 and 0.60. All five fail the target static condition and have primary errors about 11.5 to 19 px. Treating catastrophes as Gaussian centroid noise is a poor model. This experiment isolates the price of getting the linkage wrong. A blinded new epoch is the most useful remaining test.

## 6. Clocks, vectors and who knew what when

I matched the [time and position receipt](bundle_p2_v3/receipts/provenance/times_and_places.json) against 73 distinct ground-based entries. Fresh [CADC archive queries](https://ws.cadc-ccda.hia-iha.nrc-cnrc.gc.ca/argus/) recover all 53 CFHT starts, durations, filters and programs exactly. The metadata fallback for the omitted, unused 2017 frame works. The difference is stored UTC minus (archive start + half the exposure).

| Season | Records | Difference, s |
|---|---:|---|
| 2015 | 14 | -0.893624 to -0.108523 |
| 2016 | 11 | -1.017781 to -0.057937 |
| 2017 | 1 | -0.080581 |
| 2023 | 27 | -0.00000456 to +0.00000316 |

The worst frame is 1942441p. The 1.02 s wording now holds. The offset moves the target by under 0.001 arcsec at the relevant angular rates. The receipt omits shutter starts for twenty DECam entries. I queried the [NOIRLab Astro Data Archive](https://astroarchive.noirlab.edu/) for calibrated VR images of 2018A-0177 on 16 and 17 June 2018 by observing date. All twenty filenames match, including exposure 120 s. Each stored MJD matches the archive midpoint exactly in double precision and DATE-OBS plus 60 s within 0.44 microsecond. Physical shutter latency remains outside this timestamp check. I reproduced each inverse variance CFHT epoch and the mean of eight HST midpoints. The five MJD UTC values 57432.331875461, 57493.613810696, 57550.283215792, 59001.569254895 and 60050.421130256 coincide with the orbit and ephemeris rows.

I recomputed the 73 astrometric places and independently requested [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/) ICRF vectors. For ten reception epochs I used light-time correction at centers 568@399, 500@-48, W84@399 or 500@399 as appropriate. For the ten solar states I subtracted the light time once and queried geometric vectors at 500@10. The retrieved numbers agree at stored precision. Stored image pointing or measured primary coordinates can differ from those predictions by tenths of an arcsec. The fitted offsets are relative to the primary.

[The conversion](bundle_p2_v3/gd59/times.py) uses TT - UTC = (TAI - UTC) + 32.184 s. This is more precise wording than the shorthand about leap seconds alone in REPORT. I used the [USNO offsets](https://maia.usno.navy.mil/ser7/tai-utc.dat), [JPL time conventions](https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/IDL/req/time.html) and the periodic TDB minus TT correction from ERFA `dtdb`. Maximum absolute error is 1.621 ms over ten epochs and 1.690 ms over the 259 trajectory points. These meet 2 ms given the adopted leap table. Refresh that table for actual future nights. Only the unused 2015 epoch changed relative to revision 3. TDB is earlier by 0.999995 s, the observer vector moves by 25.2555 km and the remaining time error is -1.536 ms. The science arc is unaffected.

### Two distinct freezes

1. **Prediction.** [The 2015 and 2016 rule](bundle_p2_v3/data/pred_2016.json) matches `run_03/data/pred_2016.json` and all three bundles, SHA-256 `effdae085c2070629a2915941bc4923e3d304a5a162246190e9c0f3c4c532c13`. The original file time 24 December 2026 at 13:28:52 UTC precedes the retained `gd59_cf15.pkl` at 13:31:50. This supports the internal chronology. It cannot prove first access. The early fit already used HST, CFHT 2023 and a weak 2018 peak. Its marginal central 95% E and N ranges expanded by 0.2 arcsec define a rectangle with unknown joint coverage. In 2016 the box [-4.727, -1.541] by [+0.0007, +1.497] covers 6.44% of the ring. After static removal the rank-one peak gives 7.185 and 0/29 rotated boxes pass. Without removal 10/29 pass. The 2015 static-subtracted 3.397 also meets the original text but 10/29 rotations pass. These rotations are dependent. Neither 2015 nor DECam 2018 contributes an orbital point or a detection to either grade.
2. **Control protocol.** [The frozen file](bundle_p2_v3/data/protocol_v2.json) matches revision 3 and the final log hash `06e8b8073a5a6d4bf4b5f5ff7b73fc6e1d858fcd05cd1b5c3fed264f07ce3b99`. Initial record 19:34:32 UTC, position filter added at 19:38, pixel and column changes at 19:41 and 19:43, final hash logged at 19:43:16. The target was known and two timing passes had been discarded before the final version. The defensible phrase is fixed before the retained trials. The notes explicitly retract four overstatements. Neither record constitutes external preregistration.

## 7. Figure inspection and the two-season experiment

I inspected all four PNG files at native resolution, checked orientation, scale, legend, annotations, points and clipping against the arrays, and compared the two regenerations to the seal.

| Figure and native pixels | Finding |
|---|---|
| [1. Stacks](bundle_p2_v3/figures/fig1_stacks_and_controls.png), 1803 x 913 | North up, east left. Fit circles and primary crosses are correctly located. The 26 search and 25 fit frames are distinguished. The smoothed HST percentage scale and the other-night 2016 scale in units of target error are explicit. I get -3.06589 at the marked 2023 sky position, printed -3.1. The HST comparison labels are consistent with section 4. |
| [2. Relative paths](bundle_p2_v3/figures/fig2_relative_path.png), 1166 x 1034 | I repropagated the three models and 25 faint tracks. Maximum disagreement about 2.12e-7 arcsec. The 0.6, 2.9 and 41.4 labels are position costs. The 100,000 km bar is 2.8924 arcsec. Both weights use index 152 at 16 April 2023. The gap is closed. Last point MJD 61952.999199 is 30 June 2028 UTC. Ellipses have unit marginal radii in principal axes, about 39% joint normal coverage. |
| [3. Controls](bundle_p2_v3/figures/fig3_matched_controls.png), 1584 x 1122 | Both histograms include all 300, including the high 2023 tail to 19.612. Counts, static fractions and target lines agree. Close panels show 6/17 and 3/26 misses. Full panels include every miss, absolute component maxima 6.701 and 7.188 arcsec. The label now allows an offset peak. |
| [4. Forecasts](bundle_p2_v3/figures/fig4_places_2027_2028.png), 1386 x 1430 | Legend clear of axes. The 7 arcsec circle denotes radius. All plotted points fit within ±13 arcsec, largest displayed component about 12.12. The two families overlap. Counts for the entire chains require the table below. |

### Separations at 00:00 UTC on 1 May

I paired the columns before computing any radial statistic. I independently propagated all 159,680 states of each family to geocentric MJD 61526 and 61892 by bracketing and bisecting the dimensionless time equation, then computing hypot(E,N) per state. The largest discrepancies in the E, N and radial percentiles were below 7.1e-11 arcsec and in covariance below 3.34e-13 arcsec². The 1,200 plotted tracks per family agree to 4.24e-7 arcsec or better after float32 storage.

The entries are the `orbit_summary` separation percentiles in arcsec at nine decimals for comparison only. The last column gives the checked median and central interval as printed in REPORT. A radius formed from the marginal E and N medians has no such interpretation.

| Year | Family and mass | 2.5% | 16% | 50% | 84% | 97.5% | Printed |
|---|---|---:|---:|---:|---:|---:|---|
| 2027 | Closed, brightness | 0.850472864 | 1.627763336 | 2.538818334 | 3.135265691 | 3.503230163 | 2.5 (0.9 to 3.5) |
| 2027 | Closed, flat | 0.544368391 | 1.472305752 | 2.156869429 | 3.071840508 | 3.879207961 | 2.2 (0.5 to 3.9) |
| 2027 | Open, brightness | 2.770528307 | 3.257305946 | 3.676700812 | 4.035126917 | 4.389884868 | 3.7 (2.8 to 4.4) |
| 2027 | Open, flat | 2.789497940 | 3.260694856 | 3.674780557 | 4.049321284 | 4.466838485 | 3.7 (2.8 to 4.5) |
| 2028 | Closed, brightness | 0.897234859 | 1.635928047 | 2.654913950 | 3.480842219 | 3.973778632 | 2.7 (0.9 to 4.0) |
| 2028 | Closed, flat | 0.677912554 | 1.667508453 | 2.223933275 | 3.423632185 | 4.343062110 | 2.2 (0.7 to 4.3) |
| 2028 | Open, brightness | 3.285511590 | 3.867012132 | 4.368059056 | 4.846478391 | 5.331841049 | 4.4 (3.3 to 5.3) |
| 2028 | Open, flat | 3.299545874 | 3.863781178 | 4.370849389 | 4.875525717 | 5.499139148 | 4.4 (3.3 to 5.5) |

### Coverage and adjudication

| Family | Below 0.5 arcsec, 2027 / 2028 | Above 7 arcsec, 2027 / 2028 | Inside both out of 159,680 | Geometric ceiling |
|---|---:|---:|---:|---:|
| Closed, brightness | 343 / 179 | 0 / 0 | 159,158 | 99.67% |
| Closed, flat | 3,341 / 2,176 | 44 / 109 | 154,054 | 96.48% |
| Open, brightness | 0 / 0 | 0 / 26 | 159,654 | 99.98% |
| Open, flat | 0 / 0 | 423 / 1,065 | 158,615 | 99.33% |

I obtained the same joint counts. The flat open misses in 2027 are nested within the 2028 misses. One cannot add marginal losses or multiply marginal field coverages. My seed 4 nearest-neighbor check with 6,000 closed tracks and 0.05 arcsec errors puts 1,026 then 1,166 of 1,500 open draws outside the reference cutoff for brightness, 1,042 then 1,216 for flat mass. Closed comparison draws come from the reference library. These fractions illustrate potential separation. The power of a continuous fit to new measurements is unknown.

I read the new rule as follows.

1. Obtain two nights in each spring, 2027 and 2028, within ten days per season. Track the target or take short exposures. Cover a radius of at least 7 arcsec. Repropagate to the actual nights and observatory.
2. Inject into both nights at flux ratio 0.16 throughout 0.5 to 7 arcsec. Report 0.10 too. Use the same search and linkage on plants and target. I get 20 and 25 required cells from integer radial bins and 45 degree PA bins east of north, selecting the union reaching 1% of any family. Each required cell must recover at least 90% on both nights together.
3. For each family and matched track take the product of the two seasonal cell recoveries, zero outside the field, then average. A four-night null counts only with both seasons qualified and every family average at least 90%. Two marginal 90% recoveries give only 81% in the product even before field loss. The product is a working score. As a probability it would need conditional independence or direct paired injections.
4. Two agreeing nights establish a seasonal detection. Include their positions in the joint fit. A fixed-sky identification defeats the co-motion claim. Four adequately covered nulls reject continued detectable association under the stated brightness and search assumptions. They leave the historical photons to be explained. Isolated, conflicting or seasonally discordant hits, incomplete coverage, obstruction, fading or positions outside the tested zone are inconclusive.
5. Fit all epochs with full covariance. D is minimum open cost minus minimum Hill-admissible closed cost, with the same mass term on both sides when applicable. Include the parabola, both signs of depth and free asymptotic speed. D ≥ +9 under both rules rejects open paths and permits reconsidering binding at E2. D ≤ -9 under both rejects closed orbits. Otherwise the outcome is unresolved. A poor fit even for the better family, tail probability below 0.001, vetoes a decision. In scratch I verified that (9,9) passes the present positive gate, (8.999,9) and (9,8.999) fail, and a flat-mass apocenter exactly on the Hill boundary fails its gate.

The signed rule is usable for planning. Before looking at new images, fix the quantitative night-link tolerance, number of plants, treatment of recovery uncertainty, optimizer boundary checks and calibration of the poor-fit veto. The release gives a decision rule and today's positive test. It does not automate the future negative decision or calibrate either tail.

## 8. Selection, comparison population and V0

A new [MAST](https://mast.stsci.edu/) query for program 15648 returned 1,696 distinct public exposures under 205 names, 848 in each filter. All 1,672 original run 03 exposure IDs occur, leaving eight each of 2001 FL193, 2004 VA131 and 2004 VB131. Only VB131 supplies another clean null for a wide source. FL193 moved only 3.1 px and VA131 has primary S/N 3.6. I checked the [coverage record](bundle_p2_v3/receipts/survey/hst15648_coverage.json) and prior survey outputs, without reducing the whole program again.

The [selection history](bundle_p2_v3/receipts/survey/selection_history.json) matters. Ten approaches were tried. Hot pixels motivated the detector test. Of 205 names, 192 have a primary and 172 meet the motion and detection requirements. Nine second-stage candidates give four positives including the known 2006 CH69, 2004 PW117 and 2005 EO304. Only GD59 went through the extra archive search. HST also passed 11/804 false tracks on 134 objects.

**Correction to my R2 section 7.** I attributed 477/1,184 to the 18 tabulated cells. That was the total over all trials on 148 objects. I regrouped `run_03/data/inj_15648.json` and verified every cell in [the retained table](bundle_p2_v3/receipts/from_revision_2/search_run03.json). The 18 cells start at 1 arcsec and sum to **438/1,091**. The remaining 39/93 lie below 1 arcsec. The containing cell gives 14/49 and a nearby selection 7/13. These have different denominators from the 145/150 target-specific trials. Multiplying the CFHT counts by a Hubble tail area would ignore this selection history.

I kept the [sealed priority search](bundle_p2_v3/receipts/priority/search_v0_2026-12-24.json) at 24 December 2026, 20:21:38 to 20:21:41 UTC. My 25 December checks add no positive identification of an earlier public report of this wide component.

- [JPL small-body record](https://ssd-api.jpl.nasa.gov/sbdb.api?sstr=2015%20GD59&alt-des=true) gives solution 2, SPK 50835607, no other designation. I checked the [satellite list](https://ssd-api.jpl.nasa.gov/sb_sat.api), [MPC](https://minorplanetcenter.net/db_search/show_object?object_id=2015+GD59), [CBET index](https://www.cbat.eps.harvard.edu/cbet/RecentCBETs.html), [SSOLS](https://www.ssols.space/data) and name searches in arXiv, Zenodo and DataCite using 2015 GD59, 2015GD59 and K15G59D. Earlier SkyDex coverage remains prior evidence. Metadata alone can miss a row.
- [Porter et al., table on page 6](https://arxiv.org/pdf/2406.02808#page=6) list the target, F606W 24.2, and an unflagged fit at 0.6 px. Our displacement is 62.45 px. I find no identification of this wide component there. For reference, ratio 0.157 implies about two magnitudes of contrast, giving about 26.2 if 24.2 is the primary, or 26.4 if blended.
- [Johnston's combined list](https://johnstonsarchive.net/astro/asteroidmoonsall.html) returned the edition of 24 December. The extracted comparison agrees with the [frozen 22 December table](bundle_p2_v3/receipts/priority/johnston_2026-12-22.json) apart from edition and page hash. Of 223 TNO entries, removing Charon, Nix, Hydra, Kerberos and Styx leaves 218, with 189 numerical separations. The largest listed is 103,500 km for 2001 QW322. The 2016, 2020 and 2023 GD59 projections of about 112,000, 84,000 and 68,000 km cannot be ranked against heterogeneous orbital sizes.
- The [Icarus article](https://doi.org/10.1016/j.icarus.2026.117165) remains a full-text gap. Correct the short author attribution to Benecchi et al. [Crossref](https://api.crossref.org/works/10.1016/j.icarus.2026.117165) lists Porter second, Grundy third and Parker eighth. The sealed search records ADS 401 and the Grundy page 404, with archive coverage only through 21 November 2025. My OpenAlex retry returned 429. I cannot exclude conference material, unindexed supplements, or prior knowledge in programs 15648 and 23AP34. No team was contacted.

**V0 is a bounded negative search.** The date, limitations and distinction between an object already catalogued and a proposed wide component must travel with the result. Priority remains open.

## 9. Scale v1.0 ruling and disposition

**A · E2 · [OBJ] for the co-moving source and curved relative arc.** The decisive combination is the resolved two-filter HST source, the earlier position predicted within the project, repeated positive withheld light, the 2023 motion test and the failure of a perspective straight line under the measured error model. The same source survives the tighter data splits I tried. The strongest objections are the retrospective selection and dependence on one difficult final night. They limit the scope of the inference. The null fields provide a comparison at the search stage only. A successful fixed-sky reconstruction, wrong identification of that last source or adequate contrary follow-up would reopen the grade.

**A · E1 · [OBJ] for lasting mutual binding.** The corrected integrations establish that most selected closed states can survive the stated experiment. The observed arc admits a parabola and a slow hyperbola. Integration of closed states cannot establish which family nature selected. I would reconsider after new linked astrometry passes the signed two-prior test with adequate absolute fit, or after independent evidence specifically establishes binding. A recovery of the light alone would confirm a different claim. E1 governs any combined assertion of a persistent gravitational binary.

A is appropriate for a reusable geometric measurement and linkage comparable in scope to 2025 OK742 (#369) and HSC-SXDS-26917 (#1451) in the scale. The heterogeneous width comparison and incomplete population experiment supply no reference extreme of the standing of 2026 BT17 (#1328). I withhold S. Another instrument, solver or referee in the same investigation cannot confer E3.

**Release boundary.** I find no remaining R2 blocker for this internal P2 result. The limits on the general solver guarantee, HST contrast after removing two frames, nominal control spacing, conditional withholding and model gate are real. My direct checks show why none reverses the ruling. Carry those corrections and the bounded V0 statement into any public text. The README is adequate for the pinned replay. Its time estimate is approximate, and I did not verify peak memory, memory-pressure recovery or portability to other CPUs. The public Release v1 checklist remains separate. The bundle has a two-spring test, with no 30 to 120 day observing calendar or four-star visual comparison sequence. A magnitude 26 companion requires deep resolved imaging. MPC submission checks apply if absolute positions are prepared. These are relative offsets around a known TNO. No new absolute astrometry, external announcement or submission was made.

VERDICT: ASTRA_CERTIFIED_P2_EUREKA
