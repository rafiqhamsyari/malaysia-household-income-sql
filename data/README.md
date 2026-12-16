# Data

All data comes from the **Department of Statistics Malaysia (DOSM)**, published on
[OpenDOSM](https://open.dosm.gov.my/data-catalogue) and [data.gov.my](https://data.gov.my/data-catalogue)
under the **Creative Commons Attribution 4.0 International licence (CC BY 4.0)**.

| File in `data/raw/` | OpenDOSM dataset | Columns used |
| --- | --- | --- |
| `hh_income_state.csv` | Household Income by State | state, date, income_mean, income_median |
| `hh_inequality_state.csv` | Income Inequality by State | state, date, gini |
| `hh_poverty_state.csv` | Poverty by State | state, date, poverty_absolute, poverty_hardcore, poverty_relative |
| `hh_lq_state.csv` | Number of Households and Living Quarters by State | state, date, households, living_quarters |

Download links (also used by `scripts/01_download_data.py`):

- https://storage.dosm.gov.my/hies/hh_income_state.csv
- https://storage.dosm.gov.my/hies/hh_inequality_state.csv
- https://storage.dosm.gov.my/hies/hh_poverty_state.csv
- https://storage.dosm.gov.my/demography/hh_lq_state.csv

Notes from DOSM's data pages:

- Income, inequality and poverty come from household surveys, so they exist only for survey years, not every year.
- Early years cover Peninsular Malaysia only. Sabah and Sarawak are included from 1976, W.P. Kuala Lumpur from 1976, and W.P. Labuan and W.P. Putrajaya from 2007 for income.
- Income is in **nominal** ringgit (not adjusted for inflation).
- **Poverty line revision (2019).** DOSM revised how the national poverty line income is calculated for the 2019 survey. Poverty figures before 2019 and from 2019 onwards are therefore not comparable. This project compares poverty only across states within one year, or within 2019 to 2024.
- Early years use different coverage for some states and territories (see the DOSM data pages), so long-run state comparisons should be read with care.
