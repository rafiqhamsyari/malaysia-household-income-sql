-- 06_regional_gap_over_time.sql
-- Question: Is the gap between the richest and poorest state (by median household income)
--           narrowing or widening over time?
-- Techniques: GROUP BY with HAVING, scalar subqueries, ratio of MAX to MIN.
-- Early survey years that cover fewer than 10 states are left out, so the comparison stays like for like.

SELECT
    s1.year,
    COUNT(*)                                              AS states_with_data,
    MAX(s1.income_median)                                 AS highest_median,
    MIN(s1.income_median)                                 AS lowest_median,
    ROUND(1.0 * MAX(s1.income_median) / MIN(s1.income_median), 2) AS top_to_bottom_ratio,
    (SELECT s2.state FROM state_year s2
      WHERE s2.year = s1.year AND s2.income_median IS NOT NULL
      ORDER BY s2.income_median DESC LIMIT 1)             AS top_state,
    (SELECT s3.state FROM state_year s3
      WHERE s3.year = s1.year AND s3.income_median IS NOT NULL
      ORDER BY s3.income_median ASC LIMIT 1)              AS bottom_state
FROM state_year s1
WHERE s1.income_median IS NOT NULL
GROUP BY s1.year
HAVING COUNT(*) >= 10
ORDER BY s1.year;
