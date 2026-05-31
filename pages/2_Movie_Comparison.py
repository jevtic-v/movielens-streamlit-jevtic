import altair as alt
import pandas as pd
import streamlit as st

from utils import load_movies, load_ratings, get_movie_statistics


st.set_page_config(
    page_title="Movie Comparison",
    page_icon="🎞️",
    layout="wide"
)

st.title("🎞️ Movie Comparison")

st.write("""
This page allows users to select two movies and compare their rating statistics,
rating distributions, average rating by year, and number of ratings by year.
""")

movies = load_movies()
ratings = load_ratings()
movie_stats = get_movie_statistics()

movie_options = movies.sort_values("title")
movie_ids = movie_options["movieId"].tolist()

movie_titles = dict(zip(movie_options["movieId"], movie_options["title"]))


col1, col2 = st.columns(2)

with col1:
    first_movie_id = st.selectbox(
        "Select the first movie",
        movie_ids,
        format_func=lambda movie_id: movie_titles[movie_id],
        index=0
    )

with col2:
    second_movie_id = st.selectbox(
        "Select the second movie",
        movie_ids,
        format_func=lambda movie_id: movie_titles[movie_id],
        index=1
    )


if first_movie_id == second_movie_id:
    st.warning("Please select two different movies.")
    st.stop()


selected_movie_ids = [first_movie_id, second_movie_id]

selected_titles = {
    first_movie_id: movie_titles[first_movie_id],
    second_movie_id: movie_titles[second_movie_id]
}


st.subheader("Rating Statistics")

comparison_stats = movie_stats[
    movie_stats["movieId"].isin(selected_movie_ids)
].copy()

comparison_stats["average_rating"] = comparison_stats["average_rating"].round(3)
comparison_stats["rating_std"] = comparison_stats["rating_std"].round(3)

comparison_stats = comparison_stats[
    [
        "title",
        "average_rating",
        "number_of_ratings",
        "rating_std"
    ]
].rename(
    columns={
        "title": "Movie Title",
        "average_rating": "Average Rating",
        "number_of_ratings": "Number of Ratings",
        "rating_std": "Standard Deviation"
    }
)

st.dataframe(
    comparison_stats,
    use_container_width=True,
    hide_index=True
)


selected_ratings = ratings[
    ratings["movieId"].isin(selected_movie_ids)
].copy()

selected_ratings["Movie Title"] = selected_ratings["movieId"].map(selected_titles)
selected_ratings["year"] = selected_ratings["date"].dt.year


st.subheader("Rating Histogram")

histogram = alt.Chart(selected_ratings).mark_bar(opacity=0.7).encode(
    x=alt.X("rating:O", title="Rating"),
    y=alt.Y("count():Q", title="Number of Ratings"),
    color=alt.Color("Movie Title:N", title="Movie"),
    row=alt.Row("Movie Title:N", title=None),
    tooltip=[
        alt.Tooltip("Movie Title:N", title="Movie"),
        alt.Tooltip("rating:O", title="Rating"),
        alt.Tooltip("count():Q", title="Number of Ratings")
    ]
).properties(
    height=250
).resolve_scale(
    y="independent"
)

st.altair_chart(histogram, use_container_width=True)


st.subheader("Average Rating by Year")

average_by_year = selected_ratings.groupby(
    ["Movie Title", "year"]
).agg(
    average_rating=("rating", "mean")
).reset_index()

average_by_year["average_rating"] = average_by_year["average_rating"].round(3)

average_chart = alt.Chart(average_by_year).mark_line(point=True).encode(
    x=alt.X("year:O", title="Year"),
    y=alt.Y("average_rating:Q", title="Average Rating"),
    color=alt.Color("Movie Title:N", title="Movie"),
    tooltip=["Movie Title", "year", "average_rating"]
).properties(
    height=400
)

st.altair_chart(average_chart, use_container_width=True)


st.subheader("Number of Ratings by Year")

ratings_by_year = selected_ratings.groupby(
    ["Movie Title", "year"]
).agg(
    number_of_ratings=("rating", "count")
).reset_index()

count_chart = alt.Chart(ratings_by_year).mark_line(point=True).encode(
    x=alt.X("year:O", title="Year"),
    y=alt.Y("number_of_ratings:Q", title="Number of Ratings"),
    color=alt.Color("Movie Title:N", title="Movie"),
    tooltip=["Movie Title", "year", "number_of_ratings"]
).properties(
    height=400
)

st.altair_chart(count_chart, use_container_width=True)