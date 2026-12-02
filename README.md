# MedSupply Intelligence

**Predicting supply pressure before it affects patients**

[![Tests](https://github.com/fumad100/medsupply-intelligence/actions/workflows/tests.yml/badge.svg)](https://github.com/fumad100/medsupply-intelligence/actions)
[![Dashboard](https://img.shields.io/badge/dashboard-GitHub%20Pages-2364aa)](https://fumad100.github.io/medsupply-intelligence/)

MedSupply Intelligence is an evidence-aware analytics prototype for exploring whether changes in prescribing demand, medicine cost and historical disruption signals could support earlier review of medicine supply pressure.

> **Safety and scope:** This project is not a live shortage service, clinical advice or a validated medicine-availability prediction system. The committed UK prescribing series are deterministic mock data for interface demonstration. Official UK shortage statistics are aggregated; openFDA records describe the United States and are not transferred to UK decisions.

## Product

- A lightweight [GitHub Pages dashboard](https://fumad100.github.io/medsupply-intelligence/)
- A richer Streamlit medicine explorer (`streamlit run app.py`)
- A chunked pipeline for NHSBSA's very large English Prescribing Dataset
- A transparent 0–100 screening score, SQL database and test suite
- Six-month ETS prescription-demand forecasts for every eligible medicine
- A time-split descriptive benchmark for current US FDA presentation status
- Live US FDA shortage context kept visibly separate from UK analysis
- A [Medium-ready case study](MEDIUM_ARTICLE.md)

## Why the modelling scope is deliberately constrained

DHSC publishes monthly counts of supply-issue and discontinuation notifications, plus aggregate cause distributions. These data are useful for national trend analysis but do not provide public medicine-month labels. A supervised UK medicine-level shortage classifier would therefore invent its outcome variable.

The project uses two lanes:

1. **UK descriptive screening:** NHSBSA prescribing and cost signals create a transparent review queue.
2. **US benchmark:** openFDA shortage records provide medicine-level context, reported separately and never presented as UK availability.

This is a stronger portfolio decision than training a high-scoring model against an invalid target.

The included FDA classifier answers a narrower descriptive question: whether a presentation is marked `Current` in the downloaded US snapshot. It uses presentation descriptors and prior-record counts with a chronological 80/20 split. The snapshot lacks reliable historical resolution dates and non-shortage controls, so this is a methodological benchmark—not a future-event or onset model.

## Quick start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
make demo
make model
make dashboard
make test
make run
```

The demo build uses mock UK data and downloads the current openFDA shortage records. If the network is unavailable it records an explicit offline fallback in `data/processed/build_metadata.json`.

## Live NHSBSA workflow

NHSBSA adds roughly 17 million EPD rows each month. Raw files should not be committed. `medsupply.extract.nhsbsa_resources()` discovers current releases, and `aggregate_epd_csv()` reads one release in 400,000-row chunks, aggregating to medicine-month totals.

Suggested production sequence:

```python
from pathlib import Path
from medsupply.extract import nhsbsa_resources, download_file, aggregate_epd_csv

resources = nhsbsa_resources().tail(12)
for row in resources.itertuples():
    raw = download_file(row.url, Path("data/raw") / f"{row.name}.csv")
    summary = aggregate_epd_csv(raw, row.month)
    # append summary, validate, then delete or archive the large raw file
```

September 2026 currently carries an NHSBSA quality alert, so a production run should exclude it until the corrected release is published.

## Screening score

Every eligible medicine needs at least six monthly observations. Features are robust percentile ranks:

| Feature | Weight |
|---|---:|
| Three-month demand growth | 30% |
| Six-month demand volatility | 20% |
| Three-month cost-per-item growth | 20% |
| Six-month cost volatility | 15% |
| Historical disruption signal | 15% |

Bands are `Stable` (≤45), `Monitor` (>45–65) and `Review` (>65). The thresholds are product heuristics, not clinically validated cut-offs.

## Repository layout

```text
app.py                    Streamlit application
docs/index.html           Static GitHub Pages dashboard
src/medsupply/            extraction, features, scoring and database code
scripts/                   reproducible build entry points
sql/                       portfolio SQL queries
tests/                     unit tests
data/processed/            compact dashboard assets
MEDIUM_ARTICLE.md          publication-ready project story
```

## Data sources

- [NHSBSA English Prescribing Dataset with SNOMED CT](https://opendata.nhsbsa.net/dataset/english-prescribing-dataset-epd-with-snomed-code) — Open Government Licence; **NHSBSA Copyright 2021–2026**
- [DHSC medicine supply disruption statistics](https://www.gov.uk/government/statistics/medicine-supply-disruption-statistics-uk-data-to-june-2026)
- [NHSBSA Drug Tariff Part VIII](https://www.nhsbsa.nhs.uk/pharmacies-gp-practices-and-appliance-contractors/drug-tariff/drug-tariff-part-viii)
- [openFDA drug shortages API](https://open.fda.gov/apis/drug/drugshortages/)
- [House of Commons Library: Medicines shortages](https://commonslibrary.parliament.uk/research-briefings/cbp-9997/)

Accessed 2 December 2026. Review each source's licence and update status before redistribution.

## Responsible use

- No patient-level or confidential pharmacy data are used.
- A high score means “review the underlying signals,” not “a shortage will occur.”
- Model development must use time-aware validation and a genuine non-shortage comparison set.
- Geography, reporting delay, missingness and policy changes must be reported alongside metrics.
- Operational deployment would require medicine-level UK outcomes and prospective validation with supply experts.

## Author

[Fuad Mahamud](https://github.com/fumad100)

