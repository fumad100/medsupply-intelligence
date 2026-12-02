import pandas as pd

from medsupply.forecasting import forecast_demand


def test_forecast_returns_requested_nonnegative_horizon():
    index = pd.date_range("2024-01-01", periods=24, freq="MS")
    series = pd.Series(range(100, 124), index=index)
    result = forecast_demand(series, periods=6)
    assert len(result) == 6
    assert (result["forecast_items"] >= 0).all()

