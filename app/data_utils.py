from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"


def current_tour():
    return st.session_state.get("tour", "ATP").lower()


@st.cache_data
def _load(name, tour):
    folder = DATA / tour
    if name.endswith(".csv"):
        return pd.read_csv(folder / name)
    return pd.read_parquet(folder / f"{name}.parquet")


def load(name):
    """Load a data file for the tour currently selected in the switch."""
    return _load(name, current_tour())