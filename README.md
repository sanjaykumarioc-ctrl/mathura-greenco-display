# Mathura Terminal – Outdoor GreenCo Live Environment Display

## Included
- Full-screen Streamlit outdoor environmental dashboard
- Live weather API integration through Open-Meteo
- Regional modelled air-quality estimates through Open-Meteo
- Seven-day weather outlook
- Configurable refresh interval and Mathura-area coordinates
- Clear distinction between model estimates and official station readings

## Deliberately excluded
No solar generation, electricity consumption, energy KPIs, Scope 1/Scope 2 or carbon-emission calculations.

## Critical AQI limitation
The application reserves the official AQI panel for the selected Mathura CPCB/UPPCB station, but does NOT fabricate a live station reading or claim that Open-Meteo values are CPCB AQI. The official Pali Dungra station identity, station code, pollutant data availability, timestamp and an authorised/reliable machine-readable feed must be verified before enabling official Indian AQI on the screen.

Until then, the dashboard labels Open-Meteo PM values and European AQI as modelled estimates. These are not official CPCB observations or India's National AQI.

## Install
Python 3.10+
    pip install -r requirements.txt
    streamlit run app.py

Open:
    http://localhost:8501

## Display on a 55-inch TV
- Set browser zoom to 80–90% if needed.
- Use Chrome kiosk/full-screen mode.
- Set OS auto-login and app startup only on an IT-approved display PC.
- For an exposed outdoor installation, use commercial outdoor-rated signage/enclosure; a standard indoor Smart TV is not weatherproof.
- Secure the PC and dashboard on an approved network. Do not connect it directly to terminal OT/automation networks without formal IT/OT approval.

## Configuration
Edit config.json to confirm the terminal coordinates and selected station metadata. The default coordinates are approximate Mathura-area coordinates and must be confirmed before deployment.

## Production steps still required
1. Verify Pali Dungra station listing and station identifier from CPCB/UPPCB.
2. Obtain an authorised machine-readable feed or approved data export for the official station.
3. Validate Indian National AQI calculation and pollutant completeness against CPCB methodology.
4. Add stale-data detection and show observation timestamp / station distance.
5. Add offline fallback that displays "Data unavailable" or the last valid reading with its timestamp.
