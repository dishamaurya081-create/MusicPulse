
"""
MusicPulse - Phase 10: Advanced Python Analytics

Input:
    data/processed/musicpulse_tracks_cleaned.csv

Outputs:
    reports/insights/
    reports/visualizations/
    data/reports/

This script does not modify the source dataset or Oracle database.
"""

from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


# ------------------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# ------------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "musicpulse_tracks_cleaned.csv"
)

INSIGHTS_DIR = PROJECT_ROOT / "reports" / "insights"
VISUALIZATIONS_DIR = PROJECT_ROOT / "reports" / "visualizations"
DATA_REPORTS_DIR = PROJECT_ROOT / "data" / "reports"

for directory in [
    INSIGHTS_DIR,
    VISUALIZATIONS_DIR,
    DATA_REPORTS_DIR,
]:
    directory.mkdir(parents=True, exist_ok=True)

sns.set_theme(style="whitegrid")

RANDOM_STATE = 42
NUMBER_OF_CLUSTERS = 4


# ------------------------------------------------------------
# 2. HELPER FUNCTIONS
# ------------------------------------------------------------

def save_csv(dataframe, filename, output_directory=INSIGHTS_DIR):
    """Save a DataFrame as a CSV report."""
    output_path = output_directory / filename
    dataframe.to_csv(output_path, index=False)
    print(f"[SAVED] {output_path.relative_to(PROJECT_ROOT)}")


def save_chart(filename):
    """Save and close the current Matplotlib figure."""
    output_path = VISUALIZATIONS_DIR / filename
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches="tight")
    plt.close()
    print(f"[SAVED] {output_path.relative_to(PROJECT_ROOT)}")


def json_safe(value):
    """Convert NumPy and pandas values into JSON-compatible values."""
    if isinstance(value, dict):
        return {str(k): json_safe(v) for k, v in value.items()}

    if isinstance(value, list):
        return [json_safe(v) for v in value]

    if isinstance(value, (np.integer,)):
        return int(value)

    if isinstance(value, (np.floating,)):
        return float(value) if np.isfinite(value) else None

    if isinstance(value, (np.bool_,)):
        return bool(value)

    if pd.isna(value):
        return None

    if isinstance(value, (pd.Timestamp,)):
        return value.isoformat()

    return value


def require_columns(dataframe, columns):
    """Check that required columns are available."""
    missing = [column for column in columns if column not in dataframe.columns]

    if missing:
        raise ValueError(
            "The dataset is missing required columns: "
            + ", ".join(missing)
        )


# ------------------------------------------------------------
# 3. LOAD DATASET
# ------------------------------------------------------------

print("\n" + "=" * 65)
print("MUSICPULSE - ADVANCED PYTHON ANALYTICS")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Cleaned dataset not found: {INPUT_FILE}"
    )

print("\n[1/9] Loading cleaned dataset...")

df = pd.read_csv(INPUT_FILE)

print(f"Rows loaded: {len(df):,}")
print(f"Columns loaded: {len(df.columns)}")

required_columns = [
    "track_id",
    "track_name",
    "artist_name",
    "genre",
    "release_date",
    "popularity",
    "stream_count",
    "danceability",
    "energy",
    "instrumentalness",
    "tempo",
    "loudness",
    "duration_ms",
    "country",
]

require_columns(df, required_columns)

# Convert analytical columns to numeric values.
numeric_columns = [
    "popularity",
    "stream_count",
    "danceability",
    "energy",
    "instrumentalness",
    "tempo",
    "loudness",
    "duration_ms",
]

for column in numeric_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df["release_date"] = pd.to_datetime(
    df["release_date"],
    errors="coerce",
)

df["release_year"] = df["release_date"].dt.year

# Log transformation helps inspect highly skewed stream counts.
df["log_stream_count"] = np.log1p(
    df["stream_count"].clip(lower=0)
)

print("[PASS] Dataset loaded and analytical columns prepared.")


# ------------------------------------------------------------
# 4. ARTIST PERFORMANCE ANALYSIS
# ------------------------------------------------------------

print("\n[2/9] Analyzing artist performance...")

artist_analysis = (
    df.groupby("artist_name", dropna=False)
    .agg(
        total_tracks=("track_id", "count"),
        total_streams=("stream_count", "sum"),
        average_popularity=("popularity", "mean"),
        average_track_duration_ms=("duration_ms", "mean"),
    )
    .reset_index()
)

artist_analysis["average_popularity"] = (
    artist_analysis["average_popularity"].round(2)
)

artist_analysis["average_track_duration_minutes"] = (
    artist_analysis["average_track_duration_ms"] / 60000
).round(2)

artist_analysis = artist_analysis.drop(
    columns=["average_track_duration_ms"]
)

artist_analysis = artist_analysis.sort_values(
    "total_streams",
    ascending=False,
)

save_csv(artist_analysis.head(100), "artist_performance_top_100.csv")

top_artists = artist_analysis.head(10)

plt.figure(figsize=(12, 6))
sns.barplot(
    data=top_artists,
    x="total_streams",
    y="artist_name",
)
plt.title("Top 10 Artists by Total Streams")
plt.xlabel("Total Streams")
plt.ylabel("Artist")
save_chart("top_10_artists.png")


# ------------------------------------------------------------
# 5. GENRE INTELLIGENCE
# ------------------------------------------------------------

print("\n[3/9] Analyzing genre performance...")

genre_analysis = (
    df.groupby("genre", dropna=False)
    .agg(
        total_tracks=("track_id", "count"),
        total_streams=("stream_count", "sum"),
        average_popularity=("popularity", "mean"),
        average_danceability=("danceability", "mean"),
        average_energy=("energy", "mean"),
        average_instrumentalness=("instrumentalness", "mean"),
        average_tempo=("tempo", "mean"),
        average_loudness=("loudness", "mean"),
        average_duration_ms=("duration_ms", "mean"),
    )
    .reset_index()
)

round_columns = [
    column
    for column in genre_analysis.columns
    if column.startswith("average_")
]

genre_analysis[round_columns] = (
    genre_analysis[round_columns].round(3)
)

genre_analysis["average_duration_minutes"] = (
    genre_analysis["average_duration_ms"] / 60000
).round(2)

genre_analysis = genre_analysis.drop(
    columns=["average_duration_ms"]
)

genre_analysis = genre_analysis.sort_values(
    "total_streams",
    ascending=False,
)

save_csv(genre_analysis, "genre_intelligence.csv")

plt.figure(figsize=(12, 6))
sns.barplot(
    data=genre_analysis.sort_values(
        "total_streams",
        ascending=False,
    ),
    x="total_streams",
    y="genre",
)
plt.title("Total Streams by Genre")
plt.xlabel("Total Streams")
plt.ylabel("Genre")
save_chart("genre_stream_comparison.png")

plt.figure(figsize=(12, 6))
sns.barplot(
    data=genre_analysis.sort_values(
        "average_popularity",
        ascending=False,
    ),
    x="average_popularity",
    y="genre",
)
plt.title("Average Popularity by Genre")
plt.xlabel("Average Popularity")
plt.ylabel("Genre")
save_chart("genre_popularity_comparison.png")


# ------------------------------------------------------------
# 6. YEARLY TREND ANALYSIS
# ------------------------------------------------------------

print("\n[4/9] Analyzing yearly trends...")

yearly_analysis = (
    df.dropna(subset=["release_year"])
    .groupby("release_year")
    .agg(
        tracks_released=("track_id", "count"),
        total_streams=("stream_count", "sum"),
        average_popularity=("popularity", "mean"),
        average_danceability=("danceability", "mean"),
        average_energy=("energy", "mean"),
        average_tempo=("tempo", "mean"),
    )
    .reset_index()
    .sort_values("release_year")
)

yearly_analysis = yearly_analysis.round(3)

save_csv(yearly_analysis, "yearly_trends.csv")

plt.figure(figsize=(12, 6))
sns.lineplot(
    data=yearly_analysis,
    x="release_year",
    y="tracks_released",
    marker="o",
)
plt.title("Number of Tracks Released by Year")
plt.xlabel("Release Year")
plt.ylabel("Tracks Released")
plt.xticks(yearly_analysis["release_year"].astype(int))
save_chart("yearly_release_trends.png")

plt.figure(figsize=(12, 6))
sns.lineplot(
    data=yearly_analysis,
    x="release_year",
    y="average_popularity",
    marker="o",
)
plt.title("Average Track Popularity by Release Year")
plt.xlabel("Release Year")
plt.ylabel("Average Popularity")
plt.xticks(yearly_analysis["release_year"].astype(int))
save_chart("yearly_popularity_trends.png")


# ------------------------------------------------------------
# 7. COUNTRY ANALYSIS
# ------------------------------------------------------------

print("\n[5/9] Analyzing country-level performance...")

country_analysis = (
    df.dropna(subset=["country"])
    .groupby("country")
    .agg(
        total_tracks=("track_id", "count"),
        total_streams=("stream_count", "sum"),
        average_popularity=("popularity", "mean"),
        average_energy=("energy", "mean"),
    )
    .reset_index()
    .sort_values("total_streams", ascending=False)
)

country_analysis = country_analysis.round(3)

save_csv(country_analysis, "country_performance.csv")

plt.figure(figsize=(12, 6))
sns.barplot(
    data=country_analysis,
    x="total_streams",
    y="country",
)
plt.title("Total Streams by Country")
plt.xlabel("Total Streams")
plt.ylabel("Country")
save_chart("country_stream_comparison.png")


# ------------------------------------------------------------
# 8. CORRELATION AND POPULARITY SEGMENTATION
# ------------------------------------------------------------

print("\n[6/9] Calculating correlations and popularity segments...")

correlation_columns = [
    "popularity",
    "stream_count",
    "log_stream_count",
    "danceability",
    "energy",
    "instrumentalness",
    "tempo",
    "loudness",
    "duration_ms",
]

correlation_matrix = df[correlation_columns].corr(
    method="pearson"
)

correlation_matrix = correlation_matrix.round(4)

correlation_matrix.to_csv(
    DATA_REPORTS_DIR / "feature_correlation_matrix.csv"
)

print(
    "[SAVED] data/reports/feature_correlation_matrix.csv"
)

plt.figure(figsize=(12, 9))
sns.heatmap(
    correlation_matrix,
    annot=True,
    fmt=".2f",
    cmap="coolwarm",
    center=0,
)
plt.title("Music Feature Correlation Matrix")
save_chart("feature_correlation_heatmap.png")

# Popularity groups.
df["popularity_segment"] = pd.cut(
    df["popularity"],
    bins=[-1, 20, 40, 60, 80, 100],
    labels=[
        "Very Low (0-20)",
        "Low (21-40)",
        "Medium (41-60)",
        "High (61-80)",
        "Very High (81-100)",
    ],
    include_lowest=True,
)

popularity_analysis = (
    df.groupby("popularity_segment", observed=False)
    .agg(
        total_tracks=("track_id", "count"),
        total_streams=("stream_count", "sum"),
        average_popularity=("popularity", "mean"),
        average_energy=("energy", "mean"),
    )
    .reset_index()
)

popularity_analysis = popularity_analysis.round(3)

save_csv(popularity_analysis, "popularity_segments.csv")

plt.figure(figsize=(11, 6))
sns.barplot(
    data=popularity_analysis,
    x="popularity_segment",
    y="total_tracks",
)
plt.title("Track Distribution by Popularity Segment")
plt.xlabel("Popularity Segment")
plt.ylabel("Number of Tracks")
plt.xticks(rotation=20)
save_chart("popularity_distribution.png")

# Stream count distribution: log scale makes skew easier to inspect.
plt.figure(figsize=(11, 6))
sns.histplot(
    data=df,
    x="stream_count",
    bins=50,
    log_scale=(True, False),
)
plt.title("Distribution of Track Stream Counts")
plt.xlabel("Stream Count (log scale)")
plt.ylabel("Number of Tracks")
save_chart("stream_count_distribution.png")


# ------------------------------------------------------------
# 9. AUDIO FEATURE CLUSTERING
# ------------------------------------------------------------

print("\n[7/9] Performing audio-feature clustering...")

clustering_features = [
    "danceability",
    "energy",
    "instrumentalness",
    "tempo",
    "loudness",
    "duration_ms",
]

cluster_data = df[clustering_features].copy()

# Use only rows with complete clustering features.
valid_cluster_rows = cluster_data.notna().all(axis=1)

if valid_cluster_rows.sum() < NUMBER_OF_CLUSTERS:
    raise ValueError(
        "Not enough complete rows for audio-feature clustering."
    )

scaler = StandardScaler()

scaled_features = scaler.fit_transform(
    cluster_data.loc[valid_cluster_rows]
)

kmeans = KMeans(
    n_clusters=NUMBER_OF_CLUSTERS,
    random_state=RANDOM_STATE,
    n_init=10,
)

cluster_labels = kmeans.fit_predict(scaled_features)

df["audio_cluster"] = pd.Series(
    pd.NA,
    index=df.index,
    dtype="Int64",
)

df.loc[valid_cluster_rows, "audio_cluster"] = (
    cluster_labels + 1
)

cluster_analysis = (
    df.dropna(subset=["audio_cluster"])
    .groupby("audio_cluster")
    .agg(
        total_tracks=("track_id", "count"),
        average_popularity=("popularity", "mean"),
        average_stream_count=("stream_count", "mean"),
        average_danceability=("danceability", "mean"),
        average_energy=("energy", "mean"),
        average_instrumentalness=("instrumentalness", "mean"),
        average_tempo=("tempo", "mean"),
        average_loudness=("loudness", "mean"),
        average_duration_ms=("duration_ms", "mean"),
    )
    .reset_index()
)

cluster_analysis["average_duration_minutes"] = (
    cluster_analysis["average_duration_ms"] / 60000
).round(2)

cluster_analysis = cluster_analysis.drop(
    columns=["average_duration_ms"]
)

cluster_analysis = cluster_analysis.round(3)

save_csv(cluster_analysis, "audio_feature_clusters.csv")

# Export track-to-cluster mapping.
cluster_assignments = df[
    ["track_id", "track_name", "artist_name", "genre", "audio_cluster"]
].copy()

save_csv(
    cluster_assignments,
    "track_audio_cluster_assignments.csv",
)

plt.figure(figsize=(10, 7))
sns.scatterplot(
    data=df.dropna(subset=["audio_cluster"]),
    x="danceability",
    y="energy",
    hue="audio_cluster",
    palette="viridis",
    alpha=0.6,
    s=25,
)
plt.title("Audio Clusters: Danceability vs Energy")
plt.xlabel("Danceability")
plt.ylabel("Energy")
save_chart("audio_feature_clusters.png")


# ------------------------------------------------------------
# 10. AUTOMATED INSIGHTS AND SUMMARY REPORT
# ------------------------------------------------------------

print("\n[8/9] Generating automated insights...")

top_artist = artist_analysis.iloc[0]
top_genre = genre_analysis.iloc[0]
top_country = country_analysis.iloc[0]

strongest_correlations = (
    correlation_matrix["popularity"]
    .drop(labels=["popularity"])
    .sort_values(key=lambda values: values.abs(), ascending=False)
)

popularity_stream_correlation = correlation_matrix.loc[
    "popularity",
    "stream_count",
]

log_popularity_stream_correlation = correlation_matrix.loc[
    "popularity",
    "log_stream_count",
]

top_year_by_releases = yearly_analysis.loc[
    yearly_analysis["tracks_released"].idxmax()
]

outlier_count = 0

if "popularity_is_outlier" in df.columns:
    outlier_count = int(
        pd.to_numeric(
            df["popularity_is_outlier"],
            errors="coerce",
        ).fillna(0).sum()
    )

insights = {
    "project": "MusicPulse",
    "analysis_type": "Exploratory music streaming dataset analysis",
    "dataset_note": (
        "Dataset provenance has not been independently verified. "
        "Results describe this supplied dataset and must not be "
        "presented as verified Spotify industry statistics."
    ),
    "dataset": {
        "total_tracks": len(df),
        "unique_artists": int(df["artist_name"].nunique()),
        "unique_genres": int(df["genre"].nunique()),
        "unique_countries": int(df["country"].nunique()),
        "first_release_date": df["release_date"].min(),
        "last_release_date": df["release_date"].max(),
    },
    "top_performers": {
        "top_artist_by_streams": {
            "artist": top_artist["artist_name"],
            "total_streams": top_artist["total_streams"],
            "total_tracks": top_artist["total_tracks"],
        },
        "top_genre_by_streams": {
            "genre": top_genre["genre"],
            "total_streams": top_genre["total_streams"],
            "total_tracks": top_genre["total_tracks"],
        },
        "top_country_by_streams": {
            "country": top_country["country"],
            "total_streams": top_country["total_streams"],
            "total_tracks": top_country["total_tracks"],
        },
    },
    "yearly_analysis": {
        "year_with_most_releases": int(
            top_year_by_releases["release_year"]
        ),
        "maximum_releases": int(
            top_year_by_releases["tracks_released"]
        ),
    },
    "correlations": {
        "popularity_vs_stream_count": popularity_stream_correlation,
        "popularity_vs_log_stream_count": (
            log_popularity_stream_correlation
        ),
        "strongest_popularity_correlations": (
            strongest_correlations.head(5).to_dict()
        ),
    },
    "quality_observations": {
        "popularity_outlier_count": outlier_count,
        "audio_clusters_created": NUMBER_OF_CLUSTERS,
        "clustering_feature_names": clustering_features,
    },
}

insights = json_safe(insights)

insights_path = INSIGHTS_DIR / "musicpulse_automated_insights.json"

with open(insights_path, "w", encoding="utf-8") as file:
    json.dump(insights, file, indent=4, ensure_ascii=False)

print(f"[SAVED] {insights_path.relative_to(PROJECT_ROOT)}")


# ------------------------------------------------------------
# 11. FINAL EXECUTION SUMMARY
# ------------------------------------------------------------

print("\n[9/9] Analytics execution completed.")

summary = {
    "total_tracks_analyzed": len(df),
    "unique_artists": int(df["artist_name"].nunique()),
    "unique_genres": int(df["genre"].nunique()),
    "unique_countries": int(df["country"].nunique()),
    "audio_clusters": NUMBER_OF_CLUSTERS,
    "popularity_stream_correlation": float(
        popularity_stream_correlation
    ),
    "log_popularity_stream_correlation": float(
        log_popularity_stream_correlation
    ),
    "status": "SUCCESS",
}

summary_path = DATA_REPORTS_DIR / "python_analytics_summary.json"

with open(summary_path, "w", encoding="utf-8") as file:
    json.dump(json_safe(summary), file, indent=4)

print("\n" + "=" * 65)
print("MUSICPULSE PYTHON ANALYTICS COMPLETED")
print("=" * 65)

for key, value in summary.items():
    print(f"{key}: {value}")

print("\nOutput folders:")
print(f"Insights:       {INSIGHTS_DIR}")
print(f"Visualizations: {VISUALIZATIONS_DIR}")
print(f"Data reports:   {DATA_REPORTS_DIR}")

print("\nSTATUS: SUCCESS")
