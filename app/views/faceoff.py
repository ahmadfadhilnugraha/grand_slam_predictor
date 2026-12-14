import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import style
from data_utils import current_tour, load
from model_utils import COND, h2h_counts, predict
from wiki import photo_url


BLUE, ORANGE = style.BLUE, style.ORANGE
players = load("players").set_index("id")
snap = load("snapshot_players").set_index("id")
yearly = load("yearly")
THIS_YEAR = int(yearly.year.max())
active = players[players.active].sort_values("elo", ascending=False)
names, ids = active.name.tolist(), active.index.tolist()

style.hero("Face-off", "Who wins?", "Pick any two players, a surface and a format. See how they compare, "
           "and who the model expects to win.")

TOUR = current_tour().upper()
default_a, default_b = {"ATP": ("Carlos Alcaraz", "Alexander Zverev"),
                        "WTA": ("Elena Rybakina", "Aryna Sabalenka")}[TOUR]
c1, c2 = st.columns(2)
a_name = c1.selectbox("Player A", names, index=names.index(default_a) if default_a in names else 0)
b_name = c2.selectbox("Player B", names, index=names.index(default_b) if default_b in names else 1)
c3, c4 = st.columns(2)
surface = c3.segmented_control("Surface", ["Hard", "Clay", "Grass"], default="Hard") or "Hard"
if TOUR == "WTA":
    fmt, best_of = "Best of 3", 3
    c4.caption("Women's matches are best of 3 sets, including at the Grand Slams.")
else:
    fmt = c4.segmented_control("Format", ["Best of 3", "Best of 5"], default="Best of 5") or "Best of 5"
    best_of = 5 if fmt == "Best of 5" else 3
s = surface.lower()

if a_name == b_name:
    st.info("Pick two different players.")
    st.stop()

a_id, b_id = ids[names.index(a_name)], ids[names.index(b_name)]
pa, pb = players.loc[a_id], players.loc[b_id]
a_short, b_short = a_name.split()[-1], b_name.split()[-1]


def profile(pid):
    p = players.loc[pid]
    sn = snap.loc[pid] if pid in snap.index else pd.Series(dtype=float)
    out = pd.Series({f: sn.get(f, np.nan) for f in COND})
    out["elo"], out["selo"] = p.elo, p[f"elo_{s}"]
    out["rank"], out["points"], out["age"] = p.last_rank, sn.get("points", np.nan), p.age
    return out


A, B = profile(a_id), profile(b_id)
hh = h2h_counts(a_id, b_id, surface)
p_a, groups = predict(A, B, hh, best_of)


# ---------- Building blocks ----------
def photo(name, color):
    url = photo_url(name)
    if url:
        return f'<img class="h2h-photo" src="{url}" style="border-color:{color}">'
    initials = "".join(w[0] for w in name.split()[:2])
    return f'<div class="h2h-photo h2h-initials" style="border-color:{color};background:{color}">{initials}</div>'


def pill(p, color):
    return (f'<div class="name-pill" style="background:{color}">{style.flag(p.ioc)}{p["name"]}'
            f'<span class="ioc">{p.ioc}</span></div>')


def profile_card(p):
    rows = [("Rank", f"#{p.last_rank:.0f}" if pd.notna(p.last_rank) else "–"),
            ("Age", f"{p.age:.0f}" if pd.notna(p.age) else "–"),
            ("Height", f"{p.height:.0f} cm" if pd.notna(p.height) else "–"),
            ("Plays", {"R": "Right-handed", "L": "Left-handed"}.get(p.hand, "–")),
            ("Country", p.ioc),
            (f"Strength on {s}", f"{p[f'elo_{s}']:,.0f}")]
    return ('<div class="profile-card">' + "".join(
        f'<div class="p-row"><span class="k">{k}</span><span class="val">{v}</span></div>' for k, v in rows) + "</div>")


def cmp_row(label, a_val, b_val, a_txt, b_txt, better="higher", bar=False):
    """One comparison row: the better value gets its player's color, the other is dimmed."""
    a_style = b_style = a_cls = b_cls = ""
    if better and pd.notna(a_val) and pd.notna(b_val) and a_val != b_val:
        a_wins = (a_val > b_val) if better == "higher" else (a_val < b_val)
        if a_wins:
            a_style, b_cls = f"color:{BLUE}", " dim"
        else:
            b_style, a_cls = f"color:{ORANGE}", " dim"
    row = (f'<div class="cmp-row"><div class="v l{a_cls}" style="{a_style}">{a_txt}</div>'
           f'<div class="lab">{label}</div><div class="v r{b_cls}" style="{b_style}">{b_txt}</div>')
    if bar and pd.notna(a_val) and pd.notna(b_val) and (a_val + b_val) > 0:
        share = a_val / (a_val + b_val)
        row += (f'<div class="split"><div style="width:{share:.1%};background:{BLUE}"></div>'
                f'<div style="width:{1 - share:.1%};background:{ORANGE}"></div></div>')
    return row + "</div>"


def season(pid):
    y = yearly[(yearly.id == pid) & (yearly.year == THIS_YEAR)]
    w, m = int(y.wins.sum()), int(y.matches.sum())
    return w, m


def pct(v):
    return "–" if pd.isna(v) else f"{v:.0%}"


# ---------- Scoreboard header ----------
total = hh["a"] + hh["b"]
share = hh["a"] / total if total else 0.5
ring = f"conic-gradient({BLUE} 0 {share:.1%}, {ORANGE} {share:.1%} 100%)" if total else "#e5e5ea"
sub = "head-to-head wins" if total else "never met on tour"
style.html(
    f'<div class="h2h-head">'
    f'<div class="h2h-player">{photo(a_name, BLUE)}{pill(pa, BLUE)}</div>'
    f'<div class="h2h-num" style="color:{BLUE}">{hh["a"]}</div>'
    f'<div class="vs-ring" style="background:{ring}"><div class="vs-ring-inner">'
    f'<div class="vs">VS</div><div class="vs-sub">{sub}</div></div></div>'
    f'<div class="h2h-num" style="color:{ORANGE}">{hh["b"]}</div>'
    f'<div class="h2h-player">{photo(b_name, ORANGE)}{pill(pb, ORANGE)}</div></div>')

# ---------- Profiles + side-by-side comparison ----------
aw, am = season(a_id)
bw, bm = season(b_id)
rows = [
    cmp_row(f"{THIS_YEAR} win/loss", aw / am if am else np.nan, bw / bm if bm else np.nan,
            f"{aw}–{am - aw}", f"{bw}–{bm - bw}", bar=True),
    cmp_row("Career win/loss", pa.win_rate, pb.win_rate,
            f"{pa.wins}–{pa.matches - pa.wins}", f"{pb.wins}–{pb.matches - pb.wins}", bar=True),
    cmp_row("Career titles", pa.titles, pb.titles, pa.titles, pb.titles, bar=True),
    cmp_row("Grand Slam titles", pa.slam_titles, pb.slam_titles, pa.slam_titles, pb.slam_titles, bar=True),
    cmp_row(f"Win rate on {s}", pa[f"win_rate_{s}"], pb[f"win_rate_{s}"],
            pct(pa[f"win_rate_{s}"]), pct(pb[f"win_rate_{s}"]), bar=True),
    cmp_row("Peak strength score", pa.peak_elo, pb.peak_elo, f"{pa.peak_elo:,.0f}", f"{pb.peak_elo:,.0f}", bar=True),
    cmp_row(f"Head-to-head on {s}", hh["a_surface"], hh["b_surface"], hh["a_surface"], hh["b_surface"], bar=True),
    cmp_row("Head-to-head, last 3 years", hh["a_3y"], hh["b_3y"], hh["a_3y"], hh["b_3y"], bar=True),
]
style.html(f'<div class="h2h-grid">{profile_card(pa)}<div>{"".join(rows)}</div>{profile_card(pb)}</div>')
st.caption("Rank shown is the official ATP ranking at each player's most recent match.")

# ---------- Prediction ----------
style.section("Who wins next time?", f"The model's prediction for a match on {s} courts, {fmt.lower()}.")
style.html(
    f'<div class="center-col"><div class="prob-row"><span class="prob-big" style="color:{BLUE}">{p_a:.0%}</span>'
    f'<span class="prob-big" style="color:{ORANGE}">{1 - p_a:.0%}</span></div>'
    f'<div class="vs-bar"><div style="width:{p_a:.1%};background:{BLUE}"></div>'
    f'<div style="width:{1 - p_a:.1%};background:{ORANGE}"></div></div>'
    f'<div class="prob-row" style="margin-top:0"><span class="face-sub">{a_name}</span>'
    f'<span class="face-sub">{b_name}</span></div></div>')

# ---------- Why (left favors A, right favors B) ----------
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
st.caption(f"Each bar shows how strongly a factor pushes the prediction: left favors {a_name}, right favors {b_name}.")

# ---------- Condition ----------
style.section("Current condition", "Form, fatigue and rust, as of the start of the Australian Open 2027.")
cond_rows = [("Won of last 10", "form10", "pct", "higher"), ("Win rate, last 90 days", "winrate90", "pct", "higher"),
             ("Matches, last 30 days", "matches30", "num", None), ("Days since last match", "days_since_last", "num", "lower"),
             ("Retirements / walkovers, 90 days", "withdrawals90", "num", "lower")]


def fmt_val(v, kind):
    return "–" if pd.isna(v) else (f"{v:.0%}" if kind == "pct" else f"{v:.0f}")


style.html('<div class="center-col">' + "".join(
    cmp_row(label, A[f], B[f], fmt_val(A[f], k), fmt_val(B[f], k), better) for label, f, k, better in cond_rows)
    + "</div>")

style.footer()