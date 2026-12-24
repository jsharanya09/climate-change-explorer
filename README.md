# Climate Change Explorer

A web app for exploring how temperatures have changed over time in cities around the world, built with Python and Streamlit.

**[Try the live app](https://climate-change-explorer-e8crgmxroriiflwsp4xnkc.streamlit.app/Chatbot)** (it may take about 30 seconds to wake up)

![Climate Change Explorer](images/climate.png)

## What it does

- **Climate Data:** Search for a city, or compare two. See a map, current temperature, air quality, yearly average temperatures from 1980 to 2024, and the hottest and coldest years.
- **Chatbot:** Ask general questions about climate change and temperature trends.
- **Climate Agent:** Ask a question in your own words, and an AI agent looks up real data to answer it. It shows which tools it used and charts the results.

Questions to try with the agent:

- How has Atlanta changed since 1980?
- Is today warmer than normal in Boston?
- How many days above 100°F did Phoenix have in 2023?

## How it works

1. The Open-Meteo geocoding API turns a city name into coordinates.
2. Those coordinates are used to request historical, forecast and air quality data.
3. Python code turns the daily temperatures into yearly averages and other statistics.
4. On the agent page, Gemini chooses which of four Python functions to call, then answers using the data they return.

If a city isn't found or a request fails, the agent's tools return a clear error message so the agent can explain the problem.

## Built with

Python, Streamlit, Pydantic AI, Google Gemini, and the Open-Meteo APIs

## Run it yourself

1. Install the requirements:

   ```bash
   pip install -r requirements.txt streamlit
   ```

2. Create `.streamlit/secrets.toml` with your own Gemini API key:

   ```toml
   GOOGLE_API_KEY = "your-key-here"
   ```

3. Start the app:

   ```bash
   streamlit run Home_Page.py
   ```

## Limitations

- Historical temperatures are modeled estimates for an area, not readings from a single weather station.
- "Change" compares only the first and last year, so one unusual year can skew it. The line chart shows the full trend.
- The chatbot answers from general knowledge and can be wrong.

## About

A CS 1301 team project at Georgia Tech, Fall 2026.

Weather data by [Open-Meteo.com](https://open-meteo.com/)
