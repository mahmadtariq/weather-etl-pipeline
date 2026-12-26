# Weather Data ETL Pipeline & Exploratory Data Analysis

An end-to-end Python data engineering project that extracts, validates, transforms, and analyzes historical weather data for Lahore, Pakistan, using the Open-Meteo Historical Weather API.

The project implements an ETL pipeline with Pandas and Pydantic, stores processed weather records in CSV and SQLite, and provides exploratory data analysis through an interactive Streamlit dashboard.

## Project Overview

The pipeline collects daily weather observations and processes them into a structured dataset suitable for analysis.

**Location:** Lahore, Pakistan  
**Data Source:** Open-Meteo Historical Weather API  
**Data Period:** October 2025 – September 2026

## ETL Pipeline

### 1. Extract

- Retrieves historical weather data using Python Requests.
- Connects to the Open-Meteo Historical Weather API.
- Collects temperature, precipitation, wind speed, and weather codes.

### 2. Transform

Uses Pandas to:

- Convert dates into datetime format.
- Convert numerical columns into appropriate data types.
- Remove duplicate dates.
- Sort records chronologically.
- Create additional features, including temperature range and month.

### 3. Validate

Uses Pydantic to:

- Validate weather record structures and data types.
- Identify invalid records.
- Check basic weather-data constraints.
- Exclude invalid records from the validated dataset.

### 4. Clean

- Identify missing values.
- Interpolate missing numerical observations.
- Handle missing weather codes.
- Generate a data quality report.

### 5. Load

The cleaned dataset is stored in two formats:

**CSV File**
- `weather_lahore.csv`

**SQLite Database**
- `weather_lahore.db`
- Table: `weather_records`

The database supports structured storage and SQL-based retrieval of processed weather records.

## Exploratory Data Analysis

The project analyzes:

- Dataset structure and data types.
- Missing values and duplicate records.
- Descriptive statistical summaries.
- Average temperature.
- Hottest and coldest days.
- Precipitation patterns.
- Wind speed trends.
- Temperature and wind-speed correlation.

## Visualizations

The project includes:

1. Temperature trend line chart.
2. Precipitation bar chart.
3. Temperature distribution histogram.
4. Wind speed distribution histogram.
5. Temperature versus wind speed scatter plot.

## Interactive Dashboard

The Streamlit application provides an interactive interface for exploring processed weather data and visualizing weather trends.

## Technologies

- Python
- Requests
- Pandas
- Pydantic
- Pydantic Settings
- SQLite
- Matplotlib
- Streamlit
- Open-Meteo Historical Weather API

## Project Structure

```text
WEATHER ETL PIPLINE/
│
├── app.py
├── etl.py
├── eda.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
├── weather_lahore.csv
├── weather_lahore.db
│
└── visualizations/
```

## Installation

Clone the repository:

```bash
git clone https://github.com/mahmadtariq/weather-etl-pipeline.git
cd weather-etl-pipeline
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the Project

### Execute ETL Pipeline

```bash
python etl.py
```

### Run Exploratory Data Analysis

```bash
python eda.py
```

### Launch Streamlit Dashboard

```bash
streamlit run app.py
```

## Project Team

**Algorithm Architects**