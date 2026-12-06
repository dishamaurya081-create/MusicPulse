# MusicPulse — ETL & Analytics Methodology

## 1. Introduction

This document describes the methodology used to process, validate, store, analyze, and visualize the MusicPulse dataset.

The project follows a structured data analytics workflow using Python, Oracle Database, SQL, machine learning, and Power BI.

## 2. Overall Workflow

The MusicPulse pipeline consists of these stages:

1. Dataset acquisition and inspection.
2. Data cleaning and preprocessing.
3. Data validation and quality testing.
4. Oracle database design.
5. Python-to-Oracle ETL.
6. SQL analytics.
7. Advanced Python analytics.
8. Machine learning clustering.
9. Power BI visualization.
10. Reporting and documentation.

## 3. Dataset Inspection

The initial dataset was inspected using Python and Pandas.

The inspection process examined:

- Total records and columns.
- Column names and data types.
- Missing values.
- Duplicate records.
- Unique track identifiers.
- Numerical distributions.
- Categorical distributions.
- Release-date ranges.
- Potential statistical anomalies.

The initial dataset contained 85,000 records and 19 columns.

Inspection reports were generated to support subsequent cleaning decisions.

## 4. Data Cleaning

The cleaning process was implemented using Python.

### 4.1 Duplicate Handling

Track identifiers were checked for duplicates.

Duplicate track records were removed using the track identifier, retaining the first occurrence.

### 4.2 Missing Values

Missing track names and album names were replaced with descriptive placeholders.

Records with invalid or missing release dates were removed.

### 4.3 Data Type Conversion

Date fields were converted to datetime values.

Numeric fields were converted to appropriate numeric data types.

### 4.4 Range Validation

The cleaning process checks configured ranges for:

- Popularity
- Danceability
- Energy
- Instrumentalness
- Tempo
- Duration
- Musical key
- Musical mode
- Explicit-content indicator

### 4.5 Outlier Detection

Popularity and stream-count outliers are detected using statistical methods.

Outliers are retained rather than automatically removed, preserving potentially useful extreme observations.

A Boolean popularity-outlier field is added to the processed dataset.

### 4.6 Derived Features

Two date-based features are generated:

- release_year
- release_month

These support time-based analytical queries and dashboard filtering.

## 5. Data Validation

A separate validation script checks the cleaned dataset.

The validation process includes:

- Required-column verification.
- Track-ID uniqueness.
- Duplicate-row detection.
- Release-date validity.
- Release-year consistency.
- Required text-field checks.
- Numeric feature range checks.
- Non-negative streaming counts.
- Expected record-count verification.
- Outlier-retention verification.

The recorded validation result was 18 passed checks and zero failed checks.

## 6. Automated Testing

Pytest is used for unit testing reusable data-quality functions.

The automated tests cover:

1. Duplicate track removal.
2. Missing and invalid release-date handling.
3. Popularity outlier detection.
4. Retention of outlier records.
5. Handling of normal popularity values.

The recorded test result was five passing tests.

## 7. Oracle Database Design

The cleaned data is stored in Oracle Database 26ai Free.

A star schema was selected to simplify analytical querying.

The schema includes:

- DIM_ARTISTS
- DIM_GENRES
- DIM_DATE
- FACT_TRACKS

Dimension records are loaded before the fact records to maintain referential integrity.

## 8. Python-to-Oracle ETL

The ETL process is implemented using Python and the python-oracledb library.

### Extraction

The processed CSV is read using Pandas.

### Transformation

The pipeline:

- Checks required columns.
- Checks unique track identifiers.
- Validates release dates.
- Extracts unique artists, genres, and dates.
- Creates lookup mappings for generated dimension keys.
- Prepares fact-table records.

### Loading

Records are inserted in batches of 1,000.

The loading sequence is:

1. Artist dimension.
2. Genre dimension.
3. Date dimension.
4. Track fact table.

### Transaction Safety

The script checks the destination tables before loading.

It verifies record counts after insertion and commits only if the checks succeed. Errors trigger rollback handling.

The successful ETL run loaded:

- 62,391 artists.
- 12 genres.
- 4,018 dates.
- 85,000 tracks.

## 9. SQL Analytics

Oracle SQL is used to calculate analytical summaries.

The SQL analysis includes:

- Top artists by aggregated streams.
- Genre-level streaming performance.
- Yearly release trends.
- Country-level performance.
- Average popularity by genre.
- Audio-feature comparisons.
- Popularity and stream-count relationships.
- Explicit and non-explicit track comparisons.
- Popularity outlier analysis.

Four database views were created to support reusable reporting.

## 10. Advanced Python Analytics

Pandas, NumPy, Matplotlib, and Seaborn are used for deeper analysis.

The Python pipeline generates:

- Top 100 artist performance.
- Genre intelligence.
- Yearly trend summaries.
- Country performance.
- Popularity segments.
- Feature-correlation analysis.
- Audio-feature clusters.
- Track-to-cluster assignments.
- Automated analytical insights.
- Visual reports.

## 11. Machine Learning: K-Means Clustering

K-Means clustering is applied to selected audio features.

The implementation generates four clusters.

The objective is to group tracks with similar numerical audio characteristics.

These clusters represent mathematical groupings based on the selected features. They should not be interpreted as official music genres or human-verified musical categories.

## 12. Correlation Analysis

The project examines relationships between popularity and streaming counts.

Two correlations were calculated:

| Measurement | Correlation |
|---|---:|
| Popularity vs. raw stream count | 0.3575 |
| Popularity vs. log-transformed stream count | 0.7388 |

The difference illustrates the influence of skewed streaming-count distributions.

Correlation indicates association, not causation.

## 13. Power BI Dashboard Development

The cleaned and modeled data is connected to Power BI through Oracle Database.

Seven DAX measures are used:

- Total Tracks
- Total Artists
- Total Genres
- Total Streams
- Average Popularity
- Average Danceability
- Average Energy

The dashboard contains four pages:

### Page 1 — Music Overview

Displays overall KPIs and yearly performance.

### Page 2 — Artist & Genre Intelligence

Displays top artists, genre performance, average popularity, and artist details.

### Page 3 — Music Trends

Displays yearly releases, popularity trends, and relationships between audio features and popularity or streams.

### Page 4 — Geographic & Audio Intelligence

Displays country performance, audio characteristics by genre, and explicit-content comparisons.

Interactive slicers and visual cross-filtering support exploration.

## 14. Quality Assurance

The project uses several verification methods:

- Python dataset validation.
- Automated pytest unit tests.
- Oracle record-count verification.
- Analytical-view verification.
- Power BI relationship checks.
- Power BI slicer and visual-interaction tests.
- Comparison of Power BI KPIs with Oracle SQL results.

The verified Oracle summary metrics were:

| Metric | Result |
|---|---:|
| Total Tracks | 85,000 |
| Total Artists | 62,391 |
| Total Genres | 12 |
| Total Streams | 18,220,000,000 |
| Average Popularity | 48.16 |
| Average Danceability | 0.5207 |
| Average Energy | 0.5054 |

## 15. Data Interpretation and Limitations

The dataset's original provenance and authenticity have not been independently verified.

All stream counts, popularity values, and analytical conclusions are therefore interpreted as properties of the supplied dataset.

The project demonstrates the technical analytics workflow rather than making claims about verified real-world Spotify activity.

## 16. Conclusion

MusicPulse combines data engineering, database development, statistical analysis, machine learning, and business intelligence into one reproducible analytics workflow.

The methodology provides a foundation for future improvements, including verified data-source integration, predictive analytics, and selective reuse of historical insights in other applications.