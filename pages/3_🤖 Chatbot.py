# Lab 3: Chatbot page
# TODO: Rename this file to fit your page. Keep the number at the front.
#
# A chatbot built with Pydantic AI (see the Pydantic AI pages on Canvas).
# It should:
#   - use a Pydantic AI Agent with instructions that fit your project's theme (no tools yet)
#   - use Streamlit's chat elements: st.chat_message and st.chat_input
#   - remember the conversation (message_history, saved in st.session_state)
#   - use try/except so an error shows a message instead of crashing the page
#   - stay on theme, without using any API or external data
#
# Your Gemini API key goes in .streamlit/secrets.toml as GOOGLE_API_KEY.

import streamlit as st
from pydantic_ai import Agent

st.title("Climate Chatbot")
with st.container(border=True):
    left, right = st.columns(2)
    with left:
        st.write("**Meet ClimaBot**")
        st.caption("Ask questions about climate change and temperature trends.")
    with right:
        st.write("**Good to know**")
        st.caption("ClimaBot can't look up live data. For real numbers, try the Climate Data page or the Climate Agent.")
        
agent = Agent(
    "google:gemini-3.5-flash-lite",
    instructions=(
        "You are ClimaBot, a friendly and curious climate science guide for the Climate Change Explorer app. "
        "Your tone is encouraging and easy to understand for students and beginners. Only talk about climate "
        "change, global warming, weather vs. climate, temperature trends, and how data helps us study them. "
        "If the user asks about anything else, politely say you can only help with climate topics and steer "
        "them back. You cannot look up live or historical data, so answer from general knowledge in under 6 "
        "sentences. Don't make up exact numbers or statistics, if you aren't sure, say so and suggest using "
        "the app's city search and charts to check the real data."
    ),
)
if "messages" not in st.session_state:
    st.session_state.messages = []
if "memory" not in st.session_state:
    st.session_state.memory = []

with st.sidebar:
    st.header("Chat Options")
    with st.expander("What can I ask?"):
        st.write("- What's the difference between weather and climate?")
        st.write("- What causes global warming?")
        st.write("- How do scientists study temperature trends?")
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.session_state.memory = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

prompt = st.chat_input("Ask about climate change...")

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.write(prompt)
    with st.chat_message("assistant"):
        try: 
            with st.spinner("Thinking..."):
                result = agent.run_sync(
                    prompt, message_history=st.session_state.memory
                )
            reply = result.output
            st.session_state.memory = result.all_messages()
        except Exception:
            reply = "Sorry, something went wrong. Please try again."
        st.write(reply)
    
    st.session_state.messages.append({"role": "assistant", "content": reply})
