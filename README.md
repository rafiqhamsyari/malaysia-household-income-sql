# Malaysia household income, inequality and poverty by state (SQL project)

**Question:** Which Malaysian states earn the most, which are catching up, and is higher income also linked to lower inequality and poverty?

I answered it with SQL (SQLite) on official Department of Statistics Malaysia (DOSM) household survey data, covering 16 states and federal territories. Python loads the data and draws the charts. A small Streamlit app lets you explore the same database.

![Overview](reports/figures/overview.png)
![Dashboard](reports/figures/dashboard.png)

## Key findings (latest survey year: 2024)

1. **The income gap between states is large.** Median household income is highest in W.P. Kuala Lumpur (RM10,802 a month) and lowest in Kelantan (RM4,083), a ratio of 2.65 to 1. W.P. Putrajaya (RM10,769) and Selangor (RM10,726) are within about 1% of Kuala Lumpur.
2. **Growth was uneven from 2014 to 2024.** Median income grew 42.6% in the median state. Terengganu grew fastest (+75.5%, RM3,777 to RM6,627) and Selangor followed (+72.6%). W.P. Labuan (+29.9%) and Sabah (+30.6%) grew slowest. Kelantan grew +50.3% but is still the lowest, because it started far behind.
3. **Inequality and poverty are related, but loosely.** Across the 16 states, the Gini coefficient and the poverty rate have a correlation of 0.42. Sabah has both the highest poverty rate (17.7%) and the highest Gini (0.405). Terengganu has the lowest Gini (0.263) but still a poverty rate of 5.8%, so low inequality does not guarantee low poverty.
4. **The regional gap is not shrinking in a straight line.** The top-to-bottom state ratio was 3.96 in 1976, fell to 2.49 in 1989, and was 2.65 in 2024. It moves between survey years, and the top and bottom states change, so it is a rough guide only.
5. **A richer top pulling the mean away from the median was not the general pattern.** From 2014 to 2024 the mean-to-median income ratio widened in only 5 of 16 states.

Full numbers are in `reports/findings.json` and `reports/tables/`.

## What the SQL does

Each query answers one question and is saved in `sql/`.

| File | Question | SQL techniques |
| --- | --- | --- |
| `00_views.sql` | One tidy view joining income, inequality, poverty and households by state and year | `JOIN`, view, data cleaning |
| `01_latest_ranking.sql` | How do states rank today? | `RANK()`, subquery for latest year |
| `02_growth_over_a_decade.sql` | Which states grew fastest over about 10 years? | chained CTEs, self join, `RANK()` |
| `03_survey_to_survey_growth.sql` | How fast did income grow between surveys? | `LAG()` window function |
| `04_inequality_and_poverty.sql` | Do more unequal states have more poverty? | `NTILE()` quartiles, correlated filter |
| `05_mean_vs_median_gap.sql` | Where is the mean pulling away from the median? | CTEs, ratio change over time |
| `06_regional_gap_over_time.sql` | How big is the gap between richest and poorest state over time? | CTEs, `MIN`/`MAX` per group |
| `07_household_weighted_trend.sql` | What is the household-weighted trend across all states? | weighted averages with `SUM(x*w)/SUM(w)` |

## How to run

You need Python 3.9 or newer.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/01_download_data.py    # downloads the four DOSM CSV files into data/raw/
python scripts/02_build_database.py   # builds the SQLite database and the views
python scripts/03_run_queries.py      # runs every query, saves tables, charts and findings
streamlit run dashboard/app.py        # optional: interactive dashboard
```

Outputs:

- `reports/tables/` has one CSV per query
- `reports/figures/` has the charts
- `reports/findings.json` has the headline numbers used in this README
- `exports/powerbi/` has clean tables (`fact_state_year.csv`, `dim_state.csv`) ready to load into a BI tool

## Limitations

- **Poverty line change in 2019.** DOSM revised how the poverty line is calculated, so poverty before 2019 and from 2019 onwards is not comparable. I therefore do not compare poverty over time across that break. The poverty figures I use are from 2024, compared across states.
- **Nominal income.** Income is in ringgit of each year and is not adjusted for inflation. Growth rates include inflation. Because every state faces the same national price trend, comparing states with each other is still fair.
- **Survey years only.** Data exists only for survey years. The series also contains a 2020 estimate, and income dips in 2020 in several states.
- **Household-weighted figures are not official.** The weighted trend in query 07 is my own average of the state figures, weighted by household counts. DOSM calculates the official national figures from the underlying survey records.
- **Correlation is not causation.** The 0.42 correlation uses only 16 states.
- **State level only.** Differences inside a state, such as urban and rural areas, are hidden.

## Data and licence

Data: Department of Statistics Malaysia (DOSM) via OpenDOSM and data.gov.my, licensed CC BY 4.0. See `data/README.md` for sources and download links. Code: MIT licence.

Self project by Rafiq Hamsyari. Built to practise SQL on real public data.
