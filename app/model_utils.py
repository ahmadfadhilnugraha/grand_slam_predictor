import joblib
import numpy as np
import pandas as pd
import streamlit as st
from scipy.special import expit
from data_utils import DATA, load

COND = ["form10", "winrate90", "elo_trend90", "matches14", "matches30",
        "minutes14", "minutes_tourney", "days_since_last", "withdrawals90"]
GROUPS = {
    "Overall strength": ["elo_diff", "elo_diff_bo5", "log_rank_diff", "points_diff"],
    "Surface strength": ["selo_diff"],
    "Head-to-head": ["h2h", "h2h_surface", "h2h_3y"],
    "Recent form": ["form10_diff", "winrate90_diff", "elo_trend90_diff", "matches14_diff", "matches30_diff"],
    "Fatigue & rust": ["minutes14_diff", "minutes_tourney_diff", "days_since_last_diff", "withdrawals90_diff"],
    "Age": ["age_diff"],
}


@st.cache_resource
def _bundle(tour):
    return joblib.load(DATA / tour / "match_model.joblib")


def bundle():
    from data_utils import current_tour
    return _bundle(current_tour())


def smooth(a, b):
    return (a + 1) / (a + b + 2) - 0.5


def h2h_counts(a, b, surface):
    h = load("h2h_full")
    ab, ba = h[(h.id == a) & (h.opp_id == b)], h[(h.id == b) & (h.opp_id == a)]
    return {"a": int(ab.wins.sum()), "b": int(ba.wins.sum()),
            "a_surface": int(ab.loc[ab.surface == surface, "wins"].sum()),
            "b_surface": int(ba.loc[ba.surface == surface, "wins"].sum()),
            "a_3y": int(ab.wins_3y.sum()), "b_3y": int(ba.wins_3y.sum())}


def predict(A, B, hh, best_of):
    """Calibrated win probability for A, plus each factor group's contribution."""
    x = {"elo_diff": A.elo - B.elo, "selo_diff": A.selo - B.selo,
         "log_rank_diff": np.log(A["rank"]) - np.log(B["rank"]),
         "points_diff": A.points - B.points, "age_diff": A.age - B.age}
    x["elo_diff_bo5"] = x["elo_diff"] * (best_of == 5)
    x["h2h"] = smooth(hh["a"], hh["b"])
    x["h2h_surface"] = smooth(hh["a_surface"], hh["b_surface"])
    x["h2h_3y"] = smooth(hh["a_3y"], hh["b_3y"])
    for f in COND:
        x[f + "_diff"] = A[f] - B[f]
    x["minutes_tourney_diff"] = 0.0

    b = bundle()
    pipe, cols, slope = b["model"], b["features"], b["slope"]
    z = pipe[:-1].transform(pd.DataFrame([x])[cols])[0]
    contrib = pd.Series(z * pipe[-1].coef_[0] * slope, index=cols)
    p = expit(contrib.sum() + pipe[-1].intercept_[0] * slope)
    groups = pd.Series({g: contrib[[c for c in cs if c in cols]].sum() for g, cs in GROUPS.items()})
    return p, groups