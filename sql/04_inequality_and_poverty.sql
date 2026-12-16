-- 04_inequality_and_poverty.sql
-- Question: In the latest year with both measures, do the states with more income inequality
--           also have more households in poverty?
-- Techniques: CTE, correlated subquery, NTILE() window function, CASE.

WITH latest AS (
    SELECT MAX(year) AS y
    FROM state_year
    WHERE gini IS NOT NULL
      AND poverty_absolute IS NOT NULL
)
SELECT
    s.state,
    s.year,
    s.gini,
    s.poverty_absolute,
    s.income_median,
    NTILE(4) OVER (ORDER BY s.poverty_absolute DESC) AS poverty_quartile_1_is_highest,
    CASE
        WHEN s.gini > (SELECT AVG(x.gini) FROM state_year x WHERE x.year = s.year AND x.gini IS NOT NULL)
            THEN 'Above average inequality'
        ELSE 'At or below average inequality'
    END AS inequality_group
FROM state_year s
JOIN latest l ON s.year = l.y
WHERE s.gini IS NOT NULL
  AND s.poverty_absolute IS NOT NULL
ORDER BY s.poverty_absolute DESC;
