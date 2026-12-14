import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import style
from data_utils import current_tour, load
from wiki import wiki_summary, tour_profile_url

players = load("players").set_index("id")
yearly, elo_m = load("yearly"), load("elo_monthly")
recent, rivals = load("recent"), load("rivals")
CHART = {"displayModeBar": False}

# ---------- Player selection (kept in the URL so profiles can be shared) ----------
order = players.sort_values(["active", "elo"], ascending=False)
names, ids = order.name.tolist(), order.index.tolist()
wanted = st.query_params.get("player", "Carlos Alcaraz")
choice = st.selectbox("Search a player", names, index=names.index(wanted) if wanted in names else 0,
                      label_visibility="collapsed")
st.query_params["player"] = choice
pid = ids[names.index(choice)]
p = players.loc[pid]

# ---------- Header ----------
wiki = wiki_summary(p["name"])
left, right = st.columns([1, 2.2], gap="large")
with left:
    if wiki and wiki.get("thumbnail"):
        style.html(f'<img class="photo" src="{wiki["thumbnail"]["source"]}">')
    else:
        initials = "".join(w[0] for w in p["name"].split()[:2])
        style.html(f'<div class="avatar">{initials}</div>')
with right:
    status = "Active" if p.active else f"Last match {p.last_match:%Y}"
    style.html(f'<div class="eyebrow">{style.flag(p.ioc)}{p.ioc} · {status}</div>'
               f'<div class="profile-name">{p["name"]}</div>')
    facts = []
    if p.active and pd.notna(p.age):
        facts.append(f"Age {p.age:.0f}")
    hand = {"R": "Right-handed", "L": "Left-handed"}.get(p.hand)
    if hand:
        facts.append(hand)
    if pd.notna(p.height):
        facts.append(f"{p.height:.0f} cm")
    if pd.notna(p.last_rank):
        facts.append(f"Ranked #{p.last_rank:.0f} at last match")
    style.html(f'<div class="facts">{" · ".join(facts)}</div>')
    if wiki:
        style.html(f'<div class="bio">{wiki["extract"]}</div>')
    b1, b2, _ = st.columns([1, 1, 2])
    if wiki:
        b1.link_button("Wikipedia ↗", wiki["content_urls"]["desktop"]["page"], width="stretch")
    tour = current_tour().upper()
    b2.link_button(f"{tour} profile ↗", tour_profile_url(p["name"], pid, tour), width="stretch")
    if wiki:
        st.caption("Bio and photo from Wikipedia")

# ---------- Key stats ----------
style.section("Career at a glance")
c = st.columns(4)
c[0].markdown(style.metric(f"{p.wins}–{p.matches - p.wins}", f"Tour-level record · {p.win_rate:.0%} won"), unsafe_allow_html=True)
c[1].markdown(style.metric(f"{p.titles}", "Titles"), unsafe_allow_html=True)
c[2].markdown(style.metric(f"{p.slam_titles}", "Grand Slam titles"), unsafe_allow_html=True)
c[3].markdown(style.metric(f"{p.peak_elo:,.0f}", f"Peak Elo · {p.peak_date:%b %Y}"), unsafe_allow_html=True)

# ---------- Surfaces ----------
style.section("By surface", "Career win rate on each surface, with the current surface-specific Elo.")
surfaces = ["Hard", "Clay", "Grass"]
wr = [p[f"win_rate_{s.lower()}"] for s in surfaces]
best_surface = surfaces[max(range(3), key=lambda k: -1 if pd.isna(wr[k]) else wr[k])]
labels = [f"{w:.0%}  ·  Elo {p[f'elo_{s.lower()}']:,.0f}" if pd.notna(w) else "No matches"
          for s, w in zip(surfaces, wr)]
fig = go.Figure(go.Bar(x=[0 if pd.isna(w) else w for w in wr], y=surfaces, orientation="h",
                       marker_color=[style.BLUE if s == best_surface else style.BLUE_LIGHT for s in surfaces],
                       text=labels, textposition="outside", hovertemplate="%{y}: %{x:.1%}<extra></extra>"))
fig.update_xaxes(range=[0, 1.25], showticklabels=False)
fig.update_yaxes(showgrid=False, autorange="reversed")
st.plotly_chart(style.clean(fig, 220), config=CHART)

# ---------- Career charts ----------
left, right = st.columns(2, gap="large")
with left:
    style.section("Win rate by year")
    y = yearly[yearly.id == pid].assign(win_rate=lambda d: d.wins / d.matches)
    fig = go.Figure(go.Scatter(x=y.year, y=y.win_rate, mode="lines+markers", fill="tozeroy",
                    fillcolor=style.FILL,
                    line=dict(color=style.BLUE, width=3), marker=dict(size=7),
                    customdata=y[["wins", "matches"]].values,
                    hovertemplate="%{x}: %{y:.0%} (%{customdata[0]} of %{customdata[1]})<extra></extra>"))
    fig.update_yaxes(tickformat=".0%", range=[0, 1.05])
    st.plotly_chart(style.clean(fig), config=CHART)
with right:
    style.section("Elo journey")
    e = elo_m[elo_m.id == pid]
    fig = go.Figure(go.Scatter(x=e.month, y=e.elo, mode="lines", fill="tozeroy",
                            fillcolor=style.FILL, line=dict(color=style.BLUE, width=3),
                            hovertemplate="%{x|%b %Y}: %{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=[p.peak_date], y=[p.peak_elo], mode="markers+text", text=["Peak"],
                             textposition="top center", marker=dict(size=11, color=style.ORANGE),
                             textfont=dict(color=style.ORANGE), hoverinfo="skip"))
    fig.update_yaxes(range=[max(1400, e.elo.min() - 50), p.peak_elo + 80])
    st.plotly_chart(style.clean(fig), config=CHART)

# ---------- Recent matches ----------
r = recent[recent.id == pid].sort_values("tourney_date", ascending=False)
if len(r):
    style.section("Last 10 matches")
    rows = "".join(
        f'<div class="match-row"><span class="{"wl-w" if x.won else "wl-l"}">{"W" if x.won else "L"}</span>'
        f'<span class="m-main">vs {x.opp_name}</span>'
        f'<span class="m-meta">{x.tourney_name} · {x.round} · {x.score}</span>'
        f'<span class="m-date">{x.tourney_date:%d %b %Y}</span></div>'
        for x in r.itertuples())
    style.html(rows)

# ---------- Rivals ----------
style.section("Biggest rivals", "Most frequent opponents. Click a name to open their profile.")
rv = rivals[rivals.id == pid].sort_values("played", ascending=False)
cols = st.columns(4)
for i, x in enumerate(rv.itertuples()):
    with cols[i % 4]:
        label = f"{x.opp_name} · {x.wins}–{x.played - x.wins}"
        if x.opp_id in players.index:
            if st.button(label, key=f"rival_{x.opp_id}", width="stretch"):
                st.query_params["player"] = players.loc[x.opp_id, "name"]
                st.rerun()
        else:
            st.markdown(label)

style.footer()