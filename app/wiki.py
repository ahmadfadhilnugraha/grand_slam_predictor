import re, unicodedata
import requests
import streamlit as st


@st.cache_data(ttl=86400, show_spinner=False)
def wiki_summary(name):
    """Fetch a short bio and photo from Wikipedia; try the '(tennis)' page first."""
    headers = {"User-Agent": "GrandSlamPredictor/1.0 (portfolio project)"}
    for title in (f"{name} (tennis)", name):
        url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + title.replace(" ", "_")
        try:
            r = requests.get(url, headers=headers, timeout=5)
        except requests.RequestException:
            return None
        if r.ok:
            d = r.json()
            if d.get("type") == "standard" and "tennis" in d.get("extract", "").lower():
                return d
    return None


def _slug(name):
    slug = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", slug).strip("-")


def tour_profile_url(name, pid, tour):
    """Official ATP or WTA profile page for a player."""
    if tour.upper() == "WTA":
        return f"https://www.wtatennis.com/players/{pid}/{_slug(name)}"
    return f"https://www.atptour.com/en/players/{_slug(name)}/{pid.lower()}/overview"


def photo_url(name):
    w = wiki_summary(name)
    return w["thumbnail"]["source"] if w and w.get("thumbnail") else None