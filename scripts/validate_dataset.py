
import json
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "processed" / "musicpulse_tracks_cleaned.csv"
REPORT_DIR = ROOT / "reports" / "data_quality"
REPORT_FILE = REPORT_DIR / "validation_report.json"

REQUIRED_COLUMNS = [
    "track_id", "track_name", "artist_name", "album_name",
    "release_date", "genre", "duration_ms", "popularity",
    "danceability", "energy", "key", "loudness", "mode",
    "instrumentalness", "tempo", "stream_count", "country",
    "explicit", "label", "release_year", "release_month"
]


def main():
    print("=" * 60)
    print("             MUSIC PULSE DATA VALIDATOR")
    print("=" * 60)

    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Cleaned dataset not found: {INPUT_FILE}")

    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(INPUT_FILE)

    results = []

    def check(name, condition, details):
        status = "PASS" if condition else "FAIL"
        results.append({
            "check": name,
            "status": status,
            "details": details
        })
        print(f"[{status}] {name}: {details}")

    print(f"\nLoaded {len(df):,} rows and {len(df.columns)} columns.\n")

    # 1. Required columns
    missing_columns = [
        col for col in REQUIRED_COLUMNS if col not in df.columns
    ]
    check(
        "Required columns",
        len(missing_columns) == 0,
        f"Missing columns: {missing_columns}"
    )

    if missing_columns:
        raise ValueError("Required columns are missing. Validation stopped.")

    # 2. Track ID uniqueness
    duplicate_ids = int(df["track_id"].duplicated().sum())
    check(
        "Unique track IDs",
        duplicate_ids == 0,
        f"Duplicate IDs: {duplicate_ids}"
    )

    # 3. Exact duplicate rows
    duplicate_rows = int(df.duplicated().sum())
    check(
        "No exact duplicate rows",
        duplicate_rows == 0,
        f"Duplicate rows: {duplicate_rows}"
    )

    # 4. Missing release dates
    missing_dates = int(df["release_date"].isna().sum())
    parsed_dates = pd.to_datetime(df["release_date"], errors="coerce")
    invalid_dates = int(parsed_dates.isna().sum())

    check(
        "Valid release dates",
        invalid_dates == 0,
        f"Missing or invalid dates: {invalid_dates}"
    )

    # 5. Release year consistency
    expected_years = parsed_dates.dt.year
    year_mismatches = int(
        (expected_years != df["release_year"]).sum()
    )

    check(
        "Release year consistency",
        year_mismatches == 0,
        f"Mismatched release years: {year_mismatches}"
    )

    # 6. Track and artist names
    missing_names = int(
        df["track_name"].isna().sum()
        + df["artist_name"].isna().sum()
    )

    check(
        "Track and artist names present",
        missing_names == 0,
        f"Missing values across both fields: {missing_names}"
    )

    # 7. Popularity range
    popularity = pd.to_numeric(df["popularity"], errors="coerce")
    invalid_popularity = int(
        (popularity.isna() | ~popularity.between(0, 100)).sum()
    )

    check(
        "Popularity range",
        invalid_popularity == 0,
        f"Invalid popularity values: {invalid_popularity}"
    )

    # 8. Audio feature ranges
    ranges = {
        "danceability": (0, 1),
        "energy": (0, 1),
        "instrumentalness": (0, 1),
        "tempo": (1, 300),
        "duration_ms": (1, 1_800_000),
        "key": (0, 11),
        "mode": (0, 1),
        "explicit": (0, 1),
    }

    for column, (minimum, maximum) in ranges.items():
        values = pd.to_numeric(df[column], errors="coerce")
        invalid = int(
            (values.isna() | ~values.between(minimum, maximum)).sum()
        )

        check(
            f"{column} valid range",
            invalid == 0,
            f"Invalid values: {invalid}"
        )

    # 9. Stream counts
    streams = pd.to_numeric(df["stream_count"], errors="coerce")
    invalid_streams = int(
        (streams.isna() | (streams < 0)).sum()
    )

    check(
        "Stream counts are non-negative",
        invalid_streams == 0,
        f"Invalid stream counts: {invalid_streams}"
    )

    # 10. Confirm no records were lost during cleaning
    expected_rows = 85000
    check(
        "Expected dataset row count",
        len(df) == expected_rows,
        f"Expected: {expected_rows}; actual: {len(df)}"
    )

    # 11. Outlier visibility
    valid_streams = streams.dropna()

    if len(valid_streams):
        q1 = valid_streams.quantile(0.25)
        q3 = valid_streams.quantile(0.75)
        upper_bound = q3 + 1.5 * (q3 - q1)
        outlier_count = int((valid_streams > upper_bound).sum())
    else:
        upper_bound = None
        outlier_count = 0

    check(
        "Stream outliers retained",
        outlier_count > 0,
        f"Detected and retained: {outlier_count}"
    )

    # Final report
    passed = sum(r["status"] == "PASS" for r in results)
    failed = sum(r["status"] == "FAIL" for r in results)

    report = {
        "dataset": str(INPUT_FILE),
        "rows": int(len(df)),
        "columns": int(len(df.columns)),
        "checks_passed": passed,
        "checks_failed": failed,
        "overall_status": "PASS" if failed == 0 else "REVIEW REQUIRED",
        "results": results,
        "stream_outlier_analysis": {
            "iqr_upper_bound": (
                float(upper_bound) if upper_bound is not None else None
            ),
            "outliers_retained": outlier_count
        },
        "provenance_warning": (
            "Dataset provenance has not been independently verified. "
            "Do not present stream counts as verified Spotify statistics."
        )
    }

    with open(REPORT_FILE, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 60)
    print(f"CHECKS PASSED: {passed}")
    print(f"CHECKS FAILED: {failed}")
    print(f"OVERALL STATUS: {report['overall_status']}")
    print(f"\nReport saved: {REPORT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
