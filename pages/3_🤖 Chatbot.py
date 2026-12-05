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
    leftside, rightside = st.columns(2)
    with leftside:
        st.write("**Meet ClimaBot**")
        st.caption("Ask questions about climate change and temperature trends.")
    with rightside:
        st.write("**Good to know**")
        st.caption("ClimaBot can't look up live data. For real numbers, try the Climate Data page or the Climate Agent.")
        
chatbot = Agent(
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
if "screenmessages" not in st.session_state:
    st.session_state.screenmessages = []
if "chatbotmemory" not in st.session_state:
    st.session_state.chatbotmemory = []

with st.sidebar:
    st.header("Chat Options")
    with st.expander("What can I ask?"):
        st.write("- What's the difference between weather and climate?")
        st.write("- What causes global warming?")
        st.write("- How do scientists study temperature trends?")
    if st.button("Clear chat"):
        st.session_state.screenmessages = []
        st.session_state.chatbotmemory = []

for message in st.session_state.screenmessages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

question = st.chat_input("Ask about climate change...")

if question:
    st.session_state.screenmessages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        try: 
            with st.spinner("Thinking..."):
                result =  chatbot.run_sync(
                    question, message_history=st.session_state.chatbotmemory
                )
            chatbotanswer = result.output
            st.session_state.chatbotmemory = result.all_messages()
        except Exception:
            chatbotanswer = "Sorry, something went wrong. Please try again."
        st.write(chatbotanswer)
    
    st.session_state.screenmessages.append({"role": "assistant", "content": chatbotanswer})
