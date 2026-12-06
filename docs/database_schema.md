# MusicPulse — Database Schema Documentation

## 1. Overview

MusicPulse uses Oracle Database 26ai Free as its relational database.

The database follows a star-schema architecture, separating descriptive information into dimension tables and measurable track information into a central fact table.

The schema contains four primary tables:

- DIM_ARTISTS
- DIM_GENRES
- DIM_DATE
- FACT_TRACKS

Four analytical views provide summarized information for reporting and business intelligence.

## 2. Star Schema Architecture

The central FACT_TRACKS table stores track-level information.

It connects to three dimension tables:

- DIM_ARTISTS through ARTIST_KEY.
- DIM_GENRES through GENRE_KEY.
- DIM_DATE through DATE_KEY.

Each dimension table has a one-to-many relationship with FACT_TRACKS.

## 3. Dimension Tables

### 3.1 DIM_ARTISTS

**Purpose:** Stores unique artist information.

| Column | Data Type / Role | Description |
|---|---|---|
| ARTIST_KEY | Generated primary key | Unique artist identifier |
| ARTIST_NAME | Unique text | Artist name |

Primary key: ARTIST_KEY

Unique constraint: ARTIST_NAME

### 3.2 DIM_GENRES

**Purpose:** Stores unique music genre information.

| Column | Data Type / Role | Description |
|---|---|---|
| GENRE_KEY | Generated primary key | Unique genre identifier |
| GENRE_NAME | Unique text | Genre name |

Primary key: GENRE_KEY

Unique constraint: GENRE_NAME

### 3.3 DIM_DATE

**Purpose:** Stores calendar attributes associated with track release dates.

| Column | Description |
|---|---|
| DATE_KEY | Date identifier and primary key |
| FULL_DATE | Complete release date |
| RELEASE_YEAR | Calendar year |
| RELEASE_MONTH | Month number |
| MONTH_NAME | Month name |
| QUARTER_NUMBER | Calendar quarter |
| DAY_OF_MONTH | Day of month |

Primary key: DATE_KEY

## 4. Fact Table

### FACT_TRACKS

**Purpose:** Stores track-level measures and descriptive attributes.

| Column | Description |
|---|---|
| TRACK_ID | Unique track identifier and primary key |
| TRACK_NAME | Track name |
| ALBUM_NAME | Album name |
| ARTIST_KEY | Artist dimension foreign key |
| GENRE_KEY | Genre dimension foreign key |
| DATE_KEY | Date dimension foreign key |
| DURATION_MS | Track duration |
| POPULARITY | Dataset-provided popularity score |
| STREAM_COUNT | Dataset-provided streaming count |
| DANCEABILITY | Danceability feature |
| ENERGY | Energy feature |
| MUSICAL_KEY | Musical key |
| LOUDNESS | Loudness |
| MODE_VALUE | Musical mode |
| INSTRUMENTALNESS | Instrumentalness |
| TEMPO | Tempo |
| COUNTRY | Country associated with the record |
| EXPLICIT_FLAG | Explicit-content indicator |
| RECORD_LABEL | Record label |
| POPULARITY_IS_OUTLIER | Popularity outlier flag |

Primary key: TRACK_ID

Foreign keys:

- ARTIST_KEY references DIM_ARTISTS(ARTIST_KEY).
- GENRE_KEY references DIM_GENRES(GENRE_KEY).
- DATE_KEY references DIM_DATE(DATE_KEY).

## 5. Relationships

| Parent Table | Parent Key | Child Table | Foreign Key | Cardinality |
|---|---|---|---|---|
| DIM_ARTISTS | ARTIST_KEY | FACT_TRACKS | ARTIST_KEY | 1 to many |
| DIM_GENRES | GENRE_KEY | FACT_TRACKS | GENRE_KEY | 1 to many |
| DIM_DATE | DATE_KEY | FACT_TRACKS | DATE_KEY | 1 to many |

Each track references one artist, one genre, and one release date in the current dataset design.

## 6. Database Indexes

The project creates indexes to support commonly used analytical queries.

| Index | Table | Column |
|---|---|---|
| IDX_TRACK_ARTIST | FACT_TRACKS | ARTIST_KEY |
| IDX_TRACK_GENRE | FACT_TRACKS | GENRE_KEY |
| IDX_TRACK_DATE | FACT_TRACKS | DATE_KEY |
| IDX_TRACK_POPULARITY | FACT_TRACKS | POPULARITY |
| IDX_TRACK_STREAMS | FACT_TRACKS | STREAM_COUNT |

These indexes support joins, filtering, and aggregation workloads.

## 7. Analytical Views

### VW_TOP_ARTISTS

Summarizes artist performance using:

- Artist name
- Total tracks
- Total streams
- Average popularity

The view is limited to the top 10 artists by aggregated stream count.

### VW_GENRE_ANALYTICS

Summarizes genre-level information, including track counts, streaming totals, and popularity metrics.

### VW_YEARLY_TRENDS

Provides yearly summaries based on track release dates and associated measures.

### VW_COUNTRY_ANALYTICS

Aggregates track and streaming performance by country.

## 8. ETL Loading Sequence

The Python ETL pipeline loads data in the following order:

1. DIM_ARTISTS
2. DIM_GENRES
3. DIM_DATE
4. FACT_TRACKS

This order ensures that dimension records exist before their corresponding foreign keys are inserted into the fact table.

Data is inserted in batches, and the transaction is committed only after record-count verification succeeds.

## 9. Database Record Counts

The verified database counts from the completed ETL run are:

| Database Object | Records |
|---|---:|
| DIM_ARTISTS | 62,391 |
| DIM_GENRES | 12 |
| DIM_DATE | 4,018 |
| FACT_TRACKS | 85,000 |

Analytical view counts:

| View | Expected Records |
|---|---:|
| VW_TOP_ARTISTS | 10 |
| VW_GENRE_ANALYTICS | 12 |
| VW_YEARLY_TRENDS | 11 |
| VW_COUNTRY_ANALYTICS | 10 |

## 10. Power BI Integration

Power BI connects to Oracle using the database service:

**Host:** localhost:1521  
**Service:** FREEPDB1  
**Schema:** MUSICPULSE

The Power BI model uses the same three dimension-to-fact relationships.

The relationships use single-direction filtering from dimension tables to FACT_TRACKS.

## 11. Design Benefits

- Reduced duplication of descriptive information.
- Clear separation of dimensions and measures.
- Efficient analytical joins.
- Easier reporting and aggregation.
- Reusable database views.
- Direct compatibility with Power BI.

## 12. Limitations

The current schema assumes one artist and one genre per track because that is how the supplied dataset is structured.

A future version supporting multiple artists or multiple genre assignments per track may require bridge tables.

The database stores the supplied dataset's streaming values; it does not independently verify their real-world authenticity.