from pathlib import Path
import pandas as pd
import streamlit as st

DATA = Path(__file__).parent / "data"


@st.cache_data
def load(name):
    if name.endswith(".csv"):
        return pd.read_csv(DATA / name)
    return pd.read_parquet(DATA / f"{name}.parquet")