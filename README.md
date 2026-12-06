# MusicPulse — Music Streaming Trends & Intelligence Platform

**A data analytics and business intelligence project built using Python, Oracle Database, SQL, and Microsoft Power BI.**

## 1. Project Overview

MusicPulse is an end-to-end music analytics platform designed to explore music streaming patterns, artist performance, genre popularity, geographic trends, and audio characteristics.

The project demonstrates a complete data analytics workflow, including data inspection, cleaning, validation, database design, ETL processing, SQL analytics, Python-based analysis, machine learning clustering, and interactive business intelligence dashboards.

## 2. Project Objectives

- Analyze music streaming trends across multiple years.
- Identify high-performing artists and music genres.
- Compare music performance across countries.
- Explore relationships between popularity, streams, and audio features.
- Apply machine learning to group tracks by audio characteristics.
- Build an interactive Power BI dashboard.
- Develop a reusable data pipeline for future analytics applications.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Data processing and analytics |
| Pandas and NumPy | Data cleaning and manipulation |
| Matplotlib and Seaborn | Data visualization |
| Scikit-learn | K-Means clustering |
| Oracle Database 26ai Free | Relational database |
| SQL | Data querying and analytics |
| Microsoft Power BI | Interactive dashboards |
| JupyterLab | Exploratory analysis |
| Pytest | Automated testing |

## 4. Data Pipeline

The project follows this workflow:

Raw Dataset → Python Data Cleaning → Data Validation → Oracle Database → SQL Analytics → Python Analytics → Power BI Dashboard

## 5. Dataset

The development dataset contains:

- 85,000 track records
- 62,391 distinct artist records
- 12 genres
- 10 countries
- Release dates spanning 2015–2025

The dataset includes track metadata, streaming counts, popularity scores, and audio features such as danceability, energy, tempo, loudness, and instrumentalness.

**Data provenance note:** The dataset's original source and authenticity have not yet been independently verified. Its streaming counts and popularity values should therefore be treated as dataset-provided analytical values, not verified Spotify statistics.

## 6. Data Engineering

The Python ETL pipeline performs:

- Duplicate track detection and removal
- Missing-value handling
- Release-date validation
- Numeric type conversion
- Audio-feature range validation
- Popularity and streaming outlier detection
- Release year and month extraction
- Automated data-quality reporting

The cleaned dataset retains 85,000 records.

## 7. Database Architecture

The Oracle database uses a star-schema design.

### Dimension tables
- DIM_ARTISTS
- DIM_GENRES
- DIM_DATE

### Fact table
- FACT_TRACKS

### Analytical views
- VW_TOP_ARTISTS
- VW_GENRE_ANALYTICS
- VW_YEARLY_TRENDS
- VW_COUNTRY_ANALYTICS

## 8. Analytics

### SQL Analytics
- Top artists by total streams
- Genre performance analysis
- Yearly music trends
- Country-level streaming comparisons
- Audio-feature comparisons
- Popularity and streaming relationships

### Python Analytics
- Artist performance rankings
- Genre intelligence
- Yearly trends
- Country performance
- Popularity segmentation
- Audio-feature correlation
- K-Means audio-feature clustering
- Automated insight generation

## 9. Power BI Dashboard

The interactive dashboard contains four pages:

1. Music Overview
2. Artist & Genre Intelligence
3. Music Trends
4. Geographic & Audio Intelligence

Dashboard features include KPI cards, trend charts, artist rankings, genre comparisons, geographic analysis, audio-feature visualizations, and interactive slicers.

## 10. Data Validation and Testing

The project includes:

- 18 dataset validation checks
- Automated unit tests for data-quality rules
- Duplicate-track handling tests
- Missing and invalid release-date tests
- Popularity outlier detection tests
- Oracle record-count verification
- Power BI KPI comparison against Oracle SQL results

The recorded unit-test result is 5 passing tests.

## 11. Project Structure

```text
MusicPulse/
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   ├── exports/vibecut/
│   └── reports/
├── docs/
├── notebooks/
├── powerbi/
├── reports/
│   ├── data_quality/
│   ├── insights/
│   └── visualizations/
├── scripts/
├── sql/
│   └── oracle/
├── src/
│   └── musicpulse/
│       ├── analytics/
│       ├── cleaning/
│       ├── database/
│       ├── exports/
│       ├── features/
│       ├── ingestion/
│       ├── utils/
│       └── validation/
└── tests/
    ├── integration/
    └── unit/
```

## 12. Running the Project

### Create and activate the virtual environment

```bat
python -m venv .venv
.venv\Scripts\activate
```

### Install dependencies

```bat
pip install -r requirements.txt
```

### Inspect the dataset

```bat
python scripts/inspect_dataset.py
```

### Clean the dataset

```bat
python scripts/clean_dataset.py
```

### Validate the dataset

```bat
python scripts/validate_dataset.py
```

### Run automated tests

```bat
python -m pytest tests -v
```

### Run advanced analytics

```bat
python scripts/run_analytics.py
```

### Load data into Oracle

Configure your local Oracle connection using a private `.env` file before running:

```bat
python scripts/load_to_oracle.py
```

The Oracle schema must be created before loading the data.

## 13. Future Improvements

- Verify and document a trustworthy dataset source.
- Integrate additional legitimate music data sources.
- Add scheduled data refresh capabilities.
- Expand trend forecasting and predictive analytics.
- Improve artist and genre recommendation capabilities.
- Export selected historical analytics for future integration with VibeCut-AI.

## 14. Project Purpose

MusicPulse is developed as an independent academic and portfolio project demonstrating practical skills in data engineering, SQL database development, Python analytics, machine learning, and business intelligence.

**Project Name:** MusicPulse  
**Category:** Data Analytics & Business Intelligence  
**Status:** Core development completed; final documentation and portfolio preparation in progress.