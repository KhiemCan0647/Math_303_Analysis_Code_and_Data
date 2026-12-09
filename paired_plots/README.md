# MATH 303 paired plots

The three original four-panel figures have been rearranged into six figures.
Each figure has two panels: men on the left and women on the right, grouped by
shooting position. The wider layout and larger labels are intended for slides.

## Figures

Each file below is supplied in both PNG and PDF format inside `figures/`.

| Filename stem | Contents |
|---|---|
| `Biathlon_2026_Scatter_Prone` | 2026 prone observations: men and women |
| `Biathlon_2026_Scatter_Standing` | 2026 standing observations: men and women |
| `Biathlon_2022_Scatter_Prone` | 2022 prone observations: men and women |
| `Biathlon_2022_Scatter_Standing` | 2022 standing observations: men and women |
| `Biathlon_2022_vs_2026_Prone` | Fitted 2022/2026 prone curves: men and women |
| `Biathlon_2022_vs_2026_Standing` | Fitted 2022/2026 standing curves: men and women |

PNG files are 3360 × 1536 pixels and convenient for PowerPoint or Google Slides.
PDF files contain vector graphics and are suitable for LaTeX or other workflows
that accept PDF figures. Keep the aspect ratio when resizing.

`Math_303_Paired_Plots_Preview.pdf` collects the six figures in the order above,
one pair per page. It can also be presented in full-screen PDF mode.

## Preserved analysis

Only the presentation has changed. The scatter plots retain all 716 bouts from
2026 and 712 from 2022, at their exact observed coordinates, without jitter.
The horizontal axis uses the separately reported total shooting time per bout,
excluding penalties; it is not the sum of shot intervals.

The comparison plots use the existing fitted values without refitting any
model. The 2022 curves are solid blue and the 2026 curves are dashed orange.
Curves stop at each group's observed time range. No confidence bands are shown.
All figures retain common axes: 10–70 seconds and ticks from 0% to 100%.

## Optional reproduction

`data/` holds the two existing cleaned bout tables and the fitted-curve values.
`generate_plots.py` reproduces the figures from those files. It requires Python
with matplotlib, numpy, pandas, and pymupdf. Run `python generate_plots.py`.
These supporting files are not needed to insert the exported figures into slides.
