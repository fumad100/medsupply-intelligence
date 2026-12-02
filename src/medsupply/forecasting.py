from __future__ import annotations

import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing, Holt


def forecast_demand(series: pd.Series, periods: int = 6) -> pd.DataFrame:
    """Forecast monthly demand; this does not forecast supply or shortage."""
    values = pd.Series(series, dtype=float).dropna()
    if len(values) < 6:
        raise ValueError("At least six observations are required")
    values.index = pd.date_range(pd.Timestamp(series.index.min()), periods=len(values), freq="MS")
    if len(values) >= 24:
        model = ExponentialSmoothing(
            values, trend="add", damped_trend=True, seasonal="add", seasonal_periods=12,
            initialization_method="estimated",
        ).fit(optimized=True)
        method = "ETS damped trend + additive seasonality"
    else:
        model = Holt(values, damped_trend=True, initialization_method="estimated").fit(optimized=True)
        method = "Holt damped trend"
    prediction = model.forecast(periods).clip(lower=0)
    return pd.DataFrame({"month": prediction.index, "forecast_items": prediction.values, "method": method})

