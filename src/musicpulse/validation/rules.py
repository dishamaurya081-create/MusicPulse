
import pandas as pd


def remove_duplicate_tracks(df):
    """
    Remove duplicate tracks using track_id.
    Keep the first occurrence.
    """
    original_count = len(df)

    cleaned = df.drop_duplicates(
        subset=["track_id"],
        keep="first"
    ).copy()

    removed_count = original_count - len(cleaned)

    return cleaned, removed_count


def clean_release_dates(df):
    """
    Convert release dates to datetime.
    Remove rows with missing or invalid release dates.
    """
    cleaned = df.copy()

    cleaned["release_date"] = pd.to_datetime(
        cleaned["release_date"],
        errors="coerce"
    )

    invalid_count = int(cleaned["release_date"].isna().sum())

    cleaned = cleaned.dropna(
        subset=["release_date"]
    ).copy()

    return cleaned, invalid_count


def detect_popularity_outliers(series):
    """
    Detect statistical outliers using the IQR method.

    This function flags outliers but does not delete or modify them.
    """
    values = pd.to_numeric(series, errors="coerce")

    result = pd.Series(
        False,
        index=series.index,
        dtype=bool
    )

    valid = values.dropna()

    if len(valid) < 4:
        return result

    q1 = valid.quantile(0.25)
    q3 = valid.quantile(0.75)
    iqr = q3 - q1

    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    result.loc[valid.index] = (
        (valid < lower_bound) |
        (valid > upper_bound)
    )

    return result
