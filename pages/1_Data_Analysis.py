import streamlit as st

from utils import get_movie_statistics, get_all_genres, get_all_years


st.set_page_config(
    page_title="Data Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Data Analysis")

st.write("""
This page displays the 10 movies with the highest average rating.
You can filter the results by minimum number of ratings, genre, and year.
""")

movie_stats = get_movie_statistics()

st.sidebar.header("Filters")

minimum_ratings = st.sidebar.number_input(
    "Minimum number of ratings",
    min_value=1,
    max_value=int(movie_stats["number_of_ratings"].max()),
    value=10,
    step=1
)

genres = get_all_genres()

selected_genre = st.sidebar.selectbox(
    "Genre",
    ["All"] + genres
)

years = get_all_years()

selected_year = st.sidebar.selectbox(
    "Year",
    ["All"] + years
)

filtered_movies = movie_stats.copy()

filtered_movies = filtered_movies[
    filtered_movies["number_of_ratings"] >= minimum_ratings
]

if selected_genre != "All":
    filtered_movies = filtered_movies[
        filtered_movies["genres"].str.contains(selected_genre, regex=False, na=False)
    ]

if selected_year != "All":
    filtered_movies = filtered_movies[
        filtered_movies["year"] == selected_year
    ]

top_movies = filtered_movies.sort_values(
    by=["average_rating", "number_of_ratings"],
    ascending=[False, False]
).head(10)

st.subheader("Top 10 Movies")

st.dataframe(
    top_movies[
        [
            "title",
            "genres",
            "year",
            "average_rating",
            "number_of_ratings"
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

st.write(f"Number of movies after filtering: **{len(filtered_movies)}**")