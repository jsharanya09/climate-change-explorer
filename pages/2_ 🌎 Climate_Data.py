# Lab 3: Climate Change Explorer - Data Page

import requests
import streamlit as st

#Functions

@st.cache_data
def location(city):
    url = "https://geocoding-api.open-meteo.com/v1/search?name=" + city + "&count=1&language=en&format=json"
    response = requests.get(url)
    return response.json()
@st.cache_data
def history(latitude, longitude, years):
    url = ("https://archive-api.open-meteo.com/v1/archive?latitude=" + str(latitude)  + "&longitude=" + str(longitude)  + "&start_date=" + str(years[0]) + "-01-01"  + "&end_date=" + str(years[1]) + "-12-31" + "&daily=temperature_2m_mean&timezone=auto")
    response = requests.get(url)
    return response.json()

def airquality(latitude,longitude):
    url = "https://air-quality-api.open-meteo.com/v1/air-quality?latitude=" + str(latitude) + "&longitude=" + str(longitude) + "&current=us_aqi"
    response = requests.get(url)
    return response.json()

def currenttemp(latitude, longitude):
    url = "https://api.open-meteo.com/v1/forecast?latitude=" + str(latitude) + "&longitude=" + str(longitude) + "&current=temperature_2m"
    response = requests.get(url)
    return response.json()

def yearlyaverage(historicalData, years, unit):
    dates = historicalData["daily"]["time"]
    temps = historicalData["daily"]["temperature_2m_mean"]

    yearlyAverage = {}
    for year in range(years[0], years[1] + 1):
        yearTemps = []
        for i in range(len(dates)):
            if dates[i][:4] == str(year):
                yearTemps.append(temps[i])
        yearlyAverage[str(year)] = sum(yearTemps) / len(yearTemps)

    if unit == "F":
        for year in yearlyAverage:
            yearlyAverage[year] = yearlyAverage[year] * 9 / 5 + 32
    
    return yearlyAverage

    
st.title("Climate Change Explorer")
st.caption("Weather data from Open-Meteo.com")

city = st.text_input("Enter a city:")
city2 = st.text_input("Compare with another city (optional):")

if city != "":

    apiData = location(city)

    if "results" in apiData:
        #First city
        place = apiData["results"][0]
        latitude = place["latitude"]
        longitude = place["longitude"]
        cityName = place["name"]

        with st.expander("Location details: " + cityName):
            st.write("Latitude: " + str(latitude))
            st.write("Longitude: " + str(longitude))
        
        #2nd City
        cityName2 = ""
        if city2 != "":
            apiData2 = location(city2)
            if "results" in apiData2:
                place2 = apiData2["results"][0]
                latitude2 = place2["latitude"]
                longitude2 = place2["longitude"]
                cityName2 = place2["name"]

                st.write("City: " + cityName2)
                st.write("Latitude: " + str(latitude2))
                st.write("Longitude: " + str(longitude2))
            else:
                st.write("The second city entered is not found. Try a different name.")
    #These are the different tabs we will display
        map_tab, air_tab, now_tab, trend_tab, compare_tab = st.tabs(
            ["Map", "Air Quality", "Right Now", "Trends", "Compare Years"])

        #Map of both cities
        with map_tab:
            if cityName2 != "":
                st.subheader("Map of Both Cities")
                st.map({"latitude": [latitude, latitude2], "longitude": [longitude, longitude2]})
            else:
                st.subheader("Map of the city")
                st.map({"latitude": [latitude], "longitude": [longitude]})

        #Air Quality of Cities
        with air_tab:
            airqualitydata = airquality(latitude, longitude)
            index = airqualitydata["current"]["us_aqi"]

            st.subheader(f"Current air quality in {cityName}")
            if index == None:
                st.write("There is no air quality data available for this city")
            else:
                if index <= 50:
                    level = "Good"
                elif index <= 100:
                    level = "Moderate"
                elif index <= 150:
                    level = "Unhealthy for Sensitive Groups"
                elif index <= 200:
                    level = "Unhealthy"
                elif index <= 300:
                    level = "Very Unhealthy"
                else:
                    level = "Hazardous"
                st.metric("US Air Quality Index", index)
                st.write("Level: " + level)

            if cityName2 != "":
                airqualitydata2 = airquality(latitude2, longitude2)
                index2 = airqualitydata2["current"]["us_aqi"]

                st.subheader(f"Current air quality in {cityName2}")
                if index2 == None:
                    st.write("There is no air quality data available for this city")
                else:
                    if index2 <= 50:
                        level2 = "Good"
                    elif index2 <= 100:
                        level2 = "Moderate"
                    elif index2 <= 150:
                        level2 = "Unhealthy for Sensitive Groups"
                    elif index2 <= 200:
                        level2 = "Unhealthy"
                    elif index2 <= 300:
                        level2 = "Very Unhealthy"
                    else:
                        level2 = "Hazardous"
                    st.metric("US Air Quality Index", index2)
                    st.write("Level: " + level2)

        ## Year slider with user input
        with st.sidebar.form("yearForm"):
            years = st.slider("Select a year range:", 1980, 2024, (2010,2024))
            st.form_submit_button("Show Results")
            startyear, endyear = years
  

        ##choosing either celsius or fahrenheit
        unit = st.sidebar.radio("Temperature Unit:", ["C", "F"])


        #Current temperature right now in each city
        with now_tab:
            currentdata = currenttemp(latitude, longitude)
            temperature = currentdata["current"]["temperature_2m"]
            if unit == "F":
                temperature = temperature * 9 / 5 + 32

            if cityName2 != "":
                currentdata2 = currenttemp(latitude2, longitude2)
                temperature2 = currentdata2["current"]["temperature_2m"]
                if unit == "F":
                    temperature2 = temperature2 * 9 / 5 + 32

                st.subheader("Temperature right now")
                col1, col2 = st.columns(2)
                col1.metric(cityName, f"{round(temperature, 1)}{unit}")
                col2.metric(cityName2, f"{round(temperature2, 1)}{unit}")
            else:
                st.subheader(f"Temperature right now in {cityName}")
                st.metric("Current temperature", f"{round(temperature, 1)}{unit}")

        ##
        historicalData = history(latitude, longitude, years)
      
        yearlyAverage = yearlyaverage(historicalData, years, unit)

        if cityName2 != "":
            historicalData2 = history(latitude2, longitude2, years)
            yearlyAverage2 = yearlyaverage(historicalData2, years, unit)    


       
        
        #Creating graph of yearly average temperatures in a city
        with trend_tab:
            if cityName2 != "":
                st.subheader(f"Average yearly temperatures in {cityName} and {cityName2}")
                st.line_chart({cityName: yearlyAverage, cityName2: yearlyAverage2}, x_label = "Year", y_label = f"Temperature ({unit})")
            else:
                st.subheader(f"Average yearly temperatures in {cityName}")
                st.line_chart(yearlyAverage, x_label = "Year", y_label = f"Temperature ({unit})")

            #All the statistics for the cities displayed
            firstyear = str(startyear)
            lastyear = str(endyear)
            change = yearlyAverage[lastyear] - yearlyAverage[firstyear]

            total = 0
            for year in yearlyAverage:
                total += yearlyAverage[year]
            totalAverage = total/len(yearlyAverage)

            hottestyear = firstyear
            coldestyear = firstyear
            for year in yearlyAverage:
                if yearlyAverage[year] > yearlyAverage[hottestyear]:
                    hottestyear = year
                if yearlyAverage[year] < yearlyAverage[coldestyear]:
                    coldestyear = year

            st.subheader(f"Summary of {cityName}")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Change since " + firstyear, f"{round(change, 2)}{unit}")
            col2.metric("Hottest year: " + hottestyear, f"{round(yearlyAverage[hottestyear], 2)}{unit}")
            col3.metric("Coldest year: " + coldestyear, f"{round(yearlyAverage[coldestyear], 2)}{unit}")
            col4.metric("Average " + firstyear + "-" + lastyear, f"{round(totalAverage, 2)}{unit}")
            
            if cityName2 != "":
                firstyear2 = str(startyear)
                lastyear2 = str(endyear)
                change2 = yearlyAverage2[lastyear2] - yearlyAverage2[firstyear2]

                total2 = 0
                for year in yearlyAverage2:
                    total2 += yearlyAverage2[year]
                totalAverage2 = total2/len(yearlyAverage2)

                hottestyear2 = firstyear2
                coldestyear2 = firstyear2
                for year in yearlyAverage2:
                    if yearlyAverage2[year] > yearlyAverage2[hottestyear2]:
                        hottestyear2 = year
                    if yearlyAverage2[year] < yearlyAverage2[coldestyear2]:
                        coldestyear2 = year

                st.subheader(f"Summary of {cityName2}")
                col5, col6, col7, col8 = st.columns(4)
                col5.metric("Change since " + firstyear2, f"{round(change2, 2)}{unit}")
                col6.metric("Hottest year: " + hottestyear2, f"{round(yearlyAverage2[hottestyear2], 2)}{unit}")
                col7.metric("Coldest year: " + coldestyear2, f"{round(yearlyAverage2[coldestyear2], 2)}{unit}")
                col8.metric("Average " + firstyear2 + "-" + lastyear2, f"{round(totalAverage2, 2)}{unit}")
        
        


        #Bar chart that allows the user picks which years they want to compare
        with compare_tab:
            st.subheader("Compare specific years")
            userselectyears = st.multiselect("Years to display:", list(yearlyAverage.keys()), default = [firstyear, lastyear])

            bardata = {}
            bardata2 = {}
            for year in userselectyears:
                bardata[year] = yearlyAverage[year]
                if cityName2 != "":
                    bardata2[year] = yearlyAverage2[year]

            if cityName2 != "":
                st.bar_chart({cityName: bardata, cityName2: bardata2}, x_label = "Year", y_label = f"Temperature ({unit})", stack = False)
            else:
                st.bar_chart(bardata, x_label = "Year", y_label = f"Temperature ({unit})")
            st.caption("This is a dynamic chart! Pick the specific years you want to compare. It also changes with the cities and temperature unit.")
    
    else: 
        st.write("City not found. Try another name.")