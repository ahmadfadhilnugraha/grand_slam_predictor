import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import style
from data_utils import load
from model_utils import COND, h2h_counts, predict
from wiki import photo_url

BLUE, ORANGE = "#0071e3", "#f56300"
players = load("players").set_index("id")
snap = load("snapshot_players").set_index("id")
active = players[players.active].sort_values("elo", ascending=False)
names, ids = active.name.tolist(), active.index.tolist()

style.hero("Face-off", "Who wins?", "Pick any two players, a surface and a format. "
           "The model gives a calibrated win probability and shows exactly why.")
st.write("")

c1, c2 = st.columns(2)
a_name = c1.selectbox("Player A", names, index=names.index("Carlos Alcaraz") if "Carlos Alcaraz" in names else 0)
b_name = c2.selectbox("Player B", names, index=names.index("Alexander Zverev") if "Alexander Zverev" in names else 1)
c3, c4 = st.columns(2)
surface = c3.segmented_control("Surface", ["Hard", "Clay", "Grass"], default="Hard") or "Hard"
fmt = c4.segmented_control("Format", ["Best of 3", "Best of 5"], default="Best of 5") or "Best of 5"
best_of = 5 if fmt == "Best of 5" else 3

if a_name == b_name:
    st.info("Pick two different players.")
    st.stop()

a_id, b_id = ids[names.index(a_name)], ids[names.index(b_name)]
a_short, b_short = a_name.split()[-1], b_name.split()[-1]


def profile(pid):
    p = players.loc[pid]
    s = snap.loc[pid] if pid in snap.index else pd.Series(dtype=float)
    out = pd.Series({f: s.get(f, np.nan) for f in COND})
    out["elo"], out["selo"] = p.elo, p[f"elo_{surface.lower()}"]
    out["rank"], out["points"], out["age"] = p.last_rank, s.get("points", np.nan), p.age
    return out


A, B = profile(a_id), profile(b_id)
hh = h2h_counts(a_id, b_id, surface)
p_a, groups = predict(A, B, hh, best_of)


def face(name, pid, color):
    url = photo_url(name)
    img = (f'<img class="face-photo" src="{url}" style="border:4px solid {color}">' if url else
           f'<div class="face-avatar">{"".join(w[0] for w in name.split()[:2])}</div>')
    p = players.loc[pid]
    return (f'{img}<div class="face-name">{style.flag(p.ioc)}{name}</div>'
            f'<div class="face-sub">{surface} Elo {p[f"elo_{surface.lower()}"]:,.0f}</div>')


def cmp_row(label, a_val, b_val, a_txt, b_txt, better="higher", bar=False):
    """One comparison row; the better value gets its player's color, the other is dimmed."""
    a_cls = b_cls = ""
    a_col = b_col = ""
    if better and pd.notna(a_val) and pd.notna(b_val) and a_val != b_val:
        a_wins = (a_val > b_val) if better == "higher" else (a_val < b_val)
        a_col, b_cls = (f"color:{BLUE}", " dim") if a_wins else ("", "")
        b_col, a_cls = (f"color:{ORANGE}", " dim") if not a_wins else ("", a_cls)
    row = (f'<div class="cmp-row"><div class="v l{a_cls}" style="{a_col}">{a_txt}</div>'
           f'<div class="lab">{label}</div><div class="v r{b_cls}" style="{b_col}">{b_txt}</div>')
    if bar and (a_val + b_val) > 0:
        share = a_val / (a_val + b_val)
        row += (f'<div class="mini-bar"><div style="width:{share:.1%};background:{BLUE}"></div>'
                f'<div style="width:{1 - share:.1%};background:{ORANGE}"></div></div>')
    return row + "</div>"


def fmt_val(v, kind):
    if pd.isna(v):
        return "–"
    return f"{v:.0%}" if kind == "pct" else f"{v:.0f}"


# ---------- The verdict ----------
left, mid, right = st.columns([1, 1.6, 1], gap="large")
left.markdown(face(a_name, a_id, BLUE), unsafe_allow_html=True)
right.markdown(face(b_name, b_id, ORANGE), unsafe_allow_html=True)
mid.markdown(
    f'<div class="prob-row"><span class="prob-big" style="color:{BLUE}">{p_a:.0%}</span>'
    f'<span class="prob-big" style="color:{ORANGE}">{1 - p_a:.0%}</span></div>'
    f'<div class="vs-bar"><div style="width:{p_a:.1%};background:{BLUE}"></div>'
    f'<div style="width:{1 - p_a:.1%};background:{ORANGE}"></div></div>'
    f'<div class="face-sub">Win probability · {surface} · {fmt}</div>', unsafe_allow_html=True)

# ---------- Why (mirrored: left favors player A, right favors player B) ----------
top = groups.abs().idxmax()
fav = a_name if groups[top] > 0 else b_name
style.section("Why", f"The biggest factor is <b>{top.lower()}</b>, which favors <b>{fav}</b>.")
g = groups.reindex(groups.abs().sort_values().index)
fig = go.Figure(go.Bar(
    x=-g.values, y=g.index, orientation="h",
    marker_color=[BLUE if v > 0 else ORANGE for v in g.values],
    text=[f"favors {a_short}" if v > 0.005 else f"favors {b_short}" if v < -0.005 else "neutral"
          for v in g.values],
    textposition="outside", hoverinfo="skip"))
lim = max(abs(g.values).max() * 1.6, 0.1)
fig.update_xaxes(range=[-lim, lim], showticklabels=False, zeroline=True, zerolinecolor="#d2d2d7")
fig.update_yaxes(showgrid=False)
st.plotly_chart(style.clean(fig, 330), config={"displayModeBar": False})
st.caption(f"Each bar shows how strongly a factor pushes the prediction: "
           f"left favors {a_name}, right favors {b_name}.")

# ---------- Head-to-head and condition ----------
left, right = st.columns(2, gap="large")
with left:
    if hh["a"] == hh["b"]:
        summary = f"Level at {hh['a']}–{hh['b']}." if hh["a"] else "They have never played on tour."
    else:
        leader = a_name if hh["a"] > hh["b"] else b_name
        summary = f"{leader} leads {max(hh['a'], hh['b'])}–{min(hh['a'], hh['b'])}."
    style.section("Head-to-head", summary)
    style.html(
        cmp_row("Overall", hh["a"], hh["b"], hh["a"], hh["b"], bar=True)
        + cmp_row(f"On {surface.lower()}", hh["a_surface"], hh["b_surface"],
                  hh["a_surface"], hh["b_surface"], bar=True)
        + cmp_row("Last 3 years", hh["a_3y"], hh["b_3y"], hh["a_3y"], hh["b_3y"], bar=True))
with right:
    style.section("Condition", "As of the start of the Australian Open 2027.")
    rows = [("Won of last 10", "form10", "pct", "higher"),
            ("Win rate, 90 days", "winrate90", "pct", "higher"),
            ("Matches, 30 days", "matches30", "num", None),
            ("Days since last match", "days_since_last", "num", "lower"),
            ("Retirements / walkovers, 90 days", "withdrawals90", "num", "lower")]
    style.html("".join(cmp_row(label, A[f], B[f], fmt_val(A[f], kind), fmt_val(B[f], kind), better)
                       for label, f, kind, better in rows))

style.footer()