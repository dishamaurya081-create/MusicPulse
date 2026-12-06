# MusicPulse — Analytical Insights Report

## 1. Executive Summary

MusicPulse analyzes a dataset containing 85,000 music-track records across 12 genres, 62,391 artists, and 10 countries.

The analysis uses Python, Oracle SQL, statistical methods, machine learning, and Power BI to examine artist performance, genre distribution, yearly trends, geographic patterns, and audio characteristics.

This report summarizes the findings generated from the current development dataset.

**Important:** The dataset's original provenance and authenticity have not been independently verified. These findings describe the supplied dataset and should not be interpreted as verified Spotify or real-world music-industry statistics.

## 2. Dataset Overview

| Metric | Result |
|---|---:|
| Total Tracks | 85,000 |
| Unique Artists | 62,391 |
| Unique Genres | 12 |
| Countries | 10 |
| Total Dataset Streams | 18,220,000,000 |
| Average Popularity | 48.16 |
| Average Danceability | 0.5207 |
| Average Energy | 0.5054 |

## 3. Artist Performance Analysis

The artist analysis aggregates track counts, streaming values, and average popularity.

### Top Artist in the Dataset

| Metric | Result |
|---|---:|
| Artist | Anthony Walker |
| Tracks | 5 |
| Total Streams | 40,008,000 |
| Average Popularity | 62.4 |

Other high-ranking artists in the generated results include Peter Hall, Rebecca Brown, Kimberly Smith, and Jason Owens.

### Observation

Artist performance varies across the dataset. Aggregating streaming counts provides a way to identify artists with comparatively high performance within the available records.

## 4. Genre Performance Analysis

The genre analysis groups records by genre and compares track counts and aggregated streaming values.

### Leading Genre

| Metric | Result |
|---|---:|
| Genre | Hip-Hop |
| Track Count | 7,160 |
| Total Streams | 1,906,762,000 |

### Observation

Hip-Hop has the largest aggregated streaming total in the reported results.

Genre-level aggregation helps compare the distribution and performance of different music categories.

## 5. Yearly Music Trends

The dataset contains release dates spanning 2015 through 2025.

The yearly analysis groups tracks by release year and examines track counts and popularity trends.

### Observation

The reported yearly track counts are approximately within the 7,400–7,900 range.

Yearly analysis provides a way to examine how the dataset's release distribution changes over time.

## 6. Geographic Performance

The country analysis aggregates track counts and streaming values across 10 countries.

### Leading Country by Dataset Streams

| Metric | Result |
|---|---:|
| Country | Japan |
| Total Streams | Approximately 2,012,958,000 |

### Observation

Japan has the highest aggregated streaming count in the reported country analysis.

Country-level comparisons help explore geographic differences in the supplied records.

## 7. Popularity and Streaming Correlation

The project calculates Pearson correlation between popularity and streaming counts.

| Analysis | Correlation |
|---|---:|
| Popularity vs. Raw Streams | 0.3575 |
| Popularity vs. Log-transformed Streams | 0.7388 |

### Interpretation

The raw streaming-count correlation indicates a positive but comparatively moderate linear association.

After logarithmic transformation, the correlation is stronger.

This suggests that the highly skewed distribution of streaming counts influences the relationship measured using raw values.

Correlation does not establish causation.

## 8. Popularity Outlier Analysis

The cleaning and analytics pipeline identifies unusually high popularity values.

| Category | Tracks |
|---|---:|
| Popularity Outliers | 1,806 |
| Normal Popularity Records | 83,194 |
| Total | 85,000 |

The average popularity of flagged outliers is approximately 90.83, compared with approximately 47.24 for the remaining records.

### Observation

Outlier records have substantially higher average popularity in this dataset.

They were retained rather than deleted, allowing separate examination of unusual observations.

## 9. Audio Feature Analysis

The project analyzes audio characteristics including:

- Danceability
- Energy
- Instrumentalness
- Tempo
- Loudness
- Musical key
- Musical mode

The analysis includes feature comparisons across genres, correlation analysis, and clustering.

These measurements support exploration of how tracks differ in their numerical audio characteristics.

## 10. K-Means Clustering Results

K-Means clustering was applied to selected audio features.

The model generated four clusters.

### Interpretation

The four groups represent tracks with similar numerical feature patterns according to the selected inputs and clustering configuration.

They are analytical groupings, not official genres or verified listening-behavior categories.

The cluster assignments can be used for further exploratory analysis.

## 11. Power BI Dashboard Findings

The Power BI dashboard provides four analytical views:

| Dashboard Page | Main Focus |
|---|---|
| Music Overview | Overall KPIs and yearly performance |
| Artist & Genre Intelligence | Artist rankings and genre comparisons |
| Music Trends | Yearly releases, popularity, and audio relationships |
| Geographic & Audio Intelligence | Country performance and audio characteristics |

Interactive slicers allow users to explore the data by release year, genre, and country.

## 12. Key Project Findings

1. The dataset contains 85,000 track records across 12 genres and 10 countries.
2. Hip-Hop has the highest aggregated genre streaming count in the reported results.
3. Anthony Walker ranks first in the generated artist performance results.
4. Japan has the highest aggregated country streaming count in the reported results.
5. Log-transforming stream counts produces a stronger measured correlation with popularity than using raw stream counts.
6. Popularity outliers have a substantially higher average popularity score.
7. K-Means clustering groups tracks into four audio-feature clusters.

## 13. Analytical Limitations

- The dataset source and authenticity remain unverified.
- Streaming counts should not be treated as confirmed platform statistics.
- Popularity scores may not follow any independently verified platform-specific definition.
- Correlation does not imply causation.
- K-Means results depend on feature selection and preprocessing.
- The current analysis is descriptive and exploratory rather than a validated forecasting model.

## 14. Conclusion

MusicPulse demonstrates how a structured music dataset can be transformed into analytical insights through Python data processing, Oracle SQL, machine learning, and interactive Power BI reporting.

The project provides practical experience in data cleaning, database design, ETL development, statistical analysis, visualization, and quality assurance.

Future improvements can include verified data sources, additional features, predictive modeling, and expanded analytics.