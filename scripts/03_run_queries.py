"""Run every SQL query in sql/, save the result tables, draw the charts and write reports/findings.json.

Usage:  python scripts/03_run_queries.py
Output: reports/tables/*.csv, reports/figures/*.png, reports/findings.json, exports/powerbi/*.csv
"""
import json
import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "household_income.db"
SQL_DIR = ROOT / "sql"
TABLES = ROOT / "reports" / "tables"
FIGS = ROOT / "reports" / "figures"
EXPORT = ROOT / "exports" / "powerbi"

BLUE = "#2b6cb0"
ORANGE = "#dd6b20"
GREY = "#718096"

REGION = {
    "Johor": "Peninsular Malaysia",
    "Kedah": "Peninsular Malaysia",
    "Kelantan": "Peninsular Malaysia",
    "Melaka": "Peninsular Malaysia",
    "Negeri Sembilan": "Peninsular Malaysia",
    "Pahang": "Peninsular Malaysia",
    "Perak": "Peninsular Malaysia",
    "Perlis": "Peninsular Malaysia",
    "Pulau Pinang": "Peninsular Malaysia",
    "Selangor": "Peninsular Malaysia",
    "Terengganu": "Peninsular Malaysia",
    "Sabah": "East Malaysia",
    "Sarawak": "East Malaysia",
    "W.P. Kuala Lumpur": "Federal Territory",
    "W.P. Labuan": "Federal Territory",
    "W.P. Putrajaya": "Federal Territory",
}


# ---------------------------------------------------------------- queries
def run_all_queries(con):
    results = {}
    TABLES.mkdir(parents=True, exist_ok=True)
    for path in sorted(SQL_DIR.glob("0[1-9]_*.sql")):
        df = pd.read_sql_query(path.read_text(encoding="utf-8"), con)
        df.to_csv(TABLES / f"{path.stem}.csv", index=False)
        results[path.stem] = df
        print(f"{path.name:<38} {len(df):>4} rows")
    return results


# ---------------------------------------------------------------- charts
def plot_ranking(ax, r1):
    d = r1.sort_values("income_median")
    ax.barh(d["state"], d["income_median"], color=BLUE)
    ax.set_title(f"Median household income by state, {int(r1['year'].iloc[0])}\n(nominal RM per month)", fontsize=11)
    ax.tick_params(labelsize=8)
    ax.grid(axis="x", alpha=0.3)


def plot_growth(ax, r2):
    if r2.empty:
        ax.set_axis_off()
        return
    d = r2.sort_values("median_growth_pct")
    ax.barh(d["state"], d["median_growth_pct"], color=ORANGE)
    ax.set_title(
        f"Growth in median household income, {int(r2['from_year'].iloc[0])} to {int(r2['to_year'].iloc[0])}\n(% change, nominal)",
        fontsize=11,
    )
    ax.tick_params(labelsize=8)
    ax.grid(axis="x", alpha=0.3)


def plot_trend(ax, r3, r1):
    ranked = r1.sort_values("income_median", ascending=False)["state"].tolist()
    chosen = ranked[:3] + ranked[-3:]
    d = r3[(r3["state"].isin(chosen)) & (r3["year"] >= 1990)]
    for state in chosen:
        s = d[d["state"] == state].sort_values("year")
        style = "-" if state in ranked[:3] else "--"
        ax.plot(s["year"], s["income_median"], style, marker="o", markersize=3, label=state)
    ax.set_title("Median household income over time\n3 highest and 3 lowest states today (nominal RM)", fontsize=11)
    ax.legend(fontsize=7, ncol=2)
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)


def plot_gap(ax, r6):
    ax.plot(r6["year"], r6["top_to_bottom_ratio"], marker="o", color=BLUE)
    ax.set_title("Richest state's median income as a multiple\nof the poorest state's", fontsize=11)
    ax.set_ylabel("ratio (times)", fontsize=8)
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)


def plot_scatter(ax, r4):
    if r4.empty:
        ax.set_axis_off()
        return
    ax.scatter(r4["gini"], r4["poverty_absolute"], color=BLUE)
    for _, row in r4.iterrows():
        ax.annotate(row["state"], (row["gini"], row["poverty_absolute"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
    ax.set_xlabel("Gini coefficient (income inequality)", fontsize=9)
    ax.set_ylabel("Households below the poverty line (absolute)", fontsize=9)
    ax.set_title(f"Inequality and poverty by state, {int(r4['year'].iloc[0])}", fontsize=11)
    ax.tick_params(labelsize=8)
    ax.grid(alpha=0.3)


def save_single(func, args, name, size=(7, 5)):
    fig, ax = plt.subplots(figsize=size)
    func(ax, *args)
    fig.tight_layout()
    fig.savefig(FIGS / name, dpi=150)
    plt.close(fig)


def make_charts(res):
    FIGS.mkdir(parents=True, exist_ok=True)
    r1, r2, r3 = res["01_latest_ranking"], res["02_growth_over_a_decade"], res["03_survey_to_survey_growth"]
    r4, r6 = res["04_inequality_and_poverty"], res["06_regional_gap_over_time"]

    save_single(plot_ranking, (r1,), "income_ranking.png", (7, 6))
    save_single(plot_growth, (r2,), "income_growth.png", (7, 6))
    save_single(plot_trend, (r3, r1), "income_trend.png")
    save_single(plot_scatter, (r4,), "inequality_vs_poverty.png")
    save_single(plot_gap, (r6,), "regional_gap.png")

    fig, axes = plt.subplots(2, 2, figsize=(15, 11))
    plot_ranking(axes[0, 0], r1)
    plot_growth(axes[0, 1], r2)
    plot_trend(axes[1, 0], r3, r1)
    plot_gap(axes[1, 1], r6)
    fig.suptitle("Household income, inequality and poverty by state in Malaysia (source: DOSM)", fontsize=14)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(FIGS / "overview.png", dpi=150)
    plt.close(fig)
    print("charts saved to reports/figures/")


# ---------------------------------------------------------------- findings
def num(x, digits=None):
    if pd.isna(x):
        return None
    x = float(x)
    return round(x, digits) if digits is not None else x


def build_findings(res):
    f = {}
    r1, r2, r3 = res["01_latest_ranking"], res["02_growth_over_a_decade"], res["03_survey_to_survey_growth"]
    r4, r5 = res["04_inequality_and_poverty"], res["05_mean_vs_median_gap"]
    r6, r7 = res["06_regional_gap_over_time"], res["07_household_weighted_trend"]

    f["latest_year"] = int(r1["year"].iloc[0])
    f["states_in_latest_year"] = int(len(r1))
    top, bottom = r1.iloc[0], r1.iloc[-1]
    f["highest_median_income"] = {"state": top["state"], "rm_per_month": num(top["income_median"], 0)}
    f["lowest_median_income"] = {"state": bottom["state"], "rm_per_month": num(bottom["income_median"], 0)}
    f["top_to_bottom_median_ratio_latest"] = num(top["income_median"] / bottom["income_median"], 2)
    f["ranking_top5"] = [
        {"state": r.state, "median": num(r.income_median, 0), "gini": num(r.gini, 3), "poverty_absolute": num(r.poverty_absolute, 1)}
        for r in r1.head(5).itertuples()
    ]
    f["ranking_bottom5"] = [
        {"state": r.state, "median": num(r.income_median, 0), "gini": num(r.gini, 3), "poverty_absolute": num(r.poverty_absolute, 1)}
        for r in r1.tail(5).itertuples()
    ]

    if not r2.empty:
        f["growth_window"] = {"from": int(r2["from_year"].iloc[0]), "to": int(r2["to_year"].iloc[0])}
        f["growth_fastest3"] = [{"state": r.state, "pct": num(r.median_growth_pct, 1)} for r in r2.head(3).itertuples()]
        f["growth_slowest3"] = [{"state": r.state, "pct": num(r.median_growth_pct, 1)} for r in r2.tail(3).itertuples()]
        f["growth_median_state_pct"] = num(r2["median_growth_pct"].median(), 1)

    if not r4.empty:
        f["inequality_poverty_year"] = int(r4["year"].iloc[0])
        f["inequality_poverty_states"] = int(len(r4))
        if len(r4) >= 5:
            f["gini_poverty_correlation"] = num(r4["gini"].corr(r4["poverty_absolute"]), 2)
        f["highest_poverty_states"] = [{"state": r.state, "poverty_absolute": num(r.poverty_absolute, 1), "gini": num(r.gini, 3)} for r in r4.head(3).itertuples()]
        f["lowest_poverty_states"] = [{"state": r.state, "poverty_absolute": num(r.poverty_absolute, 1), "gini": num(r.gini, 3)} for r in r4.tail(3).itertuples()]
        gmax, gmin = r4.loc[r4["gini"].idxmax()], r4.loc[r4["gini"].idxmin()]
        f["highest_gini_state"] = {"state": gmax["state"], "gini": num(gmax["gini"], 3)}
        f["lowest_gini_state"] = {"state": gmin["state"], "gini": num(gmin["gini"], 3)}

    if not r5.empty:
        f["mean_median_window"] = {"from": int(r5["from_year"].iloc[0]), "to": int(r5["to_year"].iloc[0])}
        f["ratio_widening_most"] = {"state": r5.iloc[0]["state"], "change": num(r5.iloc[0]["ratio_change"], 3)}
        f["ratio_narrowing_most"] = {"state": r5.iloc[-1]["state"], "change": num(r5.iloc[-1]["ratio_change"], 3)}
        f["states_where_ratio_widened"] = int((r5["ratio_change"] > 0).sum())
        f["states_in_ratio_comparison"] = int(len(r5))

    if not r6.empty:
        first, last = r6.iloc[0], r6.iloc[-1]
        f["regional_gap"] = {
            "first_year": int(first["year"]), "first_ratio": num(first["top_to_bottom_ratio"], 2),
            "first_top": first["top_state"], "first_bottom": first["bottom_state"],
            "last_year": int(last["year"]), "last_ratio": num(last["top_to_bottom_ratio"], 2),
            "last_top": last["top_state"], "last_bottom": last["bottom_state"],
            "min_ratio": num(r6["top_to_bottom_ratio"].min(), 2),
            "min_ratio_year": int(r6.loc[r6["top_to_bottom_ratio"].idxmin(), "year"]),
            "max_ratio": num(r6["top_to_bottom_ratio"].max(), 2),
            "max_ratio_year": int(r6.loc[r6["top_to_bottom_ratio"].idxmax(), "year"]),
        }

    if not r7.empty:
        first, last = r7.iloc[0], r7.iloc[-1]
        f["weighted_trend"] = {
            "first_year": int(first["year"]), "last_year": int(last["year"]),
            "income_first": num(first["weighted_avg_median_income"], 0), "income_last": num(last["weighted_avg_median_income"], 0),
            "gini_first": num(first["weighted_gini"], 3), "gini_last": num(last["weighted_gini"], 3),
        }
        # Poverty is only compared within the period that uses the revised 2019 poverty line.
        revised = r7[r7["year"] >= 2019]
        if len(revised) >= 2:
            f["weighted_poverty_revised_line"] = {
                "first_year": int(revised.iloc[0]["year"]), "last_year": int(revised.iloc[-1]["year"]),
                "poverty_first": num(revised.iloc[0]["weighted_poverty_absolute"], 2),
                "poverty_last": num(revised.iloc[-1]["weighted_poverty_absolute"], 2),
            }
        f["poverty_note"] = "DOSM revised the poverty line in 2019, so poverty before 2019 is not comparable with 2019 onwards."


    survey_years = sorted(r3["year"].unique().tolist())
    f["survey_years_in_data"] = [int(y) for y in survey_years]
    return f


# ---------------------------------------------------------------- exports
def export_powerbi(con):
    EXPORT.mkdir(parents=True, exist_ok=True)
    fact = pd.read_sql_query("SELECT * FROM state_year ORDER BY state, year", con)
    fact.to_csv(EXPORT / "fact_state_year.csv", index=False)
    dim = pd.DataFrame({"state": sorted(fact["state"].unique())})
    dim["region"] = dim["state"].map(REGION).fillna("Other")
    dim.to_csv(EXPORT / "dim_state.csv", index=False)
    print("Power BI-ready tables saved to exports/powerbi/")


def main():
    if not DB.exists():
        sys.exit("Database not found. Run: python scripts/02_build_database.py")
    con = sqlite3.connect(DB)
    try:
        res = run_all_queries(con)
        make_charts(res)
        export_powerbi(con)
    finally:
        con.close()
    findings = build_findings(res)
    out = ROOT / "reports" / "findings.json"
    out.write_text(json.dumps(findings, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nFindings written to {out.relative_to(ROOT)}")
    print(json.dumps(findings, indent=2, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main()
