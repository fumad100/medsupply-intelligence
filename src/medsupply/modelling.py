"""A narrow openFDA benchmark: current US presentation status.

The public snapshot does not contain reliable historical non-shortage controls
or resolution event dates. This benchmark is therefore descriptive, not an
early-warning model.
"""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


def prepare_status_frame(fda: pd.DataFrame) -> pd.DataFrame:
    work = fda.copy()
    work["posted"] = pd.to_datetime(work["initial_posting_date"], errors="coerce")
    work["updated"] = pd.to_datetime(work["update_date"], errors="coerce")
    work = work[work["posted"].notna() & work["status"].notna()].copy()
    work["is_current"] = work["status"].eq("Current").astype(int)
    work["posting_year"] = work["posted"].dt.year
    work["posting_month"] = work["posted"].dt.month
    work = work.sort_values("posted")
    work["company_prior_records"] = work.groupby("company_name").cumcount()
    return work


def train_time_split_benchmark(frame: pd.DataFrame) -> tuple[Pipeline, dict]:
    frame = frame.sort_values("posted").copy()
    split = max(1, int(len(frame) * 0.8))
    train, test = frame.iloc[:split], frame.iloc[split:]
    categorical = ["dosage_form", "therapeutic_category"]
    numeric = ["posting_year", "posting_month", "company_prior_records"]
    transform = ColumnTransformer([
        ("cat", Pipeline([("impute", SimpleImputer(strategy="most_frequent")), ("onehot", OneHotEncoder(handle_unknown="ignore"))]), categorical),
        ("num", Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())]), numeric),
    ])
    model = Pipeline([("features", transform), ("classifier", LogisticRegression(max_iter=2000, class_weight="balanced"))])
    if train["is_current"].nunique() < 2 or test["is_current"].nunique() < 2:
        raise ValueError("Chronological split must contain both status classes")
    model.fit(train[categorical + numeric], train["is_current"])
    probability = model.predict_proba(test[categorical + numeric])[:, 1]
    metrics = {
        "target": "US FDA shortage presentation is Current in the downloaded snapshot",
        "train_rows": len(train), "test_rows": len(test),
        "test_start": str(test["posted"].min().date()), "test_end": str(test["posted"].max().date()),
        "positive_rate_test": float(test["is_current"].mean()),
        "average_precision": float(average_precision_score(test["is_current"], probability)),
        "brier_score": float(brier_score_loss(test["is_current"], probability)),
        "roc_auc": float(roc_auc_score(test["is_current"], probability)),
        "warning": "Descriptive US snapshot benchmark; not a future-event model and not transferable to the UK.",
    }
    return model, metrics

