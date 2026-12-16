"""Interactive dashboard for the Malaysia household income project.

Run from the project folder:
    pip install streamlit
    streamlit run dashboard/app.py

It reads the SQLite database built by scripts/02_build_database.py.
"""
import sqlite3
from pathlib import Path

import pandas as pd
import streamlit as st

DB = Path(__file__).resolve().parents[1] / "data" / "processed" / "household_income.db"

METRICS = {
    "Median household income (RM per month)": "income_median",
    "Mean household income (RM per month)": "income_mean",
    "Gini coefficient (inequality)": "gini",
    "Households below the poverty line (absolute)": "poverty_absolute",
    "Mean income divided by median income": "mean_median_ratio",
}

st.set_page_config(page_title="Malaysia household income by state", layout="wide")


@st.cache_data
def load_data():
    con = sqlite3.connect(DB)
    try:
        return pd.read_sql_query("SELECT * FROM state_year ORDER BY state, year", con)
    finally:
        con.close()


if not DB.exists():
    st.error("Database not found. Run scripts/01_download_data.py, then scripts/02_build_database.py.")
    st.stop()

df = load_data()

st.title("Household income, inequality and poverty by state in Malaysia")
st.caption(
    "Source: Department of Statistics Malaysia (DOSM), OpenDOSM, CC BY 4.0. "
    "Income is in nominal RM, so it is not adjusted for inflation."
)

metric_label = st.sidebar.selectbox("Measure", list(METRICS.keys()))
metric = METRICS[metric_label]

available = df.dropna(subset=[metric])
years = sorted(available["year"].unique().tolist())
year = st.sidebar.select_slider("Survey year", options=years, value=years[-1])
all_states = sorted(available["state"].unique().tolist())
chosen = st.sidebar.multiselect("States for the trend chart", all_states, default=all_states[:4])

snapshot = available[available["year"] == year].sort_values(metric, ascending=False)

if metric == "poverty_absolute":
    st.warning(
        "DOSM revised the poverty line in 2019 (from RM980 to RM2,208 a month). "
        "Poverty figures before 2019 are not comparable with 2019 onwards, so do not read the trend line across that break."
    )

col1, col2, col3 = st.columns(3)
if not snapshot.empty:
    col1.metric(f"Highest: {snapshot.iloc[0]['state']}", f"{snapshot.iloc[0][metric]:,.2f}")
    col2.metric(f"Lowest: {snapshot.iloc[-1]['state']}", f"{snapshot.iloc[-1][metric]:,.2f}")
    col3.metric("States with data", len(snapshot))

tab1, tab2, tab3 = st.tabs(["Ranking", "Trend over time", "Inequality and poverty"])

with tab1:
    st.subheader(f"{metric_label}, {year}")
    # Sorted bars: an ordered categorical x-axis keeps the highest-to-lowest order.
    ordered = snapshot[["state", metric]].copy()
    ordered["state"] = pd.Categorical(ordered["state"], categories=ordered["state"].tolist(), ordered=True)
    st.bar_chart(ordered.set_index("state")[metric])
    st.dataframe(snapshot[["state", "year", metric]], use_container_width=True, hide_index=True)

with tab2:
    st.subheader(f"{metric_label} over time")
    if chosen:
        trend = available[available["state"].isin(chosen)].pivot(index="year", columns="state", values=metric)
        st.line_chart(trend)
    else:
        st.info("Pick at least one state in the sidebar.")

with tab3:
    both = df.dropna(subset=["gini", "poverty_absolute"])
    both_years = sorted(both["year"].unique().tolist())
    if both_years:
        y2 = st.select_slider("Year", options=both_years, value=both_years[-1], key="scatter_year")
        pts = both[both["year"] == y2]
        st.subheader(f"Inequality and poverty by state, {y2}")
        st.scatter_chart(pts, x="gini", y="poverty_absolute")
        st.dataframe(
            pts[["state", "gini", "poverty_absolute", "income_median"]].sort_values("poverty_absolute", ascending=False),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.info("No year has both measures.")
