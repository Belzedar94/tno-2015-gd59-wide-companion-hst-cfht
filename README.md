# Co-Moving Wide Companion to Cold Classical TNO 2015 GD59 Across HST 2020 and CFHT 2016/2023 (v1.0.0)

**Author:** David Jimenez Alba (`@noemascope`, ORCID: `0009-0007-2264-3540`)  
**Calibrated Classification (`DISCOVERY_CLASSIFICATION_SCALE.md` v1.0; independently audited across 3 rounds & certified by `GPT-6.3 Astra max` R3, `VERDICT: ASTRA_CERTIFIED_P2_EUREKA`):**
- **Claim 1 (Co-moving secondary & curved relative arc across HST 2020 + CFHT 2016/2023):** **`A · E2 · [OBJ]`**
- **Claim 2 (Long-lived mutual gravitational binding):** **`A · E1 · [OBJ]`** *(open very-slow gravitational passage not yet excluded by positions alone; resolved 2027 + 2028 two-season follow-up decides)*

## Key Certified Results (100% Offline-Reproducible Across Archival HST WFC3/UVIS & CFHT MegaCam)
- **Three-Season Multi-Telescope Recovery (`2016-2023`, 7.2-Year Baseline):**
  - **HST WFC3/UVIS (`2020-06-01`, PID `15648`, visit `idy62f`, 8 frames):** Detected blind at **`2.442"`** (`PA = 245.52 deg`, **`84,427 km`** projected separation), target-tracking stack `S/N = 11.5` (vs `2.2` sky-tracking, `5.4` detector-tracking), flux ratio `0.157 +/- 0.019` (`F606W`) and `0.179 +/- 0.026` (`F814W`), consistent color (`0.14 +/- 0.20 mag`).
  - **CFHT MegaCam (`2016-02-04` to `2016-07-07`, 10 nights, 10 frames):** Strongest peak in the full search ring (`3.200"`, `E = -3.13"`, `N = +0.66"`, search `S/N = 7.1`, next peak `3.5`, flux ratio `0.172 +/- 0.024`), falling inside an internally pre-fixed 6.4% search window, with `-0.007 +/- 0.010` empty-sky null across 41 other-night cutouts and **`0/300`** (`0/294` eligible) matched empty-field false positives. Masking two independently verified damaged detector columns in `1909513p` removes a `0.38"` astrometric bias.
  - **CFHT MegaCam (`2023-04-16`, PID `23AP34`, 26 frames over 5.6 h):** Detected at **`1.968"`** (`E = -0.49"`, `N = -1.91"`, search `S/N = 6.2`, next peak `2.4`, flux ratio `0.156 +/- 0.026`), moving `14.8"` with `2015 GD59` (`Delta chi2 = 52.8` co-moving vs `1.0` sky-fixed). Passes the planned `300`-field control cut at equality (`3/300`, `2/274` eligible; `3/250` at matched 26-frame depth, honestly disclosed as the weak link alongside the `S/N = 4.9` second-half night split).
- **Curved Relative Arc & Orbital Dynamics (Energy Conserved to `3.83e-13` Across `303,876,110` Drifts):**
  - **Gravity-free 3D straight-line passage ruled out:** `chi2 = 41.45` (`0/400` simulated straight lines fit).
  - **Closed bound orbits inside the Hill sphere:** Best fit `chi2 = 0.63`, median `a = 106,354 km` (`95%` range `82,873-193,557 km`, mass from brightness) or `130,284 km` (flat log-mass prior), with **`181-182/200`** (mass-from-brightness) and **`195-196/200`** (mass-free) orbits surviving `100,000` yr under solar tidal perturbations.
  - **Honest separation of binding (`E1`):** A very slow gravitational encounter with asymptotic speed at infinity **`v_inf < 2.12 m/s`** (`2.13 m/s` mass-free; `5 m/s` gives `chi2 = 53.20`) fits nearly as well (`Delta BIC < 1`), so permanent binding stays **`A · E1 · [OBJ]`** pending two nights in April-May 2027 plus a second season in May 2028 on an 8-m class telescope (ESO VLT/FORS2, HST, or JWST).

## Explicit Scope Boundaries, Priority Honesty & Credits
- **Bounded V0 honesty:** Zero prior public reports of a companion to `2015 GD59` found across Johnston's Archive, Zenodo, arXiv, and SkyDex as of `2026-12-24`; the observing teams of **HST PID `15648`** (Porter et al.) and **CFHT `23AP34`** may hold unpublished knowledge of the pair.
- **No ordinal superlative or survey-wide rate claimed:** One system does not revise the wide-binary TNO census, and control fields share exposures (providing descriptive empirical vetoes rather than an independent survey-wide false-alarm rate).
- **Credits:** STScI/MAST (HST WFC3/UVIS PID `15648`, PI S. Porter), CADC (CFHT MegaCam `23AP34` and 2016 archival nights), NOIRLab DECam (2018 shallow check), JPL Horizons/SBDB (`2015 GD59` Solution 2), and W. R. Johnston's Archive.

**Complete Offline Archive (Zenodo Permanent DOI):** [10.5281/zenodo.25617987](https://doi.org/10.5281/zenodo.25617987)  
**Sealed `bundle_p2_v3/SHA256SUMS.txt` SHA-256 (`119` files, `97.64 MB`):** `98964b6e4bf3f555c63781c421d4bd966f306601ffe6eaa85acc30feb8057bd8`

## Verbatim Referee Trail (`GPT-6.3 Astra max`, 3 Rounds)
- `ASTRA_AUDIT_R1.md`: Independently confirmed raw HST & CFHT detections and flagged uniform control symmetry, `1909513p` columns, `v_inf` wording, and HST 205-target reconciliation (`ASTRA_NEEDS_FIX`).
- `ASTRA_AUDIT_R2.md`: Confirmed live CADC damaged columns `396/397` in `1909513p`, uniform `300`-field controls, `36/36` corruption rejections, and caught a subtle Kepler-stepper energy reversal in the 100,000-yr test (`ASTRA_NEEDS_FIX`).
- `ASTRA_AUDIT_R3.md`: Verified the new bracketed Kepler stepper across all `303,876,110` drifts (max fractional energy drift `3.83e-13`), corroborated `182/200` and `196/200` survival, `2/2` cold replays (`55/55`, `0` stderr, byte-identical), `32/32` corruption probes rejected, and all 4 figures -> **`VERDICT: ASTRA_CERTIFIED_P2_EUREKA`**.

## Quick Offline Reproduction
```bash
cd bundle_p2_v3
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python -B -W error::RuntimeWarning verify_offline.py --digest 98964b6e4bf3f555c63781c421d4bd966f306601ffe6eaa85acc30feb8057bd8
```
