"""Download the four OpenDOSM tables used in this project into data/raw/.

Source: Department of Statistics Malaysia (DOSM), published on OpenDOSM / data.gov.my
under the Creative Commons Attribution 4.0 licence (CC BY 4.0).

Usage:  python scripts/01_download_data.py
"""
import csv
import io
import ssl
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

FILES = {
    "hh_income_state.csv": (
        "https://storage.dosm.gov.my/hies/hh_income_state.csv",
        {"state", "date", "income_mean", "income_median"},
    ),
    "hh_inequality_state.csv": (
        "https://storage.dosm.gov.my/hies/hh_inequality_state.csv",
        {"state", "date", "gini"},
    ),
    "hh_poverty_state.csv": (
        "https://storage.dosm.gov.my/hies/hh_poverty_state.csv",
        {"state", "date", "poverty_absolute", "poverty_hardcore", "poverty_relative"},
    ),
    "hh_lq_state.csv": (
        "https://storage.dosm.gov.my/demography/hh_lq_state.csv",
        {"state", "date", "households", "living_quarters"},
    ),
}


def make_ssl_context():
    """Use certifi's certificates when available (fixes certificate errors on some Macs)."""
    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def download(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research project)"})
    with urllib.request.urlopen(req, context=make_ssl_context(), timeout=60) as resp:
        return resp.read()


def main():
    RAW.mkdir(parents=True, exist_ok=True)
    problems = 0
    for name, (url, required) in FILES.items():
        target = RAW / name
        try:
            payload = download(url)
        except Exception as exc:  # noqa: BLE001
            problems += 1
            print(f"[FAILED] {name}: {exc}")
            print(f"         Download it by hand from {url} and save it as {target}")
            continue

        text = payload.decode("utf-8-sig")
        header = next(csv.reader(io.StringIO(text)))
        columns = {c.strip().lower() for c in header}
        missing = required - columns
        if missing:
            problems += 1
            print(f"[CHECK]  {name}: expected columns {sorted(required)}, found {sorted(columns)}")
            print("         The file layout may have changed. Send me this message.")
            continue

        target.write_text(text, encoding="utf-8")
        rows = text.count("\n") - 1
        print(f"[OK]     {name}: about {rows} rows saved to {target.relative_to(ROOT)}")

    if problems:
        print(f"\n{problems} file(s) need attention. See the messages above.")
        sys.exit(1)
    print("\nAll four files downloaded. Next: python scripts/02_build_database.py")


if __name__ == "__main__":
    main()
