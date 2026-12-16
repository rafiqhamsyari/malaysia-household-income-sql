-- 01_latest_ranking.sql
-- Question: Which states have the highest and lowest household income in the latest survey,
--           and how do their inequality and poverty compare?
-- Techniques: CTE, joins (through the state_year view), RANK() window function.

WITH latest AS (
    SELECT MAX(year) AS y
    FROM state_year
    WHERE income_median IS NOT NULL
)
SELECT
    s.year,
    s.state,
    s.income_median,
    s.income_mean,
    s.mean_median_ratio,
    s.gini,
    s.poverty_absolute,
    RANK() OVER (ORDER BY s.income_median DESC)                                   AS rank_income,
    RANK() OVER (ORDER BY s.poverty_absolute IS NULL, s.poverty_absolute ASC)     AS rank_lowest_poverty
FROM state_year s
JOIN latest l ON s.year = l.y
ORDER BY rank_income;
