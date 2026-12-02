from __future__ import annotations

import numpy as np
import pandas as pd


def safe_pct_change(current: pd.Series, previous: pd.Series) -> pd.Series:
    previous = previous.replace(0, np.nan)
    return ((current - previous) / previous).replace([np.inf, -np.inf], np.nan)


def build_latest_features(monthly: pd.DataFrame) -> pd.DataFrame:
    """Create trailing features for every medicine with at least six months."""
    required = {"month", "medicine", "items", "price_per_item"}
    missing = required - set(monthly.columns)
    if missing:
        raise ValueError(f"Missing monthly columns: {sorted(missing)}")
    work = monthly.copy()
    work["month"] = pd.to_datetime(work["month"])
    work = work.sort_values(["medicine", "month"])
    rows = []
    for medicine, group in work.groupby("medicine", sort=True):
        group = group.tail(12)
        if len(group) < 6:
            continue
        recent = group.tail(3)
        prior = group.iloc[-6:-3]
        demand_growth = safe_pct_change(
            pd.Series([recent["items"].mean()]), pd.Series([prior["items"].mean()])
        ).iloc[0]
        price_growth = safe_pct_change(
            pd.Series([recent["price_per_item"].mean()]),
            pd.Series([prior["price_per_item"].mean()]),
        ).iloc[0]
        rows.append({
            "medicine": medicine,
            "latest_month": group["month"].max(),
            "latest_items": group.iloc[-1]["items"],
            "latest_price_per_item": group.iloc[-1]["price_per_item"],
            "demand_growth_3m": demand_growth,
            "demand_volatility_6m": group.tail(6)["items"].std() / max(group.tail(6)["items"].mean(), 1),
            "price_growth_3m": price_growth,
            "price_volatility_6m": group.tail(6)["price_per_item"].std() / max(group.tail(6)["price_per_item"].mean(), 0.01),
            "history_signal": float(group.get("history_signal", pd.Series([0])).max()),
        })
    return pd.DataFrame(rows)
