
import streamlit as st
from streamlit_mic_recorder import speech_to_text


def get_voice_input(language="en"):
    language_codes = {
        "English": "en",
        "Kannada": "kn",
        "Hindi": "hi"
    }

    return speech_to_text(
        language=language,
        start_prompt="🎙️ Speak your question",
        stop_prompt="⏹️ Stop recording",
        just_once=True,
        use_container_width=True,
        key="farm_voice_input"
    )
