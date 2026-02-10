import streamlit as st
import requests
import os
from dotenv import load_dotenv
from datetime import datetime
from collections import defaultdict
import pandas as pd
import matplotlib.pyplot as plt
import folium
from streamlit_folium import st_folium

# =================== CONFIG ===================
load_dotenv()
API_KEY = os.getenv("API_KEY")

st.set_page_config(
    page_title="Weather",
    page_icon="🌦",
    layout="wide"
)

# =================== SESSION ===================
if "city" not in st.session_state:
    st.session_state.city = ""

# =================== CSS ===================
st.markdown("""
<style>
body {
    background: linear-gradient(135deg, #0f172a, #020617);
}
.block-container {
    padding-top: 1rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #020617, #0f172a);
}

/* Cards */
.card {
    background: linear-gradient(135deg, rgba(56,189,248,0.15), rgba(168,85,247,0.15));
    backdrop-filter: blur(18px);
    padding: 26px;
    border-radius: 22px;
    border: 1px solid rgba(255,255,255,0.12);
    box-shadow: 0 20px 50px rgba(0,0,0,0.45);
    margin-bottom: 22px;
}

/* Hero */
.hero-title {
    font-size: 36px;
    font-weight: 800;
    color: #f8fafc;
}
.hero-temp {
    font-size: 64px;
    font-weight: 900;
    color: #f8fafc;
}
.subtext {
    color: #94a3b8;
    font-size: 14px;
}

/* Stats */
.stat {
    background: rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 14px;
    text-align: center;
    color: #f1f5f9;
}

/* Forecast */
.day-card {
    background: rgba(255,255,255,0.07);
    border-radius: 14px;
    padding: 14px;
    color: #f1f5f9;
    margin-bottom: 12px;
}
</style>
""", unsafe_allow_html=True)

# =================== SIDEBAR ===================
st.sidebar.markdown("## 🌦 Weather")

city_input = st.sidebar.text_input(
    "City",
    value=st.session_state.city,
    placeholder="Enter city"
)

unit = st.sidebar.selectbox(
    "Unit",
    ["Celsius (°C)", "Fahrenheit (°F)"]
)

if st.sidebar.button("🔍 Get Weather"):
    st.session_state.city = city_input.strip()

st.sidebar.markdown("---")
st.sidebar.markdown("### Features")
st.sidebar.markdown("""
- Live Weather  
- 5-Day Forecast  
- Temperature Chart  
- Interactive Map  
""")

# =================== HELPERS ===================
def badge_color_for(condition):
    if "Clear" in condition:
        return "#22c55e"
    elif "Cloud" in condition:
        return "#38bdf8"
    elif "Rain" in condition:
        return "#6366f1"
    elif "Haze" in condition or "Mist" in condition:
        return "#f59e0b"
    else:
        return "#a855f7"

# =================== MAIN ===================
if st.session_state.city:
    city = st.session_state.city
    units = "metric" if "Celsius" in unit else "imperial"
    unit_symbol = "°C" if units == "metric" else "°F"

    # -------- CURRENT WEATHER --------
    current_url = (
        f"https://api.openweathermap.org/data/2.5/weather"
        f"?q={city}&appid={API_KEY}&units={units}"
    )
    current = requests.get(current_url).json()

    if current.get("cod") != 200:
        st.error("City not found ❌")
        st.stop()

    temp = current["main"]["temp"]
    feels_like = current["main"]["feels_like"]
    humidity = current["main"]["humidity"]
    weather = current["weather"][0]["main"]
    description = current["weather"][0]["description"].title()
    wind = current["wind"]["speed"]
    updated = datetime.now().strftime("%I:%M %p")
    lat = current["coord"]["lat"]
    lon = current["coord"]["lon"]

    # -------- FORECAST --------
    forecast_url = (
        f"https://api.openweathermap.org/data/2.5/forecast"
        f"?q={city}&appid={API_KEY}&units={units}"
    )
    forecast = requests.get(forecast_url).json()

    daily = defaultdict(list)
    for item in forecast["list"]:
        date = item["dt_txt"].split(" ")[0]
        daily[date].append(item)

    days = []
    for date, items in list(daily.items())[:5]:
        mid = items[len(items)//2]
        days.append({
            "date": datetime.strptime(date, "%Y-%m-%d").strftime("%a"),
            "temp": round(mid["main"]["temp"], 1),
            "cond": mid["weather"][0]["main"]
        })

    # =================== LAYOUT ===================
    main_col, right_col = st.columns([2.6, 1.4])

    # ---------- LEFT COLUMN ----------
    with main_col:
        # HERO CARD
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        c1, c2 = st.columns([2, 1])

        with c1:
            st.markdown(f"<div class='hero-title'>{city.title()}</div>", unsafe_allow_html=True)
            st.markdown(f"<div class='hero-temp'>{temp}{unit_symbol}</div>", unsafe_allow_html=True)
            st.markdown(
                f"<div class='subtext'>{description} • Updated {updated}</div>",
                unsafe_allow_html=True
            )

        with c2:
            st.markdown("<div style='font-size:64px;text-align:center;'>☀️</div>", unsafe_allow_html=True)

        s1, s2, s3, s4 = st.columns(4)
        s1.markdown(f"<div class='stat'>🤗<br>Feels Like<br>{feels_like}{unit_symbol}</div>", unsafe_allow_html=True)
        s2.markdown(f"<div class='stat'>💧<br>Humidity<br>{humidity}%</div>", unsafe_allow_html=True)
        s3.markdown(f"<div class='stat'>🌬<br>Wind<br>{wind} m/s</div>", unsafe_allow_html=True)
        s4.markdown(f"<div class='stat'>🌈<br>Condition<br>{weather}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # TEMPERATURE TREND
        df = pd.DataFrame(days)
        st.markdown("<div class='card'><b>📈 Temperature Trend</b>", unsafe_allow_html=True)
        fig, ax = plt.subplots()
        ax.plot(df["date"], df["temp"], marker="o")
        ax.set_xlabel("Day")
        ax.set_ylabel(f"Temperature ({unit_symbol})")
        ax.set_title("5-Day Trend")
        st.pyplot(fig)
        st.markdown("</div>", unsafe_allow_html=True)

        # WEATHER MAP (FIXED + CLEAR)
        st.markdown("<div class='card'><b>🗺 Weather Map</b>", unsafe_allow_html=True)

        m = folium.Map(
            location=[lat, lon],
            zoom_start=8,
            tiles="OpenStreetMap"
        )

        folium.TileLayer(
            tiles=f"https://tile.openweathermap.org/map/clouds_new/{{z}}/{{x}}/{{y}}.png?appid={API_KEY}",
            name="Clouds",
            attr="OpenWeatherMap",
            overlay=True
        ).add_to(m)

        folium.TileLayer(
            tiles=f"https://tile.openweathermap.org/map/precipitation_new/{{z}}/{{x}}/{{y}}.png?appid={API_KEY}",
            name="Precipitation",
            attr="OpenWeatherMap",
            overlay=True
        ).add_to(m)

        folium.TileLayer(
            tiles=f"https://tile.openweathermap.org/map/temp_new/{{z}}/{{x}}/{{y}}.png?appid={API_KEY}",
            name="Temperature",
            attr="OpenWeatherMap",
            overlay=True
        ).add_to(m)

        folium.LayerControl(collapsed=False).add_to(m)

        st_folium(
            m,
            height=420,
            use_container_width=True
        )

        st.markdown("</div>", unsafe_allow_html=True)

    # ---------- RIGHT COLUMN ----------
    with right_col:
        st.markdown("<div class='card'><b>📅 5-Day Forecast</b><br><br>", unsafe_allow_html=True)

        for d in days:
            color = badge_color_for(d["cond"])
            st.markdown(
                f"""
                <div class='day-card'>
                    <b>{d['date']}</b><br>
                    <span style="font-size:22px;">{d['temp']} {unit_symbol}</span><br>
                    <span style="color:{color}; font-weight:600;">{d['cond']}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("</div>", unsafe_allow_html=True)
