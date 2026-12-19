"""Reproducible housing benchmark independent of the original web estimator."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, median_absolute_error
from sklearn.model_selection import GroupKFold, GroupShuffleSplit, GridSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "benchmark" / "artifacts"
FIELDS = ["district", "land_m2", "building_m2", "bedrooms", "bathrooms"]
SEED = 42


def load():
    archive = ROOT / "data" / "surabaya.zip"
    if not archive.exists():
        raise FileNotFoundError("See benchmark/README.md for the source archive.")
    subprocess.run([sys.executable, str(ROOT / "bersihkan.py")], check=True)
    df = pd.read_csv(ROOT / "surabaya_bersih.csv")
    x = df[["Kecamatan", "Luas Tanah", "Luas Bangunan", "Kamar Tidur", "Kamar Mandi"]].copy()
    x.columns = FIELDS
    y = df["Harga Rp"] / 1_000_000
    assert x.district.notna().all() and y.gt(0).all()
    return x, y, hashlib.sha256(archive.read_bytes()).hexdigest()


def split(x):
    groups = x.groupby(FIELDS, dropna=False).ngroup().to_numpy()
    train, test = next(GroupShuffleSplit(n_splits=1, test_size=.2, random_state=SEED)
                       .split(x, groups=groups))
    assert not set(groups[train]).intersection(groups[test])
    return train, test, groups


def metrics(y, pred):
    return {"mae": float(mean_absolute_error(y, pred)),
            "median_ae": float(median_absolute_error(y, pred)),
            "p90_ae": float(np.quantile(np.abs(y - pred), .90))}


def run(track):
    x, y, sha = load()
    train, test, groups = split(x)
    xt, yt = x.iloc[train], y.iloc[train]
    xv, yv = x.iloc[test], y.iloc[test]
    prep = ColumnTransformer([
        ("location", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["district"]),
        ("size", SimpleImputer(strategy="median"), FIELDS[1:])])
    pipeline = make_pipeline(prep, RandomForestRegressor(
        random_state=SEED, n_estimators=90, n_jobs=2))
    search = GridSearchCV(pipeline, {"randomforestregressor__min_samples_leaf": [1, 3, 8]},
                          cv=GroupKFold(n_splits=4), scoring="neg_mean_absolute_error",
                          error_score="raise")
    search.fit(xt, yt, groups=groups[train])
    model = search.best_estimator_
    baseline = DummyRegressor(strategy="median").fit(xt, yt)
    predictions = model.predict(xv)
    importance = permutation_importance(model, xv, yv, n_repeats=5, random_state=SEED,
                                        scoring="neg_mean_absolute_error")
    report = dict(source_sha256=sha, seed=SEED, unit="million IDR",
                  train=len(xt), test=len(xv), groups=len(set(groups)),
                  validation_mae_by_leaf={str(p["randomforestregressor__min_samples_leaf"]): -float(v)
                    for p, v in zip(search.cv_results_["params"], search.cv_results_["mean_test_score"])},
                  selected_leaf=search.best_params_["randomforestregressor__min_samples_leaf"],
                  baseline=metrics(yv, baseline.predict(xv)), forest=metrics(yv, predictions),
                  importance=dict(zip(FIELDS, importance.importances_mean.tolist())))
    OUT.mkdir(exist_ok=True)
    joblib.dump({"model": model, "districts": sorted(xt.district.unique().tolist())}, OUT / "model.joblib")
    (OUT / "metrics.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf8")
    print(json.dumps(report, indent=2), flush=True)
    if track:
        os.environ.setdefault("MLFLOW_ENABLE_ASYNC_LOGGING", "false")
        os.environ.setdefault("MLFLOW_DISABLE_AGENT_HINT", "1")
        import mlflow
        mlflow.set_tracking_uri("sqlite:///" + (OUT / "runs.db").as_posix())
        mlflow.set_experiment("hunian-grouped")
        with mlflow.start_run(run_name="surabaya-forest") as run_info:
            mlflow.log_params({k: report[k] for k in ("seed","train","test","groups","selected_leaf","source_sha256")})
            for key in ("baseline", "forest", "validation_mae_by_leaf", "importance"):
                mlflow.log_metrics({f"{key}_{k}": v for k,v in report[key].items()})
            mlflow.log_artifact(str(OUT / "metrics.json"))
            print("MLflow", run_info.info.run_id)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--track", action="store_true")
    run(parser.parse_args().track)

