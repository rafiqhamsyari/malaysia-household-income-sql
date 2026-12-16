-- 07_household_weighted_trend.sql
-- Question: Weighting each state by its number of households, how did income, inequality and
--           poverty move across the country over time?
-- Techniques: four-table join (through the state_year view), SUM() weighting, conditional denominators.
-- These are household-weighted averages of the state figures. They are NOT the official national
-- statistics, which DOSM computes from the survey microdata.
-- The poverty line was revised in 2019 (RM980 to RM2,208 a month), so poverty before 2019 and from 2019
-- onwards is not comparable. The poverty_line column marks which side of the break each year is on.

SELECT
    year,
    COUNT(*)                                                                    AS states_with_data,
    CASE WHEN year < 2019 THEN 'old poverty line' ELSE 'revised 2019 poverty line' END AS poverty_line,
    ROUND(SUM(income_median * households) / SUM(households), 0)                 AS weighted_avg_median_income,
    ROUND(SUM(poverty_absolute * households)
          / SUM(CASE WHEN poverty_absolute IS NOT NULL THEN households END), 2) AS weighted_poverty_absolute,
    ROUND(SUM(gini * households)
          / SUM(CASE WHEN gini IS NOT NULL THEN households END), 3)             AS weighted_gini
FROM state_year
WHERE households IS NOT NULL
  AND income_median IS NOT NULL
GROUP BY year
HAVING COUNT(*) >= 10
ORDER BY year;
