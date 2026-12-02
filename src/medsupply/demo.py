from __future__ import annotations

import hashlib

import numpy as np
import pandas as pd


MEDICINES = [
    "Amlodipine", "Amoxicillin", "Apixaban", "Atorvastatin", "Bisoprolol",
    "Carbamazepine", "Citalopram", "Clopidogrel", "Fluoxetine", "Furosemide",
    "Gabapentin", "Insulin glargine", "Lamotrigine", "Lansoprazole", "Lisdexamfetamine",
    "Losartan", "Metformin", "Methylphenidate", "Omeprazole", "Ramipril",
    "Salbutamol", "Semaglutide", "Sertraline", "Sodium valproate", "Warfarin",
]


def _seed(name: str) -> int:
    return int(hashlib.sha256(name.encode()).hexdigest()[:8], 16)


def generate_demo_monthly(periods: int = 24) -> pd.DataFrame:
    """Generate deterministic mock UK signals for UI development only."""
    months = pd.date_range("2024-10-01", periods=periods, freq="MS")
    rows = []
    for medicine in MEDICINES:
        rng = np.random.default_rng(_seed(medicine))
        base_items = rng.uniform(50_000, 1_200_000)
        base_price = rng.uniform(0.6, 18)
        growth = rng.uniform(-0.008, 0.025)
        shock_candidates = medicine in {"Lamotrigine", "Metformin", "Ramipril", "Lisdexamfetamine", "Semaglutide"}
        shock_at = rng.integers(max(6, periods // 2), periods) if shock_candidates and periods > 6 else periods + 1
        for i, month in enumerate(months):
            seasonal = 1 + 0.04 * np.sin(2 * np.pi * i / 12)
            shock = 1 + (rng.uniform(0.12, 0.32) if i >= shock_at else 0)
            items = base_items * (1 + growth) ** i * seasonal * shock * rng.normal(1, 0.025)
            price_shock = 1 + (rng.uniform(0.08, 0.28) if i >= shock_at else 0)
            price = base_price * price_shock * rng.normal(1, 0.025)
            rows.append({
                "month": month, "medicine": medicine, "items": round(max(items, 0)),
                "quantity": round(max(items * rng.uniform(24, 60), 0)),
                "actual_cost": round(max(items * price, 0), 2),
                "price_per_item": round(max(price, 0.01), 4),
                "history_signal": int(medicine in {"Lamotrigine", "Lisdexamfetamine", "Semaglutide"}),
            })
    return pd.DataFrame(rows)
