-- 00_views.sql
-- Builds one tidy view, state_year, that joins the four raw tables on (state, date).
-- Every later query reads from this view.
--
-- Raw tables (loaded by scripts/02_build_database.py):
--   income      (state, date, income_mean, income_median)        household income survey years
--   inequality  (state, date, gini)                               household income survey years
--   poverty     (state, date, poverty_absolute, poverty_hardcore, poverty_relative)
--   households  (date, state, households, living_quarters)        every year
--
-- Income is in nominal RM per month (not adjusted for inflation).

DROP VIEW IF EXISTS state_year;

CREATE VIEW state_year AS
SELECT
    i.state,
    CAST(substr(i.date, 1, 4) AS INTEGER)              AS year,
    i.income_mean,
    i.income_median,
    ROUND(1.0 * i.income_mean / i.income_median, 3)    AS mean_median_ratio,
    g.gini,
    p.poverty_absolute,
    p.poverty_hardcore,
    p.poverty_relative,
    h.households
FROM income i
LEFT JOIN inequality g ON g.state = i.state AND g.date = i.date
LEFT JOIN poverty    p ON p.state = i.state AND p.date = i.date
LEFT JOIN households h ON h.state = i.state AND h.date = i.date
WHERE i.state <> 'Malaysia';
