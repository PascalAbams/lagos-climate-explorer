from datetime import date
import json
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

import pandas as pd

# Configuration
LATITUDE = 6.5244
LONGITUDE = 3.3792
START_DATE = "1950-01-01"
TIMEZONE = "Africa/Lagos"
MODEL = "era5_seamless"

DAILY_VARIABLES = [
    "temperature_2m_max",
    "temperature_2m_min",
    "temperature_2m_mean",
    "relative_humidity_2m_max",
    "relative_humidity_2m_min",
    "relative_humidity_2m_mean",
    "apparent_temperature_max",
    "apparent_temperature_min",
    "apparent_temperature_mean",
    "dew_point_2m_mean",
    "precipitation_sum",
    "precipitation_hours",
    "wind_speed_10m_max",
    "shortwave_radiation_sum",
]

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

RAW_CSV_PATH = RAW_DIR / "lagos_daily_raw.csv"
PROCESSED_PARQUET_PATH = PROCESSED_DIR / "lagos_daily.parquet"


def _fetch_json(url: str) -> dict:
    with urlopen(url, timeout=120) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if payload.get("error"):
        raise RuntimeError(f"Open-Meteo API error: {payload.get('reason', 'Unknown error')}")
    return payload


def fetch_open_meteo_daily() -> tuple[pd.DataFrame, dict]:
    today_str = date.today().isoformat()

    # 1. Historical backbone (ERA5-Seamless)
    archive_params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": START_DATE,
        "end_date": today_str,
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": TIMEZONE,
        "models": MODEL,
    }
    archive_url = f"https://archive-api.open-meteo.com/v1/archive?{urlencode(archive_params)}"
    print(f"Fetching ERA5-Seamless archive ({START_DATE} to {today_str})...")
    archive_payload = _fetch_json(archive_url)
    archive_df = pd.DataFrame(archive_payload["daily"]).rename(columns={"time": "date"})
    archive_df = archive_df.dropna(how="all", subset=DAILY_VARIABLES)
    archive_df["source"] = MODEL

    # 2. Recent gap-filler from Forecast API (updates ~every 6 hours)
    forecast_params = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "daily": ",".join(DAILY_VARIABLES),
        "timezone": TIMEZONE,
        "past_days": 14,
        "forecast_days": 0,
    }
    forecast_url = f"https://api.open-meteo.com/v1/forecast?{urlencode(forecast_params)}"
    print("Fetching latest days from Open-Meteo Forecast API (past 14 days)...")
    forecast_payload = _fetch_json(forecast_url)
    forecast_df = pd.DataFrame(forecast_payload["daily"]).rename(columns={"time": "date"})
    forecast_df = forecast_df.dropna(how="all", subset=DAILY_VARIABLES)
    forecast_df["source"] = "forecast_recent"

    # Merge: ERA5-Seamless takes priority, Forecast fills ANY missing cell or date
    archive_df["date"] = pd.to_datetime(archive_df["date"])
    forecast_df["date"] = pd.to_datetime(forecast_df["date"])
    archive_df = archive_df.drop_duplicates(subset=["date"]).set_index("date")
    forecast_df = forecast_df.drop_duplicates(subset=["date"]).set_index("date")

    combined = archive_df.combine_first(forecast_df).reset_index()
    combined = combined.sort_values("date").reset_index(drop=True)
    combined = combined.dropna(subset=["temperature_2m_max", "temperature_2m_min"])

    metadata = {
        "latitude": archive_payload.get("latitude"),
        "longitude": archive_payload.get("longitude"),
        "elevation": archive_payload.get("elevation"),
    }
    return combined, metadata


def save_datasets(df: pd.DataFrame, metadata: dict) -> None:
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    df.to_csv(RAW_CSV_PATH, index=False)
    print(f"Saved raw CSV: {RAW_CSV_PATH}")

    processed = df.copy()
    processed["date"] = pd.to_datetime(processed["date"])
    processed = processed.sort_values("date").drop_duplicates(subset=["date"], keep="first").reset_index(drop=True)

    if {"temperature_2m_max", "temperature_2m_min"}.issubset(processed.columns):
        processed["dtr_c"] = processed["temperature_2m_max"] - processed["temperature_2m_min"]

    processed.to_parquet(PROCESSED_PARQUET_PATH, index=False)
    print(f"Saved processed Parquet: {PROCESSED_PARQUET_PATH}")

    print("\n--- Validation Summary ---")
    print(f"Grid cell used: {metadata['latitude']}° N, {metadata['longitude']}° E (elev: {metadata['elevation']} m)")
    print(f"Rows: {len(processed):,} ({processed['date'].min().date()} to {processed['date'].max().date()})")
    if "source" in processed.columns:
        print("Rows by source:", processed["source"].value_counts().to_dict())
    missing = processed.isna().sum()
    missing_cols = missing[missing > 0]
    if missing_cols.empty:
        print("Missing values: None")
    else:
        print("Missing values per column:")
        for col, count in missing_cols.items():
            print(f"  - {col}: {count}")


if __name__ == "__main__":
    data, meta = fetch_open_meteo_daily()
    save_datasets(data, meta)