import pandas as pd

from medsupply.scoring import add_pressure_score


def test_pressure_score_is_bounded_and_labelled():
    frame = pd.DataFrame({
        "medicine": ["A", "B", "C"],
        "demand_growth_3m": [0.0, 0.1, 0.3],
        "demand_volatility_6m": [0.01, 0.1, 0.2],
        "price_growth_3m": [0.0, 0.05, 0.4],
        "price_volatility_6m": [0.01, 0.05, 0.3],
        "history_signal": [0, 0, 1],
    })
    result = add_pressure_score(frame)
    assert result["pressure_score"].between(0, 100).all()
    assert set(result["pressure_band"]) <= {"Stable", "Monitor", "Review"}
    assert result.set_index("medicine").loc["C", "pressure_score"] > result.set_index("medicine").loc["A", "pressure_score"]

