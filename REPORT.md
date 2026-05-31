# MovieLens Streamlit Application Report

## Student

Vuk Jevtić

## Project Description

This project is a Streamlit application created for the Data Mining bonus assignment.  
The application uses the MovieLens dataset and contains three main pages:

1. Data Analysis
2. Movie Comparison
3. Recommendation System

The application allows users to explore movie ratings, compare two selected movies, and receive movie recommendations after rating movies.

---

## 1. Data Analysis

The Data Analysis page displays the top 10 movies with the highest average rating.

The user can filter the results by:

- minimum number of ratings
- genre
- year

The table shows the movie title, genres, year, average rating, and number of ratings.

![Data Analysis](screenshots/data.png)

---

## 2. Movie Comparison

The Movie Comparison page allows the user to select two movies and compare them.

For the selected movies, the application displays:

- average rating
- number of ratings
- standard deviation
- rating histogram
- average rating by year
- number of ratings by year

![Movie Comparison](screenshots/comp.png)

---

## 3. Recommendation System

The Recommendation System page allows users to register and log in.

Only logged-in users can rate movies.  
After a user rates at least 10 movies, the application displays 10 movie recommendations.

The recommendation system is based on the genres of movies that the user rated highly. Movies that match these genres are sorted by genre similarity, average rating, and number of ratings.

![Recommendation System](screenshots/rec.png)

---

## How to Run the Application Locally

Install the required packages:

```bash
pip install -r requirements.txt
```
Application source code:
https://github.com/PR-ULFRI/dn26-4-jevtic-v.git

Deployed application:
https://movielens-jevtic.streamlit.app