#!/usr/bin/env python3
from __future__ import annotations

import json

from medsupply.config import ARTIFACTS_DIR, PROCESSED_DIR
from medsupply.database import build_database
from medsupply.demo import generate_demo_monthly
from medsupply.extract import fetch_openfda_shortages
from medsupply.features import build_latest_features
from medsupply.scoring import add_pressure_score


def main() -> None:
    monthly = generate_demo_monthly()
    try:
        fda = fetch_openfda_shortages()
        mode = "live openFDA"
    except Exception as exc:
        # The dashboard remains reproducible offline; this fallback is explicit.
        import pandas as pd
        fda = pd.DataFrame([
            {"generic_name": "Example record", "status": "Unknown", "initial_posting_date": None,
             "update_date": None, "dosage_form": None, "company_name": None,
             "proprietary_name": None, "shortage_reason": None, "therapeutic_category": None}
        ])
        mode = f"offline fallback: {type(exc).__name__}"
    features = build_latest_features(monthly)
    pressure = add_pressure_score(features).sort_values("pressure_score", ascending=False)
    monthly.to_csv(PROCESSED_DIR / "medicine_month.csv", index=False)
    pressure.to_csv(PROCESSED_DIR / "pressure_scores.csv", index=False)
    fda.to_csv(PROCESSED_DIR / "fda_shortages.csv", index=False)
    build_database(ARTIFACTS_DIR / "medsupply.db", monthly, fda)
    metadata = {
        "mode": "demo",
        "prescribing_data": "deterministic mock data",
        "fda_data": mode,
        "medicines": len(pressure),
        "warning": "Not actual medicine availability or predictions.",
    }
    (PROCESSED_DIR / "build_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()

