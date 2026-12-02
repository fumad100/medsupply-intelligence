"""Transparent UK supply-pressure screening rules.

The score is a prioritisation aid, not a prediction of availability.
All input features are trailing, medicine-level signals scaled to robust
percentile ranks before weighting.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

WEIGHTS = {
    "demand_growth_pctile": 0.30,
    "demand_volatility_pctile": 0.20,
    "price_growth_pctile": 0.20,
    "price_volatility_pctile": 0.15,
    "history_signal_pctile": 0.15,
}


def percentile(series: pd.Series) -> pd.Series:
    """Return stable percentile ranks, treating missing values as neutral."""
    values = pd.to_numeric(series, errors="coerce")
    ranked = values.rank(method="average", pct=True)
    return ranked.fillna(0.5).clip(0, 1)


def add_pressure_score(frame: pd.DataFrame) -> pd.DataFrame:
    """Add a 0–100 supply-pressure score and human-readable band."""
    result = frame.copy()
    raw_to_rank = {
        "demand_growth_3m": "demand_growth_pctile",
        "demand_volatility_6m": "demand_volatility_pctile",
        "price_growth_3m": "price_growth_pctile",
        "price_volatility_6m": "price_volatility_pctile",
        "history_signal": "history_signal_pctile",
    }
    missing = set(raw_to_rank) - set(result.columns)
    if missing:
        raise ValueError(f"Missing pressure features: {sorted(missing)}")
    for raw, rank in raw_to_rank.items():
        result[rank] = percentile(result[raw])
    result["pressure_score"] = sum(result[col] * weight for col, weight in WEIGHTS.items())
    result["pressure_score"] = (100 * result["pressure_score"]).round(1)
    result["pressure_band"] = pd.cut(
        result["pressure_score"],
        bins=[-np.inf, 45, 65, np.inf],
        labels=["Stable", "Monitor", "Review"],
    ).astype(str)
    return result

