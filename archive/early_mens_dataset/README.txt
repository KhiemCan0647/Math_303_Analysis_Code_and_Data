Scope: Men's Olympic Individual, 20 km, 2026-02-10. Only the five user-uploaded race exports were converted.

Main table: Bouts: 356 rows, one per athlete per bout. Start here for binomial logistic regression.

Shot table: Shots: 1,780 rows in chronological shot order. Outcomes are decoded from the target code.

Athletes: 89 athlete records; join to Bouts and Shots using athlete_id. Bib is unique within this race only.

Women: No women's data were supplied or added. No missing or synthetic athlete records were generated.

Units: All *_s columns in Bouts, Shots and Athletes contain numeric seconds. Accuracy is a fraction from 0 to 1.

Positions: Individual event order is prone, standing, prone, standing. standing=1 for bouts 2 and 4.

Target codes: Five-character text in target order left to right. Nonzero digit = shot number that hit; zero = unhit target.

Shot mapping: A chronological shot k is a hit if digit k occurs in target_code. Do not match code character order to interval order.

Timing: shooting_time_s is total mat time, excluding penalties. First interval includes preparation; later intervals are between shots.

Timing limitation: Exact trigger for the first interval is unverified. unallocated_time_s is total minus interval sum; not labelled exact exit time.

Comparison tables: Source_Analysis, Source_Loops and Source_Splits preserve exported strings. Read value_mode before using these fields.

Analysis caveat: All Analysis values appear relative to Botn. Its original Total Time heading is preserved; it seems to reflect course-time differences.

Loop caveat: Source_Loops contains race totals, not five separate lap times. Penalty Time includes an unexplained component; Botn has 24.4 s with no misses.

Split caveat: Source_Splits is one unidentified timing point/sector. Its day-time basis and timing location were not supplied.

Reference: Botn, bib 58, athlete_id M2026_058. Loops/Splits reference row is absolute; other rows are differences. Analysis reference row is zero.

Validation: 89 identities; 356 bouts; 1,780 shots; all 356 miss counts agree with Final Result. 44 race shooting totals differ from the sum of displayed bout times; see validation.txt.

Repeated measures: Each athlete contributes four bouts. Account for athlete clustering; later bouts are race progression, not direct fatigue measurements.

Formulas: Excel contains simple derived-field formulas; CSVs contain numeric values. No regression was fitted.

Python: import pandas as pd; bouts = pd.read_csv("bouts.csv", dtype={"target_code": "string"})

MATLAB: bouts = readtable("bouts.csv", "TextType", "string"); See import_example.m for preserving target_code as text.

Data source: User exports from https://www.realbiathlon.com/races.html?raceId=BT2526SWRLOG__SMIN

Definitions: https://www.realbiathlon.com/explanations.html

Source names: Olympic Winter Games - 2026-02-10 1330 - Final Result.txt | Olympic Winter Games - 2026-02-10 1330 - Shooting.txt | Olympic Winter Games - 2026-02-10 1330 - Analysis.txt | Olympic Winter Games - 2026-02-10 1330 - Loop times relative to John-Olav.txt | Olympic Winter Games - 2026-02-10 1330 - Split times relative to John-Olav.txt

The original source text files are in original_sources/. Use bouts.csv for the core analysis. Keep all files together when running the import examples.
