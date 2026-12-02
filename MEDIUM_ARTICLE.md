# I Built a Medicine Supply-Pressure Dashboard—and Refused to Fake the Target Variable

*How NHS prescribing data, price signals and honest modelling constraints shaped MedSupply Intelligence*

Medicine shortages are not an abstract data problem. For patients taking medicines for epilepsy, diabetes, ADHD and other long-term conditions, a disrupted supply can mean changed treatment, repeated pharmacy visits and understandable anxiety. As a side project, I wanted to explore a practical question: **could changes in demand, cost and historical disruption help analysts review supply pressure earlier?**

The result is **MedSupply Intelligence**, an open-source Python, SQL and Plotly project. Its most important feature is not an algorithm. It is the line the project refuses to cross.

## The tempting—but invalid—version

The obvious portfolio story is: download NHS prescribing data, join it to shortage events, train a classifier and announce an accuracy score. The problem is that the public UK shortage statistics do not expose a reliable historical medicine-month outcome table. DHSC publishes useful monthly notification counts and aggregate causes, but those totals cannot tell us whether a particular medicine was in shortage in a particular month.

Without that target, a medicine-level UK classifier would be theatre. A polished dashboard would not make the label real.

I therefore split the product into two evidence lanes:

1. **UK descriptive screening**, using prescribing and cost behaviour to prioritise medicines for review.
2. **US shortage context**, using openFDA medicine-level records as a separate benchmark without claiming that US events predict UK availability.

## Building for data at NHS scale

The English Prescribing Dataset is unusually rich and unusually large—around 17 million rows per monthly release. Loading years of raw CSV files into memory would make a fragile portfolio demo.

The pipeline discovers current releases through the NHSBSA catalogue, streams each CSV in chunks, and aggregates it to a national medicine-month table. Only the fields needed for analysis survive: chemical substance, prescription items, total quantity and actual cost. This cuts storage and compute while preserving the time-series signals.

For the public demo, I committed deterministic mock prescribing data. That keeps GitHub Pages fast and prevents the dashboard from being mistaken for a live availability service. The live extractor is included for reproducible research runs.

## A transparent pressure score

For each medicine with sufficient history, the project calculates:

- three-month demand growth;
- six-month demand volatility;
- three-month cost-per-item growth;
- six-month cost volatility; and
- a historical disruption signal when an appropriate source exists.

Each feature is converted to a percentile rank, which reduces sensitivity to extreme scales. The weighted score puts the greatest emphasis on recent demand growth, followed by demand volatility and cost movement. The output bands—Stable, Monitor and Review—are triage heuristics, not clinical thresholds.

That distinction matters. The system says **“look here”**, not **“this medicine is unavailable.”**

## A benchmark that demonstrates the limitation

I also built a chronological logistic-regression benchmark using the openFDA snapshot. It classifies whether an already-listed US presentation is marked `Current`, rather than pretending to predict shortage onset. On the latest build it achieved an average precision of about 0.075 and ROC AUC of about 0.59 on the final 20% of records. Those weak results are useful: presentation descriptors and a present-day status snapshot are not a substitute for longitudinal event data. The benchmark is included for reproducibility, not promoted as a deployable model.

## What I would model with better labels

If reliable UK medicine-level shortage histories became available, I would build a medicine-month panel and define an outcome such as “new supply disruption within the next three months.” All features would be lagged so the model could not see the future. Evaluation would use rolling temporal splits, precision-recall AUC, recall among the highest-risk medicines and calibration—not a random train/test split or accuracy alone.

The baseline would be logistic regression. A gradient-boosted model could then test whether nonlinear interactions add value. Performance would be broken down by therapeutic category, new versus established medicines and data completeness. Most importantly, the model would be prospectively validated before anyone used it operationally.

## What the dashboard shows

The dashboard combines a review queue, trend explorer and methodology panel. Users can compare demand and cost-per-item signals for each medicine, see the components behind a score and read the limitations beside the visualisation rather than in fine print elsewhere.

I created two versions:

- a static Plotly dashboard for GitHub Pages; and
- a richer Streamlit application for filtering and medicine-level exploration.

The SQL layer stores the medicine-month panel and supports common analytical queries, while automated tests protect feature and scoring logic.

## What I learned

Healthcare data science is often defined by what the available data cannot support. Recognising that boundary is part of the technical work.

This project reinforced four lessons:

1. **A target variable is a claim about reality.** It cannot be substituted with a convenient proxy without changing the question.
2. **Geography matters.** US shortage patterns can inform methods but cannot silently become UK predictions.
3. **Data engineering is modelling infrastructure.** Chunking, aggregation, provenance and quality alerts determine whether later results are trustworthy.
4. **Uncertainty belongs in the product.** A limitation should shape the interface and language, not sit in a forgotten appendix.

MedSupply Intelligence is a prototype, not a shortage warning service. But it demonstrates how I approach an important healthcare question: start with the decision, examine the evidence, build only what the data can defend, and make the limitations visible.

The source code and dashboard are available on [GitHub](https://github.com/fumad100/medsupply-intelligence).

---

*Data sources: NHSBSA English Prescribing Dataset and Drug Tariff, DHSC medicine supply disruption statistics, openFDA drug shortage records, and the House of Commons Library briefing on medicines shortages. Accessed 2 December 2026. This project does not provide medical advice or live medicine-availability information.*

