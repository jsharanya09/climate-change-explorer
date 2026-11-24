import streamlit as st

# Title of App
st.title("Climate Change Explorer")

# Assignment Data
# TODO: Fill out your team number, section, and team members

st.header("CS 1301")
st.subheader("Team XX, Web Development - Section X")
st.subheader("Sharanya and Sophia")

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
""")

