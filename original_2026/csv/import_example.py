from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent
bouts = pd.read_csv(base / "bouts.csv", dtype={"athlete_id": "string", "target_code": "string"})
shots = pd.read_csv(base / "shots.csv", dtype={"athlete_id": "string", "target_index_hit": "Int64"})
men = bouts.loc[bouts["event"].eq("Men")].copy()
women = bouts.loc[bouts["event"].eq("Women")].copy()
# Optional workbook import (place the workbook next to this script):
# bouts = pd.read_excel(base / "Biathlon_2026_Shooting.xlsx", sheet_name="Bouts",
#                       dtype={"athlete_id": "string", "target_code": "string"})
assert len(bouts) == 716 and len(shots) == 3580
assert bouts.groupby("athlete_id").size().eq(4).all()
assert (bouts["hits"] + bouts["misses"]).eq(5).all()
assert bouts["target_code"].str.len().eq(5).all()
print(bouts.groupby("event").agg(athletes=("athlete_id", "nunique"), bouts=("bout", "size")))
