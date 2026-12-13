

import streamlit as st
from groq import Groq


def get_ai_farming_advice(
    question,
    crop="Not specified",
    location="Not specified",
    growth_stage="Not specified",
    language="English",
):
    api_key = st.secrets.get("GROQ_API_KEY")

    if not api_key:
        return "GROQ_API_KEY is missing from .streamlit/secrets.toml."

    try:
        client = Groq(api_key=api_key)

        prompt = f"""
You are a helpful agricultural assistant for small farmers.
Answer in {language} using simple, practical language.

Crop: {crop}
Location: {location}
Growth stage: {growth_stage}
Farmer's question: {question}

Structure your answer as:
1. Possible issue
2. What to check
3. What to do
4. Weather considerations

Do not claim a disease is confirmed without enough evidence.
Avoid unsafe pesticide recommendations.
If unsure, advise the farmer to consult a local agricultural expert.
"""

        response = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.3,
        )

        if not response.choices:
            return "Groq returned no answer. Please try again."

        answer = response.choices[0].message.content

        if answer and answer.strip():
            return answer.strip()

        return "Groq connected, but returned an empty answer."

    except Exception as error:
        print("Groq API error:", repr(error))
        return f"AI connection failed: {error}"
