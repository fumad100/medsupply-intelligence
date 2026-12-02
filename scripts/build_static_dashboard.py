#!/usr/bin/env python3
from __future__ import annotations

import html
from pathlib import Path

import pandas as pd
import plotly.express as px

from medsupply.config import DOCS_DIR, PROCESSED_DIR


def main() -> None:
    data = pd.read_csv(PROCESSED_DIR / "pressure_scores.csv").sort_values("pressure_score", ascending=False)
    fig = px.bar(
        data.head(20).sort_values("pressure_score"), x="pressure_score", y="medicine",
        orientation="h", color="pressure_band",
        color_discrete_map={"Stable": "#2a9d8f", "Monitor": "#e9c46a", "Review": "#e76f51"},
        labels={"pressure_score": "Pressure score (0–100)", "medicine": ""},
        title="Highest illustrative supply-pressure signals",
    )
    fig.update_layout(template="plotly_white", height=650, legend_title_text="Action")
    chart = fig.to_html(full_html=False, include_plotlyjs="cdn")
    rows = "".join(
        f"<tr><td>{html.escape(r.medicine)}</td><td>{r.pressure_score:.1f}</td><td>{r.pressure_band}</td></tr>"
        for r in data.head(10).itertuples()
    )
    page = f"""<!doctype html><html lang='en'><head><meta charset='utf-8'>
<meta name='viewport' content='width=device-width,initial-scale=1'><title>MedSupply Intelligence</title>
<style>body{{font-family:Inter,system-ui,sans-serif;margin:0;background:#f4f7fb;color:#132238}}main{{max-width:1150px;margin:auto;padding:42px 24px}}.hero{{background:#12355b;color:white;padding:34px;border-radius:18px}}.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:22px 0}}.card{{background:white;padding:22px;border-radius:14px;box-shadow:0 4px 22px #15304d12}}.value{{font-size:2rem;font-weight:750}}.warning{{background:#fff4db;border-left:5px solid #e9a23b;padding:15px;margin:20px 0}}table{{width:100%;border-collapse:collapse}}td,th{{padding:10px;text-align:left;border-bottom:1px solid #dde5ee}}a{{color:#64d8cb}}@media(max-width:700px){{.kpis{{grid-template-columns:1fr}}}}</style></head>
<body><main><section class='hero'><h1>MedSupply Intelligence</h1><p>Evidence-aware medicine supply-pressure screening</p><p>By <a href='https://github.com/fumad100'>Fuad Mahamud</a></p></section>
<div class='warning'><strong>Research prototype.</strong> Mock prescribing signals and screening statuses only—not actual availability, clinical advice, or validated UK predictions.</div>
<section class='kpis'><div class='card'><div>Supply pressure</div><div class='value'>Elevated</div></div><div class='card'><div>Medicines monitored</div><div class='value'>{len(data)}</div></div><div class='card'><div>Review flagged</div><div class='value'>{(data.pressure_band == 'Review').sum()}</div></div></section>
<section class='card'>{chart}</section><section class='card' style='margin-top:22px'><h2>Review queue</h2><table><thead><tr><th>Medicine</th><th>Score</th><th>Action</th></tr></thead><tbody>{rows}</tbody></table></section>
<section class='card' style='margin-top:22px'><h2>How to interpret this</h2><p>The score combines trailing demand growth and volatility, price growth and volatility, and historical disruption signals. UK public shortage statistics are aggregated, so this is a prioritisation aid rather than a medicine-level shortage prediction.</p><p>The full repository includes a Streamlit explorer, SQL database, reproducible pipeline, tests, source documentation, and a Medium-ready case study.</p></section></main></body></html>"""
    (DOCS_DIR / "index.html").write_text(page)
    print(DOCS_DIR / "index.html")


if __name__ == "__main__":
    main()
