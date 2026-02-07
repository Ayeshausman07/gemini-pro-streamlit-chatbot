import os
import streamlit as st
from dotenv import load_dotenv
import google.generativeai as gen_ai
import sys

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if not GOOGLE_API_KEY:
    st.error("GOOGLE_API_KEY not found in .env file!")
    st.stop()

#st.write("API Key found (first 10 chars):", GOOGLE_API_KEY[:10] + "...")

# -----------------------------
# Configure Google AI
# -----------------------------
gen_ai.configure(api_key=GOOGLE_API_KEY)

# -----------------------------
# List available models (backend only, no display)
# -----------------------------
try:
    models = gen_ai.list_models()

    # Filter for models that support generateContent
    available_models = [
        {
            'name': m.name,
            'display_name': getattr(m, 'display_name', 'N/A'),
            'methods': m.supported_generation_methods
        }
        for m in models
        if 'generateContent' in m.supported_generation_methods
    ]

    if not available_models:
        st.error("No models found that support generateContent!")
        st.stop()

    # -----------------------------
    # Let user choose a model (dropdown only)
    # -----------------------------
    model_options = [m['name'].replace('models/', '') for m in available_models]
    selected_model = st.selectbox("Select a model:", model_options)

    # Initialize selected model
    model = gen_ai.GenerativeModel(selected_model)

    # -----------------------------
    # Initialize chat session
    # -----------------------------
    if "chat_session" not in st.session_state or st.button("Reset Chat"):
        st.session_state.chat_session = model.start_chat(history=[])
        st.rerun()

    # -----------------------------
    # Display title
    # -----------------------------
    st.title(f"🤖 Chat with {selected_model}")

    # -----------------------------
    # Show previous chat messages
    # -----------------------------
    for message in st.session_state.chat_session.history:
        role = "assistant" if message.role == "model" else message.role
        with st.chat_message(role):
            st.markdown(message.parts[0].text)

    # -----------------------------
    # User input
    # -----------------------------
    user_prompt = st.chat_input("Ask me anything...")
    if user_prompt:
        # Show user's message in chat
        st.chat_message("user").markdown(user_prompt)

        try:
            # Send message to the AI
            gemini_response = st.session_state.chat_session.send_message(user_prompt)

            # Display AI response
            with st.chat_message("assistant"):
                st.markdown(gemini_response.text)
        except Exception as e:
            st.error(f"Error: {str(e)}")

except Exception as e:
    st.error(f"Error listing models: {str(e)}")
