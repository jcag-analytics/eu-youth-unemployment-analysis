"""Fetch Eurostat nama_10_pc: GDP per capita in purchasing power standards.

Source URL : https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/nama_10_pc/A.CP_PPS_EU27_2020_HAB.B1GQ.?format=SDMX-CSV&startPeriod=2000&endPeriod=2025
API doc    : https://wikis.ec.europa.eu/display/EUROSTATHELP/API+SDMX+2.1+-+data+query
Fetched on : 2026-12-07 (reference snapshot)
SHA256     : a4c5e420b6b1bcff2bc7d86362d3a8d914db8fb4728ee88b2984b0a436d29ec8

Current prices: the series also moves with inflation.
The raw file keeps everything the API returns; filtering happens in the cleaning
notebook.

Run from anywhere: python scripts/03_fetch_gdp_pc.py
"""
import hashlib
import io
import pathlib
import sys
from datetime import datetime

import pandas as pd
import requests

# SDMX key order for nama_10_pc: freq.unit.na_item.geo (empty geo = all geos).
# A = annual, CP_PPS_EU27_2020_HAB = current prices, PPS per inhabitant, B1GQ = GDP.
SERIES_KEY = "A.CP_PPS_EU27_2020_HAB.B1GQ."
# Request window set by the project order; Eurostat returns only what exists.
START_PERIOD = 2000
END_PERIOD = 2025
API_URL = (
    "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/nama_10_pc/"
    f"{SERIES_KEY}?format=SDMX-CSV&startPeriod={START_PERIOD}&endPeriod={END_PERIOD}"
)
# Seconds before giving up on the Eurostat server.
# R0.3 : 120 s is a wide margin for a slow download; the value was not measured.
TIMEOUT_S = 120
# Columns the downstream notebooks rely on.
REQUIRED_COLUMNS = {"geo", "TIME_PERIOD", "OBS_VALUE"}

# Reference snapshot used to produce the committed results.
REFERENCE_DATE = "2026-12-07"
REFERENCE_SHA256 = "a4c5e420b6b1bcff2bc7d86362d3a8d914db8fb4728ee88b2984b0a436d29ec8"

ROOT = pathlib.Path(__file__).resolve().parents[1]
RAW_PATH = ROOT / "data" / "raw" / "gdp_pc_raw.csv"


def fetch() -> pd.DataFrame:
    """Download the series, validate it, then save the bytes exactly as received."""
    response = requests.get(API_URL, timeout=TIMEOUT_S)
    response.raise_for_status()
    df = pd.read_csv(io.BytesIO(response.content))
    if df.empty:
        raise ValueError("Eurostat returned an empty dataset")
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"Missing columns in Eurostat response: {sorted(missing)}")
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    RAW_PATH.write_bytes(response.content)
    return df


def file_hash(path: pathlib.Path) -> str:
    """Full SHA256 of a file."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check_hash(digest: str, last_update: str) -> bool:
    """Warn if the downloaded file differs from the reference snapshot."""
    if not REFERENCE_SHA256:
        print("HASH: no reference recorded yet")
        return False
    if digest == REFERENCE_SHA256:
        print(f"HASH: identical to reference snapshot of {REFERENCE_DATE}")
        return True
    print(
        "WARNING: raw data differs from the reference snapshot.\n"
        f"  reference ({REFERENCE_DATE}): {REFERENCE_SHA256}\n"
        f"  downloaded now          : {digest}\n"
        f"  Eurostat LAST UPDATE    : {last_update}\n"
        "  Results may differ from the committed notebooks.",
        file=sys.stderr,
    )
    return False


def main() -> None:
    df = fetch()
    digest = file_hash(RAW_PATH)
    last_update = ", ".join(sorted(df["LAST UPDATE"].astype(str).unique())) if "LAST UPDATE" in df else "n/a"
    print(f"Fetched at: {datetime.now().astimezone().isoformat(timespec='seconds')}")
    print(f"Saved: {RAW_PATH.relative_to(ROOT).as_posix()} ({RAW_PATH.stat().st_size} bytes)")
    print(f"Shape: {df.shape}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"Dtypes:\n{df.dtypes}")
    # R0.3 : 3 rows, the number set by rule R0.4 (df.head(3)).
    print(f"Head:\n{df.head(3).to_string()}")
    print(f"Missing values:\n{df.isnull().sum()}")
    print(f"Eurostat LAST UPDATE: {last_update}")
    print(f"SHA256: {digest}")
    check_hash(digest, last_update)


if __name__ == "__main__":
    main()
