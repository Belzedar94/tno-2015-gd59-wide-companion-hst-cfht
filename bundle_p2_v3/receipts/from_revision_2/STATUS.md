# Files kept from bundle_p2 (revision 2)

They are exact copies. They show what was done before the referee report ASTRA_R1. This is what still holds.

| File | Status |
|---|---|
| `blind_check_notes.md`, `blind_check_code/` | Valid as a record. The blind check worked on the same cutouts with its own code, before the referee report. It left frame 1909513p out of 2016, so the damaged columns did not affect it. |
| `third_check/provenance.json`, `provenance.py` | The pixel comparison is valid (4 CFHT frames equal the archive files). The section `horizons` is **wrong**: the script added half an exposure to times that were already the middle of the exposure. Use `../provenance/times_and_places.json`. |
| `third_check/provenance_hst.json` | Valid (8 Hubble cutouts equal the archive files). |
| `third_check/crude*.json`, `crude*.py` | Valid as a rough check. The first group of 2016 contains the damaged columns. |
| `third_check/line.json`, `flyby.json`, `next_epoch.txt` | **Replaced.** They use the positions of revision 2. The new fits are in `outputs/results.json`. |
| `third_check/gate_v0_live.json`, `gate_v0.json` | Valid with their dates. The newer search is `../priority/search_v0_2026-12-24.json`. |
| `search_run03.json` | Valid for the 202 names of run 03. The full coverage is `../survey/hst15648_coverage.json`. |
