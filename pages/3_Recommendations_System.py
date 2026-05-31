import hashlib
import json
from pathlib import Path

import pandas as pd
import streamlit as st

from utils import load_movies, get_movie_statistics


st.set_page_config(
    page_title="Recommendation System",
    page_icon="⭐",
    layout="wide"
)

st.title("⭐ Recommendation System")

st.write("""
This page allows users to register, log in, rate movies, and receive movie recommendations.
Recommendations are shown after the user has rated at least ten movies.
""")


USER_DATA_DIR = Path(__file__).parent.parent / "user_data"
USER_DATA_DIR.mkdir(exist_ok=True)

USERS_FILE = USER_DATA_DIR / "users.json"
USER_RATINGS_FILE = USER_DATA_DIR / "user_ratings.csv"


def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()


def load_users():
    if USERS_FILE.exists():
        with open(USERS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {}


def save_users(users):
    with open(USERS_FILE, "w", encoding="utf-8") as file:
        json.dump(users, file, indent=4)


def load_user_ratings():
    if USER_RATINGS_FILE.exists():
        return pd.read_csv(USER_RATINGS_FILE)

    return pd.DataFrame(
        columns=[
            "username",
            "movieId",
            "rating",
            "timestamp"
        ]
    )


def save_user_rating(username, movie_id, rating):
    user_ratings = load_user_ratings()

    movie_id = int(movie_id)
    rating = float(rating)

    existing_rating = (
        (user_ratings["username"] == username)
        & (user_ratings["movieId"] == movie_id)
    )

    if existing_rating.any():
        user_ratings.loc[existing_rating, "rating"] = rating
        user_ratings.loc[existing_rating, "timestamp"] = pd.Timestamp.now().isoformat()
    else:
        new_rating = pd.DataFrame(
            [
                {
                    "username": username,
                    "movieId": movie_id,
                    "rating": rating,
                    "timestamp": pd.Timestamp.now().isoformat()
                }
            ]
        )

        user_ratings = pd.concat(
            [user_ratings, new_rating],
            ignore_index=True
        )

    user_ratings.to_csv(USER_RATINGS_FILE, index=False)


def get_current_user_ratings(username):
    user_ratings = load_user_ratings()

    return user_ratings[user_ratings["username"] == username].copy()


def get_recommendations(username):
    movies = load_movies()
    movie_stats = get_movie_statistics()
    user_ratings = get_current_user_ratings(username)

    rated_movie_ids = user_ratings["movieId"].astype(int).tolist()

    liked_movies = user_ratings[user_ratings["rating"] >= 4.0]

    candidate_movies = movie_stats[
        ~movie_stats["movieId"].isin(rated_movie_ids)
    ].copy()

    candidate_movies = candidate_movies[
        candidate_movies["number_of_ratings"] >= 50
    ]

    if liked_movies.empty:
        recommendations = candidate_movies.sort_values(
            by=["average_rating", "number_of_ratings"],
            ascending=[False, False]
        ).head(10)

        recommendations["Reason"] = "Highly rated movie"

        return recommendations

    liked_movie_details = liked_movies.merge(
        movies,
        on="movieId",
        how="left"
    )

    liked_genres = set()

    for genre_list in liked_movie_details["genres"].dropna():
        for genre in genre_list.split("|"):
            if genre != "(no genres listed)":
                liked_genres.add(genre)

    def genre_match_count(genre_list):
        if pd.isna(genre_list):
            return 0

        movie_genres = set(genre_list.split("|"))

        return len(movie_genres.intersection(liked_genres))

    candidate_movies["genre_match_count"] = candidate_movies["genres"].apply(
        genre_match_count
    )

    candidate_movies = candidate_movies[
        candidate_movies["genre_match_count"] > 0
    ]

    recommendations = candidate_movies.sort_values(
        by=[
            "genre_match_count",
            "average_rating",
            "number_of_ratings"
        ],
        ascending=[False, False, False]
    ).head(10)

    recommendations["Reason"] = "Similar genres to movies you liked"

    return recommendations


if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = None


st.sidebar.header("Account")

account_tab = st.sidebar.radio(
    "Choose an option",
    [
        "Log in",
        "Register"
    ]
)


users = load_users()


if not st.session_state.logged_in:
    if account_tab == "Register":
        st.subheader("Create an Account")

        new_username = st.text_input("Username")
        new_password = st.text_input("Password", type="password")
        confirm_password = st.text_input("Confirm password", type="password")

        if st.button("Register"):
            if not new_username or not new_password:
                st.error("Please enter both username and password.")
            elif new_username in users:
                st.error("This username already exists.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                users[new_username] = hash_password(new_password)
                save_users(users)

                st.success("Registration successful. You can now log in.")

    else:
        st.subheader("Log In")

        username = st.text_input("Username")
        password = st.text_input("Password", type="password")

        if st.button("Log in"):
            if username not in users:
                st.error("This username does not exist.")
            elif users[username] != hash_password(password):
                st.error("Incorrect password.")
            else:
                st.session_state.logged_in = True
                st.session_state.username = username
                st.success(f"Logged in as {username}.")
                st.rerun()

    st.info("You must be logged in to rate movies and receive recommendations.")
    st.stop()


st.sidebar.success(f"Logged in as: {st.session_state.username}")

if st.sidebar.button("Log out"):
    st.session_state.logged_in = False
    st.session_state.username = None
    st.rerun()


movies = load_movies()
movie_stats = get_movie_statistics()

username = st.session_state.username


st.subheader("Rate Movies")

movie_options = movies.sort_values("title")
movie_ids = movie_options["movieId"].tolist()
movie_titles = dict(zip(movie_options["movieId"], movie_options["title"]))

selected_movie_id = st.selectbox(
    "Select a movie to rate",
    movie_ids,
    format_func=lambda movie_id: movie_titles[movie_id]
)

selected_rating = st.slider(
    "Your rating",
    min_value=0.5,
    max_value=5.0,
    value=4.0,
    step=0.5
)

if st.button("Save rating"):
    save_user_rating(username, selected_movie_id, selected_rating)
    st.success("Your rating has been saved.")


user_ratings = get_current_user_ratings(username)

st.subheader("Your Ratings")

if user_ratings.empty:
    st.write("You have not rated any movies yet.")
else:
    user_ratings_display = user_ratings.merge(
        movies,
        on="movieId",
        how="left"
    )

    st.dataframe(
        user_ratings_display[
            [
                "title",
                "genres",
                "rating",
                "timestamp"
            ]
        ].rename(
            columns={
                "title": "Movie Title",
                "genres": "Genres",
                "rating": "Your Rating",
                "timestamp": "Time"
            }
        ),
        use_container_width=True,
        hide_index=True
    )


number_of_user_ratings = len(user_ratings)

st.subheader("Movie Recommendations")

st.write(f"You have rated **{number_of_user_ratings}** movies.")

if number_of_user_ratings < 10:
    st.warning("Rate at least 10 movies to receive recommendations.")
else:
    recommendations = get_recommendations(username)

    st.dataframe(
        recommendations[
            [
                "title",
                "genres",
                "year",
                "average_rating",
                "number_of_ratings",
                "Reason"
            ]
        ].rename(
            columns={
                "title": "Movie Title",
                "genres": "Genres",
                "year": "Year",
                "average_rating": "Average Rating",
                "number_of_ratings": "Number of Ratings"
            }
        ),
        use_container_width=True,
        hide_index=True
    )