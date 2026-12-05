# Lab 4: Agent page
# TODO: Rename this file to fit your page. Keep the number at the front.
#
# Your chatbot again, but now the agent can call your own Python functions as tools
# (see "Giving Your Agent Tools" on Canvas).
# It should:
#   - include at least 2 data-processing functions for your API, written by you, with type
#     hints and docstrings (the agent reads these to decide when to use each tool)
#   - include at least 2 extra tools, which you may build with help from AI. Base these tools
#     on the "cool things to do" in your Dream Project Plan (see "Building Tools for Your Plan" on Canvas)
#   - leave a comment on each tool, and any other code, that AI helped you write
#   - give your tools to a Pydantic AI Agent with tools=[...]
#   - use Streamlit's chat elements, remember the conversation, and use try/except
#   - show what the agent did: which tools it called, and a display of their results
#     (see "Displaying What the Agent Does" on Canvas)

import requests
import streamlit as st
from pydantic_ai import Agent

def get_city_info(city:str) -> dict:
    """ Look up a city's name, country, latitude, and longitude.

    Args:
        city: Name of a city. Example of "Atlanta" 
    """
    city = city.strip()

    try: 
        response = requests.get("https://geocoding-api.open-meteo.com/v1/search?name=" + city + "&count=1&language=en")
        response.raise_for_status()
        data = response.json()
    except:
        return {"error": f"Could not look up city '{city}'."}
    if "results" not in data:
        return {"error": f"No city named '{city}' was found."}
    
    place = data["results"][0]
    country = "Unknown"
    if "country" in place:
        country = place["country"]
    
    return {"name": place["name"], "country": country, "latitude": place["latitude"], "longitude": place["longitude"]}

def get_yearly_temperatures(city:str, start_year: int, end_year: int, unit:str) -> dict:
    """ Get a city's average temperature for each year in a range to see how it has changed over time.

        Args:
            city: Name of a city. Example of "Atlanta"
            start_year: First year to include, from 1940 to 2025, example 1980
            end_year: Last year to include, from 1940 to 2025, example 2020. 
            unit: "C" for celsius or "F" for Fahrenheit

    """

    unit = unit.upper()
    if unit != "C" and unit != "F":
        return {"error": "Unit must be C for Celsius or F for Fahrenheit."}
    if start_year < 1940 or end_year > 2025 or start_year > end_year:
        return {"error": "Years must be from 1940 to 2025, and start year can't be bigger than end_year."}
    
    place = get_city_info(city)
    if "error" in place:
        return place
    
    url = ("https://archive-api.open-meteo.com/v1/archive?latitude=" + str(place["latitude"])
           + "&longitude=" + str(place["longitude"])
           + "&start_date=" + str(start_year) + "-01-01"
           + "&end_date=" + str(end_year) + "-12-31"
           + "&daily=temperature_2m_mean&timezone=auto")
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
    
    except: 
        return {"error": f"Could not get temperature data for '{city}'."}
    
    dates = data["daily"]["time"]
    temps = data["daily"]["temperature_2m_mean"]


    yearly_averages = {}


    for year in range(start_year, end_year + 1):
        yearTemps = []
        
        for i in range(len(dates)):     
            if dates[i][:4] == str(year) and temps[i] != None:
                yearTemps.append(temps[i])
        
        if len(yearTemps) > 0:
            average = sum(yearTemps) / len(yearTemps)
            if unit == "F":
                average = average * 9 / 5 + 32
            yearly_averages[str(year)] = round(average, 2)

    if str(start_year) not in yearly_averages or str(end_year) not in yearly_averages:
        return {"error": f"Not enough temperature data for '{city}' in those years."}
    change = yearly_averages[str(end_year)] - yearly_averages[str(start_year)]
    return {"city": place["name"], "country": place["country"], "unit": unit, "yearly_averages": yearly_averages, "change": round(change,2)}

# Your tools go here (You must define your tools before your agent!):

# AI-assisted : tool from our plan ("current temperature vs. historical average").
# Gets today's average temperature from the Forecast API, then averages the same calendar date
# from 1991-2020 (the standard "climate normal" period) using the Historical Weather API.
def compare_today_to_average(city: str, unit: str) -> dict:
    """Compare today's average temperature in a city to the 1991-2020 average for the same date.

    Args:
        city: Name of a city, e.g. 'Atlanta'.
        unit: 'C' for Celsius or 'F' for Fahrenheit.
    """
    unit = unit.upper()
    if unit != "C" and unit != "F":
        return {"error": "Unit must be C for Celsius or F for Fahrenheit."}

    
    place = get_city_info(city)
    if "error" in place:
        return place

    # Today's average temperature (forecast)
    try:
        response = requests.get("https://api.open-meteo.com/v1/forecast?latitude=" + str(place["latitude"])
                                + "&longitude=" + str(place["longitude"])
                                + "&daily=temperature_2m_mean&forecast_days=1&timezone=auto")
        response.raise_for_status()
        today_data = response.json()
    except:
        return {"error": f"Could not get today's temperature for '{city}'."}

    today_date = today_data["daily"]["time"][0]      # e.g. "2026-12-03"
    today_temp = today_data["daily"]["temperature_2m_mean"][0]
    month_day = today_date[5:]                        # e.g. "12-03"

    # Same date in past years
    try:
        response = requests.get("https://archive-api.open-meteo.com/v1/archive?latitude=" + str(place["latitude"])
                                + "&longitude=" + str(place["longitude"])
                                + "&start_date=1991-01-01&end_date=2020-12-31"
                                + "&daily=temperature_2m_mean&timezone=auto")
        response.raise_for_status()
        history_data = response.json()
    except:
        return {"error": f"Could not get past temperature data for '{city}'."}

    dates = history_data["daily"]["time"]
    temps = history_data["daily"]["temperature_2m_mean"]

    past_values = {}
    for i in range(len(dates)):
        if dates[i][5:] == month_day and temps[i] != None:
            temp = temps[i]
            if unit == "F":
                temp = temp * 9 / 5 + 32
            past_values[dates[i][:4]] = round(temp, 2)

    if today_temp == None or len(past_values) == 0:
        return {"error": f"Not enough data to compare today for '{city}'."}

    if unit == "F":
        today_temp = today_temp * 9 / 5 + 32

    total = 0
    for year in past_values:
        total += past_values[year]
    average = total / len(past_values)

    return {
        "city": place["name"],
        "date": today_date,
        "unit": unit,
        "today": round(today_temp, 2),
        "historical_average": round(average, 2),
        "difference": round(today_temp - average, 2),
        "past_values": past_values,
    }


# AI-assisted : extra tool from our plan ("extreme days counter").
# Counts days in one year where the max temperature was above a threshold, in total and by month.
def count_hot_days(city: str, year: int, threshold: float, unit: str) -> dict:
    """Count how many days in a year a city's high temperature was above a threshold.

    Args:
        city: Name of a city, e.g. 'Phoenix'.
        year: The year to check, from 1940 to 2025, e.g. 2023.
        threshold: The temperature to count days above, e.g. 90.
        unit: 'C' for Celsius or 'F' for Fahrenheit (the threshold uses this unit).
    """
    
    unit = unit.upper()
    if unit != "C" and unit != "F":
        return {"error": "Unit must be C for Celsius or F for Fahrenheit."}

    if year < 1940 or year > 2025:
        return {"error": "Year must be from 1940 to 2025."}

    place = get_city_info(city)
    if "error" in place:
        return place

    try:
        response = requests.get("https://archive-api.open-meteo.com/v1/archive?latitude=" + str(place["latitude"])
                                + "&longitude=" + str(place["longitude"])
                                + "&start_date=" + str(year) + "-01-01"
                                + "&end_date=" + str(year) + "-12-31"
                                + "&daily=temperature_2m_max&timezone=auto")
        response.raise_for_status()
        data = response.json()
    except:
        return {"error": f"Could not get temperature data for '{city}'."}

    dates = data["daily"]["time"]
    highs = data["daily"]["temperature_2m_max"]

    hot_days_by_month = {}
    for month in ["01", "02", "03", "04", "05", "06", "07", "08", "09", "10", "11", "12"]:
        hot_days_by_month[month] = 0

    hot_days = 0
    for i in range(len(dates)):
        if highs[i] != None:
            high = highs[i]
            if unit == "F":
                high = high * 9 / 5 + 32
            if high > threshold:
                hot_days += 1
                month = dates[i][5:7]                  # e.g. "07"
                hot_days_by_month[month] += 1

    return {
        "city": place["name"],
        "year": year,
        "threshold": threshold,
        "unit": unit,
        "hot_days": hot_days,
        "hot_days_by_month": hot_days_by_month,
    }

def show_results(steps, tool_results):
    if len(steps) > 0:
        with st.expander("Tools used", expanded=True):
            for step in steps:
                st.caption(step)

    for toolentry in tool_results:
        with st.container(border=True):  
            data = toolentry["result"]
            if "error" in data:
                st.write(toolentry["tool"] + " error: " + data["error"])

            elif toolentry["tool"] == "get_city_info":
                st.subheader(data["name"] + ", " + data["country"])
                st.map({"latitude": [data["latitude"]], "longitude": [data["longitude"]]})

            elif toolentry["tool"] == "get_yearly_temperatures":
                st.subheader("Yearly average temperature in " + data["city"])
                st.line_chart(data["yearly_averages"], x_label="Year", y_label="Temperature (" + data["unit"] + ")")
                st.metric("Change over the period", str(data["change"]) + data["unit"])
            
            elif toolentry["tool"] == "compare_today_to_average":
                st.subheader("Today vs. normal in " + data["city"] + " (" + data["date"] + ")")
                todaycolumn, averagecolumn, differencecolumn = st.columns(3)
                todaycolumn.metric("Today", str(data["today"]) + data["unit"])
                averagecolumn.metric("1991-2020 average", str(data["historical_average"]) + data["unit"])
                differencecolumn.metric("Difference", str(data["difference"]) + data["unit"])
                st.bar_chart(data["past_values"], x_label="Year", y_label="Temperature on this date (" + data["unit"] + ")")
            
            elif toolentry["tool"] == "count_hot_days":
                st.subheader("Days above " + str(data["threshold"]) + data["unit"] + " in " + data["city"] + ", " + str(data["year"]))
                st.metric("Hot days", data["hot_days"])
                st.bar_chart(data["hot_days_by_month"], x_label="Month", y_label="Hot days")

# Your agent goes here:


st.title("Climate Agent")
with st.container(border=True):
    left, right = st.columns(2)
    left.write("**Ask about real temperature data for any city.**")
    right.caption("The agent looks it up and shows charts of what it found.")
agent = Agent(
    "google:gemini-3.5-flash-lite",
    instructions=(
        "You are ClimaBot, a friendly climate data assistant for the Climate Change Explorer app. "
        "Keep answers short and easy to understand. Only talk about climate and weather topics. "
        "Use get_city_info to find where a city is. "
        "Use get_yearly_temperatures to see how a city's temperature has changed over the years. "
        "Use compare_today_to_average to tell if today is warmer or colder than normal for a city. "
        "Use count_hot_days to count how many hot days a city had in a year. count_hot_days only counts day ABOVE a temperature. If the user asks about cold days or days below a temperature, say you can't look that up yet.If the user doesn't say a year for count_hot_days, ask them which year they mean. "
        "If the user doesn't say which years for get_yearly_temperatures, use 1940 to 2025 and tell them which years you used. "
        "Always use the tools for real data instead of guessing. "
        "When showing temperatures, use 'F' if the user doesn't say Celsius or Fahrenheit. "
        "But if the user gives a temperature threshold (like 'days over 30') without a unit, do not guess: ask them which unit they mean before calling count_hot_days."
        "If a tool returns an error, explain it to the user. "
        "Always say the city and country you looked up, so the user can tell if it's the right place."
    ),
    tools=[get_city_info, get_yearly_temperatures, compare_today_to_average, count_hot_days],
)


if "agent_messages" not in st.session_state:
    st.session_state.agent_messages = []

if "agent_memory" not in st.session_state:
    st.session_state.agent_memory = []

with st.sidebar:

    st.header("Agent Options")
    with st.expander("Try asking"):
        st.write("- How has Atlanta changed since 1980?")
        st.write("- Is today warmer than normal in Boston?")
        st.write("- How many days above 100F did Phoenix have in 2023?")
    if st.button("Clear agent chat"):
        st.session_state.agent_messages = []
        st.session_state.agent_memory = []

for message in st.session_state.agent_messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message["role"] == "assistant":
            show_results(message["steps"], message["tool_results"])

prompt = st.chat_input("Ask about a city's temperature, e.g. 'How has Atlanta changed since 1980?'")

if prompt:
    st.session_state.agent_messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)

    with st.chat_message("assistant"):
        steps = []
        tool_results = []
        try:
            with st.spinner("Looking up data..."):
                result = agent.run_sync(
                    prompt, message_history=st.session_state.agent_memory
                )
            reply = result.output
            st.session_state.agent_memory = result.all_messages()
            # Loop from the "Displaying What the Agent Does" Canvas page
            for msg in result.new_messages():
                for part in msg.parts:
                    if part.part_kind == "tool-call":
                        steps.append("Called " + part.tool_name + " with " + str(part.args_as_dict()))
                    elif part.part_kind == "tool-return":
                        tool_results.append({"tool": part.tool_name, "result": part.content})
        except Exception:
            reply = "Sorry, something went wrong. Please try again."
        st.write(reply)
        show_results(steps, tool_results)

    # This saves the answer so it doesn't dissapear whenever a new question is asked. 
    st.session_state.agent_messages.append(
        {"role": "assistant", "content": reply, "steps": steps, "tool_results": tool_results}
    )