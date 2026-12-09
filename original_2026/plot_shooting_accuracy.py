"""Plot the Bouts sheet in four panels, with no model fitted.

Usage (pandas, openpyxl and matplotlib required):
    python plot_shooting_accuracy.py Biathlon_2026_Shooting.xlsx
    python plot_shooting_accuracy.py /path/to/workbook.xlsx --output plot.png
"""
from pathlib import Path
import argparse
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", nargs="?", type=Path,
                        default=Path(__file__).with_name("Biathlon_2026_Shooting.xlsx"))
    parser.add_argument("--output", type=Path,
                        default=Path(__file__).with_name("Biathlon_Shooting_Time_vs_Accuracy.png"))
    args = parser.parse_args()
    bouts = pd.read_excel(args.workbook, sheet_name="Bouts",
                          dtype={"athlete_id": str, "target_code": str})
    required = ["athlete_id", "event", "bout", "position", "shooting_time_s", "hits", "misses", "accuracy"]
    if bouts[required].isna().any().any():
        raise ValueError("Missing values in a field needed for the bout-level plots.")
    if not (bouts["hits"] + bouts["misses"]).eq(5).all():
        raise ValueError("Every bout must have five shot outcomes.")
    if not np.allclose(bouts["accuracy"], bouts["hits"] / 5):
        raise ValueError("Accuracy must equal hits divided by five.")
    if not bouts["event"].isin(["Men", "Women"]).all() or not bouts["position"].isin(["Prone", "Standing"]).all():
        raise ValueError("Unexpected event or shooting position.")

    # Keep the actual recorded values. Do not jitter, average or join the points.
    bouts["accuracy_pct"] = 100 * bouts["hits"] / 5
    colors = {"Prone": "#23669D", "Standing": "#BA6130"}
    xmin = 10 * math.floor(bouts["shooting_time_s"].min() / 10)
    xmax = 10 * math.ceil(bouts["shooting_time_s"].max() / 10)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "axes.labelcolor": "#263343", "text.color": "#263343"})
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.5), sharex=True, sharey=True)
    for row, position in enumerate(["Prone", "Standing"]):
        for col, event in enumerate(["Men", "Women"]):
            ax = axes[row, col]
            data = bouts.loc[(bouts["event"] == event) & (bouts["position"] == position)]
            ax.set_axisbelow(True)
            ax.grid(axis="both", color="#E2E7ED", linewidth=0.7)
            ax.scatter(data["shooting_time_s"], data["accuracy_pct"],
                       s=30, alpha=0.42, color=colors[position], linewidths=0)
            ax.set_title(f"{event} · {position}", loc="left", fontsize=13, fontweight="bold", pad=10)
            ax.text(1, 1.035, f"{len(data)} bouts · {data['athlete_id'].nunique()} athletes",
                    transform=ax.transAxes, ha="right", fontsize=9, color="#596577")
            ax.set_xlim(xmin, xmax)
            ax.set_ylim(-5, 105)
            ax.set_xticks(np.arange(xmin, xmax + 1, 10))
            ax.set_yticks(np.arange(0, 101, 20))
            ax.yaxis.set_major_formatter(PercentFormatter(xmax=100, decimals=0))
            for side in ["top", "right"]:
                ax.spines[side].set_visible(False)
            for side in ["bottom", "left"]:
                ax.spines[side].set_color("#BAC4CF")
            ax.tick_params(length=0, pad=7, colors="#596577")
            if row == 1:
                ax.set_xlabel("Shooting time per bout (seconds)", labelpad=10)
            if col == 0:
                ax.set_ylabel("Observed accuracy (hits / 5)", labelpad=10)
            print(f"{event}, {position}: {len(data)} bouts, {data['athlete_id'].nunique()} athletes")

    fig.suptitle("Shooting time and accuracy", x=0.08, y=0.97, ha="left", fontsize=20, fontweight="bold")
    fig.text(0.08, 0.900, "2026 Olympic Individual events · One point represents one five-shot bout", fontsize=11, color="#596577")
    fig.subplots_adjust(left=0.09, right=0.97, bottom=0.16, top=0.835, hspace=0.40, wspace=0.12)
    fig.text(0.08, 0.065, "Accuracy takes six values: 0%, 20%, 40%, 60%, 80%, 100%. Darker areas reflect overlapping points.", fontsize=9, color="#596577")
    fig.text(0.08, 0.035, "Source: supplied men’s and women’s Shooting tables. All 716 bouts retained; no fitted regression curves.", fontsize=9, color="#596577")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output, dpi=220, facecolor="white")
    plt.close(fig)
    print(f"Saved {args.output}")


if __name__ == "__main__":
    main()
