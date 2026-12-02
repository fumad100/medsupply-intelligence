"""Downloaders for official public sources.

Raw NHS files are deliberately excluded from Git because a single monthly EPD
release contains roughly 17 million rows. The aggregation function reads them
in chunks and retains only national medicine-month summaries.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Iterable

import pandas as pd
import requests

from .config import NHSBSA_CKAN_PACKAGE_URL, OPENFDA_SHORTAGES_URL

USER_AGENT = "MedSupply-Intelligence/0.1 (github.com/fumad100)"


def _get_json(url: str, params: dict | None = None, timeout: int = 60) -> dict:
    response = requests.get(url, params=params, headers={"User-Agent": USER_AGENT}, timeout=timeout)
    response.raise_for_status()
    return response.json()


def fetch_openfda_shortages(limit: int = 1000) -> pd.DataFrame:
    """Fetch all records currently exposed by the openFDA shortage endpoint."""
    rows: list[dict] = []
    skip = 0
    while True:
        payload = _get_json(OPENFDA_SHORTAGES_URL, {"limit": limit, "skip": skip})
        batch = payload.get("results", [])
        rows.extend(batch)
        total = int(payload.get("meta", {}).get("results", {}).get("total", len(rows)))
        if not batch or len(rows) >= total:
            break
        skip += len(batch)
        time.sleep(0.1)
    flattened = []
    for row in rows:
        flattened.append({
            "generic_name": row.get("generic_name", "Unknown"),
            "proprietary_name": row.get("proprietary_name"),
            "company_name": row.get("company_name"),
            "dosage_form": row.get("dosage_form"),
            "status": row.get("status"),
            "initial_posting_date": row.get("initial_posting_date"),
            "update_date": row.get("update_date"),
            "shortage_reason": row.get("shortage_reason"),
            "therapeutic_category": "; ".join(row.get("therapeutic_category", [])),
        })
    return pd.DataFrame(flattened)


def nhsbsa_resources() -> pd.DataFrame:
    """Return the current official EPD resource catalogue."""
    result = _get_json(NHSBSA_CKAN_PACKAGE_URL)["result"]
    resources = pd.DataFrame(result["resources"])
    resources = resources[resources["name"].str.startswith("EPD_SNOMED_", na=False)].copy()
    resources["month"] = pd.to_datetime(resources["name"].str.extract(r"(\d{6})")[0], format="%Y%m")
    return resources.sort_values("month")


def download_file(url: str, destination: Path, chunk_bytes: int = 2**20) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with requests.get(url, stream=True, headers={"User-Agent": USER_AGENT}, timeout=180) as response:
        response.raise_for_status()
        with destination.open("wb") as handle:
            for block in response.iter_content(chunk_size=chunk_bytes):
                handle.write(block)
    return destination


def aggregate_epd_csv(path: Path, month: str | pd.Timestamp, chunksize: int = 400_000) -> pd.DataFrame:
    """Aggregate a large NHS EPD CSV to national chemical-substance totals."""
    wanted = ["BNF_CHEMICAL_SUBSTANCE", "ITEMS", "TOTAL_QUANTITY", "ACTUAL_COST"]
    totals = []
    for chunk in pd.read_csv(path, usecols=wanted, chunksize=chunksize, low_memory=False):
        chunk = chunk.dropna(subset=["BNF_CHEMICAL_SUBSTANCE"])
        numeric = ["ITEMS", "TOTAL_QUANTITY", "ACTUAL_COST"]
        chunk[numeric] = chunk[numeric].apply(pd.to_numeric, errors="coerce").fillna(0)
        totals.append(chunk.groupby("BNF_CHEMICAL_SUBSTANCE", as_index=False)[numeric].sum())
    result = pd.concat(totals).groupby("BNF_CHEMICAL_SUBSTANCE", as_index=False).sum()
    result = result.rename(columns={"BNF_CHEMICAL_SUBSTANCE": "medicine", "ITEMS": "items", "TOTAL_QUANTITY": "quantity", "ACTUAL_COST": "actual_cost"})
    result["month"] = pd.to_datetime(month)
    result["price_per_item"] = result["actual_cost"] / result["items"].replace(0, pd.NA)
    return result


def write_source_manifest(path: Path, entries: Iterable[dict]) -> None:
    path.write_text(json.dumps(list(entries), indent=2, default=str) + "\n")

