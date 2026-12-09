# MATH 303 — analysis code and datasets

Collected on December 7, 2026 for the project **Shooting Time and Accuracy in Individual Biathlon**.
This is a consolidated copy of the saved analysis, data, and plotting files. The original statistical scripts and datasets have been preserved. `run_analysis.py` and this top-level documentation were added to make the collection easier to use.

## Start here

Extract the ZIP first. Open a terminal in the extracted `Math_303_Analysis_Code_and_Data` folder, then run:

```bash
python -m pip install -r requirements.txt
python run_analysis.py
```

On Windows, `py` can be used in place of `python` if that is how Python is installed. On systems that use `python3`, use that command instead. The exact versions used for verification are recorded in `requirements-tested.txt`.

The runner refits **both years**, exports model results, and regenerates the analysis figures and six paired slide figures. New files go into `regenerated/`. Running it again replaces files in that output folder; it does not overwrite the original datasets, scripts, or supplied results. No network access is needed after installing the Python packages.

The expected inputs are 712 bouts in 2022 and 716 bouts in 2026. Each row represents one five-shot bout. See `DATA_GUIDE.md` for definitions and missing-data notes.

## Where everything is

| Folder or file | Contents / purpose |
|---|---|
| `analysis/` | Main analysis script, 2022 raw inputs, both-year fitted results, 2022 Excel workbook, and original analysis plots. Start here to inspect the mathematics in code. |
| `analysis/analyze_biathlon_2022.py` | Fits the binomial logistic model, computes athlete-clustered covariance and Wald tests, checks separate position fits, and exports probabilities and expected costs. Despite its filename, it also refits 2026 when the reference-data argument is supplied. |
| `analysis/data/bouts_2022.csv` | Cleaned 2022 bout-level dataset. |
| `analysis/data/bouts_2026_reference.csv` | Prepared 2026 bout-level data used in the two-year comparison. Its model-input columns agree with the original 2026 CSV and workbook. |
| `analysis/data/shots_2022.csv` | 2022 shot-level data; retained for reference, not the rows used in the bout-level regression. |
| `analysis/data/model_coefficients.csv` | All 16 coefficients across the two years and two sex-specific models, with clustered SEs, confidence intervals and p-values. |
| `analysis/data/model_summary.csv` | Eight year/event/position summaries: time slopes, uncertainty, predictions at 25 and 30 seconds, and expected costs. |
| `analysis/data/model_results.json` | Full coefficient vectors, covariance matrices, interaction tests, source information and sensitivity checks. |
| `analysis/data/fitted_curves.csv` | 2,000 fitted probability values used for plotting. These are model outputs, not additional observed data. |
| `analysis/data/data_issues_2022.csv` | Explicit record of incomplete interval sequences and the documented time repair. |
| `analysis/Biathlon_2022_Shooting.xlsx` | 2022 workbook with Bouts, Shots, Results and Guide sheets. |
| `original_2026/` | Original 2026 Excel workbook, regression script, scatter-plot script and CSV data package. |
| `original_2026/csv/` | Both-sex 2026 bouts and shots, dictionary, Python/MATLAB import examples, validation information and the two original shooting-table exports. |
| `paired_plots/` | Existing plotting script, source tables, and six pairs of plots in PDF/PNG, plus a combined PDF preview. |
| `report_figures/` | The saved four-panel report plots: 2022 scatter, 2026 scatter, and the two-year fitted-curve comparison, each in PDF and PNG. |
| `archive/early_mens_dataset/` | Earlier men-only 2026 workbook and tables, including athletes, race/loop/split exports and import examples. Kept for completeness; use the both-sex data above for the final analysis. |
| `archive/2026_earlier_plot_version/` | Earlier 2026 regression script and output plots with confidence shading. The later script in `original_2026/` omits the shading; the fitted method is the same. |
| `archive/exploratory/` | An earlier saved shooting dataset that was not used in the final Olympic analysis. |
| `VERIFICATION.txt` | What was checked when this package was assembled. |
| `FILE_MANIFEST.csv` | File inventory, byte sizes, SHA-256 checksums and origin notes. |

The README and analysis notes inside older folders are preserved historical notes. For example, a data-conversion README may say that no regression had yet been fitted. The top-level guide describes the complete collection and the later analysis.

## Run individual parts

From the top-level folder:

```bash
# Refit both years directly; this updates the saved outputs inside analysis/.
python analysis/analyze_biathlon_2022.py --reference-2026 original_2026/csv/bouts.csv

# Original 2026 regression, with a vector PDF output.
python original_2026/fit_shooting_logistic.py original_2026/Biathlon_2026_Shooting.xlsx --output original_2026/Biathlon_Logistic_Accuracy_Curves.pdf

# Original 2026 scatter plot only; no model is fitted by this script.
python original_2026/plot_shooting_accuracy.py original_2026/Biathlon_2026_Shooting.xlsx --output original_2026/Biathlon_Shooting_Time_vs_Accuracy.pdf

# Draw the six paired figures from the saved paired_plots/data tables.
python paired_plots/generate_plots.py
```

For routine reproduction, prefer `run_analysis.py`: it keeps the supplied results unchanged and passes newly fitted curve data to the paired-plot script automatically.

The original 2026 regression script prints its coefficient summaries to the terminal. The main two-year script also saves the summaries as CSV/JSON. The paired-plot script only draws supplied observations and fitted values; it does not estimate the coefficients itself.

## Excel builder and plotting details

`analysis/build_workbook.mjs` is the original code that assembled the 2022 workbook from `analysis/data/workbook_data.json`. It uses Node.js and `@oai/artifact-tool`, a dependency from the original authoring environment. It is included as source code, but is not required for the Python analysis and is not run by `run_analysis.py`. The finished Excel workbook is already included. Editing an Excel input does not automatically refit the statistical model.

The 2022 script parses its raw source text on each run. The 2026 fitting scripts start from the prepared CSV/workbook; they do not reconstruct the 2026 workbook from raw text. Both the prepared tables and original exports are supplied.

The saved report figures are included directly. The runner regenerates the original analysis layouts and paired slide layouts; it does not rebuild the report document or promise identical layout/metadata for every historical figure version. PDF plots are vector files and are the preferred format for zooming or adding to the report/slides.

## Model and scope

For each year and event (men or women), the model is:

```text
H_i ~ Binomial(5, p_i)
logit(p_i) = beta_0 + beta_1*(t_i - 30)
            + beta_2*S_i + beta_3*(t_i - 30)*S_i
S_i = 0 for prone, 1 for standing
```

The coefficients are estimated by numerical optimization. Uncertainty uses athlete-clustered sandwich covariance with the finite-sample correction described in the report. The probability curve is logistic; a time coefficient is a slope on the log-odds scale.

Shooting time is the **separately reported total bout time**, excluding penalties. It is not the sum of displayed shot intervals. The analysis describes associations, and the expected-cost calculation does not establish a causal recommendation to shoot faster. No formal between-year slope-equality test is supplied.
