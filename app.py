import streamlit as st
import requests
from datetime import datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import json
from html import escape

ROOT = Path(__file__).parent
CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
TZ = ZoneInfo("Asia/Kolkata")

st.set_page_config(
    page_title="Mathura GreenCo | Live Environment",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

def fetch_weather():
    url = "https://api.open-meteo.com/v1/forecast"
    params = {
        "latitude": CONFIG["latitude"],
        "longitude": CONFIG["longitude"],
        "current": "temperature_2m,relative_humidity_2m,apparent_temperature,precipitation,wind_speed_10m,wind_direction_10m",
        "daily": "precipitation_sum,temperature_2m_max,temperature_2m_min,uv_index_max",
        "timezone": "Asia/Kolkata",
        "forecast_days": 7,
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()

def fetch_air_estimate():
    url = "https://air-quality-api.open-meteo.com/v1/air-quality"
    params = {
        "latitude": CONFIG["latitude"],
        "longitude": CONFIG["longitude"],
        "current": "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,ozone,carbon_monoxide,european_aqi,us_aqi",
        "timezone": "Asia/Kolkata",
    }
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()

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
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return directions[round(float(deg) / 45) % 8]

def metric_card(label, value, extra=""):
    return (
        '<div class="metric-card">'
        f'<div class="metric-label">{escape(str(label))}</div>'
        f'<div class="metric-value">{escape(str(value))}</div>'
        f'<div class="metric-extra">{escape(str(extra))}</div>'
        '</div>'
    )

def main():
    now = datetime.now(TZ)
    weather = air = None
    weather_error = air_error = None

    try:
        weather = fetch_weather()
    except Exception as exc:
        weather_error = str(exc)

    try:
        air = fetch_air_estimate()
    except Exception as exc:
        air_error = str(exc)

    # Build the air-quality panel. Open-Meteo values remain explicitly modelled.
    if air:
        ac = air.get("current", {})
        aqi_value = fmt(ac.get("european_aqi"), "", 0)
        air_cards = (
            metric_card("PM2.5 · µg/m³", fmt(ac.get("pm2_5"), "", 1))
            + metric_card("PM10 · µg/m³", fmt(ac.get("pm10"), "", 1))
        )
    else:
        aqi_value = "—"
        air_cards = (
            metric_card("PM2.5 · µg/m³", "Unavailable")
            + metric_card("PM10 · µg/m³", "Unavailable")
        )

    station_name = escape(str(CONFIG.get("cpcb_station_name", "Station to be verified")))
    agency = escape(str(CONFIG.get("cpcb_agency", "CPCB/UPPCB")))
    air_status = "Model estimate available" if air else "Model estimate temporarily unavailable"

    # Weather cards
    if weather:
        cur = weather.get("current", {})
        weather_cards = "".join([
            metric_card("Temperature", fmt(cur.get("temperature_2m"), " °C")),
            metric_card("Feels like", fmt(cur.get("apparent_temperature"), " °C")),
            metric_card("Humidity", fmt(cur.get("relative_humidity_2m"), " %", 0)),
            metric_card("Wind speed", fmt(cur.get("wind_speed_10m"), " km/h")),
            metric_card("Wind direction", wind_direction(cur.get("wind_direction_10m"))),
            metric_card("Current rainfall", fmt(cur.get("precipitation"), " mm")),
        ])
        daily = weather.get("daily", {})
        if daily.get("time"):
            weather_cards += metric_card(
                "Today's rain forecast",
                fmt((daily.get("precipitation_sum") or [None])[0], " mm"),
            )
            weather_cards += metric_card(
                "Today's max UV",
                fmt((daily.get("uv_index_max") or [None])[0], "", 1),
            )
        else:
            weather_cards += metric_card("Today's forecast", "Unavailable")
    else:
        weather_cards = metric_card("Live weather", "Temporarily unavailable") * 2
        weather_cards += metric_card("Weather service", "No current readings") * 2

    # Pollutant indicators
    if air:
        ac = air.get("current", {})
        pollutant_cards = "".join([
            metric_card("NO₂ · µg/m³", fmt(ac.get("nitrogen_dioxide"), "", 1)),
            metric_card("SO₂ · µg/m³", fmt(ac.get("sulphur_dioxide"), "", 1)),
            metric_card("O₃ · µg/m³", fmt(ac.get("ozone"), "", 1)),
            metric_card("CO · µg/m³", fmt(ac.get("carbon_monoxide"), "", 0)),
        ])
    else:
        pollutant_cards = "".join([
            metric_card("NO₂ · µg/m³", "—"),
            metric_card("SO₂ · µg/m³", "—"),
            metric_card("O₃ · µg/m³", "—"),
            metric_card("CO · µg/m³", "—"),
        ])

    # Seven-day forecast strip
    forecast_cards = []
    if weather and weather.get("daily", {}).get("time"):
        daily = weather["daily"]
        for i, day in enumerate(daily["time"][:7]):
            try:
                day_label = datetime.fromisoformat(day).strftime("%a %d %b")
            except (TypeError, ValueError):
                day_label = str(day)
            lows = daily.get("temperature_2m_min") or []
            highs = daily.get("temperature_2m_max") or []
            rains = daily.get("precipitation_sum") or []
            low = fmt(lows[i] if i < len(lows) else None, "°")
            high = fmt(highs[i] if i < len(highs) else None, "°")
            rain = fmt(rains[i] if i < len(rains) else None, " mm")
            forecast_cards.append(
                '<div class="forecast-card">'
                f'<div class="forecast-day">{escape(day_label)}</div>'
                f'<div class="forecast-temp">{escape(low)} <span>/</span> {escape(high)}</div>'
                f'<div class="forecast-rain">Rain {escape(rain)}</div>'
                '</div>'
            )
    else:
        forecast_cards.append('<div class="forecast-unavailable">7-day forecast currently unavailable.</div>')

    refresh_minutes = int(CONFIG.get("refresh_minutes", 15))
    refresh_stamp = now.strftime("%d-%m-%Y %I:%M:%S %p IST")

    page = f"""
    <style>
    html, body, [data-testid="stAppViewContainer"], .stApp {{
        height:100%;
        background:#08291f;
        color:#f4fff7;
    }}
    #MainMenu, footer, header, [data-testid="stToolbar"],
    [data-testid="stDecoration"], [data-testid="stStatusWidget"],
    [data-testid="stSidebar"] {{display:none !important;}}
    .block-container {{
        max-width:none !important;
        width:100% !important;
        height:100vh !important;
        min-height:0 !important;
        padding:clamp(10px,1.15vw,22px) !important;
        overflow:hidden !important;
    }}
    .dashboard {{
        height:calc(100vh - 2.3vw);
        min-height:560px;
        display:grid;
        grid-template-rows:auto minmax(0,1fr) auto auto auto;
        gap:clamp(9px,1.05vh,15px);
        font-family:Arial,Helvetica,sans-serif;
        color:#f4fff7;
    }}
    .topbar {{
        display:flex;justify-content:space-between;align-items:center;
        border-bottom:1px solid rgba(255,255,255,.22);
        padding:0 0 clamp(8px,.9vh,13px) 0;
    }}
    .brand {{font-size:clamp(22px,1.8vw,34px);font-weight:900;letter-spacing:.4px;}}
    .subbrand {{font-size:clamp(13px,1.05vw,19px);color:#b9e8c8;font-weight:750;letter-spacing:1px;margin-top:5px;}}
    .clock {{text-align:right;font-size:clamp(13px,1vw,18px);line-height:1.5;color:#d6f3df;}}
    .main-grid {{
        display:grid;grid-template-columns:.95fr 1.25fr 1.25fr;
        gap:clamp(9px,.8vw,16px);min-height:0;
    }}
    .panel {{
        min-width:0;min-height:0;overflow:hidden;
        background:rgba(255,255,255,.065);
        border:1px solid rgba(255,255,255,.15);
        border-radius:15px;
        padding:clamp(12px,1.1vw,21px);
        display:flex;flex-direction:column;gap:clamp(8px,1vh,14px);
    }}
    .panel-title {{
        color:#bce9cb;font-size:clamp(13px,1.02vw,19px);
        font-weight:900;letter-spacing:.8px;line-height:1.25;
    }}
    .aqi-number {{font-size:clamp(58px,5.2vw,100px);font-weight:950;line-height:.95;color:#fff;}}
    .aqi-label {{font-size:clamp(15px,1.15vw,22px);font-weight:800;color:#c9f1d4;}}
    .aqi-cards {{display:grid;grid-template-columns:1fr;gap:clamp(8px,.9vh,13px);}}
    .metric-grid {{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(8px,.9vh,13px);min-height:0;}}
    .metric-card {{
        background:rgba(255,255,255,.075);
        border:1px solid rgba(255,255,255,.12);
        border-radius:11px;
        padding:clamp(9px,.85vw,16px);
        min-height:clamp(62px,7.2vh,94px);
        display:flex;flex-direction:column;justify-content:center;
        overflow:hidden;
    }}
    .metric-label {{font-size:clamp(12px,.88vw,16px);color:#c5e8d0;line-height:1.25;}}
    .metric-value {{font-size:clamp(19px,1.48vw,28px);font-weight:850;color:#fff;line-height:1.25;margin-top:5px;overflow-wrap:anywhere;}}
    .metric-extra {{font-size:11px;color:#c5e8d0;}}
    .station-box {{
        margin-top:auto;background:rgba(0,0,0,.15);border-radius:9px;
        padding:clamp(9px,.8vw,14px);font-size:clamp(11px,.78vw,14px);
        line-height:1.45;color:#d1e9d8;
    }}
    .station-status {{font-weight:900;color:#f6df9c;margin-bottom:3px;}}
    .source-note {{font-size:clamp(10px,.72vw,13px);line-height:1.4;color:#c3dfcc;margin-top:auto;}}
    .forecast-section {{min-width:0;}}
    .forecast-heading {{font-size:clamp(14px,1.02vw,19px);font-weight:900;letter-spacing:.8px;color:#bce9cb;margin-bottom:7px;}}
    .forecast-grid {{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:clamp(5px,.5vw,10px);}}
    .forecast-card {{
        background:rgba(255,255,255,.085);border:1px solid rgba(255,255,255,.09);
        border-radius:10px;text-align:center;padding:clamp(9px,.8vw,15px) 4px;
        min-width:0;
    }}
    .forecast-day {{font-size:clamp(11px,.78vw,15px);font-weight:800;color:#c5e8d0;}}
    .forecast-temp {{font-size:clamp(14px,1.05vw,20px);font-weight:900;margin-top:7px;white-space:nowrap;}}
    .forecast-temp span {{color:#a9d8b8;font-weight:500;}}
    .forecast-rain {{font-size:clamp(10px,.72vw,13px);color:#c5e8d0;margin-top:5px;}}
    .banner {{
        background:#d7f5df;color:#123b25;border-radius:10px;
        padding:clamp(10px,.9vh,15px) 12px;font-weight:950;
        font-size:clamp(13px,1.05vw,20px);text-align:center;letter-spacing:.45px;
    }}
    .footerline {{font-size:clamp(10px,.68vw,13px);color:#b9d9c3;text-align:center;line-height:1.35;}}
    .forecast-unavailable {{color:#d6f3df;padding:12px;}}
    @media (max-height:800px) {{
        .dashboard {{height:calc(100vh - 18px);gap:7px;}}
        .panel {{padding:9px;gap:6px;}}
        .metric-card {{min-height:54px;padding:7px;}}
        .aqi-number {{font-size:clamp(48px,4.3vw,70px);}}
        .forecast-card {{padding:7px 3px;}}
    }}
    @media (max-width:900px) {{
        .block-container {{overflow:auto !important;}}
        .dashboard {{height:auto;min-height:100vh;}}
        .main-grid {{grid-template-columns:1fr;}}
        .panel {{min-height:220px;}}
        .forecast-grid {{grid-template-columns:repeat(2,minmax(0,1fr));}}
    }}
    </style>

    <div class="dashboard">
      <div class="topbar">
        <div>
          <div class="brand">MATHURA MARKETING TERMINAL</div>
          <div class="subbrand">GREENCO PAVILION · LIVE ENVIRONMENT</div>
        </div>
        <div class="clock">🌿 &nbsp; {now.strftime('%d %b %Y')}<br>{now.strftime('%I:%M:%S %p')} IST</div>
      </div>

      <div class="main-grid">
        <section class="panel">
          <div class="panel-title">AIR QUALITY · MODELLED REGIONAL DATA</div>
          <div class="aqi-number">{escape(aqi_value)}</div>
          <div class="aqi-label">European AQI · model estimate</div>
          <div class="aqi-cards">{air_cards}</div>
          <div class="station-box">
            <div class="station-status">{escape(air_status)}</div>
            Preferred official station: {station_name} · {agency}<br>
            Official CPCB/UPPCB station feed: <b>NOT CONNECTED</b><br>
            Open-Meteo grid estimate only. Not India National AQI, not a station measurement and not an official reading.
          </div>
        </section>

        <section class="panel">
          <div class="panel-title">LIVE WEATHER · MATHURA REGION</div>
          <div class="metric-grid">{weather_cards}</div>
          <div class="source-note">Source: Open-Meteo weather forecast API · configured coordinates.</div>
        </section>

        <section class="panel">
          <div class="panel-title">AVAILABLE POLLUTANT INDICATORS · MODEL ESTIMATES</div>
          <div class="metric-grid">{pollutant_cards}</div>
          <div class="source-note">Source: Open-Meteo Air Quality API · model/grid estimates at configured coordinates. These are not official CPCB/UPPCB station observations.</div>
        </section>
      </div>

      <section class="forecast-section">
        <div class="forecast-heading">7-DAY WEATHER OUTLOOK</div>
        <div class="forecast-grid">{''.join(forecast_cards)}</div>
      </section>

      <div class="banner">CLEAN AIR&nbsp; · &nbsp;RESPONSIBLE WATER USE&nbsp; · &nbsp;PROTECT BIODIVERSITY&nbsp; · &nbsp;KEEP OUR SURROUNDINGS GREEN</div>

      <div class="footerline">
        Weather: Open-Meteo · Air quality: modelled estimates only · Official CPCB/UPPCB station feed pending verification ·
        Refresh every {refresh_minutes} minutes · Last page refresh: {refresh_stamp}
      </div>
    </div>
    """
    # Remove Python-string indentation before Markdown parses the HTML.\n    # Indented HTML lines can be treated as code blocks by Streamlit.\n    page = "\\n".join(line.lstrip() for line in page.splitlines())\n    st.markdown(page, unsafe_allow_html=True)

    # Refresh the complete dashboard at the configured interval.
    st.markdown(
        f"<meta http-equiv='refresh' content='{refresh_minutes * 60}'>",
        unsafe_allow_html=True,
    )

if __name__ == "__main__":
    main()
