import streamlit as st
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
import json
from pathlib import Path

ROOT = Path(__file__).parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
TZ = ZoneInfo("Asia/Kolkata")

st.set_page_config(page_title="Mathura GreenCo | Live Environment", page_icon="🌿", layout="wide")

def fetch_weather():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": CONFIG["latitude"], "longitude": CONFIG["longitude"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,wind_direction_10m",
        "daily": "precipitation_sum,temperature_2m_max,temperature_2m_min,uv_index_max",
        "timezone": "Asia/Kolkata", "forecast_days": 7
    }
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

def fetch_air_estimate():
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": CONFIG["latitude"], "longitude": CONFIG["longitude"],
        "current": "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,ozone,carbon_monoxide,european_aqi,us_aqi",
        "timezone": "Asia/Kolkata"
    }
    r = requests.get(url, params=params, timeout=20)
    r.raise_for_status()
    return r.json()

def fmt(value, unit="", digits=1):
    if value is None:
        return "—"
    try:
        return f"{float(value):,.{digits}f}{unit}"
    except (TypeError, ValueError):
        return "—"

def wind_direction(deg):
    if deg is None:
        return "—"
    dirs = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return dirs[round(float(deg) / 45) % 8]


def main():
    now = datetime.now(TZ)

    # TV-first layout: compact spacing, no sidebar, and no page scrolling at 16:9.
    st.markdown("""
    <style>
    #MainMenu, footer, header, [data-testid="stToolbar"],
    [data-testid="stDecoration"], [data-testid="stStatusWidget"] {visibility:hidden; height:0;}
    [data-testid="stSidebar"] {display:none;}
    .stApp {
        background:linear-gradient(125deg,#061b16 0%,#103c2d 55%,#08271e 100%);
        color:#f5fff7;
        overflow:hidden;
    }
    .block-container {
        max-width:100% !important;
        padding:0.55rem 1.25rem 0.35rem 1.25rem !important;
    }
    h1,h2,h3,p,span,label,div {color:#f5fff7;}
    h1 {font-size:1.45rem !important; margin:0 !important; line-height:1.1;}
    h2 {font-size:1.02rem !important; margin:0.1rem 0 0.35rem 0 !important;}
    [data-testid="stMetric"] {
        background:rgba(255,255,255,.075);
        border:1px solid rgba(255,255,255,.13);
        border-radius:10px;
        padding:7px 10px 5px 10px;
        min-height:76px;
    }
    [data-testid="stMetricLabel"] p {
        color:#c5e8d0 !important; font-size:.76rem !important;
        margin-bottom:1px !important;
    }
    [data-testid="stMetricValue"] {
        color:#fff !important; font-size:1.55rem !important;
        line-height:1.15 !important;
    }
    [data-testid="stMetricDelta"] {font-size:.68rem !important;}
    [data-testid="stVerticalBlock"] {gap:.35rem !important;}
    [data-testid="stHorizontalBlock"] {gap:.55rem !important;}
    .topbar {
        display:flex; justify-content:space-between; align-items:center;
        border-bottom:1px solid rgba(255,255,255,.22);
        padding:0 0 7px 0; margin-bottom:7px;
    }
    .brand {font-size:1.35rem;font-weight:850;letter-spacing:.35px;}
    .subbrand {font-size:.85rem;color:#b9e8c8;font-weight:650;letter-spacing:.8px;}
    .clock {text-align:right;font-size:.88rem;color:#d6f3df;line-height:1.45;}
    .panel {
        background:rgba(255,255,255,.055);
        border:1px solid rgba(255,255,255,.13);
        border-radius:12px;padding:9px 10px 7px 10px;
        height:100%;
    }
    .panel-title {
        color:#bce9cb;font-size:.83rem;font-weight:800;
        letter-spacing:.8px;margin-bottom:6px;
    }
    .aqi-number {font-size:4.3rem;font-weight:900;line-height:1.0;color:#fff;}
    .aqi-label {font-size:1.0rem;font-weight:750;color:#c9f1d4;margin-top:3px;}
    .station {font-size:.73rem;color:#c6dfce;line-height:1.35;margin-top:8px;}
    .smallnote {font-size:.67rem;color:#c3dfcc;line-height:1.3;}
    .forecast {
        display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:5px;
    }
    .day {
        background:rgba(255,255,255,.075);border-radius:8px;
        padding:5px 3px;text-align:center;min-height:58px;
    }
    .dayname {font-size:.68rem;color:#c5e8d0;font-weight:700;}
    .daytemp {font-size:.88rem;font-weight:800;margin-top:3px;}
    .dayrain {font-size:.64rem;color:#c5e8d0;}
    .banner {
        background:#d7f5df;color:#123b25;border-radius:8px;
        padding:7px 10px;font-weight:850;font-size:.88rem;
        text-align:center;letter-spacing:.35px;
    }
    .footerline {font-size:.63rem;color:#b9d9c3;text-align:center;line-height:1.25;}
    div[data-testid="stAlert"] {padding:.45rem .65rem !important;margin:.25rem 0 !important;}
    div[data-testid="stAlert"] p {font-size:.72rem !important;}
    @media (max-height:800px) {
        .block-container {padding-top:.3rem !important;padding-bottom:.2rem !important;}
        [data-testid="stMetric"] {min-height:65px;padding:5px 8px;}
        [data-testid="stMetricValue"] {font-size:1.35rem !important;}
        .aqi-number {font-size:3.5rem;}
        .panel {padding:7px 8px 5px;}
    }
    </style>
    """, unsafe_allow_html=True)

    weather = None
    air = None
    weather_error = None
    air_error = None
    try:
        weather = fetch_weather()
    except Exception as e:
        weather_error = str(e)
    try:
        air = fetch_air_estimate()
    except Exception as e:
        air_error = str(e)

    st.markdown(f"""
    <div class="topbar">
      <div>
        <div class="brand">MATHURA MARKETING TERMINAL</div>
        <div class="subbrand">GREENCO PAVILION · LIVE ENVIRONMENT</div>
      </div>
      <div class="clock">🌿 &nbsp; {now.strftime('%d %b %Y')}<br>
        {now.strftime('%I:%M:%S %p')} IST</div>
    </div>
    """, unsafe_allow_html=True)

    # Three primary panels fit across the TV screen.
    left, middle, right = st.columns([0.95, 1.25, 1.25], gap="small")

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">AIR QUALITY · MODELLED REGIONAL DATA</div>', unsafe_allow_html=True)
        if air:
            ac = air.get("current", {})
            st.markdown(
                f'<div class="aqi-number">{fmt(ac.get("european_aqi"), "", 0)}</div>'
                '<div class="aqi-label">European AQI · model estimate</div>',
                unsafe_allow_html=True
            )
            st.metric("PM2.5 · µg/m³", fmt(ac.get("pm2_5"), "", 1))
            st.metric("PM10 · µg/m³", fmt(ac.get("pm10"), "", 1))
            st.markdown(
                f'<div class="station">Preferred official station: {CONFIG["cpcb_station_name"]}'
                f' · {CONFIG["cpcb_agency"]}<br>Official CPCB/UPPCB feed: NOT CONNECTED</div>',
                unsafe_allow_html=True
            )
            st.markdown(
                '<div class="smallnote">Open-Meteo grid estimate only. Not India National AQI, '
                'not a station measurement and not an official reading.</div>',
                unsafe_allow_html=True
            )
        else:
            st.markdown('<div class="aqi-number">—</div><div class="aqi-label">Air-quality estimate unavailable</div>', unsafe_allow_html=True)
            st.markdown(f'<div class="station">Official station: {CONFIG["cpcb_station_name"]} · {CONFIG["cpcb_agency"]}<br>Official feed not connected.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with middle:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">LIVE WEATHER · MATHURA REGION</div>', unsafe_allow_html=True)
        if weather:
            cur = weather.get("current", {})
            w1, w2 = st.columns(2)
            w1.metric("Temperature", fmt(cur.get("temperature_2m"), " °C"))
            w2.metric("Feels like", fmt(cur.get("apparent_temperature"), " °C"))
            w3, w4 = st.columns(2)
            w3.metric("Humidity", fmt(cur.get("relative_humidity_2m"), " %", 0))
            w4.metric("Wind speed", fmt(cur.get("wind_speed_10m"), " km/h"))
            w5, w6 = st.columns(2)
            w5.metric("Wind direction", wind_direction(cur.get("wind_direction_10m")))
            w6.metric("Current rainfall", fmt(cur.get("precipitation"), " mm"))
            daily = weather.get("daily", {})
            if daily.get("time"):
                w7, w8 = st.columns(2)
                w7.metric("Today's rain forecast", fmt(daily.get("precipitation_sum", [None])[0], " mm"))
                w8.metric("Today's max UV", fmt(daily.get("uv_index_max", [None])[0], "", 1))
        else:
            st.error("Weather service unavailable; no live readings shown.")
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="panel-title">AVAILABLE POLLUTANT INDICATORS · MODEL ESTIMATES</div>', unsafe_allow_html=True)
        if air:
            ac = air.get("current", {})
            p1, p2 = st.columns(2)
            p1.metric("NO₂ · µg/m³", fmt(ac.get("nitrogen_dioxide"), "", 1))
            p2.metric("SO₂ · µg/m³", fmt(ac.get("sulphur_dioxide"), "", 1))
            p3, p4 = st.columns(2)
            p3.metric("O₃ · µg/m³", fmt(ac.get("ozone"), "", 1))
            p4.metric("CO · µg/m³", fmt(ac.get("carbon_monoxide"), "", 0))
            st.markdown('<div class="smallnote">Source: Open-Meteo Air Quality API · model/grid estimates at configured coordinates. These are not official CPCB/UPPCB station observations.</div>', unsafe_allow_html=True)
        else:
            st.info("Pollutant estimates currently unavailable.")
        st.markdown('</div>', unsafe_allow_html=True)

    # Compact seven-day outlook as a single horizontal strip, not a scrolling table.
    st.markdown('<div class="panel-title" style="margin-top:7px;">7-DAY WEATHER OUTLOOK</div>', unsafe_allow_html=True)
    if weather and weather.get("daily", {}).get("time"):
        daily = weather["daily"]
        day_cards = []
        for i, day in enumerate(daily["time"][:7]):
            try:
                day_label = datetime.fromisoformat(day).strftime("%a %d")
            except (TypeError, ValueError):
                day_label = str(day)
            low = fmt(daily.get("temperature_2m_min", [None]*7)[i], "°")
            high = fmt(daily.get("temperature_2m_max", [None]*7)[i], "°")
            rain = fmt(daily.get("precipitation_sum", [None]*7)[i], " mm")
            day_cards.append(
                f'<div class="day"><div class="dayname">{day_label}</div>'
                f'<div class="daytemp">{low} / {high}</div>'
                f'<div class="dayrain">Rain {rain}</div></div>'
            )
        st.markdown('<div class="forecast">' + "".join(day_cards) + '</div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="smallnote">Forecast unavailable.</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="banner" style="margin-top:7px;">'
        'CLEAN AIR&nbsp; · &nbsp;RESPONSIBLE WATER USE&nbsp; · &nbsp;PROTECT BIODIVERSITY&nbsp; · &nbsp;KEEP OUR SURROUNDINGS GREEN'
        '</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f'<div class="footerline">Weather: Open-Meteo · Air quality: modelled estimates only · '
        f'Official CPCB/UPPCB station feed pending verification · Refresh every {CONFIG["refresh_minutes"]} minutes · '
        f'Last page refresh: {now.strftime("%d-%m-%Y %H:%M:%S")} IST</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        f"<meta http-equiv='refresh' content='{int(CONFIG['refresh_minutes'])*60}'>",
        unsafe_allow_html=True
    )


main()
