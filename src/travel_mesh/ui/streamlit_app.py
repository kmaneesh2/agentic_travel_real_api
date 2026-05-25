import os
import time
from datetime import date, timedelta
from typing import Any

import pandas as pd
import requests
import streamlit as st

HOST_URL = os.getenv("HOST_AGENT_URL", "http://host-agent:10000")

st.set_page_config(
    page_title="Agentic Travel Mesh",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .main { background: linear-gradient(180deg, #f7fbff 0%, #ffffff 42%); }
    .hero {
        padding: 1.8rem 2rem;
        border-radius: 1.4rem;
        background: linear-gradient(135deg, #0f172a 0%, #1d4ed8 48%, #06b6d4 100%);
        color: white;
        box-shadow: 0 18px 45px rgba(15,23,42,.22);
        margin-bottom: 1rem;
    }
    .hero h1 { font-size: 2.4rem; margin-bottom: .25rem; }
    .hero p { font-size: 1.03rem; color: #dbeafe; }
    .metric-card {
        padding: 1rem;
        border-radius: 1rem;
        background: #ffffff;
        border: 1px solid #e5e7eb;
        box-shadow: 0 8px 24px rgba(15,23,42,.06);
    }
    .result-card {
        padding: 1rem 1.1rem;
        border-radius: 1rem;
        background: #ffffff;
        border: 1px solid #e2e8f0;
        box-shadow: 0 8px 22px rgba(15,23,42,.05);
        margin-bottom: .75rem;
    }
    .badge {
        display: inline-block;
        padding: .2rem .55rem;
        border-radius: 999px;
        background: #e0f2fe;
        color: #075985;
        font-size: .78rem;
        font-weight: 700;
        margin-right: .35rem;
    }
    .source { color: #64748b; font-size: .85rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <h1>✈️ Agentic Travel Mesh</h1>
      <p>Enterprise-style ADK + A2A + real API travel planner with independent Flight, Hotel, Activity and Weather agents.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("API setup")
    st.caption("The app uses real APIs. Add keys in your .env file before running Docker Compose.")
    st.code(
        "DUFFEL_ACCESS_TOKEN=...\nGEOAPIFY_API_KEY=...\nOPENTRIPMAP_API_KEY=...",
        language="env",
    )
    st.divider()
    st.subheader("Service URLs")
    st.write(f"Host Agent: `{HOST_URL}`")
    st.write("Jaeger: `http://localhost:16686`")
    st.divider()
    st.subheader("Provider usage")
    st.markdown(
        """
        - **Flights**: Duffel API
        - **Hotels**: Geoapify Places API; Overpass only if no Geoapify key
        - **Activities**: OpenTripMap; Wikipedia only if no OpenTripMap key
        - **Weather/geocoding**: Open-Meteo
        """
    )

with st.form("trip_form", border=False):
    st.subheader("Plan a real trip")
    c1, c2, c3 = st.columns([1.2, 1.2, .8])
    origin = c1.text_input("Origin city or IATA", "PHX", help="Duffel works best with IATA airport codes like PHX, JFK, LHR.")
    destination = c2.text_input("Destination city or IATA", "LHR")
    adults = c3.number_input("Adults", min_value=1, max_value=9, value=1)

    c4, c5, c6 = st.columns([1, 1, 1])
    departure_date = c4.date_input("Departure date", date.today() + timedelta(days=35))
    return_date = c5.date_input("Return date", date.today() + timedelta(days=42))
    budget_usd = c6.number_input("Budget USD optional", min_value=0, value=2500, step=100)

    interests_text = st.text_input(
        "Interests for activities",
        "interesting_places, cultural, museums, foods, architecture",
        help="OpenTripMap supports kinds such as interesting_places, cultural, museums, architecture, natural, foods.",
    )
    submitted = st.form_submit_button("✨ Build my trip plan", use_container_width=True)


def _extract_agents(data: dict[str, Any]) -> dict[str, Any]:
    return data.get("agents", {}) if isinstance(data, dict) else {}


def _data_for(agents: dict[str, Any], agent_name: str) -> dict[str, Any]:
    return agents.get(agent_name, {}).get("data", {}) or {}


def render_flights(flight_data: dict[str, Any]) -> None:
    offers = flight_data.get("offers", [])
    st.caption(f"Source: {flight_data.get('source', 'Duffel Flights API')}")
    if flight_data.get("message"):
        st.warning(flight_data["message"])
    if not offers:
        st.info("No flight offers returned. Check Duffel token, IATA codes, dates, and account access.")
        return
    for idx, offer in enumerate(offers, start=1):
        amount = offer.get("total_amount", "N/A")
        currency = offer.get("total_currency", "")
        owner = offer.get("owner", "Unknown airline")
        with st.container(border=True):
            top = st.columns([.8, 2, 1])
            top[0].metric("Offer", f"#{idx}")
            top[1].markdown(f"### {owner}")
            top[2].metric("Total", f"{amount} {currency}")
            for s in offer.get("slices", []):
                st.markdown(f"<span class='badge'>{s.get('origin')} → {s.get('destination')}</span> <span class='source'>Duration: {s.get('duration')}</span>", unsafe_allow_html=True)
                rows = []
                for seg in s.get("segments", []):
                    rows.append({
                        "Airline": seg.get("airline"),
                        "Flight": seg.get("flight_number"),
                        "Depart": seg.get("departing_at"),
                        "Arrive": seg.get("arriving_at"),
                    })
                if rows:
                    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def render_hotels(hotel_data: dict[str, Any]) -> None:
    hotels = hotel_data.get("hotels", [])
    st.caption(f"Source: {hotel_data.get('source', 'Geoapify / Overpass')}")
    if not hotels:
        st.info("No accommodations returned. Add GEOAPIFY_API_KEY for best hotel search results.")
        return
    cols = st.columns(2)
    for i, hotel in enumerate(hotels):
        with cols[i % 2]:
            with st.container(border=True):
                st.markdown(f"### 🏨 {hotel.get('name', 'Unnamed accommodation')}")
                st.write(hotel.get("address") or "Address unavailable")
                if hotel.get("distance_m") is not None:
                    st.caption(f"Approx distance: {round(float(hotel['distance_m'])/1000, 2)} km")
                cats = hotel.get("categories") or []
                if cats:
                    st.caption(" • ".join(cats[:3]))
                if hotel.get("website"):
                    st.link_button("Website", hotel["website"])


def render_activities(activity_data: dict[str, Any]) -> None:
    activities = activity_data.get("activities", [])
    weather = activity_data.get("weather", {})
    st.caption(f"Activities source: {activity_data.get('source', 'OpenTripMap / Wikipedia')}")
    if weather.get("forecast"):
        daily = weather["forecast"]
        df = pd.DataFrame(daily)
        st.markdown("#### 🌤 Weather forecast")
        st.dataframe(df, use_container_width=True, hide_index=True)
    if not activities:
        st.info("No activities returned. Add OPENTRIPMAP_API_KEY for richer activity search results.")
        return
    st.markdown("#### 🧭 Suggested activities")
    for item in activities:
        with st.container(border=True):
            st.markdown(f"### 📍 {item.get('name', 'Unnamed attraction')}")
            if item.get("summary"):
                st.write(item["summary"])
            meta = []
            if item.get("kinds"):
                meta.append(str(item["kinds"]).replace(",", " • "))
            if item.get("distance_m") is not None:
                meta.append(f"{round(float(item['distance_m'])/1000, 2)} km away")
            if item.get("rating"):
                meta.append(f"Rating: {item['rating']}")
            if meta:
                st.caption(" | ".join(meta))

if submitted:
    if return_date < departure_date:
        st.error("Return date must be after departure date.")
        st.stop()

    payload = {
        "origin": origin,
        "destination": destination,
        "departure_date": departure_date.isoformat(),
        "return_date": return_date.isoformat(),
        "adults": int(adults),
        "budget_usd": float(budget_usd) if budget_usd else None,
        "interests": [x.strip() for x in interests_text.split(",") if x.strip()],
    }

    started = time.time()
    with st.spinner("Calling Host Agent → remote agents → real APIs..."):
        try:
            response = requests.post(f"{HOST_URL.rstrip('/')}/plan-trip", json=payload, timeout=120)
            response.raise_for_status()
            data = response.json()
        except Exception as exc:
            st.error(f"Unable to generate trip plan: {exc}")
            st.stop()

    agents = _extract_agents(data)
    flight_data = _data_for(agents, "airline")
    hotel_data = _data_for(agents, "hotel")
    activity_data = _data_for(agents, "activity")

    flight_count = len(flight_data.get("offers", []))
    hotel_count = len(hotel_data.get("hotels", []))
    activity_count = len(activity_data.get("activities", []))
    elapsed = round(time.time() - started, 2)

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Flight offers", flight_count)
    m2.metric("Hotels", hotel_count)
    m3.metric("Activities", activity_count)
    m4.metric("Runtime", f"{elapsed}s")

    for line in data.get("summary", []):
        st.success(line)
    if data.get("warnings"):
        st.warning("\n".join(data["warnings"]))

    tab1, tab2, tab3, tab4, tab5 = st.tabs(["✈️ Flights", "🏨 Hotels", "🧭 Activities + Weather", "🧠 Agent responses", "🛠 Debug JSON"])
    with tab1:
        render_flights(flight_data)
    with tab2:
        render_hotels(hotel_data)
    with tab3:
        render_activities(activity_data)
    with tab4:
        st.markdown("### Agent execution status")
        status_rows = []
        for name, result in agents.items():
            status_rows.append({
                "Agent": name,
                "Status": result.get("status"),
                "Warnings": "; ".join(result.get("warnings", [])),
            })
        st.dataframe(pd.DataFrame(status_rows), use_container_width=True, hide_index=True)
    with tab5:
        st.download_button("Download response JSON", data=str(data), file_name="trip-response.json", use_container_width=True)
        st.json(data)
else:
    st.info("Enter your route and click **Build my trip plan**. Use IATA airport codes for the best Duffel flight results.")
