# Data guide

## Main observations

| Year | Event | Athletes | Bouts | Shots |
|---|---|---:|---:|---:|
| 2022 | Men | 92 | 368 | 1,840 |
| 2022 | Women | 86 | 344 | 1,720 |
| 2026 | Men | 89 | 356 | 1,780 |
| 2026 | Women | 90 | 360 | 1,800 |

The regression uses bout-level records: 712 in 2022 and 716 in 2026. Each athlete contributes four bouts. The shot-level tables contain 3,560 rows for 2022 and 3,580 for 2026.

## Main columns

| Column | Meaning |
|---|---|
| `athlete_id` | Identifier used to group the four observations from an athlete within an event/year. Do not use it to identify the same person across years. |
| `event` | Men or Women. Separate models are fitted for each event and year. |
| `bout` | Chronological bout number, 1 to 4. |
| `position` | Prone for bouts 1/3, standing for bouts 2/4. |
| `standing` | Indicator: 0 for prone, 1 for standing. |
| `shooting_time_s` | Separately reported total shooting-bout duration in seconds; the predictor used by the report. Excludes penalties. |
| `hits` | Hit count, an integer from 0 to 5. |
| `misses` | 5 minus hits. |
| `accuracy` | Observed hits / 5, as a fraction. This is not the unknown probability p. |
| `target_code` | Original five-character text code. Preserve leading zeros when reading CSV. Nonzero digits identify the chronological shots that hit. |
| `shot_1_interval_s` to `shot_5_interval_s` | Displayed chronological shot intervals, where their positions are unambiguous. These are not the predictor used by the fitted model. |
| `interval_status`, `interval_count`, `source_interval_text` | Information about complete or ambiguous displayed interval sequences. |
| `late_bout` | Indicator for bouts 3/4; retained in the data but not used in the fitted model. |

The source target code is in target order, while shot intervals are in chronological shot order. The presence of digit k in the target code indicates that shot k hit; do not pair code characters directly with chronological intervals.

## Recorded data issues

- **2026:** Maria Remenova's fourth bout contains four displayed intervals, so their chronological allocation is ambiguous. The five chronological interval fields are blank for that bout, while the raw interval sequence is retained. Its reported total time (22.9 seconds) and three hits are available, so the bout remains in the regression.
- **2022:** Zhang Chunyu's third bout and Polona Klemencic's second bout each contain four displayed intervals. Their ambiguous interval fields are blank, but their total-time bout records remain in the model.
- **2022:** Zhang Chunyu's fourth-bout total time was absent at the end of the uploaded text. The analysis records the previously website-verified value of 32.5 seconds, preserves the original blank in `source_total_time_s`, and marks the repair in `time_status` and `data_note`.
- The 2022 women's uploaded filename contains the men's date. The 2022 dataset records the women's event date as February 7 and the men's as February 8. Historical source filenames are not authoritative event-date fields.

These notes describe the existing analysis decisions; packaging the files did not introduce new repairs or observations. The main script includes sensitivity checks for omitting the repaired record and for restricting to complete interval sequences; these are saved in `model_results.json`.

## Read without losing text codes

```python
import pandas as pd

bouts = pd.read_csv(
    "original_2026/csv/bouts.csv",
    dtype={"athlete_id": "string", "target_code": "string"},
)
```

For a complete 2026 variable dictionary, see `original_2026/csv/dictionary.csv`. The 2022 Excel Guide sheet and analysis notes document its additional provenance columns.

## Outputs versus observations

`model_coefficients.csv`, `model_summary.csv`, `model_results.json` and `fitted_curves.csv` are derived model outputs. `bouts_2022.csv`, `bouts_2026_reference.csv`, and the original 2026 `bouts.csv` are the observations used for fitting. The paired-plot folder contains copies of those data so that its original script remains independently runnable; these are not extra races or extra observations.

The early men-only package includes other race tables that were not used in the final both-sex shooting analysis. The exploratory shooting file is also excluded from the final analysis.
