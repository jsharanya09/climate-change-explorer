# Lab 3: API data page
# TODO: Rename this file to fit your page. Keep the number at the front, since it sets the
#       page's order in the sidebar (for example, 2_Pokedex.py).
#
# This page shows data from your API, processed with your own Python code. No AI on this page.
# It should have:
#   - at least 2 meaningful user inputs (for example st.selectbox, st.text_input, st.slider)
#   - at least 2 dynamic visuals that change based on the user's input: charts, displays of
#     images, or other visualizations (see the example website for examples!)

import requests
import streamlit as st

#Functions

@st.cache_data
def location(city):
    url = "https://geocoding-api.open-meteo.com/v1/search?name=" + city + "&count=1&language=en&format=json"
    response = requests.get(url, timeout = 30)
    return response.json()
@st.cache_data
def history(latitude, longitude, years):
    url = ("https://archive-api.open-meteo.com/v1/archive?latitude=" + str(latitude)  + "&longitude=" + str(longitude)  + "&start_date=" + str(years[0]) + "-01-01"  + "&end_date=" + str(years[1]) + "-12-31" + "&daily=temperature_2m_mean&timezone=auto")
    response = requests.get(url, timeout = 30)
    return response.json()

st.title("Climate Change Explorer")
st.caption("Weather data from Open-Meteo.com")

city = st.text_input("Enter a city:")

if city != "":

    apiData = location(city)

    if "results" in apiData:
        place = apiData["results"][0]
        latitude = place["latitude"]
        longitude = place["longitude"]
        cityName = place["name"]

        st.write("City: " + cityName)
        st.write("Latitude: " + str(latitude))
        st.write("Longitude: " + str(longitude))
        
        
        ## Year slider with user input
        with st.form("yearForm"):
            years = st.slider("Select a year range:", 1980, 2024, (2010,2024))
            st.form_submit_button("Show Results")
            startyear, endyear = years
  

        ##choosing either celsius or fahrenheit
        unit = st.radio("Temperature Unit:", ["C", "F"])

        ##
        historicalData = history(latitude, longitude, years)
      
        dates = historicalData["daily"]["time"]
        temps = historicalData["daily"]["temperature_2m_mean"]

        yearlyAverage = {}
        for year in range(startyear, endyear + 1):
            yearTemps = []
            for i in range(len(dates)):
                if dates[i][:4] == str(year):
                    yearTemps.append(temps[i])
            yearlyAverage[str(year)] = sum(yearTemps) / len(yearTemps)

        if unit == "F":
            for year in yearlyAverage:
                yearlyAverage[year] = yearlyAverage[year] * 9 / 5 + 32
       
       
        
        #Creating graph of yearly average temperatures in a city
        

        st.subheader(f"Average yearly temperatures in {cityName}")
       
        st.line_chart(yearlyAverage, x_label = "Year", y_label = f"Temperature ({unit})")

    else:
        st.write("City not found. Try another name.")

   