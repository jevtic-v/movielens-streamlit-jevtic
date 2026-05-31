from pathlib import Path

import pandas as pd
import streamlit as st


DATA_DIR = Path(__file__).parent / "data" / "ml-32m"


@st.cache_data
def load_movies():
    movies = pd.read_csv(DATA_DIR / "movies.csv")

    movies["year"] = movies["title"].str.extract(r"\((\d{4})\)\s*$")
    movies["year"] = pd.to_numeric(movies["year"], errors="coerce").astype("Int64")

    return movies


@st.cache_data
def load_ratings():
    ratings = pd.read_csv(
        DATA_DIR / "ratings.csv",
        usecols=["userId", "movieId", "rating", "timestamp"]
    )

    ratings["date"] = pd.to_datetime(ratings["timestamp"], unit="s")

    return ratings


@st.cache_data
def get_movie_statistics():
    movies = load_movies()
    ratings = load_ratings()

    stats = ratings.groupby("movieId").agg(
        average_rating=("rating", "mean"),
        number_of_ratings=("rating", "count"),
        rating_std=("rating", "std")
    ).reset_index()

    stats["rating_std"] = stats["rating_std"].fillna(0)

    stats = stats.merge(movies, on="movieId", how="left")

    return stats


@st.cache_data
def get_all_genres():
    movies = load_movies()

    genres = set()

    for genre_list in movies["genres"].dropna():
        for genre in genre_list.split("|"):
            if genre != "(no genres listed)":
                genres.add(genre)

    return sorted(genres)


@st.cache_data
def get_all_years():
    movies = load_movies()

    years = movies["year"].dropna().astype(int).unique()

    return sorted(years)