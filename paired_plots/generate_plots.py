"""Export six two-panel figures from the existing observations and model curves.

Run: python generate_plots.py
Requires matplotlib, numpy, pandas, and pymupdf. No model is refitted.
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
import fitz

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
FIGURES = ROOT / "figures"
FIGURES.mkdir(exist_ok=True)
BLUE, ORANGE = "#23669D", "#BA6130"
INK, MUTED = "#263343", "#596577"
plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 17,
    "text.color": INK,
    "axes.labelcolor": INK,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})


def frame(title, subtitle, position, ylabel, notes):
    # Wide canvas leaves room for a slide heading when inserted into a 16:9 slide.
    fig, axes = plt.subplots(1, 2, figsize=(14, 6.4), sharex=True, sharey=True)
    fig.text(.075, .955, title, ha="left", va="top", fontsize=25, weight="bold")
    fig.text(.075, .875, subtitle, ha="left", va="top", fontsize=16, color=MUTED)
    fig.subplots_adjust(left=.09, right=.975, bottom=.245, top=.745, wspace=.18)
    for ax, event in zip(axes, ["Men", "Women"]):
        ax.set_title(f"{event} · {position}", loc="left", fontsize=20, weight="bold", pad=12)
        ax.set_xlim(10, 70)
        ax.set_ylim(-5, 105)
        ax.set_xticks(np.arange(10, 71, 10))
        ax.set_yticks(np.arange(0, 101, 20))
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.tick_params(length=0, pad=7, colors=MUTED, labelsize=16)
        ax.grid(color="#E2E7ED", linewidth=1)
        ax.set_axisbelow(True)
        for side in ["top", "right"]:
            ax.spines[side].set_visible(False)
        for side in ["bottom", "left"]:
            ax.spines[side].set_color("#BAC4CF")
            ax.spines[side].set_linewidth(1)
    axes[0].set_ylabel(ylabel, fontsize=17, labelpad=12)
    fig.text(.53, .135, "Total shooting time per bout (seconds)", ha="center", fontsize=18)
    for y, note in zip([.067, .025], notes):
        fig.text(.075, y, note, fontsize=12.5, color=MUTED, va="bottom")
    return fig, axes


def save(fig, stem):
    fig.canvas.draw()
    # Check that text stays inside the exported canvas.
    renderer = fig.canvas.get_renderer()
    bounds = fig.bbox
    for txt in fig.findobj(matplotlib.text.Text):
        if txt.get_visible() and txt.get_text():
            box = txt.get_window_extent(renderer)
            assert box.x0 >= -1 and box.y0 >= -1, (stem, txt.get_text(), box)
            assert box.x1 <= bounds.x1 + 1 and box.y1 <= bounds.y1 + 1, (stem, txt.get_text(), box)
    fig.savefig(FIGURES / f"{stem}.png", dpi=240, facecolor="white")
    fig.savefig(FIGURES / f"{stem}.pdf", facecolor="white")
    plt.close(fig)
    return FIGURES / f"{stem}.pdf"


def main():
    pdfs = []
    for year, expected in [(2026, 716), (2022, 712)]:
        bouts = pd.read_csv(DATA / f"bouts_{year}.csv")
        assert len(bouts) == expected
        shown = 0
        for position in ["Prone", "Standing"]:
            fig, axes = frame(
                f"{year} shooting time and accuracy",
                f"{position} shooting · Olympic Individual events",
                position, "Observed accuracy (hits / 5)",
                ["Each point represents one five-shot bout; overlapping observations appear darker.",
                 "Time is the separately reported total bout duration, excluding penalties."],
            )
            for ax, event in zip(axes, ["Men", "Women"]):
                d = bouts[bouts.event.eq(event) & bouts.position.eq(position)]
                assert d.shooting_time_s.between(10, 70).all()
                assert np.allclose(d.accuracy, d.hits / 5)
                pts = ax.scatter(d.shooting_time_s, 100*d.accuracy,
                                 s=48, color=BLUE if position == "Prone" else ORANGE,
                                 alpha=.48, linewidths=0)
                assert len(pts.get_offsets()) == len(d)
                ax.text(.965, .08, f"{len(d)} bouts", transform=ax.transAxes,
                        ha="right", fontsize=15, color=MUTED)
                shown += len(d)
            pdfs.append(save(fig, f"Biathlon_{year}_Scatter_{position}"))
        assert shown == expected

    curves = pd.read_csv(DATA / "fitted_curves.csv")
    shown = 0
    for position in ["Prone", "Standing"]:
        fig, axes = frame(
            "Shooting time and accuracy: 2022 vs 2026",
            f"{position} shooting · Fitted relationships in Olympic Individual events",
            position, "Predicted hit probability",
            ["Curves stop at each group's observed time range. Confidence bands are not shown.",
             "Comparisons between years are descriptive; the fitted associations do not establish causation."],
        )
        for ax, event in zip(axes, ["Men", "Women"]):
            for year, color, style in [(2022, BLUE, "-"), (2026, ORANGE, "--")]:
                c = curves[curves.year.eq(year) & curves.event.eq(event) & curves.position.eq(position)]
                assert len(c) == 250
                line, = ax.plot(c.shooting_time_s, 100*c.predicted_hit_probability,
                                color=color, linestyle=style, linewidth=3.2, label=str(year))
                assert np.array_equal(line.get_xdata(), c.shooting_time_s.to_numpy())
                assert np.array_equal(line.get_ydata(), (100*c.predicted_hit_probability).to_numpy())
                shown += len(c)
            ax.legend(frameon=False, loc="lower left", ncol=2, fontsize=16,
                      handlelength=2.2, columnspacing=1.5)
        pdfs.append(save(fig, f"Biathlon_2022_vs_2026_{position}"))
    assert shown == len(curves) == 2000
    with fitz.open() as combined:
        for path in pdfs:
            with fitz.open(path) as one:
                combined.insert_pdf(one)
        combined.set_metadata({"title": "MATH 303 Biathlon — paired plots",
                               "subject": "Six figures, each pairing men and women for one shooting position"})
        combined.save(ROOT / "Math_303_Paired_Plots_Preview.pdf", garbage=4, deflate=True)
    print("Created 6 paired figures (PDF + PNG) and a 6-page preview.")
    print("Verified: all 1,428 bouts and all 2,000 existing fitted-curve values are retained.")


if __name__ == "__main__":
    main()
