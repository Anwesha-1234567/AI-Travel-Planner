
import os
import re
from urllib.parse import quote
import streamlit as st
from dotenv import load_dotenv
from google import genai

# =====================================================
# CONFIGURATION
# =====================================================

load_dotenv()
API_KEY = os.getenv("GEMINI_API_KEY")

st.set_page_config(
    page_title="Voyage Luxe | AI Travel Planner",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# =====================================================
# SESSION STATE
# =====================================================

defaults = {
    "page": "planner",
    "itinerary": "",
    "trip_details": {},
    "selected_day": 1
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# =====================================================
# LUXURY DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@500;600;700&display=swap');

.stApp {
    background: #101820;
    color: #F5F1E8;
    font-family: 'DM Sans', sans-serif;
}

h1, h2, h3 {
    font-family: 'Playfair Display', serif !important;
    color: #E8C783 !important;
}

p, label {
    color: #E8E5DE;
}

.brand {
    text-align: center;
    color: #D9B56D;
    font-size: 14px;
    letter-spacing: 6px;
    font-weight: 700;
    margin-bottom: 20px;
}

.hero {
    background: linear-gradient(135deg, #1D3440, #263D42);
    border: 1px solid #92784C;
    border-radius: 20px;
    padding: 38px 20px;
    text-align: center;
    margin-bottom: 25px;
}

.hero h1 {
    font-size: 42px;
    margin-bottom: 8px;
}

.hero p {
    color: #E5DCCB;
}

.info-card {
    background: #1B2932;
    border: 1px solid #806B46;
    border-radius: 15px;
    padding: 20px 10px;
    text-align: center;
    min-height: 110px;
}

.info-card p {
    color: #C9BFAE;
    font-size: 12px;
    letter-spacing: 2px;
}

.info-card h3 {
    font-size: 24px;
    margin: 5px 0;
}

.day-card {
    background: #1B2932;
    border: 1px solid #806B46;
    border-radius: 15px;
    padding: 18px;
    margin-bottom: 12px;
}

.day-card p {
    color: #D5D0C7;
}

div.stButton > button {
    background: #D9B56D;
    color: #17232A;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    min-height: 42px;
}

div.stButton > button:hover {
    background: #F0D49A;
    color: #17232A;
}

div[data-testid="stForm"] {
    background: #192731;
    border: 1px solid #806B46;
    border-radius: 18px;
    padding: 25px;
}

div[data-testid="stExpander"] {
    background: #1B2932;
    border: 1px solid #806B46;
    border-radius: 12px;
}

.footer {
    text-align: center;
    color: #A6A093;
    font-size: 12px;
    margin-top: 45px;
    padding: 15px;
}
</style>
""", unsafe_allow_html=True)


# =====================================================
# IMAGE FUNCTION
# =====================================================


def get_travel_image(search_text, width=1200, height=650, image_number=0):

    images = [
        "photo-1507525428034-b723cf961d3e",
        "photo-1476514525535-07fb3b4ae5f1",
        "photo-1464822759023-fed622ff2c3b",
        "photo-1500530855697-b586d89ba3ee",
        "photo-1470770841072-f978cf4d019e",
        "photo-1518837695005-2083093ee35b",
        "photo-1501785888041-af3ef285b470",
        "photo-1441974231531-c6227db76b6e",
        "photo-1530789253388-582c481c54b0",
        "photo-1469474968028-56623f02e42e",
        "photo-1497250681960-ef046c08a56e",
        "photo-1500534623283-312aade485b7",
        "photo-1519046904884-53103b34b206",
        "photo-1501785888041-af3ef285b470"
    ]

    selected_image = images[image_number % len(images)]

    return (
        f"https://images.unsplash.com/{selected_image}"
        f"?auto=format&fit=crop&w={width}&q=80"
    )



# =====================================================
# AI ITINERARY GENERATION
# =====================================================

def generate_itinerary(destination, days, travellers, budget, style, food):

    client = genai.Client(api_key=API_KEY)

    prompt = f"""
    Act as a professional travel planner.

    Create a detailed travel itinerary.

    Destination: {destination}
    Duration: {days} days
    Travellers: {travellers}
    Total budget: ₹{budget}
    Travel style: {style}
    Food preference: {food}

    Instructions:
    1. Create exactly {days} days of itinerary.
    2. Use headings like ## Day 1: Exploring the Destination.
    3. Include morning, afternoon and evening activities.
    4. Suggest real attractions and places.
    5. Include approximate costs in Indian Rupees.
    6. Suggest local food and transportation.
    7. Include practical travel tips.
    8. Keep the plan within the budget as much as possible.
    9. Do not invent exact opening hours or reservation availability.

    At the end include:
    ## Estimated Budget Breakdown
    ## Travel Tips
    ## Important Things to Remember

    Make the itinerary clear, attractive and useful.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text


# =====================================================
# SPLIT ITINERARY INTO DAYS
# =====================================================

def get_day_sections(itinerary):

    sections = re.split(
        r"(?=^##\s*Day\s+\d+)",
        itinerary,
        flags=re.MULTILINE | re.IGNORECASE
    )

    return [
        section.strip()
        for section in sections
        if re.match(
            r"^##\s*Day\s+\d+",
            section.strip(),
            re.IGNORECASE
        )
    ]


def get_day_title(day_text):

    return day_text.split("\n")[0].replace("##", "").strip()


# =====================================================
# HEADER
# =====================================================

st.markdown(
    '<div class="brand">VOYAGE LUXE</div>',
    unsafe_allow_html=True
)


# =====================================================
# PAGE 1: TRIP PLANNER
# =====================================================

if st.session_state.page == "planner":

    st.markdown("""
    <div class="hero">
        <h1>Discover Your Next Journey</h1>
        <p>Beautiful destinations. Thoughtful plans. Unforgettable experiences.</p>
    </div>
    """, unsafe_allow_html=True)

    st.image(
        get_travel_image("beautiful luxury tropical travel landscape"),
        use_container_width=True
    )

    st.markdown("## Plan Your Perfect Trip")

    st.write(
        "Tell us about your journey. Our AI will create a personalised travel experience."
    )

    with st.form("trip_form"):

        col1, col2 = st.columns(2)

        with col1:
            destination = st.text_input(
                "Destination",
                placeholder="Example: Goa, Manali, Jaipur"
            )

            days = st.selectbox(
                "Number of days",
                [2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 14]
            )

            travellers = st.number_input(
                "Number of travellers",
                min_value=1,
                max_value=20,
                value=2
            )

        with col2:
            budget = st.number_input(
                "Total budget (₹)",
                min_value=1000,
                max_value=1000000,
                value=20000,
                step=1000
            )

            style = st.selectbox(
                "Travel style",
                [
                    "Adventure",
                    "Relaxation",
                    "Luxury",
                    "Budget Friendly",
                    "Cultural",
                    "Nature and Wildlife"
                ]
            )

            food = st.selectbox(
                "Food preference",
                [
                    "Vegetarian",
                    "Non-Vegetarian",
                    "Vegan",
                    "No Preference"
                ]
            )

        submitted = st.form_submit_button(
            "✨ Generate My Travel Plan",
            use_container_width=True
        )

    if submitted:

        if not destination.strip():
            st.warning("Please enter your destination.")

        elif not API_KEY:
            st.error("Gemini API key was not found. Check your .env file.")

        else:

            with st.spinner("Crafting your personalised travel experience..."):

                try:
                    result = generate_itinerary(
                        destination,
                        days,
                        travellers,
                        budget,
                        style,
                        food
                    )

                    if not result:
                        st.error("No itinerary was returned. Please try again.")

                    else:
                        st.session_state.itinerary = result

                        st.session_state.trip_details = {
                            "destination": destination,
                            "days": days,
                            "travellers": travellers,
                            "budget": budget,
                            "style": style,
                            "food": food
                        }

                        st.session_state.selected_day = 1
                        st.session_state.page = "overview"
                        st.rerun()

                except Exception as e:
                    st.error(f"Something went wrong: {e}")

    st.markdown(
        '<div class="footer">VOYAGE LUXE · Your AI-powered travel companion</div>',
        unsafe_allow_html=True
    )


# =====================================================
# PAGE 2: TRIP OVERVIEW
# =====================================================

elif st.session_state.page == "overview":

    details = st.session_state.trip_details
    destination = details.get("destination", "Your Trip")
    itinerary = st.session_state.itinerary
    day_sections = get_day_sections(itinerary)

    if st.button("← Plan Another Trip"):
        st.session_state.page = "planner"
        st.rerun()

    st.image(
        get_travel_image(destination + " famous tourist destination"),
        use_container_width=True
    )

    st.markdown(f"""
    <div class="hero">
        <h1>{destination}</h1>
        <p>Your personalised journey is ready to explore.</p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            f'<div class="info-card"><p>DURATION</p><h3>{details.get("days", 0)} Days</h3></div>',
            unsafe_allow_html=True
        )

    with col2:
        st.markdown(
            f'<div class="info-card"><p>TRAVELLERS</p><h3>{details.get("travellers", 0)}</h3></div>',
            unsafe_allow_html=True
        )

    with col3:
        st.markdown(
            f'<div class="info-card"><p>YOUR BUDGET</p><h3>₹{details.get("budget", 0):,}</h3></div>',
            unsafe_allow_html=True
        )

    st.write("")
    st.markdown("## Your Journey")

    st.write(
        f"Explore your {details.get('days')} days in {destination}, planned around your travel preferences."
    )

    if day_sections:

        for index, day in enumerate(day_sections, start=1):

            title = get_day_title(day)

            with st.container():

                col1, col2 = st.columns([1, 1.5])

                with col1:
                    st.image(
                        get_travel_image(
                            destination + " travel sightseeing landscape " + title,
                            700,
                            450,
                            index - 1
                        ),
                        use_container_width=True
                    )

                with col2:
                    st.markdown(
                        f"""
                        <div class="day-card">
                            <p style="color:#D9B56D; letter-spacing:2px;">DAY {index}</p>
                            <h3>{title}</h3>
                            <p>Discover the experiences and places planned for this day.</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

                    if st.button(
                        f"Explore Day {index} →",
                        key=f"explore_{index}",
                        use_container_width=True
                    ):
                        st.session_state.selected_day = index
                        st.session_state.page = "day"
                        st.rerun()

    else:
        st.warning("The itinerary could not be separated into individual days.")
        st.markdown(itinerary)

    st.markdown("---")
    st.markdown("## More Travel Information")

    with st.expander("Estimated Budget Breakdown"):
        st.markdown(itinerary)

    with st.expander("Your Travel Preferences"):
        st.write(f"**Travel style:** {details.get('style')}")
        st.write(f"**Food preference:** {details.get('food')}")

    st.markdown(
        '<div class="footer">VOYAGE LUXE · Travel beautifully, travel confidently</div>',
        unsafe_allow_html=True
    )


# =====================================================
# PAGE 3: INDIVIDUAL DAY DETAILS
# =====================================================

elif st.session_state.page == "day":

    details = st.session_state.trip_details
    destination = details.get("destination", "Your Destination")
    day_sections = get_day_sections(st.session_state.itinerary)
    selected_day = st.session_state.selected_day

    if st.button("← Back to Trip Overview"):
        st.session_state.page = "overview"
        st.rerun()

    if day_sections and 1 <= selected_day <= len(day_sections):

        current_day = day_sections[selected_day - 1]
        title = get_day_title(current_day)

        st.image(
            get_travel_image(
                destination + " sightseeing travel " + title,
                1200,
                550,
                selected_day - 1
            ),
            use_container_width=True
        )

        st.markdown(
            f'<div class="brand">DAY {selected_day} · {destination.upper()}</div>',
            unsafe_allow_html=True
        )

        st.markdown(f"# {title}")

        st.markdown(current_day)

    else:
        st.warning("Day details are not available.")

    st.markdown("---")

    col1, col2, col3 = st.columns(3)

    with col1:
        if selected_day > 1:
            if st.button("← Previous Day"):
                st.session_state.selected_day -= 1
                st.rerun()

    with col2:
        st.markdown(
            f"<p style='text-align:center;'>Day {selected_day} of {len(day_sections)}</p>",
            unsafe_allow_html=True
        )

    with col3:
        if selected_day < len(day_sections):
            if st.button("Next Day →"):
                st.session_state.selected_day += 1
                st.rerun()

    st.markdown(
        '<div class="footer">VOYAGE LUXE · Make every journey memorable</div>',
        unsafe_allow_html=True
    )
