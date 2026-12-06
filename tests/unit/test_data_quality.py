
import pandas as pd

from src.musicpulse.validation.rules import (
    remove_duplicate_tracks,
    clean_release_dates,
    detect_popularity_outliers,
)


def test_duplicate_tracks_are_removed():
    df = pd.DataFrame({
        "track_id": ["T001", "T002", "T001"],
        "track_name": ["Song A", "Song B", "Song A Duplicate"]
    })

    cleaned, removed = remove_duplicate_tracks(df)

    assert len(cleaned) == 2
    assert removed == 1
    assert cleaned["track_id"].is_unique
    assert cleaned.iloc[0]["track_name"] == "Song A"


def test_missing_release_dates_are_removed():
    df = pd.DataFrame({
        "track_id": ["T001", "T002", "T003"],
        "release_date": [
            "2020-01-15",
            None,
            "invalid-date"
        ]
    })

    cleaned, invalid_count = clean_release_dates(df)

    assert len(cleaned) == 1
    assert invalid_count == 2
    assert cleaned["release_date"].notna().all()


def test_popularity_outlier_is_detected():
    popularity = pd.Series([
        40, 42, 43, 44, 45,
        46, 47, 48, 49, 50,
        100
    ])

    outliers = detect_popularity_outliers(popularity)

    assert outliers.iloc[-1]
    assert outliers.sum() == 1


def test_popularity_outlier_is_not_deleted():
    popularity = pd.Series([
        40, 42, 43, 44, 45,
        46, 47, 48, 49, 50,
        100
    ])

    outliers = detect_popularity_outliers(popularity)

    # Detection should not change the original data.
    assert len(popularity) == 11
    assert popularity.iloc[-1] == 100
    assert outliers.sum() == 1


def test_normal_popularity_values_have_no_outliers():
    popularity = pd.Series([
        40, 42, 43, 44, 45,
        46, 47, 48, 49, 50
    ])

    outliers = detect_popularity_outliers(popularity)

    assert outliers.sum() == 0
