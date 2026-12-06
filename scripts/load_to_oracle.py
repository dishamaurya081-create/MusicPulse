
"""
MusicPulse: Load cleaned Spotify-style track data into Oracle.

Loads:
    DIM_ARTISTS
    DIM_GENRES
    DIM_DATE
    FACT_TRACKS

Safety:
    - Refuses to load if any target table already contains records.
    - Uses a single transaction.
    - Rolls back on failure.
"""

import os
import sys
from pathlib import Path
from datetime import datetime

import pandas as pd
import oracledb
from dotenv import load_dotenv


# --------------------------------------------------
# PROJECT PATHS AND SETTINGS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "musicpulse_tracks_cleaned.csv"
)

BATCH_SIZE = 1000

TABLES = [
    "DIM_ARTISTS",
    "DIM_GENRES",
    "DIM_DATE",
    "FACT_TRACKS",
]


# --------------------------------------------------
# ENVIRONMENT CONFIGURATION
# --------------------------------------------------

load_dotenv(PROJECT_ROOT / ".env")

DB_USER = os.getenv("ORACLE_USER")
DB_PASSWORD = os.getenv("ORACLE_PASSWORD")
DB_DSN = os.getenv("ORACLE_DSN")

if not DB_USER or not DB_PASSWORD or not DB_DSN:
    sys.exit(
        "ERROR: Oracle configuration is incomplete. "
        "Check the .env file."
    )


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def clean_value(value):
    """Convert pandas/numpy values into Oracle-compatible values."""

    if pd.isna(value):
        return None

    if hasattr(value, "item"):
        value = value.item()

    if isinstance(value, bool):
        return int(value)

    return value


def get_table_count(cursor, table_name):
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    return cursor.fetchone()[0]


def insert_in_batches(cursor, sql, rows, description):
    """Insert records in batches and report progress."""

    total = len(rows)

    for start in range(0, total, BATCH_SIZE):
        batch = rows[start:start + BATCH_SIZE]
        cursor.executemany(sql, batch)

        completed = min(start + BATCH_SIZE, total)

        print(
            f"\r{description}: {completed:,}/{total:,}",
            end="",
            flush=True,
        )

    if total:
        print()


# --------------------------------------------------
# MAIN ETL PROCESS
# --------------------------------------------------

def main():

    print("=" * 60)
    print("MUSICPULSE - PYTHON TO ORACLE ETL")
    print("=" * 60)

    if not CSV_PATH.exists():
        sys.exit(f"ERROR: Cleaned CSV not found: {CSV_PATH}")

    print("\nReading cleaned dataset...")

    df = pd.read_csv(CSV_PATH)

    print(f"Dataset rows: {len(df):,}")
    print(f"Dataset columns: {len(df.columns)}")

    if df.empty:
        sys.exit("ERROR: Dataset is empty.")

    required_columns = [
        "track_id",
        "track_name",
        "artist_name",
        "album_name",
        "release_date",
        "genre",
        "duration_ms",
        "popularity",
        "danceability",
        "energy",
        "key",
        "loudness",
        "mode",
        "instrumentalness",
        "tempo",
        "stream_count",
        "country",
        "explicit",
        "label",
        "popularity_is_outlier",
    ]

    missing = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing:
        sys.exit(f"ERROR: Missing columns: {missing}")

    # Clean important text fields.
    for column in [
        "track_id",
        "artist_name",
        "genre",
    ]:
        df[column] = df[column].astype("string").str.strip()

        if df[column].isna().any() or (df[column] == "").any():
            sys.exit(
                f"ERROR: Missing or blank values in {column}."
            )

    # Track IDs must be unique.
    if df["track_id"].duplicated().any():
        sys.exit("ERROR: Duplicate track IDs detected.")

    # Parse dates.
    df["release_date"] = pd.to_datetime(
        df["release_date"],
        errors="coerce",
    )

    if df["release_date"].isna().any():
        sys.exit("ERROR: Invalid release dates detected.")

    # Create database date keys.
    df["date_key"] = (
        df["release_date"].dt.strftime("%Y%m%d").astype(int)
    )

    # Prepare unique dimensions.
    artists = sorted(df["artist_name"].unique().tolist())
    genres = sorted(df["genre"].unique().tolist())

    unique_dates = (
        df[["date_key", "release_date"]]
        .drop_duplicates(subset=["date_key"])
        .sort_values("date_key")
    )

    print(f"\nUnique artists: {len(artists):,}")
    print(f"Unique genres: {len(genres):,}")
    print(f"Unique release dates: {len(unique_dates):,}")

    # Connect to Oracle.
    print("\nConnecting to Oracle Database...")

    connection = oracledb.connect(
        user=DB_USER,
        password=DB_PASSWORD,
        dsn=DB_DSN,
    )

    print("Oracle connection successful.")

    cursor = connection.cursor()

    try:
        # Confirm database identity.
        cursor.execute("""
            SELECT
                USER,
                SYS_CONTEXT('USERENV', 'CON_NAME')
            FROM DUAL
        """)

        current_user, container_name = cursor.fetchone()

        print(f"Connected user: {current_user}")
        print(f"Container: {container_name}")

        if current_user.upper() != "MUSICPULSE":
            raise RuntimeError(
                "Connected user is not MUSICPULSE."
            )

        if container_name.upper() != "FREEPDB1":
            raise RuntimeError(
                "Connected container is not FREEPDB1."
            )

        # Safety check: do not duplicate existing data.
        print("\nChecking target tables...")

        existing_counts = {}

        for table in TABLES:
            count = get_table_count(cursor, table)
            existing_counts[table] = count
            print(f"{table}: {count:,} records")

        if any(existing_counts.values()):
            raise RuntimeError(
                "At least one target table already contains data. "
                "No records were inserted. Stop and inspect the "
                "tables before proceeding."
            )

        # --------------------------------------------------
        # 1. LOAD ARTIST DIMENSION
        # --------------------------------------------------

        print("\n[1/4] Loading DIM_ARTISTS...")

        artist_sql = """
            INSERT INTO DIM_ARTISTS (ARTIST_NAME)
            VALUES (:1)
        """

        artist_rows = [(artist,) for artist in artists]

        insert_in_batches(
            cursor,
            artist_sql,
            artist_rows,
            "Artists",
        )

        cursor.execute("""
            SELECT ARTIST_NAME, ARTIST_KEY
            FROM DIM_ARTISTS
        """)

        artist_map = {
            name: key for name, key in cursor.fetchall()
        }

        # --------------------------------------------------
        # 2. LOAD GENRE DIMENSION
        # --------------------------------------------------

        print("\n[2/4] Loading DIM_GENRES...")

        genre_sql = """
            INSERT INTO DIM_GENRES (GENRE_NAME)
            VALUES (:1)
        """

        genre_rows = [(genre,) for genre in genres]

        insert_in_batches(
            cursor,
            genre_sql,
            genre_rows,
            "Genres",
        )

        cursor.execute("""
            SELECT GENRE_NAME, GENRE_KEY
            FROM DIM_GENRES
        """)

        genre_map = {
            name: key for name, key in cursor.fetchall()
        }

        # --------------------------------------------------
        # 3. LOAD DATE DIMENSION
        # --------------------------------------------------

        print("\n[3/4] Loading DIM_DATE...")

        date_sql = """
            INSERT INTO DIM_DATE (
                DATE_KEY,
                FULL_DATE,
                RELEASE_YEAR,
                RELEASE_MONTH,
                MONTH_NAME,
                QUARTER_NUMBER,
                DAY_OF_MONTH
            )
            VALUES (
                :1, :2, :3, :4, :5, :6, :7
            )
        """

        date_rows = []

        for row in unique_dates.itertuples(index=False):
            release_date = row.release_date.to_pydatetime()

            date_rows.append((
                int(row.date_key),
                release_date,
                release_date.year,
                release_date.month,
                release_date.strftime("%B"),
                ((release_date.month - 1) // 3) + 1,
                release_date.day,
            ))

        insert_in_batches(
            cursor,
            date_sql,
            date_rows,
            "Dates",
        )

        # --------------------------------------------------
        # 4. LOAD FACT TABLE
        # --------------------------------------------------

        print("\n[4/4] Loading FACT_TRACKS...")

        df["artist_key"] = df["artist_name"].map(artist_map)
        df["genre_key"] = df["genre"].map(genre_map)

        if df["artist_key"].isna().any():
            raise RuntimeError("Some artist keys could not be mapped.")

        if df["genre_key"].isna().any():
            raise RuntimeError("Some genre keys could not be mapped.")

        fact_columns = [
            "track_id",
            "track_name",
            "album_name",
            "artist_key",
            "genre_key",
            "date_key",
            "duration_ms",
            "popularity",
            "stream_count",
            "danceability",
            "energy",
            "key",
            "loudness",
            "mode",
            "instrumentalness",
            "tempo",
            "country",
            "explicit",
            "label",
            "popularity_is_outlier",
        ]

        fact_df = df[fact_columns].copy()

        fact_df = fact_df.rename(columns={
            "key": "musical_key",
            "mode": "mode_value",
            "explicit": "explicit_flag",
            "label": "record_label",
        })

        fact_sql = """
            INSERT INTO FACT_TRACKS (
                TRACK_ID,
                TRACK_NAME,
                ALBUM_NAME,
                ARTIST_KEY,
                GENRE_KEY,
                DATE_KEY,
                DURATION_MS,
                POPULARITY,
                STREAM_COUNT,
                DANCEABILITY,
                ENERGY,
                MUSICAL_KEY,
                LOUDNESS,
                MODE_VALUE,
                INSTRUMENTALNESS,
                TEMPO,
                COUNTRY,
                EXPLICIT_FLAG,
                RECORD_LABEL,
                POPULARITY_IS_OUTLIER
            )
            VALUES (
                :1, :2, :3, :4, :5,
                :6, :7, :8, :9, :10,
                :11, :12, :13, :14, :15,
                :16, :17, :18, :19, :20
            )
        """

        fact_rows = [
            tuple(clean_value(value) for value in row)
            for row in fact_df.itertuples(
                index=False,
                name=None,
            )
        ]

        insert_in_batches(
            cursor,
            fact_sql,
            fact_rows,
            "Tracks",
        )

        # --------------------------------------------------
        # VERIFY BEFORE COMMIT
        # --------------------------------------------------

        print("\nChecking inserted record counts...")

        final_counts = {}

        for table in TABLES:
            count = get_table_count(cursor, table)
            final_counts[table] = count
            print(f"{table}: {count:,}")

        if final_counts["FACT_TRACKS"] != len(df):
            raise RuntimeError(
                "Fact table row count does not match CSV row count."
            )

        if final_counts["DIM_ARTISTS"] != len(artists):
            raise RuntimeError("Artist count verification failed.")

        if final_counts["DIM_GENRES"] != len(genres):
            raise RuntimeError("Genre count verification failed.")

        if final_counts["DIM_DATE"] != len(unique_dates):
            raise RuntimeError("Date count verification failed.")

        connection.commit()

        print("\n" + "=" * 60)
        print("ETL COMPLETED SUCCESSFULLY")
        print("=" * 60)

        print(f"Tracks loaded: {final_counts['FACT_TRACKS']:,}")
        print(f"Artists loaded: {final_counts['DIM_ARTISTS']:,}")
        print(f"Genres loaded: {final_counts['DIM_GENRES']:,}")
        print(f"Dates loaded: {final_counts['DIM_DATE']:,}")

    except Exception:
        connection.rollback()
        print("\nERROR: ETL failed. Transaction rolled back.")
        raise

    finally:
        cursor.close()
        connection.close()
        print("\nOracle connection closed.")


if __name__ == "__main__":
    main()
