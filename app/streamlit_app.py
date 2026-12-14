from pathlib import Path
import streamlit as st

ASSETS = Path(__file__).parent / "assets"
st.set_page_config(page_title="Courtcast · Grand Slam predictions", page_icon=str(ASSETS / "icon.svg"),
                   layout="wide")
st.logo(str(ASSETS / "logo.svg"), size="large", icon_image=str(ASSETS / "icon.svg"))

import style
style.apply()

pages = [
    st.Page("views/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("views/faceoff.py", title="Face-off", icon=":material/sports_tennis:"),
    st.Page("views/players.py", title="Players", icon=":material/person:"),
    st.Page("views/time_machine.py", title="Time machine", icon=":material/history:"),
    st.Page("views/track_record.py", title="Track record", icon=":material/verified:"),
]
st.navigation(pages, position="top").run()