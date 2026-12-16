"""Load the four raw CSV files into a SQLite database and create the state_year view.

Usage:  python scripts/02_build_database.py
Output: data/processed/household_income.db
"""
import sqlite3
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
DB = ROOT / "data" / "processed" / "household_income.db"
VIEWS = ROOT / "sql" / "00_views.sql"

# raw file -> (table name, text columns, numeric columns)
TABLES = {
    "hh_income_state.csv": ("income", ["state", "date"], ["income_mean", "income_median"]),
    "hh_inequality_state.csv": ("inequality", ["state", "date"], ["gini"]),
    "hh_poverty_state.csv": (
        "poverty",
        ["state", "date"],
        ["poverty_absolute", "poverty_hardcore", "poverty_relative"],
    ),
    "hh_lq_state.csv": ("households", ["state", "date"], ["households", "living_quarters"]),
}


def load(csv_name, text_cols, num_cols):
    path = RAW / csv_name
    if not path.exists():
        sys.exit(f"Missing {path}. Run: python scripts/01_download_data.py")
    df = pd.read_csv(path, encoding="utf-8-sig")
    df.columns = [c.strip().lower() for c in df.columns]
    for col in text_cols:
        df[col] = df[col].astype(str).str.strip()
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df[text_cols + num_cols]
    dupes = int(df.duplicated(subset=["state", "date"]).sum())
    if dupes:
        print(f"  warning: {dupes} duplicate (state, date) rows in {csv_name}; keeping the first of each")
        df = df.drop_duplicates(subset=["state", "date"], keep="first")
    return df


def main():
    DB.parent.mkdir(parents=True, exist_ok=True)
    if DB.exists():
        DB.unlink()
    con = sqlite3.connect(DB)
    try:
        for csv_name, (table, text_cols, num_cols) in TABLES.items():
            df = load(csv_name, text_cols, num_cols)
            df.to_sql(table, con, index=False)
            years = df["date"].str[:4].astype(int)
            print(f"{table:<11} {len(df):>5} rows, {df['state'].nunique():>2} states, {years.min()}-{years.max()}")
        con.execute("CREATE INDEX idx_income_key ON income(state, date)")
        con.execute("CREATE INDEX idx_inequality_key ON inequality(state, date)")
        con.execute("CREATE INDEX idx_poverty_key ON poverty(state, date)")
        con.execute("CREATE INDEX idx_households_key ON households(state, date)")
        con.executescript(VIEWS.read_text(encoding="utf-8"))
        n, y0, y1 = con.execute("SELECT COUNT(*), MIN(year), MAX(year) FROM state_year").fetchone()
        print(f"\nstate_year view: {n} rows, survey years {y0}-{y1}")
        con.commit()
    finally:
        con.close()
    print(f"Database written to {DB.relative_to(ROOT)}")
    print("Next: python scripts/03_run_queries.py")


if __name__ == "__main__":
    main()
