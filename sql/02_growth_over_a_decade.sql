-- 02_growth_over_a_decade.sql
-- Question: Which states grew their median household income fastest over the last ~10 years?
-- Techniques: chained CTEs, self-join on the same view, RANK() window function.
-- Notes: income is nominal RM, so growth includes inflation. The comparison between states is fair
--        because every state faces the same national price trend.
--        Poverty is deliberately NOT compared here: the poverty line was revised in 2019, so poverty
--        figures from before 2019 and after 2019 are not comparable (see README).

WITH bounds AS (
    SELECT MAX(year) AS latest_year
    FROM state_year
    WHERE income_median IS NOT NULL
),
base AS (
    -- latest survey year that is at least 10 years before the latest year
    SELECT MAX(s.year) AS base_year
    FROM state_year s, bounds b
    WHERE s.income_median IS NOT NULL
      AND s.year <= b.latest_year - 10
)
SELECT
    cur.state,
    base.base_year                                                              AS from_year,
    bounds.latest_year                                                          AS to_year,
    old.income_median                                                           AS median_from,
    cur.income_median                                                           AS median_to,
    ROUND(100.0 * (cur.income_median - old.income_median) / old.income_median, 1) AS median_growth_pct,
    RANK() OVER (ORDER BY 1.0 * (cur.income_median - old.income_median) / old.income_median DESC) AS growth_rank
FROM state_year cur
CROSS JOIN bounds
CROSS JOIN base
JOIN state_year old
  ON old.state = cur.state
 AND old.year  = base.base_year
WHERE cur.year = bounds.latest_year
ORDER BY growth_rank;
