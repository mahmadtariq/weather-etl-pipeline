
import sqlite3
import requests
import pandas as pd

from pathlib import Path
from typing import Optional
from pydantic import BaseModel, ValidationError, ConfigDict
from pydantic_settings import BaseSettings, SettingsConfigDict


# --------------------------------------------------
# PROJECT SETTINGS
# --------------------------------------------------

PROJECT_DIR = Path(__file__).resolve().parent

class Settings(BaseSettings):
    API_URL: str = "https://archive-api.open-meteo.com/v1/archive"
    API_KEY: Optional[str] = None

    model_config = SettingsConfigDict(
        env_file=PROJECT_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
API_URL = settings.API_URL

CITY = "Lahore"
LATITUDE = 31.5204
LONGITUDE = 74.3587

START_DATE = "2025-10-01"
END_DATE = "2026-09-30"

CSV_PATH = PROJECT_DIR / "weather_lahore.csv"
DB_PATH = PROJECT_DIR / "weather_lahore.db"


# --------------------------------------------------
# PYDANTIC VALIDATION MODEL
# --------------------------------------------------

class WeatherRecord(BaseModel):
    model_config = ConfigDict(extra="ignore")

    date: str
    temperature_max_c: Optional[float] = None
    temperature_min_c: Optional[float] = None
    temperature_mean_c: Optional[float] = None
    precipitation_mm: Optional[float] = None
    wind_speed_max_kmh: Optional[float] = None
    weather_code: Optional[int] = None


# --------------------------------------------------
# EXTRACT
# --------------------------------------------------

def extract_data():

    print("\n========== EXTRACT ==========")
    print("Connecting to Open-Meteo API...")

    parameters = {
        "latitude": LATITUDE,
        "longitude": LONGITUDE,
        "start_date": START_DATE,
        "end_date": END_DATE,
        "daily": [
            "weather_code",
            "temperature_2m_max",
            "temperature_2m_min",
            "temperature_2m_mean",
            "precipitation_sum",
            "wind_speed_10m_max"
        ],
        "timezone": "Asia/Karachi"
    }

    try:
        response = requests.get(
            API_URL,
            params=parameters,
            timeout=30
        )
        response.raise_for_status()

        data = response.json()

        print("Data extracted successfully!")
        return data

    except requests.exceptions.RequestException as error:
        print("API ERROR:", error)
        return None


# --------------------------------------------------
# TRANSFORM
# --------------------------------------------------

def transform_data(data):

    print("\n========== TRANSFORM ==========")

    if data is None or "daily" not in data:
        print("No daily weather data found.")
        return None

    daily = data["daily"]

    df = pd.DataFrame({
        "date": daily["time"],
        "temperature_max_c": daily["temperature_2m_max"],
        "temperature_min_c": daily["temperature_2m_min"],
        "temperature_mean_c": daily["temperature_2m_mean"],
        "precipitation_mm": daily["precipitation_sum"],
        "wind_speed_max_kmh": daily["wind_speed_10m_max"],
        "weather_code": daily["weather_code"]
    })

    df["date"] = pd.to_datetime(df["date"])

    duplicates = df.duplicated(subset=["date"]).sum()
    df = df.drop_duplicates(subset=["date"])
    df = df.sort_values("date").reset_index(drop=True)

    numeric_columns = [
        "temperature_max_c",
        "temperature_min_c",
        "temperature_mean_c",
        "precipitation_mm",
        "wind_speed_max_kmh",
        "weather_code"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    df["temperature_range_c"] = (
        df["temperature_max_c"] - df["temperature_min_c"]
    )

    df["month"] = df["date"].dt.month_name()
    df["month_number"] = df["date"].dt.month

    print("Data transformed successfully!")
    print("Duplicate dates removed:", duplicates)

    return df


# --------------------------------------------------
# VALIDATE
# --------------------------------------------------

def validate_data(df):

    print("\n========== VALIDATE ==========")

    valid_records = []
    invalid_records = []

    for index, row in df.iterrows():

        try:
            record = WeatherRecord(
                date=row["date"].strftime("%Y-%m-%d"),

                temperature_max_c=row["temperature_max_c"],
                temperature_min_c=row["temperature_min_c"],
                temperature_mean_c=row["temperature_mean_c"],
                precipitation_mm=row["precipitation_mm"],
                wind_speed_max_kmh=row["wind_speed_max_kmh"],
                weather_code=row["weather_code"]
            )

            if (
                record.precipitation_mm is not None
                and record.precipitation_mm < 0
            ):
                raise ValueError("Negative precipitation")

            if (
                record.wind_speed_max_kmh is not None
                and record.wind_speed_max_kmh < 0
            ):
                raise ValueError("Negative wind speed")

            if (
                record.temperature_min_c is not None
                and record.temperature_max_c is not None
                and record.temperature_min_c > record.temperature_max_c
            ):
                raise ValueError("Minimum temperature exceeds maximum")

            valid_records.append(index)

        except (ValidationError, ValueError, TypeError) as error:
            invalid_records.append(index)
            print(f"Invalid record at row {index}: {error}")

    print("Valid records:", len(valid_records))
    print("Invalid records:", len(invalid_records))

    return df.loc[valid_records].copy()


# --------------------------------------------------
# DATA CLEANING
# --------------------------------------------------

def clean_data(df):

    print("\n========== CLEAN ==========")

    print("Missing values before cleaning:")
    print(df.isnull().sum())

    numeric_columns = [
        "temperature_max_c",
        "temperature_min_c",
        "temperature_mean_c",
        "precipitation_mm",
        "wind_speed_max_kmh"
    ]

    df[numeric_columns] = (
        df[numeric_columns]
        .interpolate(limit_direction="both")
    )

    df["weather_code"] = (
        df["weather_code"].ffill().bfill()
    )

    print("\nMissing values after cleaning:")
    print(df.isnull().sum())

    return df


# --------------------------------------------------
# LOAD — CSV + SQLITE DATABASE
# --------------------------------------------------

def load_data(df):

    print("\n========== LOAD ==========")

    # Save CSV
    df.to_csv(CSV_PATH, index=False)

    print(f"CSV saved: {CSV_PATH.name}")

    # Save SQLite database
    with sqlite3.connect(DB_PATH) as connection:

        df.to_sql(
            "weather_records",
            connection,
            if_exists="replace",
            index=False
        )

    print(f"SQLite database saved: {DB_PATH.name}")
    print("Table created: weather_records")
    print("Database records:", len(df))


# --------------------------------------------------
# DATA QUALITY REPORT
# --------------------------------------------------

def quality_report(df):

    print("\n========== DATA QUALITY ==========")

    print("Rows:", df.shape[0])
    print("Columns:", df.shape[1])
    print("Duplicate rows:", df.duplicated().sum())

    print("\nMissing values:")
    print(df.isnull().sum())


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("=" * 55)
    print("LAHORE WEATHER ETL PIPELINE")
    print("=" * 55)

    print(f"Location: {CITY}")
    print(f"Period: {START_DATE} to {END_DATE}")

    data = extract_data()

    if data is None:
        return

    df = transform_data(data)

    if df is None or df.empty:
        print("No records available.")
        return

    df = validate_data(df)

    if df.empty:
        print("No valid records available.")
        return

    df = clean_data(df)

    quality_report(df)

    load_data(df)

    print("\n" + "=" * 55)
    print("ETL PIPELINE COMPLETED SUCCESSFULLY")
    print("=" * 55)


if __name__ == "__main__":
    main()
