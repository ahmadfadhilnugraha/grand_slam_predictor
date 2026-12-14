from pathlib import Path
import streamlit as st

APP = Path(__file__).parent
ASSETS = APP / "assets"
st.set_page_config(page_title="Courtcast · Grand Slam predictions", page_icon=str(ASSETS / "icon.svg"),
                   layout="wide")
st.logo(str(ASSETS / "logo.svg"), size="large", icon_image=str(ASSETS / "icon.svg"))

import style

# ---------- Tour choice: the URL wins (shared links, switch clicks), otherwise the session remembers ----------
if "tour" in st.query_params:
    st.session_state.tour = "WTA" if st.query_params["tour"].lower() == "wta" else "ATP"
tour = st.session_state.get("tour", "ATP")
st.query_params["tour"] = tour.lower()   # put it back in the URL after page changes

style.set_theme(tour)
style.apply()
def tour_link(label):
    active = tour == label
    look = ("padding:6px 18px;border-radius:999px;font-weight:600;font-size:14px;text-decoration:none;"
            + (f"background:{style.BLUE};color:#ffffff;" if active else "color:#6e6e73;"))
    return f'<a href="?tour={label.lower()}" target="_self" style="{look}">{label}</a>'


style.html('<div style="position:fixed;top:76px;right:28px;z-index:1000002;display:flex;gap:2px;padding:4px;'
           'border-radius:999px;background:rgba(255,255,255,0.92);'
           'box-shadow:0 4px 16px rgba(0,0,0,0.10),inset 0 0 0 1px #e5e5ea">'
           + tour_link("ATP") + tour_link("WTA") + '</div>')
           

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/faceoff.py", title="Face-off", icon=":material/sports_tennis:"),
    st.Page("views/players.py", title="Players", icon=":material/person:"),
    st.Page("views/time_machine.py", title="Time machine", icon=":material/history:"),
    st.Page("views/track_record.py", title="Track record", icon=":material/verified:"),
]
nav = st.navigation(pages, position="top")

# ---------- WTA placeholder until its data exists ----------
if tour == "WTA" and not (APP / "data" / "wta" / "players.parquet").exists():
    style.hero("WTA Tour · Coming soon", 'Women\'s predictions<br><span class="grad">are on the way.</span>',
               "We're building the same model for the WTA Tour: strength scores, head-to-head records, "
               "current condition and 10,000 simulated tournaments. It'll be ready before the Australian Open 2027 draw.",
               chips=["Australian Open 2027 · 17–31 January", "Switch to ATP to explore the men's predictions"])
    style.footer()
    st.stop()

nav.run()