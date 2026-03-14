import streamlit as st
import os
from dotenv import load_dotenv
from serpapi import GoogleSearch
from agno.agent import Agent
from agno.tools.serpapi import SerpApiTools
from agno.models.google import Gemini
from datetime import datetime, timedelta

# Load environment variables from .env
load_dotenv()
SERPAPI_KEY = os.getenv("SERPAPI_KEY")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY

st.set_page_config(page_title="🌍 PackBag Travel Planner", layout="wide")

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:wght@700&family=DM+Sans:wght@400;500&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
        background-color: #0f1117;
        color: #e8e0d5;
    }

    .hero {
        text-align: center;
        padding: 3rem 1rem 2rem;
    }
    .hero h1 {
        font-family: 'Playfair Display', serif;
        font-size: 3.2rem;
        color: #f5c97a;
        margin-bottom: 0.4rem;
    }
    .hero p {
        color: #8a8a9a;
        font-size: 1.05rem;
    }

    .section-label {
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        color: #f5c97a;
        margin-bottom: 0.5rem;
        margin-top: 1.5rem;
    }

    .date-pill {
        display: inline-block;
        background: #1e2130;
        border: 1px solid #2e3250;
        border-radius: 50px;
        padding: 0.5rem 1.2rem;
        font-size: 0.95rem;
        color: #f5c97a;
        margin-top: 0.5rem;
    }

    .flight-card {
        background: #1a1d2e;
        border: 1px solid #2a2d45;
        border-radius: 14px;
        padding: 1.4rem;
        text-align: center;
        transition: transform 0.2s;
        margin-bottom: 1rem;
    }
    .flight-card:hover { transform: translateY(-4px); }
    .flight-card h3 { color: #f5c97a; margin: 0.5rem 0; font-size: 1.1rem; }
    .flight-card .price { font-size: 1.6rem; font-weight: 700; color: #7ed4a0; }
    .flight-card .meta { color: #8a8a9a; font-size: 0.88rem; margin: 0.2rem 0; }

    .book-btn {
        display: inline-block;
        margin-top: 0.8rem;
        padding: 0.5rem 1.4rem;
        background: #f5c97a;
        color: #0f1117;
        font-weight: 700;
        border-radius: 50px;
        text-decoration: none;
        font-size: 0.9rem;
    }

    .itinerary-box {
        background: #1a1d2e;
        border: 1px solid #2a2d45;
        border-radius: 14px;
        padding: 1.8rem 2rem;
        margin-top: 1rem;
        line-height: 1.8;
    }

    .stButton > button {
        background: #f5c97a !important;
        color: #0f1117 !important;
        font-weight: 700 !important;
        border-radius: 50px !important;
        padding: 0.6rem 2.5rem !important;
        font-size: 1rem !important;
        border: none !important;
        width: 100%;
        margin-top: 1rem;
    }

    .stTextInput > div > div > input,
    .stSelectbox > div > div,
    .stNumberInput > div > div > input,
    .stTextArea textarea,
    .stDateInput > div > div > input {
        background: #1a1d2e !important;
        color: #e8e0d5 !important;
        border: 1px solid #2a2d45 !important;
        border-radius: 8px !important;
    }

    .stSlider > div { background: transparent !important; }

    hr { border-color: #2a2d45; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
    <h1>✈ PackBag Travel Planner</h1>
    <p>Your personalized itinerary, powered by AI — flights, activities, and more.</p>
</div>
""", unsafe_allow_html=True)

st.markdown("---")

# Inputs
col1, col2 = st.columns(2)
with col1:
    st.markdown('<div class="section-label">Departure</div>', unsafe_allow_html=True)
    source = st.text_input("Airport Code", "BOM", label_visibility="collapsed")

with col2:
    st.markdown('<div class="section-label">Destination</div>', unsafe_allow_html=True)
    destination = st.text_input("Airport Code ", "DEL", label_visibility="collapsed")

col3, col4 = st.columns(2)
with col3:
    st.markdown('<div class="section-label">Start Date</div>', unsafe_allow_html=True)
    departure_date = st.date_input("Start Date", label_visibility="collapsed")

with col4:
    st.markdown('<div class="section-label">Trip Duration (days)</div>', unsafe_allow_html=True)
    num_days = st.slider("Days", 1, 14, 5, label_visibility="collapsed")

# Auto-calculate return date
return_date = departure_date + timedelta(days=num_days)
st.markdown(
    f'<div class="date-pill">📅 {departure_date.strftime("%d %b %Y")} → {return_date.strftime("%d %b %Y")} &nbsp;({num_days} days)</div>',
    unsafe_allow_html=True
)

st.markdown('<div class="section-label">Travel Theme</div>', unsafe_allow_html=True)
travel_theme = st.selectbox(
    "Theme",
    ["💑 Couple Getaway", "👨‍👩‍👧‍👦 Family Vacation", "🏔️ Adventure Trip", "🧳 Solo Exploration"],
    label_visibility="collapsed"
)

col5, col6 = st.columns(2)
with col5:
    st.markdown('<div class="section-label">Budget</div>', unsafe_allow_html=True)
    budget = st.radio("Budget", ["Economy", "Standard", "Luxury"], horizontal=True, label_visibility="collapsed")

with col6:
    st.markdown('<div class="section-label">Flight Class</div>', unsafe_allow_html=True)
    flight_class = st.radio("Class", ["Economy", "Business", "First Class"], horizontal=True, label_visibility="collapsed")

st.markdown('<div class="section-label">Interests & Activities</div>', unsafe_allow_html=True)
activity_preferences = st.text_area(
    "Activities",
    "Sightseeing, local food, historical sites",
    label_visibility="collapsed"
)

st.markdown("---")

# Helpers
def format_datetime(iso_string):
    try:
        dt = datetime.strptime(iso_string, "%Y-%m-%d %H:%M")
        return dt.strftime("%d %b %Y, %I:%M %p")
    except:
        return "N/A"


def fetch_flights(src, dest, dep_date, ret_date):
    params = {
        "engine": "google_flights",
        "departure_id": src,
        "arrival_id": dest,
        "outbound_date": str(dep_date),
        "return_date": str(ret_date),
        "currency": "INR",
        "hl": "en",
        "api_key": SERPAPI_KEY,
    }
    results = GoogleSearch(params).get_dict()
    return results


def extract_cheapest_flights(flight_data):
    best = flight_data.get("best_flights", [])
    return sorted(best, key=lambda x: x.get("price", float("inf")))[:3]


# Agents
researcher = Agent(
    name="Researcher",
    instructions=[
        "Research top attractions and activities for the destination.",
        "Match suggestions to the traveler's interests and travel theme.",
        "Include safety tips, best time to visit each spot, and cultural notes.",
        "Keep it concise — bullet points preferred.",
    ],
    model=Gemini(id="gemini-2.5-flash"),
    tools=[SerpApiTools(api_key=SERPAPI_KEY)],
)

planner = Agent(
    name="Planner",
    instructions=[
        "Create a detailed day-by-day itinerary using the research provided.",
        "Format each day clearly: Day N (date) → Morning / Afternoon / Evening.",
        "Include estimated travel times between spots.",
        "Keep the tone friendly and practical.",
    ],
    model=Gemini(id="gemini-2.5-flash"),
)

# Generate
if st.button("🚀 Generate My Travel Plan"):

    # Flights
    with st.spinner("Fetching flights..."):
        flight_data = fetch_flights(source, destination, departure_date, return_date)
        cheapest_flights = extract_cheapest_flights(flight_data)

    st.markdown("## ✈️ Flight Options")

    if cheapest_flights:
        cols = st.columns(len(cheapest_flights))
        for idx, flight in enumerate(cheapest_flights):
            with cols[idx]:
                flights_info = flight.get("flights", [{}])
                dep_airport = flights_info[0].get("departure_airport", {})
                arr_airport = flights_info[-1].get("arrival_airport", {})
                airline_name = flights_info[0].get("airline", "Unknown Airline")
                airline_logo = flight.get("airline_logo", "")
                price = flight.get("price", "N/A")
                duration = flight.get("total_duration", "N/A")
                dep_time = format_datetime(dep_airport.get("time", ""))
                arr_time = format_datetime(arr_airport.get("time", ""))

                # Try to get booking link
                booking_link = "#"
                departure_token = flight.get("departure_token", "")
                if departure_token:
                    try:
                        params_token = {
                            "engine": "google_flights",
                            "departure_id": source,
                            "arrival_id": destination,
                            "outbound_date": str(departure_date),
                            "return_date": str(return_date),
                            "currency": "INR",
                            "hl": "en",
                            "api_key": SERPAPI_KEY,
                            "departure_token": departure_token,
                        }
                        token_results = GoogleSearch(params_token).get_dict()
                        booking_token = token_results.get("best_flights", [{}])[idx].get("booking_token", "")
                        if booking_token:
                            booking_link = f"https://www.google.com/travel/flights?tfs={booking_token}"
                    except Exception:
                        pass

                logo_html = f'<img src="{airline_logo}" width="80" style="margin-bottom:0.5rem;" /><br/>' if airline_logo else ""

                st.markdown(f"""
                <div class="flight-card">
                    {logo_html}
                    <h3>{airline_name}</h3>
                    <div class="meta">🛫 {dep_time}</div>
                    <div class="meta">🛬 {arr_time}</div>
                    <div class="meta">⏱ {duration} min</div>
                    <div class="price">₹{price:,}</div>
                    <a class="book-btn" href="{booking_link}" target="_blank">Book Now →</a>
                </div>
                """, unsafe_allow_html=True)
    else:
        st.warning("No flights found. Try different dates or airport codes.")

    st.markdown("---")

    # Research
    with st.spinner("Researching destination..."):
        research_prompt = (
            f"Research top attractions and activities in {destination} for a "
            f"{num_days}-day {travel_theme} trip. "
            f"Traveler enjoys: {activity_preferences}. Budget: {budget}."
        )
        research_results = researcher.run(research_prompt, stream=False)

    # Itinerary
    with st.spinner("Building your itinerary..."):
        planning_prompt = (
            f"Create a {num_days}-day itinerary for a {travel_theme} trip to {destination}. "
            f"Start date: {departure_date}, End date: {return_date}. "
            f"Interests: {activity_preferences}. Budget: {budget}. Flight class: {flight_class}. "
            f"Use this research:\n{research_results.content}"
        )
        itinerary = planner.run(planning_prompt, stream=False)

    st.markdown("## 🗺️ Your Itinerary")
    st.markdown(f'<div class="itinerary-box">{itinerary.content}</div>', unsafe_allow_html=True)

    st.success("✅ Your travel plan is ready!")
