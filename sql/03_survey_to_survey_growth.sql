-- 03_survey_to_survey_growth.sql
-- Question: How did each state's median household income change from one survey year to the next?
-- Techniques: LAG() window function with PARTITION BY, percentage change.
-- Output feeds the trend chart and the dashboard.

SELECT
    state,
    year,
    income_median,
    LAG(year)          OVER (PARTITION BY state ORDER BY year) AS prev_year,
    LAG(income_median) OVER (PARTITION BY state ORDER BY year) AS prev_median,
    ROUND(
        100.0 * (income_median - LAG(income_median) OVER (PARTITION BY state ORDER BY year))
        / LAG(income_median) OVER (PARTITION BY state ORDER BY year),
        1
    ) AS growth_pct
FROM state_year
WHERE income_median IS NOT NULL
ORDER BY state, year;
