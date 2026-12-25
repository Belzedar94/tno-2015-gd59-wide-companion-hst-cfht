# Attacks on the result

24 December 2026, revision 4. Attacks come from the author, from a blind check inside the project, and from the referee reports ASTRA_R1 and ASTRA_R2.

## Faults found so far

| Fault | Found by | Effect | State |
|---|---|---|---|
| **The two-body step of the 100,000-year test could stop too early** | referee, report R2 | 16 and 806 bad steps, orbits thrown out by the code and not by the Sun; 181 of 200 with the mass free instead of 195 to 196 | new step with a bracket and an energy test for every step; the case of the referee is a fixed test |
| A better open path was missed (5 m/s, mass from brightness) | referee, report R2 | chi2 85.0 instead of 53.2; the speed limit did not change | every solution is now a start for the other mass rule, the next speeds and the other side in depth |
| "No shared pixels" was false for the control fields | referee, report R2 | limits on a false-alarm rate were quoted that the fields cannot give | withdrawn; counts only, with real distances between the fields |
| Reserved nights were used in the cosmic-ray check of the search map | referee, report R2 | small, all results stay | taken out before anything is measured |
| The equal rule was not fully equal | referee, report R2 | one condition is asked of the target only, and the target is judged more strictly | stated, and counted both ways |
| One second too much in the time scale for 2015 | referee, report R2 | none in the fit | leap seconds of the date |
| Two paths in figure 2 had a gap of 18 days | referee, report R2 | drawing only | joined at the observation of 2023 |
| A cosmic ray in the 2023 fit (frame 2869561p) | author, before revision 1 | position moved by 0.1 arcsec | frame left out by a rule that is the same for all fields |
| A cosmic ray pulled the Hubble centroid (idy62ffnq) | author, before revision 1 | F814W ratio 0.114 instead of 0.179 | corrected |
| Open paths with gravity were not tested | author, after revision 1 | "bound" sounded proven | tested since revision 2 |
| The target failed the cut used for the empty fields of 2023 | referee | the published control was not matched | one rule for all, new control fields |
| Two changes to the sealed files passed the verifier | referee | a false report could have been sealed | both are now part of the self-test |
| The Hill test used a value from after the fit | referee | circular | mass prior alone |
| Half an exposure added twice in a check script | referee | 0.11 arcsec in a check, none in the result | corrected table |
| Damaged columns in frame 1909513p not masked | author, for revision 3, after the referee's question | the mask alone moves the first 2016 position by 0.35 arcsec in the old code; with the new estimator the whole shift is 0.38 arcsec, and the closed orbit has chi2 8.1 instead of 0.6 | masked in all frames |
| Three archive targets were never searched | referee | the count of 202 was called complete | searched, nothing new |

## Attacks and answers

| Attack | Answer |
|---|---|
| It is a background star or galaxy | Hubble: S/N 11.5 following the target, 2.2 following the sky. 2016: no light at the same sky places on other nights. 2023: a source fixed on the sky gains 1 in chi2, a co-moving one 53. |
| It is a detector fault | It follows the target on two cameras. The Hubble detector stack gives 5.4, because the target moved only about 6 px on the chip. |
| It is a ghost or a wing of the target | Field stars show nothing at the same offset, and the angle on the sky changes from year to year. |
| Peaks like this are common | 2016: 0 of 300 empty fields. 2023: 3 of 300, exactly at the limit, all with a wrongly centered artificial primary. These are counts. The fields overlap and share exposures, so no false-alarm rate follows. |
| 2023 passes only because weak fields are counted too | Partly right. Among fields with as many frames as the target it is 3 of 250 (1.2 per cent), above the limit of 1 per cent. The planned test counts all fields and passes exactly at the limit. The three high fields have a known cause that does not fit the target. |
| Planting 25 primaries at once spoils the fields | The four high fields were made again with one primary alone. Three stay high, one becomes normal. |
| 274 of 300 planted pairs found sounds better than it is | Right. That is the place only. Found **and** promoted are 150 of 300 in 2023 and 226 of 300 in 2016. |
| The two halves of 2023 are not independent | Split before anything is measured, the first half alone promotes the source. The second half has it as the highest peak but does not promote it. It is one night, so this is an internal repeat only. |
| The rule was chosen to pass | Partly fair. The target was known when the rule was written. The numbers in it come from revision 2 and from the referee's own test. The changes made after the first trials are listed in `data/protocol_v2.json`, all before the control fields that are kept. The mask for damaged columns is one of these changes. |
| It is an unrelated body passing by | A straight line fails (chi2 41 against 0.6). A slow open path with gravity fits. Such slow meetings are rare under assumed numbers, which is not evidence for this pair. |
| The curve hangs on one night | Correct. Without 2023 a straight line fits as well (see the cases in REPORT.md). |
| Then it is not proven to be bound | Correct. That is claim 2, graded E1. |
| The error of 2023 is too small | With twice the error the line still fails by 18. |
| The colors differ and the air shifts the positions | Included as one common error of all CFHT positions. |
| The pair would not last | In a model with only the Sun, 181 to 182 and 195 to 196 of 200 fitted orbits last 100,000 years. One or two of them change their fate with rounding. Planets, passing bodies and longer times were not tested. |
| Two more seasons will settle it | Not surely. The rule in REPORT.md names the outcomes that decide nothing, and the closest and farthest tracks leave the searched zone. |

## Blind check of revision 2

A second analyst (a fresh AI agent of the same model family) had only the raw cutouts and wrote their own code. They left out frame 1909513p because of its bad seeing.

| Epoch | This folder: E, N | Blind check: E, N |
|---|---|---|
| 2016 | -3.13, +0.66 | -3.13, +0.64 |
| 2020 | -2.22, -1.01 | -2.22, -1.02 |
| 2023 | -0.49, -1.91 | -0.53, -1.87 |

Their closed orbit also fits well (chi2 1.0), and their straight line fails (49.6). The referee reports are further looks with other code. None of this is a confirmation from outside.

## What stays weak

1. **The night of 2023.** It carries the curve of the path. Its S/N is 6.2, most of it from the first half. Its control test passes exactly at the limit, and would fail at equal depth.
2. **"Bound" is an inference.** A parabola fits almost as well.
3. **The mass** comes from the brightness.
4. **Priority** is open. Two teams may know the pair.
5. **New images are the real test.** Nothing in this folder replaces them.
