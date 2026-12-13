import io
import os
import base64

import json



import html



from datetime import datetime



from gtts import gTTS







import pandas as pd

import streamlit as st



import streamlit.components.v1 as components



from streamlit_mic_recorder import speech_to_text







from services.knowledge_service import get_farming_advice



from services.ai_service import get_ai_farming_advice



from services.auth_service import sign_up, sign_in, sign_out

from services.farm_data_service import (

    load_profile,

    save_profile,

    load_history,

    save_history,

    clear_history,

)













 # --------------------------------------------------



 # PAGE CONFIGURATION



 # --------------------------------------------------







st.set_page_config(



    page_title="AI Farm Assistant",



    page_icon="🌱",



    layout="wide",



    initial_sidebar_state="expanded",



)



 # --------------------------------------------------

 # AUTHENTICATION

 # --------------------------------------------------



if "auth_user" not in st.session_state:

    st.session_state["auth_user"] = None



if st.session_state["auth_user"] is None:

    st.title("🌱 AI Farm Assistant")

    st.subheader("Welcome, Farmer")

    st.write("Log in or create an account to access your farm assistant.")



    login_tab, signup_tab = st.tabs(["Login", "Create account"])



    with login_tab:

        with st.form("login_form"):

            login_email = st.text_input("Email address")

            login_password = st.text_input(

                "Password",

                type="password",

            )

            login_clicked = st.form_submit_button(

                "Login",

                type="primary",

                use_container_width=True,

            )



        if login_clicked:

            if not login_email.strip() or not login_password:

                st.warning("Enter your email and password.")

            else:

                try:

                    st.session_state["auth_user"] = sign_in(

                        login_email,

                        login_password,

                    )

                    st.rerun()

                except Exception as error:

                    print("Login error:", repr(error))

                    st.error(

                        "Login failed. Check your credentials, "

                        "email confirmation, and Supabase settings."

                    )



    with signup_tab:

        with st.form("signup_form"):

            signup_name = st.text_input("Full name")

            signup_email = st.text_input("Email address")

            signup_password = st.text_input(

                "Create password",

                type="password",

            )

            signup_confirm = st.text_input(

                "Confirm password",

                type="password",

            )

            signup_clicked = st.form_submit_button(

                "Create account",

                type="primary",

                use_container_width=True,

            )



        if signup_clicked:

            if not signup_name.strip() or not signup_email.strip():

                st.warning("Enter your name and email.")

            elif len(signup_password) < 8:

                st.warning("Password must contain at least 8 characters.")

            elif signup_password != signup_confirm:

                st.warning("The passwords do not match.")

            else:

                try:

                    response = sign_up(

                        signup_email,

                        signup_password,

                        signup_name,

                    )



                    if response.session and response.user:

                        st.success("Account created! You are ready to log in.")

                    else:

                        st.success(

                            "Account created! Check your email to confirm "

                            "your account, then log in."

                        )

                except Exception as error:

                    print("Signup error:", repr(error))

                    st.error(

                        "Account creation failed. Check the email "

                        "and Supabase Authentication settings."

                    )



    st.stop()













 # --------------------------------------------------



 # SESSION STATE



 # --------------------------------------------------







if "farm_history" not in st.session_state:



    st.session_state["farm_history"] = []







if "recognized_problem" not in st.session_state:



    st.session_state["recognized_problem"] = ""







if "last_answer" not in st.session_state:



    st.session_state["last_answer"] = ""







if "last_language" not in st.session_state:



    st.session_state["last_language"] = "English"















 # --------------------------------------------------



 # CUSTOM CSS



 # --------------------------------------------------







st.markdown(

    """

    <style>

    :root { --farm-green: #1f6539; --farm-dark: #123c26; --farm-light: #edf6e9; --farm-ink: #24352a; }

    .stApp { background: linear-gradient(145deg, #f7faf5 0%, #edf5e9 100%); color: var(--farm-ink); }

    .block-container { padding-top: 1.8rem; padding-bottom: 3rem; max-width: 1280px; }

    [data-testid="stSidebar"] { background: linear-gradient(180deg, #e5f1e2 0%, #f4f8f1 100%); border-right: 1px solid #d7e6d2; }

    [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3 { color: var(--farm-dark); font-weight: 800; }

    h1, h2, h3 { color: var(--farm-dark); letter-spacing: -0.35px; }

    h1 { font-weight: 800; }

    .hero { position: relative; overflow: hidden; padding: 34px 36px; margin: 0 0 24px; border-radius: 24px; color: white; background: linear-gradient(120deg, #123c26 0%, #1f6539 55%, #4c9560 100%); box-shadow: 0 16px 36px rgba(25, 76, 42, .18); animation: farmFadeIn .65s ease-out both; }

    .hero:after { content: ""; position: absolute; width: 230px; height: 230px; border: 1px solid rgba(255,255,255,.18); border-radius: 50%; right: -60px; top: -85px; box-shadow: 0 0 0 28px rgba(255,255,255,.04), 0 0 0 58px rgba(255,255,255,.035); pointer-events: none; }

    .hero-kicker { display: inline-block; padding: 7px 12px; border: 1px solid rgba(255,255,255,.28); border-radius: 999px; background: rgba(255,255,255,.10); color: #f1f9ee; font-size: 12px; font-weight: 750; letter-spacing: 1.2px; }

    .hero h1 { color: white !important; font-size: clamp(28px, 3vw, 42px); line-height: 1.15; margin: 18px 0 12px; }

    .hero p { max-width: 740px; color: #edf7ec !important; font-size: 16px; line-height: 1.75; margin-bottom: 0; }

    .hero-points { margin-top: 22px; color: #e7f5e4; font-size: 13px; font-weight: 600; }

    .info-card { height: 100%; box-sizing: border-box; background: rgba(255,255,255,.94); padding: 23px; border-radius: 18px; border: 1px solid #dce9d9; border-top: 4px solid #438653; min-height: 160px; margin-bottom: 16px; box-shadow: 0 5px 18px rgba(36,73,42,.055); animation: cardEntrance .65s ease-out both; transition: transform .28s ease, box-shadow .28s ease, border-color .28s ease; }

    .info-card:hover { transform: translateY(-6px); border-color: #b7d5b3; box-shadow: 0 14px 30px rgba(30,90,50,.14); }

    .info-card .card-icon { font-size: 27px; margin-bottom: 13px; }

    .info-card h3 { color: #205c35 !important; font-size: 19px; margin: 0 0 9px; }

    .info-card p { color: #526456 !important; line-height: 1.65; margin: 0; font-size: 14px; }

    .info-card:nth-of-type(2) { animation-delay: .12s; }

    .info-card:nth-of-type(3) { animation-delay: .24s; }

    div.stButton > button, div.stFormSubmitButton > button { border-radius: 11px; font-weight: 650; min-height: 44px; transition: transform .2s ease, box-shadow .2s ease, background-color .2s ease; }

    div.stButton > button:hover, div.stFormSubmitButton > button:hover { transform: translateY(-2px); box-shadow: 0 6px 16px rgba(30,90,50,.18); }

    div.stButton > button[kind="primary"], div.stFormSubmitButton > button[kind="primary"] { background: #287644; border: 1px solid #287644; color: white; }

    div.stButton > button[kind="primary"]:hover, div.stFormSubmitButton > button[kind="primary"]:hover { background: #205c35; border-color: #205c35; }

    div[data-baseweb="input"] input, div[data-baseweb="textarea"] textarea { border-radius: 10px; }

    [data-testid="stMetric"] { background: rgba(255,255,255,.95); border: 1px solid #dce9d9; border-radius: 15px; padding: 17px; box-shadow: 0 4px 14px rgba(36,73,42,.04); transition: transform .22s ease, box-shadow .22s ease; }

    [data-testid="stMetric"]:hover { transform: translateY(-3px); box-shadow: 0 9px 20px rgba(36,73,42,.09); }

    [data-testid="stMetricLabel"] { color: #526456; }

    [data-testid="stMetricValue"] { color: #205c35; font-weight: 750; }

    [data-testid="stExpander"] { background: rgba(255,255,255,.88); border: 1px solid #dce9d9; border-radius: 12px; }

    hr { border-color: #dce9d9; }

    @keyframes farmFadeIn { from { opacity: 0; transform: translateY(12px); } to { opacity: 1; transform: translateY(0); } }

    @keyframes cardEntrance { from { opacity: 0; transform: translateY(16px); } to { opacity: 1; transform: translateY(0); } }

    [data-testid="stMainBlockContainer"] { animation: farmFadeIn .55s ease-out both; }

    @media (prefers-reduced-motion: reduce) { *, *::before, *::after { animation: none !important; transition: none !important; } }

    </style>

    """,

    unsafe_allow_html=True,

)





 # HELPER FUNCTIONS



 # --------------------------------------------------







LANGUAGES = {



    "English": {



        "speech_code": "en",



        "tts_code": "en-IN",



    },



    "Kannada": {



        "speech_code": "kn",



        "tts_code": "kn-IN",



    },



    "Hindi": {



        "speech_code": "hi",



        "tts_code": "hi-IN",



    },



}











def display_list(value):



    """Display a list or text in a readable format."""







    if isinstance(value, list):



        for item in value:



            st.markdown(f"- {item}")



    elif value:



        st.write(value)



    else:



        st.write("No information available.")



















def speak_text(text, language):



    """Speak farming advice in English, Kannada, or Hindi."""







    text = str(text).strip()







    if not text:



        st.warning("There is no advice to read aloud.")



        return







    # Kannada: generate MP3 audio using Google Text-to-Speech.



    if language == "Kannada":



        try:



            with st.spinner("Generating Kannada audio..."):



                audio_buffer = io.BytesIO()







                tts = gTTS(



                    text=text,



                    lang="kn",



                    slow=False



                )







                tts.write_to_fp(audio_buffer)



                audio_buffer.seek(0)







            st.audio(



                audio_buffer.getvalue(),



                format="audio/mp3"



            )







            st.caption(



                "Kannada audio is ready. Press Play to listen."



            )







        except Exception as error:



            st.error(f"Kannada audio error: {error}")



            print("Kannada TTS error:", repr(error))







        return







    # English and Hindi: keep browser speech synthesis.



    language_settings = {



        "English": "en-IN",



        "Hindi": "hi-IN",



    }







    voice_code = language_settings.get(language, "en-IN")



    safe_text = json.dumps(text)



    safe_language = json.dumps(voice_code)







    components.html(



        f"""



        <script>



        const message = {safe_text};



        const lang = {safe_language};







        if ("speechSynthesis" in window) {{



            window\.speechSynthesis.cancel();







            const utterance =



                new SpeechSynthesisUtterance(message);







            utterance.lang = lang;



            utterance.rate = 0.9;







            const voices =



                window\.speechSynthesis.getVoices();







            const matchingVoice = voices.find(



                voice =>



                    voice.lang.toLowerCase() ===



                    lang.toLowerCase()



            );







            if (matchingVoice) {{



                utterance.voice = matchingVoice;



            }}







            window\.speechSynthesis.speak(utterance);



        }}



        </script>



        """,



        height=0,



    )



















def analyze_crop_image(image_bytes, mime_type, crop, location, growth_stage, description, language):
    """Analyze a crop photo with Groq's vision-capable model."""
    try:
        from groq import Groq
    except ImportError as error:
        raise RuntimeError("The Groq Python package is missing. Install it with: pip install groq") from error

    api_key = None
    try:
        api_key = st.secrets.get("GROQ_API_KEY")
    except Exception:
        pass
    api_key = api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY was not found. Add it to .streamlit/secrets.toml or your environment.")

    encoded_image = base64.b64encode(image_bytes).decode("utf-8")
    data_url = f"data:{mime_type};base64,{encoded_image}"
    prompt = f"""You are a cautious agricultural support assistant. Review the uploaded crop photo and the farmer's details.
Crop: {crop}
Location: {location or 'Not provided'}
Growth stage: {growth_stage or 'Not provided'}
Farmer's description: {description or 'No additional description'}
Respond in {language}. Use these headings: What I can observe; Possible causes (not a confirmed diagnosis); What the farmer can check next; Safe next steps; When to contact a local agricultural expert. Do not claim certainty from an image alone. Do not recommend specific pesticide dosages or mixing instructions. If the image is unclear or does not show a crop, say so and ask for a clearer photo."""

    client = Groq(api_key=api_key)
    completion = client.chat.completions.create(
        model="qwen/qwen3.8-27b",
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": data_url}},
            ],
        }],
        temperature=0.2,
        max_completion_tokens=1200,
    )
    return completion.choices[0].message.content or "The model did not return an analysis. Please try again with a clearer image."


def get_advice(crop, location, growth_stage, problem, language):



    """



    Check the local knowledge base first.



    If no matching issue exists, ask the configured AI service.



    """







    known_advice = get_farming_advice(crop, problem)







    if known_advice:



        return {



            "source": "knowledge_base",



            "answer": known_advice,



        }







    answer = get_ai_farming_advice(



        question=problem,



        crop=crop,



        location=location or "Not specified",



        growth_stage=growth_stage or "Not specified",



        language=language,



    )







    return {



        "source": "ai",



        "answer": answer,



    }











 # --------------------------------------------------



 # SIDEBAR NAVIGATION



 # --------------------------------------------------







with st.sidebar:



    st.markdown("## 🌱 Farm Assistant")



    st.caption("Smart support for farmers")



    st.divider()







    page = st.radio(



        "Navigation",



       [

    "Dashboard",

    "Crop Guide",

    "Weather",

    "History",

    "My Profile",

    "About",

],



        label_visibility="collapsed",



    )







    st.divider()







    st.markdown("### 🌍 Language")



    language = st.selectbox(



        "Choose your language",



        ["English", "Kannada", "Hindi"],



        key="app_language",



    )







    st.caption(



        "Use your preferred language for questions "



        "and AI responses."



    )

    st.divider()



auth_user = st.session_state.get("auth_user", {})



if auth_user:

    st.caption(f"Logged in: {auth_user.get('email', '')}")



if st.button("🚪 Logout", use_container_width=True):

    sign_out()

    st.rerun()















 # --------------------------------------------------



 # HOME PAGE



 # --------------------------------------------------







if page == "Dashboard":











    # Premium welcome banner and animated feature cards

    st.markdown(

        """<section class="hero">

<div class="hero-kicker">🌱 YOUR SMART FARMING COMPANION</div>

<h1>Grow smarter.<br>Farm with confidence.</h1>

<p>Practical crop guidance, AI-powered answers and live weather information — designed to help you make your next farming decision with more confidence.</p>

<div class="hero-points">🌿 Crop care &nbsp; · &nbsp; 🤖 AI guidance &nbsp; · &nbsp; 🌦️ Live weather &nbsp; · &nbsp; 🎙️ Voice support</div>

</section>""",

        unsafe_allow_html=True,

    )



    card1, card2, card3 = st.columns(3, gap="medium")

    with card1:

        st.markdown(

            """<div class="info-card"><div class="card-icon">🌿</div><h3>Crop Care</h3><p>Explore common crop symptoms and get clear, practical steps to investigate the problem.</p></div>""",

            unsafe_allow_html=True,

        )

    with card2:

        st.markdown(

            """<div class="info-card"><div class="card-icon">🤖</div><h3>AI Farming Advice</h3><p>Ask questions using your crop, location and growth stage for guidance tailored to your situation.</p></div>""",

            unsafe_allow_html=True,

        )

    with card3:

        st.markdown(

            """<div class="info-card"><div class="card-icon">🌦️</div><h3>Weather & Voice</h3><p>Check live weather and ask your farming questions by voice in supported languages.</p></div>""",

            unsafe_allow_html=True,

        )



    st.markdown("<div style='height:8px'></div>", unsafe_allow_html=True)


    # Farm question form



    st.subheader("🌱 Tell Us About Your Farm")







    st.caption(



        "Enter your crop details and describe the issue "



        "to receive farming guidance."



    )







    crop_options = [



        "Tomato",



        "Rice",



        "Chilli",



        "Groundnut",



        "Maize",



        "Cotton",



        "Sugarcane",



        "Wheat",



        "Potato",



        "Onion",



        "Other",



    ]







    with st.form("farm_question_form"):







        crop = st.selectbox(



            "🌾 Select your crop",



            crop_options,



        )







        if crop == "Other":



            crop = st.text_input(



                "Enter your crop name",



                placeholder="e.g. Banana",



            )







        location = st.text_input(



            "📍 Farm location (optional)",



            placeholder="e.g. Mysuru, Karnataka",



        )







        growth_stage = st.selectbox(



            "🌿 Crop growth stage",



            [



                "Not sure",



                "Seedling",



                "Vegetative growth",



                "Flowering",



                "Fruiting / grain formation",



                "Harvesting stage",



            ],



        )







        problem = st.text_area(



            "📝 Describe your question or crop problem",



            value=st.session_state["recognized_problem"],



            placeholder=(



                "Example: My tomato leaves are turning yellow. "



                "What could be the reason?"



            ),



            height=120,



        )







        submitted = st.form_submit_button(



            "🌿 Get Farming Advice",



            use_container_width=True,



            type="primary",



        )







    # Crop photo analysis
    st.divider()
    st.subheader("📷 Upload a Crop Photo for AI Analysis")
    st.caption("Upload a clear photo of affected leaves, stems, fruit, or the whole plant. The analysis is preliminary and may be wrong.")

    crop_image = st.file_uploader(
        "Choose a crop image",
        type=["jpg", "jpeg", "png", "webp"],
        help="JPG, JPEG, PNG, or WEBP. Keep the image under 10 MB.",
        key="crop_problem_image",
    )
    image_description = st.text_area(
        "What symptoms have you noticed? (optional)",
        placeholder="e.g. Yellow spots appeared three days ago after heavy rain.",
        height=80,
        key="crop_image_description",
    )

    if crop_image is not None:
        if crop_image.size > 10 * 1024 * 1024:
            st.error("Please upload an image smaller than 10 MB.")
        else:
            st.image(crop_image, caption="Uploaded crop photo", use_container_width=True)
            if st.button("🔎 Analyze Crop Photo", type="primary", use_container_width=True, key="analyze_crop_photo"):
                with st.spinner("🌿 Reviewing the photo and preparing possible explanations..."):
                    try:
                        image_mime = crop_image.type or "image/jpeg"
                        image_answer = analyze_crop_image(
                            image_bytes=crop_image.getvalue(),
                            mime_type=image_mime,
                            crop=str(crop),
                            location=str(location).strip(),
                            growth_stage=str(growth_stage),
                            description=image_description.strip(),
                            language=language,
                        )
                        st.session_state["last_answer"] = image_answer
                        st.session_state["last_language"] = language
                        st.session_state["farm_history"].insert(0, {
                            "time": datetime.now().strftime("%d-%m-%Y %H:%M"),
                            "crop": str(crop),
                            "location": str(location).strip(),
                            "stage": str(growth_stage),
                            "question": "Crop photo analysis: " + (image_description.strip() or "Uploaded crop photo"),
                            "language": language,
                            "source": "vision_ai",
                            "answer": image_answer,
                        })
                        st.session_state["current_result"] = {
                            "source": "vision_ai",
                            "answer": image_answer,
                            "question": "Crop photo analysis: " + (image_description.strip() or "Uploaded crop photo"),
                        }
                        st.success("Photo analysis is ready. Treat it as preliminary guidance, not a confirmed diagnosis.")
                        st.rerun()
                    except Exception as error:
                        print("Crop image analysis error:", repr(error))
                        st.error("We couldn't analyze this image. Check your Groq API key, model access, internet connection, and try again.")

    # Voice input



    st.divider()



    st.subheader("🎙️ Ask Using Your Voice")







    st.write(



        f"Selected language: **{language}**. "



        "Allow microphone access if your browser requests it."



    )







    try:



        recognized_text = speech_to_text(



            language=LANGUAGES[language]["speech_code"],



            start_prompt="🎙️ Start speaking",



            stop_prompt="⏹️ Stop recording",



            just_once=True,



            use_container_width=True,



            key="farm_voice_input",



        )







        if recognized_text:



            st.session_state["recognized_problem"] = (



                recognized_text



            )







            st.success(



                "Voice recognized! Your question is shown below "



                "after you select Use this question."



            )







            st.write(recognized_text)







            if st.button(



                "Use this question",



                key="use_voice_question",



            ):



                st.rerun()







    except Exception:



        st.info(



            "Voice input is unavailable in this browser session. "



            "You can still type your question above."



        )







    # Process farmer question



    if submitted:







        if not crop or not crop.strip():



            st.warning("Please enter your crop name.")







        elif not problem or not problem.strip():



            st.warning("Please enter or speak your question.")







        else:



            with st.spinner(



                "🌾 Checking farming knowledge and preparing advice..."



            ):



                try:



                    result = get_advice(



                        crop=crop.strip(),



                        location=location.strip(),



                        growth_stage=growth_stage,



                        problem=problem.strip(),



                        language=language,



                    )







                    source = result["source"]



                    answer = result["answer"]







                    st.session_state["last_answer"] = (



                        answer if isinstance(answer, str)



                        else json.dumps(



                            answer, ensure_ascii=False



                        )



                    )







                    st.session_state["last_language"] = language







                    st.session_state["farm_history"].insert(



                        0,



                        {



                            "time": datetime.now().strftime(



                                "%d-%m-%Y %H:%M"



                            ),



                            "crop": crop,



                            "location": location,



                            "stage": growth_stage,



                            "question": problem,



                            "language": language,



                            "source": source,



                            "answer": answer,



                        },



                    )







                    st.session_state["recognized_problem"] = ""







                    st.session_state["current_result"] = {



                        "source": source,



                        "answer": answer,



                        "question": problem,



                    }







                except Exception as error:



                    st.error(



                        "Something went wrong while preparing advice."



                    )



                    st.caption(



                        "Check your terminal for the technical error."



                    )



                    print("Farm advice error:", error)







    # Display farming advice



    result = st.session_state.get("current_result")







    if result:







        st.divider()



        st.subheader("🌿 Your Farming Advice")







        if result["source"] == "knowledge_base":



            st.caption("Source: Local farming knowledge base")







            advice = result["answer"]







            st.markdown("#### 🔎 Possible causes")



            display_list(advice.get("possible_causes", []))







            st.markdown("#### 🧪 What to check")



            display_list(advice.get("checks", []))







            st.markdown("#### ✅ Recommended actions")



            display_list(advice.get("actions", []))







            response_for_speech = (



                "Possible causes. "



                + "; ".join(



                    str(x)



                    for x in advice.get("possible_causes", [])



                )



                + ". Recommended actions. "



                + "; ".join(



                    str(x)



                    for x in advice.get("actions", [])



                )



            )







        else:



            st.caption("Source: AI farming assistant")



            st.markdown(result["answer"])



            response_for_speech = str(result["answer"])







        st.warning(



            "This is general guidance, not a confirmed diagnosis. "



            "Check the crop and local conditions before taking action. "



            "Consult a local agricultural expert for serious problems."



        )







        speech_col, clear_col = st.columns(2)







        with speech_col:



            if st.button(



                "🔊 Read advice aloud",



                use_container_width=True,



            ):



                speak_text(response_for_speech, language)







        with clear_col:



            if st.button(



                "🧹 Clear displayed answer",



                use_container_width=True,



            ):



                st.session_state.pop("current_result", None)



                st.rerun()











 # --------------------------------------------------



 # CROP GUIDE PAGE



 # --------------------------------------------------







elif page == "Crop Guide":







    st.title("🌱 Crop Guide")



    st.write(



        "Select a crop to ask Gemini for general growing guidance."



    )







    guide_crop = st.selectbox(



        "Choose a crop",



        [



            "Tomato",



            "Rice",



            "Chilli",



            "Groundnut",



            "Maize",



            "Cotton",



            "Sugarcane",



            "Wheat",



            "Potato",



            "Onion",



            "Banana",



        ],



        key="guide_crop",



    )







    guide_question = st.text_area(



        "What would you like to know?",



        placeholder=(



            "e.g. How should I prepare the soil "



            "before planting?"



        ),



        key="guide_question",



    )







    if st.button(



        "Get Crop Guidance",



        type="primary",



        key="get_crop_guide",



    ):







        if not guide_question.strip():



            st.warning("Please enter your question.")







        else:



            with st.spinner("Preparing crop guidance..."):



                guide_answer = get_ai_farming_advice(



                    question=guide_question,



                    crop=guide_crop,



                    location="Not specified",



                    growth_stage="Not specified",



                    language=language,



                )







            st.markdown("### 🌾 Guidance")



            st.markdown(guide_answer)







            st.warning(



                "Adapt general guidance to your soil, climate, "



                "crop variety, and local agricultural recommendations."



            )







            if st.button(



                "🔊 Read crop guidance aloud",



                key="speak_crop_guide",



            ):



                speak_text(guide_answer, language)















 # --------------------------------------------------



 # WEATHER PAGE



 # --------------------------------------------------







elif page == "Weather":







    from services.weather_service import get_weather







    st.title("🌦️ Farm Weather")



    st.write(



        "Check current weather conditions to help "



        "plan your farming activities."



    )







    weather_location = st.text_input(



        "Enter your village or city",



        placeholder="e.g. Mysuru, Karnataka",



        key="weather_location",



    )







    if st.button(



        "🌤️ Check Live Weather",



        key="check_live_weather",



        type="primary",



    ):







        if not weather_location.strip():



            st.warning("Please enter your location.")







        else:



            with st.spinner("Fetching live weather..."):



                st.session_state["weather_data"] = get_weather(



                    weather_location.strip()



                )







            # Clear advice from the previous location



            st.session_state.pop("weather_answer", None)







    # Display saved weather after every Streamlit rerun



    weather_data = st.session_state.get("weather_data")







    if weather_data:







        if weather_data["success"]:







            st.success(



                f"Weather for {weather_data['location']}"



            )







            st.caption(



                f"Observation time: {weather_data['time']}"



            )







            col1, col2, col3 = st.columns(3)







            with col1:



                st.metric(



                    "🌡️ Temperature",



                    f"{weather_data['temperature']} °C",



                )







            with col2:



                st.metric(



                    "💧 Humidity",



                    f"{weather_data['humidity']}%",



                )







            with col3:



                st.metric(



                    "🌧️ Precipitation",



                    f"{weather_data['precipitation']} mm",



                )







            col4, col5 = st.columns(2)







            with col4:



                st.metric(



                    "🌬️ Wind Speed",



                    f"{weather_data['wind_speed']} km/h",



                )







            with col5:



                st.metric(



                    "🌡️ Feels Like",



                    f"{weather_data['feels_like']} °C",



                )







            st.info(



                f"Current conditions: "



                f"{weather_data['description']}"



            )







            st.divider()



            st.subheader("🌱 Farming Weather Advice")







            st.write(



                "Ask a question about your crop and these "



                "current weather conditions."



            )







            weather_question = st.text_area(



                "Ask about weather and farming",



                placeholder=(



                    "e.g. What precautions should I take "



                    "for my crop in this weather?"



                ),



                key="weather_question",



            )







            if st.button(



                "🤖 Get Farming Advice",



                key="ask_weather_ai",



                type="primary",



            ):







                if not weather_question.strip():



                    st.warning("Please enter a farming question.")







                else:



                    weather_context = (



                        f"Current weather in "



                        f"{weather_data['location']}: "



                        f"{weather_data['description']}. "



                        f"Temperature: "



                        f"{weather_data['temperature']} °C. "



                        f"Humidity: "



                        f"{weather_data['humidity']}%. "



                        f"Precipitation: "



                        f"{weather_data['precipitation']} mm. "



                        f"Wind speed: "



                        f"{weather_data['wind_speed']} km/h. "



                    )







                    with st.spinner(



                        "Preparing farming advice..."



                    ):



                        st.session_state["weather_answer"] = (



                            get_ai_farming_advice(



                                question=(



                                    weather_context



                                    + weather_question



                                ),



                                crop="Not specified",



                                location=weather_data["location"],



                                growth_stage="Not specified",



                                language=language,



                            )



                        )







            # Keep the generated answer visible after reruns



            if st.session_state.get("weather_answer"):



                st.markdown("### 🌿 Advice")



                st.markdown(



                    st.session_state["weather_answer"]



                )







        else:



            st.error(weather_data["error"])







    else:



        st.info(



            "Enter your location and click "



            "'Check Live Weather' to begin."



        )











 # --------------------------------------------------

 # HISTORY PAGE

 # --------------------------------------------------



elif page == "History":



    st.title("📚 Farming History")

    st.write("View your previous farming questions and answers.")



    # Clear saved history

    if st.button("🗑️ Clear history"):

        try:

            clear_history()



            st.session_state["farm_history"] = []

            st.session_state["history_loaded"] = True



            st.success("Your saved history has been cleared.")

            st.rerun()



        except Exception as error:

            print("History clearing error:", repr(error))

            st.error(

                "Could not clear your saved history. "

                "Please try again."

            )



    # Get the current history

    history = st.session_state.get("farm_history", [])



    # Show message if history is empty

    if not history:

        st.info(

            "No questions yet. Ask something on the Home page."

        )



    # Display saved history

    else:

        st.write(f"**Total saved questions: {len(history)}**")



        for index, item in enumerate(history):



            crop = item.get("crop", "Unknown crop")

            question = item.get("question", "")

            saved_time = item.get(

                "time",

                item.get("created_at", "Saved question")

            )



            with st.expander(

                f"{saved_time} — {crop}: {question[:65]}"

            ):

                st.write("**Crop:**", crop)

                st.write("**Location:**", item.get("location", ""))



                st.write(

                    "**Growth stage:**",

                    item.get(

                        "stage",

                        item.get("growth_stage", "")

                    )

                )



                st.write("**Language:**", item.get("language", ""))

                st.write("**Question:**", question)



                answer = item.get("answer", {})

                source = item.get("source", "ai")



                # Local knowledge-base answer

                if (

                    source == "knowledge_base"

                    and isinstance(answer, dict)

                ):

                    st.write("**Source:** Local knowledge base")



                    st.write("**Possible causes:**")

                    display_list(

                        answer.get("possible_causes", [])

                    )



                    st.write("**What to check:**")

                    display_list(

                        answer.get("checks", [])

                    )



                    st.write("**Recommended actions:**")

                    display_list(

                        answer.get("actions", [])

                    )



                # AI-generated answer

                else:

                    st.write("**Source:** AI farming assistant")



                    if isinstance(answer, dict):

                        st.json(answer)



                    elif answer:

                        st.markdown(str(answer))



                    else:

                        st.info("No saved answer is available.")





 # --------------------------------------------------



 # ABOUT PAGE



 # --------------------------------------------------







elif page == "About":







    st.title("ℹ️ About AI Farm Assistant")







    st.markdown(



        """



        AI Farm Assistant is a prototype designed to help farmers



        access general farming information using a simple interface.







        ### Features



        - 🌱 Crop and farming questions



        - 🤖 AI-generated farming guidance using the configured AI service



        - 📚 A local knowledge base for selected crop symptoms



        - 🎙️ Browser-based speech recognition



        - 🔊 Browser-based spoken responses



        - 🌍 English, Kannada, and Hindi language options



        - 📋 Session-based question history







        ### Responsible use



        Verify important decisions with local agricultural experts.



        Do not apply pesticides or fertilizers solely based on an



        unverified AI response.



        """



    )







    st.caption(



        "Built as a prototype. Features should be tested "



        "before real-world agricultural use."



    )



 # --------------------------------------------------

 # MY PROFILE PAGE

 # --------------------------------------------------



elif page == "My Profile":



    st.title("👤 My Farmer Profile")

    st.write("Manage your personal details and farming preferences.")



    auth_user = st.session_state.get("auth_user", {})

    languages = ["English", "Kannada", "Hindi"]



    try:

        profile = load_profile() or {}



        with st.form("farmer_profile_form"):

            full_name = st.text_input(

                "Full name",

                value=profile.get("full_name", ""),

            )



            email = st.text_input(

                "Email address",

                value=auth_user.get("email", ""),

                disabled=True,

            )



            farm_location = st.text_input(

                "Farm location",

                value=profile.get("location", ""),

                placeholder="e.g. Mysuru, Karnataka",

            )



            saved_language = profile.get(

                "preferred_language", "English"

            )

            language_index = (

                languages.index(saved_language)

                if saved_language in languages

                else 0

            )



            preferred_language = st.selectbox(

                "Preferred language",

                languages,

                index=language_index,

            )



            save_clicked = st.form_submit_button(

                "💾 Save Profile",

                type="primary",

                use_container_width=True,

            )



        if save_clicked:

            if not full_name.strip():

                st.warning("Please enter your full name.")

            else:

                try:

                    save_profile(

                        full_name=full_name,

                        location=farm_location,

                        language=preferred_language,

                    )

                    st.success("Your profile was saved successfully!")

                except Exception as error:

                    print("Profile save error:", repr(error))

                    st.error(

                        "Could not save your profile. "

                        "Please check your Supabase connection."

                    )



    except Exception as error:

        print("Profile loading error:", repr(error))

        st.error(

            "Could not load your profile. "

            "Please check your login and Supabase settings."

        )




