from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent / "src"))

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from medsupply.config import PROCESSED_DIR
from medsupply.demo import generate_demo_monthly
from medsupply.features import build_latest_features
from medsupply.forecasting import forecast_demand
from medsupply.scoring import add_pressure_score

st.set_page_config(page_title="MedSupply Intelligence", page_icon="💊", layout="wide")


@st.cache_data
def load_data():
    if (PROCESSED_DIR / "medicine_month.csv").exists():
        monthly = pd.read_csv(PROCESSED_DIR / "medicine_month.csv", parse_dates=["month"])
        pressure = pd.read_csv(PROCESSED_DIR / "pressure_scores.csv", parse_dates=["latest_month"])
    else:
        # Makes a fresh Streamlit Cloud checkout immediately runnable.
        monthly = generate_demo_monthly()
        pressure = add_pressure_score(build_latest_features(monthly))
    if (PROCESSED_DIR / "fda_shortages.csv").exists():
        fda = pd.read_csv(PROCESSED_DIR / "fda_shortages.csv")
    else:
        fda = pd.DataFrame(columns=["generic_name", "status"])
    return monthly, pressure, fda


monthly, pressure, fda = load_data()

st.title("MedSupply Intelligence")
st.caption("Evidence-aware medicine supply-pressure screening · UK descriptive signals + US FDA shortage context")
st.warning("Research prototype. Scores are screening signals—not actual medicine availability, clinical advice, or validated UK shortage predictions.")

latest = pressure.sort_values("pressure_score", ascending=False)
c1, c2, c3, c4 = st.columns(4)
c1.metric("Supply pressure", "Elevated" if latest["pressure_score"].max() >= 65 else "Normal")
c2.metric("Medicines monitored", f"{len(latest):,}")
c3.metric("Review flagged", int((latest["pressure_band"] == "Review").sum()))
c4.metric("FDA records", f"{len(fda):,}")

tab_overview, tab_medicine, tab_method = st.tabs(["Portfolio", "Medicine explorer", "Method & limitations"])

with tab_overview:
    left, right = st.columns([1.4, 1])
    with left:
        fig = px.bar(
            latest.head(15).sort_values("pressure_score"), x="pressure_score", y="medicine",
            orientation="h", color="pressure_band",
            color_discrete_map={"Stable": "#2a9d8f", "Monitor": "#e9c46a", "Review": "#e76f51"},
            labels={"pressure_score": "Pressure score (0–100)", "medicine": ""},
            title="Highest screening scores",
        )
        fig.update_layout(legend_title_text="Action", height=520)
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Review queue")
        show = latest.loc[:, ["medicine", "pressure_score", "pressure_band", "demand_growth_3m", "price_growth_3m"]].head(12).copy()
        show["demand_growth_3m"] = show["demand_growth_3m"].map(lambda x: f"{x:.1%}")
        show["price_growth_3m"] = show["price_growth_3m"].map(lambda x: f"{x:.1%}")
        st.dataframe(show, hide_index=True, use_container_width=True)

with tab_medicine:
    medicine = st.selectbox("Medicine", sorted(monthly["medicine"].unique()))
    selected = monthly[monthly["medicine"] == medicine].sort_values("month")
    score = pressure[pressure["medicine"] == medicine].iloc[0]
    m1, m2, m3 = st.columns(3)
    m1.metric("Pressure score", f"{score.pressure_score:.1f}", score.pressure_band)
    m2.metric("3-month demand change", f"{score.demand_growth_3m:.1%}")
    m3.metric("3-month price change", f"{score.price_growth_3m:.1%}")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=selected["month"], y=selected["items"], name="Prescription items", line=dict(color="#2364aa")))
    fig.add_trace(go.Scatter(x=selected["month"], y=selected["price_per_item"], name="Cost per item", yaxis="y2", line=dict(color="#f18f01")))
    fig.update_layout(
        title=f"Illustrative demand and cost signals: {medicine}",
        yaxis=dict(title="Items"), yaxis2=dict(title="£ per item", overlaying="y", side="right"),
        legend=dict(orientation="h"), height=480,
    )
    st.plotly_chart(fig, use_container_width=True)
    history = selected.set_index("month")["items"]
    future = forecast_demand(history, periods=6)
    forecast_fig = go.Figure()
    forecast_fig.add_trace(go.Scatter(x=selected["month"], y=selected["items"], name="History"))
    forecast_fig.add_trace(go.Scatter(x=future["month"], y=future["forecast_items"], name="Illustrative forecast", line=dict(dash="dash")))
    forecast_fig.update_layout(title="Six-month prescription demand forecast", yaxis_title="Items", height=380)
    st.plotly_chart(forecast_fig, use_container_width=True)
    st.caption(f"Method: {future['method'].iloc[0]}. Forecasts demand—not supply availability.")

with tab_method:
    st.markdown("""
    ### What the score means
    The transparent score ranks medicines on trailing demand growth, demand volatility,
    price growth, price volatility and prior disruption signals. It is intended to help
    an analyst decide what to review; it does **not** assert that a medicine is unavailable.

    ### Geography
    UK NHSBSA prescribing and tariff data describe England/UK market signals. FDA shortage
    data provide a separate US benchmark and must not be transferred to UK decisions.

    ### Demo mode
    The committed dashboard uses deterministic mock prescribing signals so GitHub Pages
    remains lightweight. Run the documented live-data pipeline to replace them with official
    aggregates. No patient-level data are used.
    """)

st.divider()
st.caption("Built by Fuad Mahamud · github.com/fumad100 · Data sources: NHSBSA, DHSC and openFDA")

