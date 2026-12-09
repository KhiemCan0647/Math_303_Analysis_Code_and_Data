from pathlib import Path
import pandas as pd
base = Path(__file__).resolve().parent
bouts = pd.read_csv(base / "bouts.csv", dtype={"athlete_id": "string", "target_code": "string"})
shots = pd.read_csv(base / "shots.csv")
athletes = pd.read_csv(base / "athletes.csv")
assert len(bouts) == 356 and len(shots) == 1780
assert bouts["misses"].sum() == 315
print(bouts.head())
# Excel alternative: pd.read_excel("Biathlon_2026_Men.xlsx", sheet_name="Bouts", dtype={"target_code": "string"})
