#!/usr/bin/env python3
from __future__ import annotations

import json
import joblib
import pandas as pd

from medsupply.config import ARTIFACTS_DIR, PROCESSED_DIR
from medsupply.modelling import prepare_status_frame, train_time_split_benchmark


def main() -> None:
    fda = pd.read_csv(PROCESSED_DIR / "fda_shortages.csv")
    frame = prepare_status_frame(fda)
    model, metrics = train_time_split_benchmark(frame)
    joblib.dump(model, ARTIFACTS_DIR / "fda_status_model.joblib")
    (ARTIFACTS_DIR / "fda_status_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()

