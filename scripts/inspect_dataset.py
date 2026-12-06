
from pathlib import Path
import json
import pandas as pd

# Project paths
ROOT = Path(__file__).resolve().parents[1]

DATA_FILE = ROOT / "data" / "raw" / "spotify_2015_2025_85k.csv"
REPORT_DIR = ROOT / "data" / "reports"

REPORT_DIR.mkdir(parents=True, exist_ok=True)

REQUIRED_COLUMNS = [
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
]


def inspect_dataset():

    print("=" * 60)
    print("             MUSIC PULSE DATA INSPECTOR")
    print("=" * 60)

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {DATA_FILE}"
        )

    print("\nLoading dataset...")

    df = pd.read_csv(DATA_FILE)

    print("\nDataset loaded successfully.")

    # 1. Basic information
    rows, columns = df.shape

    print("\n[1] DATASET OVERVIEW")
    print(f"Rows: {rows:,}")
    print(f"Columns: {columns}")

    # 2. Required column validation
    missing_columns = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    extra_columns = [
        col for col in df.columns
        if col not in REQUIRED_COLUMNS
    ]

    print("\n[2] COLUMN VALIDATION")
    print(f"Missing required columns: {missing_columns}")
    print(f"Unexpected columns: {extra_columns}")

    # 3. Missing values
    missing = df.isnull().sum()

    print("\n[3] MISSING VALUES")
    print(missing[missing > 0])

    missing_report = pd.DataFrame({
        "column": missing.index,
        "missing_count": missing.values,
        "missing_percentage": (
            missing.values / rows * 100
        ).round(2)
    })

    missing_report.to_csv(
        REPORT_DIR / "missing_values.csv",
        index=False
    )

    # 4. Duplicate checks
    duplicate_rows = int(df.duplicated().sum())

    duplicate_track_ids = int(
        df["track_id"].duplicated().sum()
    )

    print("\n[4] DUPLICATE CHECK")
    print(f"Duplicate rows: {duplicate_rows}")
    print(f"Duplicate track IDs: {duplicate_track_ids}")

    # 5. Date validation
    dates = pd.to_datetime(
        df["release_date"],
        errors="coerce"
    )

    invalid_dates = int(dates.isna().sum())

    print("\n[5] DATE VALIDATION")
    print(f"Invalid dates: {invalid_dates}")

    # 6. Numerical summary
    numeric = df.select_dtypes(include="number")

    numeric_summary = numeric.describe().T

    numeric_summary.to_csv(
        REPORT_DIR / "numeric_summary.csv"
    )

    print("\n[6] NUMERICAL SUMMARY")
    print(numeric_summary.to_string())

    # 7. Categorical summary
    categorical_columns = [
        "genre",
        "country",
        "artist_name",
        "label"
    ]

    categorical_summary = []

    for column in categorical_columns:

        categorical_summary.append({
            "column": column,
            "unique_values": int(df[column].nunique()),
            "most_common_value": str(
                df[column].mode().iloc[0]
                if not df[column].mode().empty
                else None
            )
        })

    categorical_df = pd.DataFrame(
        categorical_summary
    )

    categorical_df.to_csv(
        REPORT_DIR / "categorical_summary.csv",
        index=False
    )

    # 8. Stream count distribution
    stream_distribution = (
        df["stream_count"]
        .value_counts()
        .head(15)
    )

    print("\n[7] MOST COMMON STREAM COUNTS")
    print(stream_distribution.to_string())

    # 9. Basic data quality flags
    quality_flags = []

    if duplicate_rows > 0:
        quality_flags.append(
            "Exact duplicate records detected"
        )

    if duplicate_track_ids > 0:
        quality_flags.append(
            "Duplicate track identifiers detected"
        )

    if invalid_dates > 0:
        quality_flags.append(
            "Invalid release dates detected"
        )

    if "popularity" in df.columns:
        if not df["popularity"].between(0, 100).all():
            quality_flags.append(
                "Popularity outside expected 0-100 range"
            )

    if "stream_count" in df.columns:
        if (df["stream_count"] < 0).any():
            quality_flags.append(
                "Negative stream counts detected"
            )

    # Repeated round-number stream counts are a review flag,
    # not proof that data is synthetic.
    round_number_share = float(
        df["stream_count"].mod(1000).eq(0).mean() * 100
    )

    if round_number_share > 50:
        quality_flags.append(
            "High concentration of stream counts "
            "on multiples of 1000; investigate provenance"
        )

    # 10. Save main report
    overview = {
        "project": "MusicPulse",
        "dataset": DATA_FILE.name,
        "total_records": int(rows),
        "total_columns": int(columns),
        "missing_required_columns": missing_columns,
        "duplicate_rows": duplicate_rows,
        "duplicate_track_ids": duplicate_track_ids,
        "invalid_release_dates": invalid_dates,
        "unique_artists": int(df["artist_name"].nunique()),
        "unique_genres": int(df["genre"].nunique()),
        "unique_countries": int(df["country"].nunique()),
        "minimum_release_date": (
            str(dates.min().date())
            if dates.notna().any() else None
        ),
        "maximum_release_date": (
            str(dates.max().date())
            if dates.notna().any() else None
        ),
        "round_number_stream_count_percentage": round(
            round_number_share, 2
        ),
        "quality_flags": quality_flags
    }

    with open(
        REPORT_DIR / "dataset_overview.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            overview,
            file,
            indent=4
        )

    print("\n[8] QUALITY FLAGS")

    if quality_flags:
        for flag in quality_flags:
            print(f"WARNING: {flag}")
    else:
        print("No basic quality flags detected.")

    print("\nReports saved to:")
    print(REPORT_DIR)

    print("\n" + "=" * 60)
    print("       DATASET INSPECTION COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    inspect_dataset()
