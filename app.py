import streamlit as st

st.set_page_config(
    page_title="MovieLens Streamlit Application",
    page_icon="🎬",
    layout="wide"
)

st.title("🎬 MovieLens Streamlit Application")

st.write("""
This application was created for the Data Mining bonus assignment.

Use the pages in the sidebar to explore the dataset, compare movies, and get movie recommendations.
""")

st.subheader("Application pages")

st.markdown("""
1. **Data Analysis** – explore the highest-rated movies using filters  
2. **Movie Comparison** – compare two selected movies  
3. **Recommendation System** – register, log in, rate movies, and receive recommendations  
""")