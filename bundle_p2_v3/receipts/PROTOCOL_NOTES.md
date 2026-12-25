# Notes on data/protocol_v2.json

The frozen file is unchanged (SHA-256 `06e8b8073a5a6d4bf4b5f5ff7b73fc6e1d858fcd05cd1b5c3fed264f07ce3b99`). Four of its sentences are wrong or too strong. These notes replace them. They change no number of the search.

| Words in the file | What is true |
|---|---|
| "The target, the empty fields and the planted pairs go through exactly the same code and the same numbers." | True for the search, the promotion and the fit. The test of 2023 has one more condition that only the target must meet: no frame with static light above 0.30 of the primary at the peak. The result for the empty fields with this condition added is in `outputs/results.json` (`controls2023/with_the_extra_test_of_the_target`). |
| "This is the only cosmic-ray rule." | True for the search. The fit stage has a second rule: a frame that differs by more than 4 sigma near the peak is left out. The file describes it under `fit_stage`. |
| "fields closer than 10 arcsec share pixels. The count is repeated on a subset with no shared pixels, and upper limits are quoted from that subset" | Fields 10 arcsec apart still share pixels. A search zone has a radius of 46 px (8.6 arcsec), so two centers must be 92 px apart (17 arcsec). The noise squares reach further, to 102 px on each side. All fields share exposures, PSF stars and the static model. No upper limit on a true rate is claimed. |
| "No planted field had been kept yet" (changes of 19:41 and 19:43 UTC) | Two trial passes had been made and thrown away. The rule was written before the fields that are kept, and after the target result was known. It is an internal, dated rule, made after the fact. |
