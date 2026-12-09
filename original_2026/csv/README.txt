BIATHLON 2026 — SHOOTING TABLES ONLY

Start with bouts.csv (716 rows: 356 men, 360 women). Each row is one athlete's five-shot bout. shots.csv (3,580 rows) is optional for individual-shot analysis.

The Excel workbook contains the same records in Bouts and Shots. Headers are in row 1, with no merged data cells. All times are numeric seconds. target_code must remain text to preserve leading zeros. Bouts contains source values and transparent formulas for position, counts, accuracy and indicators. CSV files contain the corresponding calculated values.

Use event to filter Men or Women. athlete_id identifies repeated observations; bib alone can collide between events. Use shooting_time_s as t, hits/misses as the binomial response, and position or standing as the position variable. For early-versus-late comparisons, compare bouts 1 vs 3 and 2 vs 4.

Target codes list targets left to right, while shot intervals are chronological. Example: 05431 includes shots 1,3,4,5, so shot 2 missed. Do not pair code digits position-by-position with time intervals.

shooting_time_s excludes miss penalties and is not pure aiming time. The five intervals need not sum to shooting_time_s. No source times were adjusted. Expected cost C=t+300(1-p) needs a fitted probability p, which has not been estimated here.

Only the two Shooting files in original_sources were converted. Filenames are unchanged; the repeated timestamp is not treated as a verified event date. Other tables are excluded. No source observations were removed or imputed. See dictionary.csv for every variable and validation.json for counts and source hashes.

Python: run import_example.py in this directory, or use pandas.read_excel on the Bouts sheet.
MATLAB: run import_example.m in this directory, or use readtable with Sheet='Bouts'.
Python import was checked; MATLAB code is supplied for use in MATLAB.

SOURCE GAP: Maria Remenova (W019), bout 4, lists four intervals (11.7s 2.3s 1.9s 1.8s), not five. The missing interval position cannot be identified from the text. All five chronological interval cells are blank for this bout, flagged ambiguous_sequence; source_interval_text preserves the four values. Total bout time 22.9 s and the target code 12300 (3 hits, 2 misses) are available for the main analysis. There are 3,579 raw interval values, of which 3,575 can be assigned unambiguously to a shot.

TIME CONVERSION: the source value 1:06.5 is stored as 66.5 numeric seconds.
