
import os
import re
import time
import streamlit as st
from dotenv import load_dotenv
from google import genai

# ==========================================
# PAGE SETTINGS
# ==========================================

st.set_page_config(
    page_title="Voyage Luxe | AI Travel Planner",
    page_icon="✈️",
    layout="wide"
)

# ==========================================
# PREMIUM NAVY AND GOLD DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0B1220;
    color: #F5F7FA;
}

.block-container {
    max-width: 1150px;
    padding-top: 2rem;
    padding-bottom: 2rem;
}

.hero {
    text-align: center;
    padding: 35px 15px;
    background: linear-gradient(135deg, #111D32, #192944);
    border: 1px solid #B99A54;
    border-radius: 18px;
    margin-bottom: 25px;
}

.hero h1 {
    color: #F0D28D;
    font-size: 42px;
    margin-bottom: 8px;
}

.hero p {
    color: #D3DCE8;
    font-size: 16px;
}

.section-heading {
    color: #F0D28D;
    font-size: 25px;
    font-weight: 700;
    margin-top: 22px;
    margin-bottom: 8px;
}

.section-description {
    color: #C0CAD8;
    font-size: 15px;
    margin-bottom: 18px;
}

div[data-testid="stVerticalBlockBorderWrapper"] {
    background-color: #111D30;
    border: 1px solid #34445C;
    border-radius: 15px;
    padding: 12px;
}

.stTextInput label,
.stNumberInput label,
.stSelectbox label {
    color: #F0D28D !important;
    font-weight: 600 !important;
}

.stTextInput input,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    border: 1px solid #D4AF37 !important;
    border-radius: 8px !important;
    -webkit-text-fill-color: #172033 !important;
}

.stTextInput input::placeholder {
    color: #657084 !important;
    -webkit-text-fill-color: #657084 !important;
}

.stSelectbox div[data-baseweb="select"] > div {
    background-color: #FFFFFF !important;
    color: #172033 !important;
    border-color: #D4AF37 !important;
}

.stSelectbox div[data-baseweb="select"] span {
    color: #172033 !important;
}

div[role="listbox"] {
    background-color: #FFFFFF !important;
}

div[role="option"] {
    color: #172033 !important;
}

.stButton button {
    background-color: #D4AF37 !important;
    color: #101827 !important;
    border: none !important;
    border-radius: 9px !important;
    font-weight: 700 !important;
    padding: 12px 20px !important;
    width: 100%;
}

.stButton button:hover {
    background-color: #F0D28D !important;
    color: #101827 !important;
}

.day-title {
    color: #F0D28D;
    font-size: 25px;
    font-weight: 700;
    margin-top: 15px;
    margin-bottom: 12px;
}

.summary-title {
    color: #F0D28D;
    font-size: 24px;
    font-weight: 700;
    margin-top: 25px;
    margin-bottom: 12px;
}

.stMarkdown p,
.stMarkdown li {
    color: #F1F4F8;
    line-height: 1.7;
}

hr {
    border-color: #34445C;
}

@media (max-width: 600px) {
    .hero h1 {
        font-size: 30px;
    }

    .block-container {
        padding-left: 1rem;
        padding-right: 1rem;
    }
}
</style>
""", unsafe_allow_html=True)

# ==========================================
# LOAD GEMINI API KEY
# ==========================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# ==========================================
# HERO SECTION
# ==========================================

st.markdown("""
<div class="hero">
    <h1>✈️ VOYAGE LUXE</h1>
    <p>Your journey, thoughtfully planned by AI.</p>
    <p>Discover places, experiences and memories made for you.</p>
</div>
""", unsafe_allow_html=True)

# ==========================================
# TRIP DETAILS
# ==========================================

st.markdown(
    '<div class="section-heading">Plan Your Journey</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="section-description">'
    'Tell us about your trip and let AI create a personalised itinerary.'
    '</div>',
    unsafe_allow_html=True
)

with st.container(border=True):
    destination = st.text_input(
        "📍 Destination",
        placeholder="e.g. Goa, Manali, Kerala"
    )

    col1, col2 = st.columns(2)

    with col1:
        days = st.number_input(
            "📅 Number of days",
            min_value=1,
            max_value=30,
            value=3,
            step=1
        )

        travellers = st.number_input(
            "👥 Number of travellers",
            min_value=1,
            max_value=50,
            value=2,
            step=1
        )

    with col2:
        budget = st.number_input(
            "💰 Total budget (₹)",
            min_value=1000,
            max_value=10000000,
            value=15000,
            step=1000
        )

        travel_style = st.selectbox(
            "✨ Travel style",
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
        "🍽️ Food preference",
        [
            "No preference",
            "Vegetarian",
            "Non-vegetarian",
            "Vegan"
        ]
    )

    generate_button = st.button(
        "✨ Generate My Travel Itinerary",
        use_container_width=True
    )

# ==========================================
# GENERATE ITINERARY
# ==========================================

if generate_button:

    if not destination.strip():
        st.warning("Please enter your destination first.")

    elif not api_key:
        st.error(
            "Gemini API key not found. Please check your .env file."
        )

    else:
        client = genai.Client(api_key=api_key)

        prompt = f"""
You are a helpful and practical travel planner.

Create a personalised travel itinerary using these details:

Destination: {destination}
Number of days: {days}
Number of travellers: {travellers}
Total trip budget: ₹{budget}
Travel style: {travel_style}
Food preference: {food}

IMPORTANT FORMATTING RULES:

Create a separate section for every day using these exact headings:

## Day 1 — [Theme of the day]

### 🌅 Morning
Suggest an activity and an approximate cost.

### ☀️ Afternoon
Suggest an activity and an approximate cost.

### 🌙 Evening
Suggest an activity and an approximate cost.

### 🍽️ Food Recommendations
Suggest suitable food and approximate prices.

### 💰 Estimated Daily Expense
Give an approximate daily expense.

Repeat this format for Day 2, Day 3 and every remaining day,
up to Day {days}.

After all daily sections, add these headings:

## Overall Budget Breakdown
Show approximate costs for accommodation, food, transport,
activities and other expenses. Explain whether the plan fits
the total budget.

## Top Places to Visit
List the main attractions.

## Recommended Local Foods
Suggest local dishes suitable for the food preference.

## Transportation Suggestions
Recommend practical ways to travel locally.

## Packing Checklist
Give a useful checklist.

## Important Travel Tips
Include practical advice.

Keep the plan suitable for the budget and travel style.
Consider the number of travellers when estimating costs.
Do not invent precise real-time prices, opening hours or availability.
Label costs as estimates and advise checking current details.
Use clear bullet points and friendly language.
"""

        st.markdown(
            '<div class="section-heading">Your Journey Awaits</div>',
            unsafe_allow_html=True
        )

        with st.spinner(
            "✈️ Crafting your personalised travel experience..."
        ):
            try:
                response = None

                # Retry temporary Gemini server errors
                for attempt in range(3):
                    try:
                        response = client.models.generate_content(
                            model="gemini-3.5-flash-lite",
                            contents=prompt
                        )
                        break

                    except Exception as e:
                        error_message = str(e)

                        if (
                            "503" in error_message
                            or "UNAVAILABLE" in error_message
                        ):
                            if attempt < 2:
                                wait_time = 5 * (attempt + 1)
                                st.warning(
                                    "Gemini is busy. "
                                    f"Retrying in {wait_time} seconds..."
                                )
                                time.sleep(wait_time)
                            else:
                                raise
                        else:
                            raise

                # Display the generated itinerary
                if response and response.text:
                    itinerary_text = response.text.strip()

                    st.success(
                        "🎉 Your travel itinerary is ready!"
                    )

                    # Find headings such as "Day 1 — Beach Day"
                    
                    # Find each day's heading
                    day_pattern = re.compile(
                        r"(?im)^\s*(?:#{1,3}\s*)?(?:\*\*)?(Day\s+\d+\b[^\n]*?)(?:\*\*)?\s*$"
                    )

                    
                    # Clean up the AI response
                    itinerary_text = itinerary_text.replace("\r\n", "\n")

                    # Match day headings with or without Markdown
                    day_pattern = re.compile(
                        r"(?im)^\s*#{0,3}\s*\*{0,2}\s*"
                        r"(Day\s+\d+\s*[—–:-]?[^\n]*)"
                    )

                    parts = day_pattern.split(itinerary_text)

                    if len(parts) >= 3:
                        # Display any introduction before Day 1
                        introduction = parts[0].strip()
                        if introduction:
                            st.markdown(introduction)

                        # Each pair contains a day heading and its content
                        for i in range(1, len(parts), 2):
                            day_title = parts[i].strip().strip("*")
                            day_content = parts[i + 1].strip()

                            # Separate the final summary from the last day
                            summary_match = re.search(
                                r"(?im)^\s*#{1,3}\s*"
                                r"(?:Overall Budget|Budget Breakdown|"
                                r"Top Places|Recommended Local Foods|"
                                r"Transportation Suggestions|Packing Checklist|"
                                r"Important Travel Tips)\b.*$",
                                day_content
                            )

                            summary_text = ""
                            if summary_match:
                                summary_text = day_content[
                                    summary_match.start():
                                ].strip()
                                day_content = day_content[
                                    :summary_match.start()
                                ].strip()

                            st.markdown(
                                f'<div class="day-title">'
                                f'✨ {day_title}</div>',
                                unsafe_allow_html=True
                            )

                            with st.container(border=True):
                                st.markdown(day_content)

                            if summary_text:
                                st.markdown(
                                    '<div class="summary-title">'
                                    '✨ Your Trip Summary</div>',
                                    unsafe_allow_html=True
                                )
                                with st.container(border=True):
                                    st.markdown(summary_text)

                    else:
                        with st.container(border=True):
                            st.markdown(itinerary_text)


                    # Find the summary section
                    summary_pattern = re.compile(
                        r"(?im)^\s*#{1,3}\s*"
                        r"(?:Overall Budget Breakdown|Overall Budget|"
                        r"Budget Breakdown|Top Places to Visit|Top Places|"
                        r"Recommended Local Foods|Transportation Suggestions|"
                        r"Packing Checklist|Important Travel Tips)\b.*$"
                    )

                    if day_matches:
                        # Locate the first summary heading after the final day
                        summary_start = len(itinerary_text)
                        summary_match = summary_pattern.search(
                            itinerary_text,
                            day_matches[-1].end()
                        )

                        if summary_match:
                            summary_start = summary_match.start()

                        # Create a separate card for every day
                        for i, match in enumerate(day_matches):
                            start = match.end()

                            if i + 1 < len(day_matches):
                                end = day_matches[i + 1].start()
                            else:
                                end = summary_start

                            day_content = itinerary_text[start:end].strip()

                            st.markdown(
                                f'<div class="day-title">✨ '
                                f'{match.group(1).strip()}</div>',
                                unsafe_allow_html=True
                            )

                            with st.container(border=True):
                                st.markdown(day_content)

                        # Display the trip summary in a separate card
                        if summary_start < len(itinerary_text):
                            summary_text = itinerary_text[summary_start:].strip()

                            st.markdown(
                                '<div class="summary-title">'
                                '✨ Your Trip Summary</div>',
                                unsafe_allow_html=True
                            )

                            with st.container(border=True):
                                st.markdown(summary_text)

                    else:
                        # Fallback if the AI uses unexpected headings
                        with st.container(border=True):
                            st.markdown(itinerary_text)


            except Exception as e:
                st.error(
                    "We couldn't generate your itinerary right now. "
                    "Please try again in a few minutes."
                )

                with st.expander("Technical details"):
                    st.code(str(e))

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.markdown("""
<div style="text-align:center; padding:12px;">
    <p style="color:#f0d28d; font-size:14px; font-weight:700;">
        VOYAGE LUXE
    </p>
    <p style="color:#b9c4d2; font-size:12px;">
        Crafted for curious travellers • Powered by Generative AI
    </p>
</div>
""", unsafe_allow_html=True)
