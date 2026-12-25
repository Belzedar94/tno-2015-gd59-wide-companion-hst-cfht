# 2015 GD59 has a faint source that moves with it

Bundle P2, revision 4 (`bundle_p2_v3`), 24 December 2026. It answers the referee report ASTRA_R2 on revision 3. Not published anywhere.

**Two separate claims, two grades**

1. **A · E2 · [OBJ]** A second source moves with 2015 GD59 in Hubble images of 2020 and CFHT images of 2016 and 2023, and its place relative to the primary changes along a curved path.
2. **A · E1 · [OBJ]** The two bodies are bound to each other for a long time.

The faint source is 2.44 arcsec from 2015 GD59 in Hubble images of 1 June 2020. That is 84,000 km on the sky. It is 2.0 magnitudes fainter. CFHT images of 2016 and 2023 show it at other places around the target, along a curved path.

- The same search rule was used for the target and for 300 empty fields in each season. Empty fields as strong: 0 of 300 in 2016, 3 of 300 in 2023. These are counts. The fields overlap and share exposures, so they give no calibrated false-alarm rate.
- A straight line without gravity does not fit (chi2 41.4). A closed orbit fits (chi2 0.6).
- An open path with gravity also fits (chi2 1.2 for a parabola). So "bound" is an inference, not a measurement.
- For open paths, chi2 has risen by 9 at a speed **at infinity** of about 2.12 m/s. This is a number of the two-body model, without a confidence level. It is not a limit on the present speed.
- In a model with only the Sun, 181 to 182 of 200 fitted closed orbits stay in place for 100,000 years (mass from the brightness), or 195 to 196 of 200 (mass free).
- Two more seasons of images are needed, and even they may not decide (see "Next images" in REPORT.md).

## Files

| File | What it is |
|---|---|
| `REPORT.md` | full result, tables, limits |
| `R3_CHANGES_VS_ASTRA_R2.md` | what changed after the referee report, point by point |
| `RED_TEAM_AUDIT.md` | attacks on the result and answers |
| `VERDICT.json` | the two claims and every test with its value |
| `outputs/` | all numbers (`results.json`), every control field (`controls.csv`), start and fate of every orbit of the 100,000-year test (`survival.csv`), maps |
| `data/` | raw cutouts and the frozen rule (`protocol_v2.json`; corrections to its wording are in `receipts/PROTOCOL_NOTES.md`) |
| `receipts/` | priority search, times, survey coverage, files kept from revision 2 |

## Check it

```
python -B -W error::RuntimeWarning verify_offline.py --digest <sha256 of SHA256SUMS.txt>
```

The digest is kept outside this folder, in `../r3_remediation/SHA256SUMS_DIGEST_V3.txt`. The check needs no network. It first tests a single two-body step on the case of the referee. Then it recomputes everything from the raw cutouts and compares every number, map, figure and text. It takes 7 to 10 minutes with 4 processes, and longer on a busy computer. All processes together used up to 1.1 GB of memory. If other programs take the memory, a step waits and is repeated. It needs Python 3.12.0, NumPy 2.3.5, SciPy 1.18.0 and Matplotlib 3.10.8, and was sealed on Windows with an AMD processor (AVX2). The comparison is byte by byte, so the check does not start on a system that rounds in another way. There, `reproduce_all.py --out DIR` still runs. The last digits then differ, and one or two borderline orbits of the 100,000-year test can change their fate.
