
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.musicpulse.validation.rules import (
    remove_duplicate_tracks,
    clean_release_dates,
    detect_popularity_outliers,
)


INPUT_FILE = ROOT / "data" / "raw" / "spotify_2015_2025_85k.csv"
OUTPUT_DIR = ROOT / "data" / "processed"
REPORT_DIR = ROOT / "reports" / "data_quality"

OUTPUT_FILE = OUTPUT_DIR / "musicpulse_tracks_cleaned.csv"
REPORT_FILE = REPORT_DIR / "cleaning_report.json"

REQUIRED_COLUMNS = [
    "track_id", "track_name", "artist_name", "album_name",
    "release_date", "genre", "duration_ms", "popularity",
    "danceability", "energy", "key", "loudness", "mode",
    "instrumentalness", "tempo", "stream_count", "country",
    "explicit", "label",
]

NUMERIC_COLUMNS = [
    "duration_ms", "popularity", "danceability", "energy",
    "key", "loudness", "mode", "instrumentalness",
    "tempo", "stream_count", "explicit",
]


def main():
    print("=" * 60)
    print("             MUSIC PULSE DATA CLEANER")
    print("=" * 60)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Dataset not found: {INPUT_FILE}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    print("\nLoading original dataset...")
    df = pd.read_csv(INPUT_FILE)

    original_rows = len(df)

    print(f"Loaded {original_rows:,} rows and {len(df.columns)} columns.")

    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]

    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")

    report = {
        "input_file": str(INPUT_FILE),
        "original_rows": original_rows,
        "actions": {},
        "warnings": [],
    }

    # 1. Remove duplicate tracks using track_id.
    df, duplicate_tracks_removed = remove_duplicate_tracks(df)

    report["actions"]["duplicate_tracks_removed"] = (
        duplicate_tracks_removed
    )

    # 2. Clean text fields.
    text_columns = [
        "track_id", "track_name", "artist_name",
        "album_name", "genre", "country", "label",
    ]

    for column in text_columns:
        df[column] = df[column].astype("string").str.strip()
        df[column] = df[column].replace("", pd.NA)

    # 3. Replace missing display names.
    missing_track_names = int(df["track_name"].isna().sum())
    missing_album_names = int(df["album_name"].isna().sum())

    df["track_name"] = df["track_name"].fillna("Unknown Track")
    df["album_name"] = df["album_name"].fillna("Unknown Album")

    report["actions"]["missing_track_names_filled"] = missing_track_names
    report["actions"]["missing_album_names_filled"] = missing_album_names

    # 4. Clean release dates using the tested validation rule.
    df, invalid_dates_removed = clean_release_dates(df)

    report["actions"]["invalid_date_rows_removed"] = invalid_dates_removed

    # 5. Convert numerical columns.
    for column in NUMERIC_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    # 6. Validate numerical ranges.
    valid_ranges = {
        "duration_ms": (1, 1_800_000),
        "popularity": (0, 100),
        "danceability": (0, 1),
        "energy": (0, 1),
        "key": (0, 11),
        "loudness": (-100, 10),
        "mode": (0, 1),
        "instrumentalness": (0, 1),
        "tempo": (1, 300),
        "stream_count": (0, None),
        "explicit": (0, 1),
    }

    invalid_value_counts = {}

    for column, (minimum, maximum) in valid_ranges.items():
        invalid = df[column].isna()

        if minimum is not None:
            invalid |= df[column] < minimum

        if maximum is not None:
            invalid |= df[column] > maximum

        invalid_value_counts[column] = int(invalid.sum())
        df.loc[invalid, column] = np.nan

    report["actions"]["invalid_numeric_values_set_to_missing"] = (
        invalid_value_counts
    )

    # 7. Detect popularity outliers using the tested rule.
    popularity_outliers = detect_popularity_outliers(df["popularity"])

    df["popularity_is_outlier"] = popularity_outliers

    report["popularity_outlier_analysis"] = {
        "detected": int(popularity_outliers.sum()),
        "removed": 0,
        "method": "IQR",
    }

    # 8. Detect stream-count outliers without deleting them.
    valid_streams = df["stream_count"].dropna()

    if len(valid_streams):
        q1 = valid_streams.quantile(0.25)
        q3 = valid_streams.quantile(0.75)
        iqr = q3 - q1
        upper_bound = q3 + (1.5 * iqr)

        stream_outliers = valid_streams > upper_bound
        stream_outlier_count = int(stream_outliers.sum())
    else:
        upper_bound = None
        stream_outlier_count = 0

    report["stream_count_outliers"] = {
        "iqr_upper_bound": (
            float(upper_bound) if upper_bound is not None else None
        ),
        "detected": stream_outlier_count,
        "removed": 0,
    }

    # 9. Add date dimensions.
    df["release_year"] = df["release_date"].dt.year
    df["release_month"] = df["release_date"].dt.month

    # 10. Export cleaned data.
    df.to_csv(OUTPUT_FILE, index=False, date_format="%Y-%m-%d")

    report["final_rows"] = int(len(df))
    report["final_columns"] = int(len(df.columns))
    report["rows_removed_total"] = int(original_rows - len(df))

    report["remaining_missing_values"] = {
        column: int(count)
        for column, count in df.isna().sum().items()
        if count > 0
    }

    report["output_file"] = str(OUTPUT_FILE)

    report["warnings"].append(
        "Dataset provenance has not been independently verified. "
        "Do not present stream counts as verified Spotify statistics."
    )

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, default=str)

    print("\nCLEANING SUMMARY")
    print("-" * 40)
    print(f"Original rows: {original_rows:,}")
    print(f"Final rows: {len(df):,}")
    print(f"Duplicate tracks removed: {duplicate_tracks_removed:,}")
    print(f"Invalid dates removed: {invalid_dates_removed:,}")
    print(f"Popularity outliers detected: {popularity_outliers.sum():,}")
    print(f"Stream-count outliers detected: {stream_outlier_count:,}")

    print("\nCleaned dataset:")
    print(OUTPUT_FILE)

    print("\nCleaning report:")
    print(REPORT_FILE)

    print("\n" + "=" * 60)
    print("          DATA CLEANING COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    main()
