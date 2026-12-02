-- Highest current pressure-screening candidates.
-- Run after loading pressure_scores as a table in an analytical database.
SELECT medicine, pressure_score, pressure_band,
       demand_growth_3m, price_growth_3m
FROM pressure_scores
ORDER BY pressure_score DESC
LIMIT 20;

-- National monthly medicine trend from the compact SQLite data model.
SELECT medicine, month, items, price_per_item
FROM medicine_month
WHERE medicine = :medicine
ORDER BY month;

-- FDA records are intentionally kept separate from UK prescribing facts.
SELECT therapeutic_category, status, COUNT(*) AS presentations
FROM fda_shortage
GROUP BY therapeutic_category, status
ORDER BY presentations DESC;

