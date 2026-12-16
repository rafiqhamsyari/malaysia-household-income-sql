-- 05_mean_vs_median_gap.sql
-- Question: Is the mean income pulling away from the median in some states?
--           A rising mean/median ratio means higher earners are gaining faster than the typical household.
-- Techniques: chained CTEs, self-join, RANK() window function.

WITH bounds AS (
    SELECT MAX(year) AS latest_year
    FROM state_year
    WHERE income_median IS NOT NULL
),
base AS (
    SELECT MAX(s.year) AS base_year
    FROM state_year s, bounds b
    WHERE s.income_median IS NOT NULL
      AND s.year <= b.latest_year - 10
)
SELECT
    cur.state,
    base.base_year                                   AS from_year,
    bounds.latest_year                               AS to_year,
    old.mean_median_ratio                            AS ratio_from,
    cur.mean_median_ratio                            AS ratio_to,
    ROUND(cur.mean_median_ratio - old.mean_median_ratio, 3) AS ratio_change,
    RANK() OVER (ORDER BY cur.mean_median_ratio - old.mean_median_ratio DESC) AS widening_rank
FROM state_year cur
CROSS JOIN bounds
CROSS JOIN base
JOIN state_year old
  ON old.state = cur.state
 AND old.year  = base.base_year
WHERE cur.year = bounds.latest_year
ORDER BY widening_rank;
