# 2022 Olympic biathlon: shooting time and accuracy

The fitted relationship is downward in all four 2022 groups, as it was in 2026. The evidence is strongest for men in both positions and women prone. Women standing has a weaker negative estimate: its approximate two-sided slope test gives p = 0.058. These results support recurrence of the observed association, without establishing that deliberately spending more time causes lower accuracy.

## Data and timing definition

The supplied Shooting tables contain 92 men and 86 women. Each athlete contributes four five-shot bouts, giving 368 men's bouts and 344 women's bouts: 712 bouts and 3,560 shots altogether. The men's event was February 8, 2022; the women's event was February 7, 2022. Only Shooting data were converted.

One row in `bouts_2022.csv` is one bout. Bouts 1 and 3 are prone; bouts 2 and 4 are standing. Hits are counted from the nonzero digits of the five-character target code, and observed accuracy is hits/5. Target codes retain leading zeros as text in Excel. For CSV imports, explicitly set `target_code` to text/string.

The predictor `shooting_time_s` is the separately reported **Time column**, matching the earlier project outline, 2026 workbook, and fitted script. It is not the sum of the last four shot intervals. The alternative measures `first_to_fifth_s` and `sum_intervals_s` are retained for later work but are not predictors in this analysis.

| Group | Bouts | Mean shooting time | Observed hit percentage |
|---|---:|---:|---:|
| Men prone | 184 | 34.47 s | 84.89% |
| Men standing | 184 | 28.86 s | 78.80% |
| Women prone | 172 | 36.50 s | 85.47% |
| Women standing | 172 | 32.35 s | 76.74% |

These percentages summarize all observed shots in each group. They are different quantities from predicted accuracy at a specified time.

## Source issues and decisions

1. **Zhang Chunyu, men's bout 4:** the uploaded text ends after the target code and omits the final total time. The live RealBiathlon Shooting row reports **32.5 s**. This verified value is used; `source_total_time_s` remains blank, and `time_status` identifies the repair. No time was estimated from intervals.
2. **Zhang Chunyu, men's bout 3:** the source lists four intervals (20.2, 10.0, 9.4, 10.8 s), a target code of `00000`, and a total time of 56.4 s. The total-time model retains this bout as 0/5 hits.
3. **Polona Klemencic, women's bout 2:** four intervals (13.9, 2.8, 5.4, 3.0 s), target code `43020`, and total time 28.4 s. The model retains this bout as 3/5 hits. The live page also displays only four intervals.
4. For both incomplete sequences, the raw text is preserved. All five chronological interval cells and the two alternative interval sums are left blank because the omitted interval's position is not established. The reason for the missing intervals is not inferred.
5. The women's upload has a duplicated header and a filename containing the men's date. The duplicate header was discarded; the verified women's event date is stored in `race_date`. Source filenames and file hashes are recorded in `data/model_results.json`.

As a sensitivity check, omitting Zhang's repaired fourth bout changes the men's standing slope from -0.06082 to -0.06094. Restricting to complete interval sequences also leaves all four slopes negative. That restriction changes the men's prone slope from -0.09105 to -0.07697, showing that Zhang's slow, zero-hit prone bout has some influence. The primary model retains it because its required total time and hit count are available.

## Model and estimation

For bout i, the working model is

\[
H_i\sim\mathrm{Binomial}(5,p_i),\qquad
p_i=\frac{1}{1+\exp(-z_i)},
\]
\[
z_i=\beta_0+\beta_1(t_i-30)+\beta_2S_i+\beta_3(t_i-30)S_i,
\]

where S = 0 for prone and S = 1 for standing. Men's and women's models are fitted separately by maximizing the binomial log-likelihood. The code uses the same objective, optimization method, centering at 30 seconds, and athlete-clustered covariance correction as the previous analysis. A separate two-parameter fit for each position checks the four-parameter model numerically.

| Coefficient | Men | Women |
|---|---:|---:|
| beta_0 | 2.220759 | 2.461129 |
| beta_1 | -0.091045 | -0.091944 |
| beta_2 | -0.946707 | -1.193987 |
| beta_3 | 0.030224 | 0.063473 |

Equivalently, each group has

\[
\widehat p(t)=\frac{1}{1+\exp[-(A+B(t-30))]}.
\]

| Group | A: log-odds at 30 s | B: log-odds change per second |
|---|---:|---:|
| Men prone | 2.220759 | -0.091045 |
| Men standing | 1.274052 | -0.060821 |
| Women prone | 2.461129 | -0.091944 |
| Women standing | 1.267142 | -0.028471 |

B is not a percentage-point change. Because the logistic function is increasing, a negative B means the fitted hit probability decreases with time. It imposes a monotone curve; we have not shown that every part of the actual relationship is monotone.

## Predicted probabilities and uncertainty

| Group | Predicted at 25 s | Predicted at 30 s | Change, percentage points | Approximate slope p-value |
|---|---:|---:|---:|---:|
| Men prone | 93.56% | 90.21% | -3.35 | 0.000081 |
| Men standing | 82.89% | 78.14% | -4.75 | <0.000001 |
| Women prone | 94.89% | 92.14% | -2.75 | <0.000001 |
| Women standing | 80.37% | 78.03% | -2.34 | 0.058 |

Both evaluation times fall within every group's observed range, although 25 seconds is near the lower edge for women's prone shooting. Predictions near sparsely populated edges should be interpreted cautiously.

The p-values test whether each log-odds time slope is zero. Standard errors group all four bouts from an athlete together. The covariance is

\[
\widehat V=\frac{G}{G-1}\frac{N-1}{N-4}
I^{-1}\left(\sum_g U_gU_g^T\right)I^{-1},
\]

with I = X'WX and U_g the sum of score contributions from athlete g. Tests use a standard-normal approximation, with no multiple-testing adjustment. The women's standing 95% slope interval is approximately [-0.05794, 0.00099], so the data do not clearly distinguish this slope from zero at the conventional 5% level. The other three slope intervals are wholly negative. Full covariance, standard errors and intervals are supplied in the CSV/JSON outputs; plots have no confidence shading.

The within-event time-by-position interaction is beta_3. Its p-value is **0.241 for men** and **0.00596 for women** in 2022. Thus the women's 2022 log-odds slopes show evidence of a position difference, with a stronger negative slope for prone. The men's difference is less clearly resolved. This is distinct from testing whether either position's own slope is zero.

## Comparison with 2026

The 2026 models were refitted from the earlier workbook and reproduce the previous estimates.

| Group | 2022 slope | 2026 slope |
|---|---:|---:|
| Men prone | -0.09105 | -0.07685 |
| Men standing | -0.06082 | -0.04476 |
| Women prone | -0.09194 | -0.07681 |
| Women standing | -0.02847 | -0.04549 |

All eight estimated slopes are negative. This comparison supports the statement that the downward fitted association is not unique to the 2026 events. It does not establish identical effects across years or a general law for biathlon. No formal cross-year equality test was performed. The athletes, venues and race conditions differ, and the same athlete can appear in both years. A future pooled comparison would require stable athlete identifiers, not the race-local bib-based IDs.

The figures stop at each group's observed time range. The overlaid curves compare the fitted models; they do not show uncertainty in differences between years.

## Expected time cost

Using the same project metric,

\[
\widehat C(t,S)=t+300[1-\widehat p(t,S)],
\]

the modelled shooting-plus-penalty cost changes as follows:

| Group | Cost at 25 s | Cost at 30 s | Difference |
|---|---:|---:|---:|
| Men prone | 44.32 s | 59.37 s | +15.05 s |
| Men standing | 76.32 s | 95.57 s | +19.25 s |
| Women prone | 40.34 s | 53.59 s | +13.25 s |
| Women standing | 83.89 s | 95.92 s | +12.03 s |

These are conditional expectations under the fitted associations. They do not predict the benefit of instructing a particular athlete to shoot five seconds faster. Difficulty steadying the rifle could cause both delay and misses; athlete skill could also relate to both speed and accuracy. Clustering standard errors does not remove either explanation.

For all four fitted B < 0, the derivative of this cost is 1 - 300 B p(1-p) > 1. The fitted cost therefore increases over the observed range. A boundary minimum is a model implication, not a validated optimal shooting strategy.

## Note for later report integration

This analysis uses one observation per five-shot bout. The December 2020 RealBiathlon article discussed earlier analyzes individual shot intervals and hit/miss outcomes across multiple seasons and non-team race formats. Its findings are relevant background, but are not a direct replication of this total-bout-time regression. That distinction should remain explicit when citing it.

The newer group report's TXT/PDF was not accessible during this run. Method alignment was checked against the earlier `Math_303_Group_Project_outline.txt`, `Biathlon_Report.tex`, and `fit_shooting_logistic.py`. No existing group report was modified.

## Sources

- Men: https://www.realbiathlon.com/races.html?raceId=BT2122SWRLOG__SMIN&year=2022&level=1&discipline=Total&category=shooting&relative=total&overview=false&min=120&chart=false&stat=&rank=false&movingavg=none&localtime=false&compare=total
- Women: https://www.realbiathlon.com/races.html?raceId=BT2122SWRLOG__SWIN&year=2022&level=1&discipline=Total&category=shooting&relative=total&overview=false&min=120&chart=false&stat=&rank=false&movingavg=none&localtime=false&compare=total
- Background article: https://www.realbiathlon.com/blog/index.php/2020/12/23/when-somethings-gotta-give-shooting-speed-vs-accuracy/
- Original uploads: `Olympic Winter Games - 2022-02-08 0930 - Men Shooting.txt` and `Olympic Winter Games - 2022-02-08 0930 - Women Shooting.txt`. Unmodified bytes are bundled under shorter names in `source_files/`.

## Reproduce and use the files

`Biathlon_2022_Shooting.xlsx` contains Results, Bouts, Shots and Guide sheets. The Bouts schema retains the earlier field names. Excel updates descriptive summaries, hit counts, accuracy and predictions from their inputs; the maximum-likelihood coefficients must be refitted with Python after editing source data.

From the unzipped folder, run:

```bash
python analyze_biathlon_2022.py --reference-2026 data/bouts_2026_reference.csv
```

Install/use numpy, pandas, scipy and matplotlib in your usual Python environment. The optional original XLSX reference also needs openpyxl for reading. The script exports clean CSVs, unrounded model results, sensitivity checks, and all three plots in PNG and vector PDF. CSV outputs can be used directly in R or MATLAB. The separate workbook builder uses `@oai/artifact-tool`; running Python does not require this package.

Validation included unique athlete/bout keys, exactly four bouts per athlete, five shots per bout, agreement between shot and bout hit counts, valid target codes, source-line provenance, likelihood convergence, positive-definite information matrices, independent position fits, reproduction of 2026 estimates, and workbook result checks against Python calculations.
