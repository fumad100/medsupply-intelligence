import pandas as pd

from medsupply.demo import generate_demo_monthly
from medsupply.features import build_latest_features


def test_feature_builder_returns_one_row_per_eligible_medicine():
    monthly = generate_demo_monthly(periods=12)
    result = build_latest_features(monthly)
    assert result["medicine"].is_unique
    assert len(result) == monthly["medicine"].nunique()
    assert result["demand_growth_3m"].notna().all()


def test_feature_builder_rejects_missing_columns():
    try:
        build_latest_features(pd.DataFrame({"medicine": ["A"]}))
    except ValueError as exc:
        assert "Missing monthly columns" in str(exc)
    else:
        raise AssertionError("Expected ValueError")

