
from pathlib import Path
import json

import pandas as pd
import streamlit as st


# ---------------------------------------------------------
# APP CONFIGURATION
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parent
INSIGHTS_DIR = ROOT / "reports" / "insights"

st.set_page_config(
    page_title="MusicPulse | Music Intelligence",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    [data-testid="stMetric"] {
        background: rgba(90, 130, 220, 0.08);
        border: 1px solid rgba(120, 150, 220, 0.18);
        padding: 16px;
        border-radius: 12px;
    }
    .project-subtitle {
        color: #9AA4B2;
        font-size: 1rem;
        margin-top: -12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ---------------------------------------------------------
# DATA LOADING
# ---------------------------------------------------------

@st.cache_data
def load_csv(filename):
    path = INSIGHTS_DIR / filename
    return pd.read_csv(path)


@st.cache_data
def load_summary():
    path = INSIGHTS_DIR / "musicpulse_automated_insights.json"
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


required_files = [
    "artist_performance_top_100.csv",
    "genre_intelligence.csv",
    "yearly_trends.csv",
    "country_performance.csv",
    "popularity_segments.csv",
    "audio_feature_clusters.csv",
    "musicpulse_automated_insights.json",
]

missing_files = [
    filename
    for filename in required_files
    if not (INSIGHTS_DIR / filename).exists()
]

if missing_files:
    st.error("Some required analytics files are missing from the repository:")
    for filename in missing_files:
        st.write(f"- {filename}")
    st.stop()

try:
    artists = load_csv("artist_performance_top_100.csv")
    genres = load_csv("genre_intelligence.csv")
    yearly = load_csv("yearly_trends.csv")
    countries = load_csv("country_performance.csv")
    segments = load_csv("popularity_segments.csv")
    clusters = load_csv("audio_feature_clusters.csv")
    summary = load_summary()
except Exception as error:
    st.error(f"Unable to load MusicPulse analytics data: {error}")
    st.stop()


# ---------------------------------------------------------
# FORMATTING HELPERS
# ---------------------------------------------------------

def format_number(value):
    return f"{value:,.0f}"


def format_streams(value):
    value = float(value)

    if value >= 1_000_000_000:
        return f"{value / 1_000_000_000:.2f}B"
    if value >= 1_000_000:
        return f"{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"{value / 1_000:.1f}K"

    return format_number(value)


dataset = summary["dataset"]
top_performers = summary["top_performers"]
correlations = summary["correlations"]

total_tracks = dataset["total_tracks"]
total_artists = dataset["unique_artists"]
total_genres = dataset["unique_genres"]
total_countries = dataset["unique_countries"]
total_streams = genres["total_streams"].sum()


# ---------------------------------------------------------
# SIDEBAR NAVIGATION
# ---------------------------------------------------------

st.sidebar.title("🎧 MusicPulse")
st.sidebar.caption("Music Streaming Trends & Intelligence")

page = st.sidebar.radio(
    "Navigate",
    [
        "Overview",
        "Artist & Genre Intelligence",
        "Music Trends",
        "Geographic & Audio Intelligence",
    ],
)

st.sidebar.divider()
st.sidebar.markdown("**Project information**")
st.sidebar.write("85,000 track records")
st.sidebar.write("2015–2025 analysis period")
st.sidebar.write("Python • Oracle SQL • Power BI")

st.sidebar.divider()
st.sidebar.markdown(
    "[GitHub Repository](https://github.com/dishamaurya081-create/MusicPulse)"
)


# ---------------------------------------------------------
# COMMON HEADER AND DATA DISCLAIMER
# ---------------------------------------------------------

st.title("🎧 MusicPulse")
st.markdown(
    '<p class="project-subtitle">'
    "Music Streaming Trends & Intelligence Analytics Platform"
    "</p>",
    unsafe_allow_html=True,
)

st.warning(
    "Dataset provenance has not been independently verified. "
    "The figures shown here describe the supplied analytical dataset "
    "and must not be interpreted as verified Spotify industry statistics."
)

st.caption(
    f"Dataset period: {dataset['first_release_date'][:4]}–"
    f"{dataset['last_release_date'][:4]} | "
    "Analytics generated using Python and SQL"
)


# ---------------------------------------------------------
# PAGE 1: OVERVIEW
# ---------------------------------------------------------

if page == "Overview":

    st.header("Music Analytics Overview")
    st.write(
        "An executive overview of track records, artist coverage, "
        "genres, streaming values and music trends."
    )

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Total Tracks", format_number(total_tracks))
    c2.metric("Unique Artists", format_number(total_artists))
    c3.metric("Genres", format_number(total_genres))
    c4.metric("Countries", format_number(total_countries))

    c5, c6, c7 = st.columns(3)

    c5.metric("Total Dataset Streams", format_streams(total_streams))
    c6.metric(
        "Average Popularity",
        f"{genres['average_popularity'].mean():.2f}/100",
    )
    c7.metric(
        "Popularity / Log Streams Correlation",
        f"{correlations['popularity_vs_log_stream_count']:.4f}",
    )

    st.divider()

    left, right = st.columns(2)

    with left:
        st.subheader("Yearly Track Releases")
        yearly_chart = yearly.sort_values("release_year").set_index(
            "release_year"
        )[["tracks_released"]]
        st.line_chart(yearly_chart)

    with right:
        st.subheader("Genre Streaming Comparison")
        genre_chart = genres.sort_values(
            "total_streams", ascending=False
        ).set_index("genre")[["total_streams"]]
        st.bar_chart(genre_chart)

    st.divider()

    a, b, c = st.columns(3)

    a.metric(
        "Top Artist",
        top_performers["top_artist_by_streams"]["artist"],
    )
    b.metric(
        "Top Genre",
        top_performers["top_genre_by_streams"]["genre"],
    )
    c.metric(
        "Top Country",
        top_performers["top_country_by_streams"]["country"],
    )

    st.subheader("Dataset Coverage")
    st.dataframe(
        yearly[
            [
                "release_year",
                "tracks_released",
                "total_streams",
                "average_popularity",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )


# ---------------------------------------------------------
# PAGE 2: ARTIST AND GENRE INTELLIGENCE
# ---------------------------------------------------------

elif page == "Artist & Genre Intelligence":

    st.header("Artist & Genre Intelligence")
    st.write(
        "Compare artist performance and understand how genres "
        "differ in track volume, streaming values and audio features."
    )

    top_n = st.slider(
        "Number of artists to display",
        min_value=5,
        max_value=100,
        value=10,
        step=5,
    )

    top_artists = artists.sort_values(
        "total_streams", ascending=False
    ).head(top_n)

    left, right = st.columns(2)

    with left:
        st.subheader(f"Top {top_n} Artists by Streams")
        artist_chart = top_artists.set_index("artist_name")[["total_streams"]]
        st.bar_chart(artist_chart)

    with right:
        st.subheader("Genre Performance")
        genre_chart = genres.sort_values(
            "total_streams", ascending=False
        ).set_index("genre")[["total_streams"]]
        st.bar_chart(genre_chart)

    st.divider()

    st.subheader("Average Popularity by Genre")
    popularity_chart = genres.sort_values(
        "average_popularity", ascending=False
    ).set_index("genre")[["average_popularity"]]
    st.bar_chart(popularity_chart)

    st.subheader("Artist Performance Details")
    st.dataframe(
        top_artists[
            [
                "artist_name",
                "total_tracks",
                "total_streams",
                "average_popularity",
                "average_track_duration_minutes",
            ]
        ],
        hide_index=True,
        use_container_width=True,
    )

    st.download_button(
        "Download Artist Performance CSV",
        data=artists.to_csv(index=False).encode("utf-8"),
        file_name="musicpulse_artist_performance.csv",
        mime="text/csv",
    )


# ---------------------------------------------------------
# PAGE 3: MUSIC TRENDS
# ---------------------------------------------------------

elif page == "Music Trends":

    st.header("Music Trends")
    st.write(
        "Explore release patterns, popularity changes and "
        "audio characteristics across the 2015–2025 period."
    )

    yearly_sorted = yearly.sort_values("release_year")

    left, right = st.columns(2)

    with left:
        st.subheader("Track Releases by Year")
        st.line_chart(
            yearly_sorted.set_index("release_year")[["tracks_released"]]
        )

    with right:
        st.subheader("Average Popularity by Year")
        st.line_chart(
            yearly_sorted.set_index("release_year")[["average_popularity"]]
        )

    st.divider()

    st.subheader("Audio Feature Trends")
    feature_choice = st.selectbox(
        "Choose an audio feature",
        [
            "average_danceability",
            "average_energy",
            "average_tempo",
        ],
        format_func=lambda value: value.replace(
            "average_", ""
        ).replace("_", " ").title(),
    )

    st.line_chart(
        yearly_sorted.set_index("release_year")[[feature_choice]]
    )

    st.subheader("Yearly Analytics Table")
    st.dataframe(
        yearly_sorted,
        hide_index=True,
        use_container_width=True,
    )

    st.metric(
        "Year with Most Releases",
        str(summary["yearly_analysis"]["year_with_most_releases"]),
        delta=format_number(
            summary["yearly_analysis"]["maximum_releases"]
        ) + " tracks",
    )

    st.divider()

    st.subheader("Popularity and Streaming Relationship")

    col1, col2 = st.columns(2)

    col1.metric(
        "Popularity vs Stream Count",
        f"{correlations['popularity_vs_stream_count']:.4f}",
    )
    col2.metric(
        "Popularity vs Log Stream Count",
        f"{correlations['popularity_vs_log_stream_count']:.4f}",
    )

    st.caption(
        "The log-transformed stream-count relationship is stronger "
        "in this dataset. Correlation does not establish causation."
    )


# ---------------------------------------------------------
# PAGE 4: GEOGRAPHIC AND AUDIO INTELLIGENCE
# ---------------------------------------------------------

elif page == "Geographic & Audio Intelligence":

    st.header("Geographic & Audio Intelligence")
    st.write(
        "Compare country-level dataset values and explore "
        "audio-feature clusters and popularity segments."
    )

    left, right = st.columns(2)

    with left:
        st.subheader("Country Streaming Comparison")
        country_chart = countries.sort_values(
            "total_streams", ascending=False
        ).set_index("country")[["total_streams"]]
        st.bar_chart(country_chart)

    with right:
        st.subheader("Tracks by Country")
        track_chart = countries.sort_values(
            "total_tracks", ascending=False
        ).set_index("country")[["total_tracks"]]
        st.bar_chart(track_chart)

    st.subheader("Country Performance Details")
    st.dataframe(
        countries.sort_values("total_streams", ascending=False),
        hide_index=True,
        use_container_width=True,
    )

    st.divider()

    st.subheader("Audio Feature Clustering")
    st.caption(
        "K-Means grouped tracks into four clusters using "
        "danceability, energy, instrumentalness, tempo, "
        "loudness and duration."
    )

    cluster_chart = clusters.copy()
    cluster_chart["audio_cluster"] = (
        "Cluster " + cluster_chart["audio_cluster"].astype(str)
    )

    st.bar_chart(
        cluster_chart.set_index("audio_cluster")[["total_tracks"]]
    )

    st.dataframe(
        clusters,
        hide_index=True,
        use_container_width=True,
    )

    st.divider()

    st.subheader("Popularity Segments")

    segment_chart = segments.set_index("popularity_segment")[
        ["total_tracks"]
    ]
    st.bar_chart(segment_chart)

    st.dataframe(
        segments,
        hide_index=True,
        use_container_width=True,
    )


# ---------------------------------------------------------
# FOOTER
# ---------------------------------------------------------

st.divider()

st.caption(
    "MusicPulse | Academic Data Analytics Project | "
    "Python • Oracle SQL • Machine Learning • Streamlit"
)

st.caption(
    "For methodology, source code, SQL scripts and documentation, "
    "visit the GitHub repository linked in the sidebar."
)
