"""Check the published snapshot using Python 3.10+."""
import json
from pathlib import Path

data = json.loads(Path("site/model.json").read_text(encoding="utf-8-sig"))

from statistics import mean, median

errors = [abs(row[-2] - row[-1]) for row in data["listings"]]
assert len(errors) == data["test"] == 1623
assert data["train"] + len(errors) == 7995
assert abs(mean(errors) - data["metrics"]["CatBoost"][0]) < 0.01
print(f"Absolute error, million IDR: mean {mean(errors):.2f}, median {median(errors):.2f}")
print("LightGBM test MAE:", data["metrics"]["LightGBM"][0])
