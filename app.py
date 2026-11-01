import os
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai

# --------------------------------------------------
# LOAD API KEY
# --------------------------------------------------

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("Gemini API key not found. Check your .env file.")
    st.stop()

client = genai.Client(api_key=api_key)


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="✈️",
    layout="wide"
)


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

    /* Main background */
    .stApp {
        background-color: #f7f9fc;
    }

    /* Main title */
    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: 700;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        color: #666666;
        margin-bottom: 35px;
    }

    /* Input card */
    .input-card {
        background-color: white;
        padding: 25px;
        border-radius: 15px;
        border: 1px solid #e5e7eb;
        margin-bottom: 20px;
    }

    /* Section headings */
    .section-title {
        font-size: 23px;
        font-weight: 600;
        margin-bottom: 15px;
    }

    /* Result box */
    .result-card {
        background-color: white;
        padding: 30px;
        border-radius: 15px;
        border: 1px solid #e5e7eb;
        margin-top: 25px;
    }

    /* Button */
    .stButton > button {
        width: 100%;
        border-radius: 10px;
        height: 50px;
        font-size: 17px;
        font-weight: 600;
    }

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown(
    '<div class="main-title">✈️ AI Travel Planner</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Plan smarter. Travel better. Powered by Generative AI.</div>',
    unsafe_allow_html=True
)


# --------------------------------------------------
# INPUT SECTION
# --------------------------------------------------

st.markdown(
    '<div class="section-title">🧳 Tell us about your trip</div>',
    unsafe_allow_html=True
)

col1, col2 = st.columns(2)

with col1:

    destination = st.text_input(
        "📍 Destination",
        placeholder="Example: Goa"
    )

    days = st.number_input(
        "📅 Number of days",
        min_value=1,
        max_value=15,
        value=3
    )

    travellers = st.number_input(
        "👥 Number of travellers",
        min_value=1,
        max_value=20,
        value=2
    )


with col2:

    budget = st.number_input(
        "💰 Total budget (₹)",
        min_value=1000,
        max_value=500000,
        value=15000,
        step=1000
    )

    travel_style = st.selectbox(
        "🎯 Travel style",
        [
            "Relaxed",
            "Adventure",
            "Family",
            "Romantic",
            "Budget",
            "Luxury",
            "Food & Culture"
        ]
    )

    food = st.selectbox(
        "🍴 Food preference",
        [
            "No preference",
            "Vegetarian",
            "Non-vegetarian",
            "Vegan"
        ]
    )


# --------------------------------------------------
# GENERATE BUTTON
# --------------------------------------------------

st.write("")

generate = st.button("✨ Generate My Travel Plan")


if generate:

    if destination.strip() == "":
        st.warning("📍 Please enter a destination.")
        st.stop()

    prompt = f"""
You are an expert travel planner.

Create a personalized travel itinerary.

Travel details:

Destination: {destination}
Number of days: {days}
Number of travellers: {travellers}
Total budget: ₹{budget}
Travel style: {travel_style}
Food preference: {food}

Create a practical and easy-to-follow travel plan.

For each day include:

- Morning activity
- Afternoon activity
- Evening activity
- Food recommendation
- Approximate daily expense

At the end include:

1. Estimated total budget
2. Top places to visit
3. Recommended local foods
4. Transportation suggestions
5. Packing checklist
6. Important travel tips

Use clear headings, bullet points and emojis.

Make sure the recommendations fit the user's budget.
"""


    # --------------------------------------------------
    # GEMINI RESPONSE
    # --------------------------------------------------

    with st.spinner("🤖 Creating your personalized travel plan..."):

        try:

            response = None

            for attempt in range(3):

                try:

                    response = client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=prompt
                    )

                    break

                except Exception as e:

                    error_message = str(e)

                    if "503" in error_message or "UNAVAILABLE" in error_message:

                        if attempt < 2:

                            wait_time = 5 * (attempt + 1)

                            st.warning(
                                f"Gemini is temporarily busy. "
                                f"Retrying in {wait_time} seconds..."
                            )

                            time.sleep(wait_time)

                        else:
                            raise e

                    else:
                        raise e


            # --------------------------------------------------
            # DISPLAY RESULT
            # --------------------------------------------------

            if response:

                st.success("🎉 Your travel plan is ready!")

                st.markdown(
                    '<div class="result-card">',
                    unsafe_allow_html=True
                )

                st.markdown(response.text)

                st.markdown(
                    '</div>',
                    unsafe_allow_html=True
                )


        except Exception as e:

            st.error(
                "Gemini is currently unavailable. "
                "Please try again in a few minutes."
            )

            st.code(str(e))