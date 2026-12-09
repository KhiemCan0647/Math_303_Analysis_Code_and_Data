"""Convenience runner added when the existing project files were collected.

Run from an extracted copy: python run_analysis.py
Original scripts and supplied results are preserved. New outputs go to regenerated/.
The statistical fitting code is copied unchanged from analysis/.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "regenerated"


def run_script(script, arguments, log_path):
    env = os.environ.copy()
    env["PYTHONUTF8"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    with log_path.open("w", encoding="utf-8") as log:
        result = subprocess.run(
            [sys.executable, str(script), *map(str, arguments)],
            cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, env=env,
        )
    if result.returncode:
        print(log_path.read_text(encoding="utf-8", errors="replace"))
        raise SystemExit(f"Script failed. See {log_path}")


def main():
    analysis = OUTPUT / "analysis"
    paired = OUTPUT / "paired_plots"
    analysis.mkdir(parents=True, exist_ok=True)
    (paired / "data").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "analysis/analyze_biathlon_2022.py",
                    analysis / "analyze_biathlon_2022.py")
    shutil.copytree(ROOT / "analysis/source_files", analysis / "source_files",
                    dirs_exist_ok=True)

    print("1/2: Refitting the 2022 and 2026 models and exporting results...", flush=True)
    run_script(
        analysis / "analyze_biathlon_2022.py",
        ["--reference-2026", ROOT / "original_2026/csv/bouts.csv"],
        OUTPUT / "analysis_run.log",
    )

    for original, renamed in [
        ("bouts_2022.csv", "bouts_2022.csv"),
        ("bouts_2026_reference.csv", "bouts_2026.csv"),
        ("fitted_curves.csv", "fitted_curves.csv"),
    ]:
        shutil.copyfile(analysis / "data" / original, paired / "data" / renamed)
    shutil.copyfile(ROOT / "paired_plots/generate_plots.py", paired / "generate_plots.py")
    print("2/2: Drawing paired plots using the newly fitted curves...", flush=True)
    run_script(paired / "generate_plots.py", [], OUTPUT / "paired_plots_run.log")

    print("Finished. Original inputs and saved results are unchanged.")
    print(f"Model coefficients, clustered SEs, tests and predictions: {analysis / 'data'}")
    print(f"Full-panel analysis plots: {analysis}")
    print(f"Paired PDF/PNG plots: {paired / 'figures'}")
    print(f"Run logs: {OUTPUT}")


if __name__ == "__main__":
    main()
