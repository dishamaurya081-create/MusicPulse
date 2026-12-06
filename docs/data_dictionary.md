# MusicPulse — Data Dictionary

## 1. Overview

This document describes the fields used in the MusicPulse dataset, their meanings, data types, and analytical purposes.

The original dataset contains 19 columns. The cleaned dataset contains 22 columns after adding derived fields and a data-quality indicator.

## 2. Original Dataset Fields

| Column | Data Type | Description | Role |
|---|---|---|---|
| track_id | String | Unique identifier assigned to a track | Primary identifier |
| track_name | String | Name of the track | Descriptive |
| artist_name | String | Name of the artist | Descriptive |
| album_name | String | Album associated with the track | Descriptive |
| release_date | Date | Track release date | Time dimension |
| genre | String | Music genre classification | Category |
| duration_ms | Integer | Track duration in milliseconds | Audio feature |
| popularity | Numeric | Dataset-provided popularity score | Measure |
| danceability | Decimal | Danceability score | Audio feature |
| energy | Decimal | Energy score | Audio feature |
| key | Integer | Musical key encoded as an integer | Audio feature |
| loudness | Decimal | Loudness value in decibels | Audio feature |
| mode | Integer | Musical mode indicator | Audio feature |
| instrumentalness | Decimal | Instrumentalness score | Audio feature |
| tempo | Decimal | Track tempo in beats per minute | Audio feature |
| stream_count | Integer | Dataset-provided streaming count | Measure |
| country | String | Country associated with the record | Geographic dimension |
| explicit | Boolean/Integer | Explicit-content indicator | Classification |
| label | String | Record-label information | Descriptive |

## 3. Derived Fields

The cleaning pipeline adds the following fields:

| Column | Data Type | Description |
|---|---|---|
| popularity_is_outlier | Boolean | Indicates whether popularity was flagged as an outlier |
| release_year | Integer | Year extracted from release_date |
| release_month | Integer | Month extracted from release_date |

## 4. Oracle Database Schema

MusicPulse uses a star-schema model with three dimension tables and one fact table.

### 4.1 DIM_ARTISTS

| Column | Description |
|---|---|
| ARTIST_KEY | Generated primary key |
| ARTIST_NAME | Unique artist name |

### 4.2 DIM_GENRES

| Column | Description |
|---|---|
| GENRE_KEY | Generated primary key |
| GENRE_NAME | Unique genre name |

### 4.3 DIM_DATE

| Column | Description |
|---|---|
| DATE_KEY | Date identifier |
| FULL_DATE | Complete calendar date |
| RELEASE_YEAR | Release year |
| RELEASE_MONTH | Release month number |
| MONTH_NAME | Month name |
| QUARTER_NUMBER | Calendar quarter |
| DAY_OF_MONTH | Day number |

### 4.4 FACT_TRACKS

| Column | Description |
|---|---|
| TRACK_ID | Track identifier and primary key |
| TRACK_NAME | Track name |
| ALBUM_NAME | Album name |
| ARTIST_KEY | Foreign key to DIM_ARTISTS |
| GENRE_KEY | Foreign key to DIM_GENRES |
| DATE_KEY | Foreign key to DIM_DATE |
| DURATION_MS | Track duration in milliseconds |
| POPULARITY | Dataset-provided popularity score |
| STREAM_COUNT | Dataset-provided streaming count |
| DANCEABILITY | Danceability score |
| ENERGY | Energy score |
| MUSICAL_KEY | Musical key |
| LOUDNESS | Loudness in decibels |
| MODE_VALUE | Musical mode |
| INSTRUMENTALNESS | Instrumentalness score |
| TEMPO | Tempo in beats per minute |
| COUNTRY | Country associated with the record |
| EXPLICIT_FLAG | Explicit-content indicator |
| RECORD_LABEL | Record-label information |
| POPULARITY_IS_OUTLIER | Popularity outlier indicator |

## 5. Important Data Definitions

### Popularity

A numeric score supplied by the dataset. It is analyzed as a measure of relative popularity within the supplied records. Its source-specific meaning has not been independently verified.

### Stream Count

The streaming count supplied by the dataset. It is aggregated for artist, genre, year, and country analysis. It should not be interpreted as verified platform-wide listening activity.

### Danceability

A numerical audio characteristic describing how suitable a track is for dancing.

### Energy

A numerical audio characteristic representing the intensity and activity of a track.

### Instrumentalness

A numerical feature indicating the likelihood that a track contains no vocals.

### Tempo

The estimated speed of a track, measured in beats per minute.

### Musical Key

An integer representation of the track's musical key.

### Mode

A binary indicator representing major or minor musical mode in the supplied data.

## 6. Data-Quality Rules

The project applies these checks:

- Track identifiers must be unique.
- Exact duplicate records are not retained.
- Release dates must be valid.
- Track and artist names must be present after cleaning.
- Popularity must remain within the accepted 0–100 range.
- Danceability and energy must remain within 0–1.
- Instrumentalness must remain within 0–1.
- Tempo must remain within the configured 60–200 range.
- Duration must remain within the configured 90,000–420,000 millisecond range.
- Musical key must remain within 0–11.
- Mode must remain within 0–1.
- Streaming counts must be non-negative.
- Outliers are flagged for analysis rather than automatically deleted.

## 7. Naming Differences Between Python and Oracle

Some field names differ between the cleaned CSV and Oracle schema:

| Cleaned CSV | Oracle |
|---|---|
| key | MUSICAL_KEY |
| mode | MODE_VALUE |
| explicit | EXPLICIT_FLAG |
| label | RECORD_LABEL |
| artist_name | ARTIST_NAME in DIM_ARTISTS |
| genre | GENRE_NAME in DIM_GENRES |

## 8. Dataset Limitations

The source dataset's provenance and authenticity have not been independently verified. Its field names and values are treated as supplied dataset attributes, not as proof of official Spotify API definitions.

All analytical findings should be interpreted within the context of this dataset.