Mathura GreenCo Live Environment Dashboard - V5

Upload app.py, config.json and requirements.txt to the ROOT of your existing GitHub repository.
In Streamlit Community Cloud, keep the main file path as app.py. Commit the replacement and wait for redeployment.
V5 renders the full dashboard through st.components.v1.html (browser HTML iframe), rather than Streamlit Markdown. This prevents nested HTML panels from being printed as literal text.
The air-quality values are Open-Meteo model estimates, not official CPCB/UPPCB station readings.
Confirm terminal coordinates and official station identity before operational use.
