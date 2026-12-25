# What changed after the referee report ASTRA_R2

Revision 3 is `bundle_p2_v2` (manifest sha256 `95dfa4e6087b6981f1dac3d26ca06ed92da1d60437bd72af00d09f58054aef67`). Revision 2 is `bundle_p2` (`980dd42a265e9975c9bc9bb82b2d800857029f28d0a4d7cb9b537f221df2186c`). Both are untouched. Revision 4 is this folder. The answers to the report before that, ASTRA_R1, are in `R2_CHANGES_VS_ASTRA_R1.md` of `bundle_p2_v2`.

## Result in short

- The positions, the error matrix and the closed orbits are the same as in revision 3. The two grades are the same: **A · E2 · [OBJ]** for the source and its curved path, **A · E1 · [OBJ]** for a lasting pair.
- The decisive fault was real. The two-body step of the 100,000-year test could stop too early and throw orbits out. It is replaced, both runs were repeated, and the old counts are withdrawn.
- Two claims of revision 3 are withdrawn: "fields that share no pixels", and the limits on a false-alarm rate that were built on it.

## Numbers that changed

| Quantity | Revision 3 | Revision 4 | Referee |
|---|---|---|---|
| Survive 100,000 years, mass from the brightness | 181 of 200 | 181 to 182 of 200 | 182 |
| Survive 100,000 years, mass free | 181 of 200 | 195 to 196 of 200 | 196 |
| Left / close / survive at steps of 1 year, brightness | 7 / 12 / 181 | 5 / 14 / 181 | 6 / 12 / 182 |
| Left / close / survive at steps of 1 year, mass free | 14 / 5 / 181 | 4 / 1 / 195 | 4 / 0 / 196 |
| Open path at 5 m/s, mass from the brightness: chi2, with mass term | 84.96, 89.81 | 53.20, 85.69 | 53.20, 85.69 |
| Slow meeting that is caught for a time | "below 3e-11" | about 3.4e-11 | 3.4e-11 |
| Speed at infinity where chi2 has risen by 9 | "below 2.12" and "below 2.1" m/s | about 2.12 and 2.13 m/s | about 2.12 and 2.13 |
| 2023 fields without shared pixels | "52" | 17 (search zones), 6 (all pixels) | the claim is false |
| Stored times against the middle of the exposure, 2016 | "within 0.9 s" | early by up to 1.02 s | about one second |
| TDB of the 2015 frames | 1 s too late | corrected | 1 s too late |

## Section 9, item 1: dynamics

| Request | Done | Where |
|---|---|---|
| Add the one-step test | The exact numbers of the referee are a fixed check in `verify_offline.py`: energy, place against an independent integration (1.7e-9 km), and 40,000 random orbits with eccentricities up to almost 1. The verifier also runs the old step on the same case and demands that it **fails**, so the test is known to have teeth. | `gd59/survive.py`, `gd59/faults.py` |
| Protect steps that do not converge | Bracketed root, final test of the equation, energy and angular momentum kept to 1 part in 10^12. A step that fails is divided, up to 12 times, and then the program stops. No step is ever accepted without the test. 303,876,110 steps, 0 divided, largest energy change 1.4e-13. | `gd59/survive.py` |
| Publish the fate of every orbit | 400 rows with the exact start state, the fate and the year of loss in four runs. | `outputs/survival.csv` |
| Repeat both runs with the same event years | Steps of 1, 0.5 and 0.25 years, all looked at in the years 1, 11, 21 and so on. Survivors: 181, 181, 182, 182 and 195, 196, 196, 196 (the last number is a run with the start changed by 1 part in 10^12). | REPORT.md |
| Is it exactly 182 and 196? | Not in every run. One or two orbits sit on the edge, and rounding decides their fate. We give the range and did not tune the code to the numbers of the referee. | REPORT.md |
| Wide orbits, 38 of 54 in revision 3 | 38 of 54, 38 of 54, 39 of 54, 39 of 54. | REPORT.md |
| Fit the open paths again | Starts are passed between the mass rules, neighboring speeds and both sides in depth. Speed at infinity is also fitted as a free number; the best value is the parabola. | `gd59/more.py` |
| Correct the capture number | About 3.4e-11, printed with two digits. | REPORT.md |
| Odds and grades apart | The chance numbers are called model numbers, not odds, and no grade uses them. Each test in `VERDICT.json` belongs to one claim. | REPORT.md, `VERDICT.json` |
| "At least half" against "more than half" | Now more than half, at every step size, and the energy test must hold. | `gd59/verdict.py` |
| Far point not tested in the gate for the closed orbit | Now tested: far point 0.36 of the Hill radius. | `gd59/verdict.py` |
| Greater than 9, or 9 or more | 9 or more everywhere. | `gd59/verdict.py`, REPORT.md |

## Section 9, item 2: imaging and controls

| Request | Done |
|---|---|
| Condition asked of the target only | Named in REPORT.md. Asked of the fields too, the counts are 0 of 208 and 0 of 172. The planned count without it stays the test. |
| Second rule for cosmic rays | Named. Frame 2869561p stays in the search (26 frames) and is left out of the position (25 frames). |
| Depth | Table of all depths. At equal depth 2023 gives 3 of 250, which would **not** pass 1 per cent. Said openly. |
| Batches | The three high fields come from three batches of 25. The four strongest fields were made again with one primary alone: three stay high, no. 155 becomes normal. |
| Disjoint fields or honest limits | Real distances were computed. Only 3 and 17 fields have separate search zones. No limit on a true rate is claimed any more. The values for independent fields are printed as an ideal case and labeled so. |
| Isolate the withheld data | A night left out is removed before the search map, the cosmic-ray check and the fit. The two halves of 2023 are also split before any reduction: S/N 5.1 (promoted) and 4.9 (not promoted). Called an internal repeat. |
| Located against promoted | Two separate lines: 283 and 274 located, 226 and 150 also promoted. The test in `VERDICT.json` is renamed to "located". |
| Keep all high fields | Kept, listed by number, and counted. |
| Shift of frame 1909513p | Said now: the mask alone moves the place by 0.35 arcsec in the old code. The whole shift of 0.38 arcsec, and the change of chi2, also come from the new weights, errors and estimator. |
| "Tails left in" | Replaced by the exact choice of the error pairs. |
| Date of the rule | "Before the retained trials", and after the target was known. Corrections to the wording of the frozen file are in `receipts/PROTOCOL_NOTES.md`; the file itself is unchanged. |

## Section 9, item 3: release

| Request | Done |
|---|---|
| Clocks | Largest difference 1.02 s in 2016. One dated conversion to TDB for every row (`gd59/times.py`). The 2015 row was asked again from JPL Horizons (`data/ephem_v3.json`); it moved by 25 km and is not in the fit. |
| Freeze history | `data/pred_2016.json` covers **2015 and 2016**. Corrected in the report, the limits and `VERDICT.json`. Not called a 95 per cent region. |
| Johnston's list | Dated 22 December 2026, all five entries of Pluto left out and named. The later page seen by the referee is mentioned. No rank. |
| Threshold language | "About 2.12 and 2.13 m/s at infinity", "working limit", "no confidence level". |
| Survey | Of the three targets added in revision 3, only 2004 VB131 is a clean null. |
| Joint coverage and undecided outcomes | Rule and table in REPORT.md. The searched zone alone holds 99.67, 96.48, 99.98, 99.33 per cent of the tracks in both years. |
| Signed difference, mass term, equality | Fixed in REPORT.md: D of 9 or more under both mass rules, or -9 or less under both. Anything else stays open. |
| Archive scripts need a file that was left out | They now read `receipts/provenance/cfht2017_meta.json`. |
| Dates and gaps of the priority search | Kept as they were. |

## Figures

| Figure | Change |
|---|---|
| 1 | Search with 26 frames and fit with 25 are both named. Units of every color bar are stated, also for the night without the target. Hubble values are named as smoothed. The circle is named as the place of the fit. |
| 2 | The thick and the thin line meet at the observation of 16 April 2023, without a gap. Dates are named as UTC. The ellipses are named as one standard error per axis. |
| 3 | "2016, 300 planted pairs" and "2023, 300 planted pairs". Misses are named as "strongest peak not at the planted place". Fields fail because too little area is left, not only because of starlight. A new row shows all 300 differences of each season in the full range, so no miss is outside the axes. |
| 4 | The legend is outside the axes, above the panels. The axes are wide enough for all points, and none is cut off. |

## Checks

- The checks of revision 3 are all kept: exact bytes, schema, resealed forgeries, planted faults, missing file with exit 2. New: the one-step test, the old step that must fail it, and four more forgeries (a fate and a start state in `survival.csv`, the survivor count 200, the old chi2 at 5 m/s).
- If the computer has no free memory, a step waits up to 12 minutes and is repeated. In the long control stages only the pass that failed is repeated. Seeds are fixed, so the numbers stay the same; this was tested with failures put in on purpose in one pass of each kind. Any other error stops the check at once (`gd59/patient.py`). Before, four tries within about one minute could end in a failure that had nothing to do with the data.
- The test programs change files in a scratch copy only.

## What was not done

- No new observation, and no contact with the two teams.
- No calibrated false-alarm rate. The images do not hold enough separate sky for it.
- No fit of simulated new seasons, so the power of the next test is not known.
- No planets and no passing bodies in the 100,000-year test.
- The paywalled article (Icarus 457, 117165) was not read.
- The verdict of the referee on this revision is not known. This file does not claim it.
