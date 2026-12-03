import streamlit as st

# Title of App
st.title("Climate Change Explorer")

# Assignment Data
# TODO: Fill out your team number, section, and team members

with st.container(border=True):
    left, right = st.columns(2)
    with left:
        st.subheader("CS 1301")
        st.write("Web Development, Section D")
    with right:
        st.subheader("Team 04")
        st.write("Sharanya Jagarlamudi and Sophia Cantone")

# TODO (optional): Add a group photo to the images folder and show it here, for example:
# st.image("images/group_photo.jpg")

st.image("images/climate.png", width = "stretch")

# Introduction
# TODO: Write a quick description for all of your pages in this lab below, in the form:
st.write("""
Welcome to the Climate Change Explorer! Our app helps you investigate how temperatures have changed over time in cities around the world. You can navigate between the pages using the sidebar to the left. The following pages are:

1. **Home Page**: An introduction to our app and our team.
2. **Climate Data**: Search for a city (and optionally a second city to compare), choose a year range, and pick Celsius or Fahrenheit. See the city on a map, its current air quality, a line chart of average yearly temperatures, summary stats like the hottest and coldest years, and a bar chart comparing the years you choose. Data comes from the Open-Meteo APIs.
3. **Chatbot**: Ask an AI assistant questions about climate change and temperature trends.
4. **Climate Agent**: Ask questions in your own words and the AI agent looks up real data for you: where a city is, how its temperature changed over the years, whether today is warmer than normal, and how many hot days it had in a year. It shows which tools it used and charts of the results.
""")
