# MusicPulse — Limitations & Future Scope

## 1. Introduction

MusicPulse is an end-to-end music data analytics project developed using Python, Oracle Database, SQL, machine learning, and Power BI.

Although the current implementation demonstrates a complete analytics workflow, certain limitations remain. This document identifies those limitations and describes possible future improvements.

## 2. Current Project Limitations

### 2.1 Dataset Authenticity

The original dataset source and authenticity have not been independently verified.

Some track and artist names, as well as streaming-count distributions, require further investigation.

Therefore, the project treats all records as supplied analytical data rather than verified Spotify listening records.

### 2.2 Dataset Coverage

The current dataset contains:

- 85,000 tracks.
- 62,391 distinct artists.
- 12 genres.
- 10 countries.
- Release dates from 2015 to 2025.

This coverage is limited to the records and categories present in the supplied dataset.

It does not necessarily represent the full music industry or all streaming platforms.

### 2.3 Static Dataset

The current pipeline processes a local CSV dataset.

It does not automatically collect live music data or continuously update streaming statistics.

### 2.4 Streaming Metrics

Streaming counts are treated as numerical values supplied by the dataset.

Their collection methodology, platform coverage, and real-world accuracy have not been independently established.

### 2.5 Popularity Metrics

Popularity is analyzed as a dataset-provided numerical score.

Its original calculation method and relationship to any particular streaming platform are not independently verified.

### 2.6 Machine Learning Limitations

K-Means clustering produces four groups based on selected audio features.

The resulting clusters are mathematical groupings and do not automatically correspond to recognizable musical genres or listener preferences.

Additional evaluation would be needed before using them in a recommendation system.

### 2.7 Predictive Analytics

The current implementation focuses on descriptive and exploratory analytics.

It does not yet include a validated forecasting model for future popularity or streaming activity.

### 2.8 Database Scalability

The current implementation uses Oracle Database 26ai Free and a local development environment.

A larger production deployment could require additional performance tuning, monitoring, backup procedures, and infrastructure.

## 3. Future Scope

### 3.1 Verified Data Sources

Integrate datasets with documented provenance, suitable licensing, and reliable collection methods.

Potential sources could include:

- Official music-platform APIs where access is permitted.
- Publicly documented research datasets.
- Licensed music analytics datasets.

### 3.2 Automated Data Ingestion

Develop scheduled ingestion pipelines to retrieve and process updated data automatically.

### 3.3 Predictive Analytics

Explore machine learning models for:

- Popularity estimation.
- Streaming trend forecasting.
- Genre classification.
- Artist performance prediction.

Models should be evaluated using suitable validation data and performance metrics.

### 3.4 Recommendation Intelligence

Investigate recommendation methods based on:

- Audio-feature similarity.
- Genre preferences.
- Artist similarity.
- Historical performance patterns.

### 3.5 Advanced Clustering

Experiment with additional clustering techniques and evaluate cluster quality using appropriate metrics.

### 3.6 Dashboard Enhancements

Future dashboard improvements could include:

- Additional drill-through pages.
- More detailed trend comparisons.
- Forecasting visualizations.
- Automated refresh.
- Expanded data-quality monitoring.

### 3.7 VibeCut-AI Integration

MusicPulse is being developed as an independent academic and portfolio project.

After the standalone project is complete, selected historical analytics may be exported for potential integration with VibeCut-AI.

Possible outputs include:

- Historical genre performance.
- Artist performance summaries.
- Audio-feature profiles.
- Track similarity groupings.
- Yearly trend summaries.

MusicPulse would complement VibeCut's existing trend-discovery capabilities rather than duplicate or replace them.

## 4. Conclusion

The current MusicPulse implementation provides a working foundation for end-to-end music data analytics.

Its limitations are primarily related to dataset provenance, live data availability, predictive modeling, and production scalability.

Addressing these areas in future versions can improve the reliability, analytical depth, and practical applicability of the platform.