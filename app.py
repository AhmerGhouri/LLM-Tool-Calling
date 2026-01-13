import streamlit as st
import os
from dotenv import load_dotenv
from agent import WeatherAgent

# Load environment variables if available
load_dotenv()

st.set_page_config(page_title="Weather Agent Chatbot", page_icon="🌤️")

st.title("🌤️ Weather Agent Chatbot")
st.markdown("Ask me anything about the weather in any city! (Powered by Hugging Face)")

# Sidebar for API Keys
with st.sidebar:
    st.header("Configuration")
    
    # Use environment variables if they exist, otherwise show input
    env_hf = os.getenv("HUGGINGFACE_TOKEN")
    env_owm = os.getenv("OPENWEATHER_API_KEY")

    if env_hf and env_owm:
        st.success("✅ API Keys loaded from `.env`")
        hf_token = env_hf
        owm_key = env_owm
    else:
        hf_token = st.text_input("Hugging Face Token", type="password", value="")
        owm_key = st.text_input("OpenWeatherMap API Key", type="password", value="")
        
        if not hf_token or not owm_key:
            st.warning("Please provide both API keys (or set them in `.env`) to start chatting.")
            st.info("Get your Hugging Face token [here](https://huggingface.co/settings/tokens) and OpenWeatherMap key [here](https://home.openweathermap.org/api_keys).")

# Initialize Chat Memory
if "messages" not in st.session_state:
    st.session_state.messages = []

# Initialize Agent
if hf_token and owm_key:
    if "agent" not in st.session_state or st.session_state.get("last_keys") != (hf_token, owm_key):
        st.session_state.agent = WeatherAgent(hf_token, owm_key)
        st.session_state.last_keys = (hf_token, owm_key)
else:
    st.session_state.agent = None

# Display Chat History
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat Input
if prompt := st.chat_input("What's the weather like in Tokyo?"):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Generate response
    with st.chat_message("assistant"):
        if st.session_state.agent:
            with st.spinner("Consulting the weather spirits..."):
                response = st.session_state.agent.ask(prompt)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
        else:
            st.error("Agent not initialized. Please provide API keys in the sidebar.")
