from __future__ import annotations

import sqlite3
from pathlib import Path

import pandas as pd


SCHEMA = """
CREATE TABLE IF NOT EXISTS medicine_month (
    month TEXT NOT NULL,
    medicine TEXT NOT NULL,
    items REAL NOT NULL,
    quantity REAL,
    actual_cost REAL,
    price_per_item REAL,
    history_signal REAL DEFAULT 0,
    PRIMARY KEY (month, medicine)
);
CREATE INDEX IF NOT EXISTS idx_medicine_month_name ON medicine_month(medicine);
CREATE TABLE IF NOT EXISTS fda_shortage (
    generic_name TEXT,
    proprietary_name TEXT,
    company_name TEXT,
    dosage_form TEXT,
    status TEXT,
    initial_posting_date TEXT,
    update_date TEXT,
    shortage_reason TEXT,
    therapeutic_category TEXT
);
"""


def build_database(path: Path, monthly: pd.DataFrame, fda: pd.DataFrame) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as connection:
        connection.executescript(SCHEMA)
        monthly.copy().assign(month=lambda x: pd.to_datetime(x["month"]).dt.strftime("%Y-%m-%d")).to_sql(
            "medicine_month", connection, if_exists="replace", index=False
        )
        fda.to_sql("fda_shortage", connection, if_exists="replace", index=False)
        connection.execute("CREATE INDEX IF NOT EXISTS idx_medicine_month_name ON medicine_month(medicine)")
    return path

