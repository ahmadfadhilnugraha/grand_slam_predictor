import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import style
from data_utils import load
from collections import defaultdict

PALETTE = ["#0071e3", "#f56300", "#1e9e4a", "#8e44ad", "#d70015", "#00a3a3",
           "#8b5a2b", "#e754a6", "#1f2f6b", "#b8860b", "#546e7a", "#6b8e23"]
START = "1995-01-01"
BASE = 1700   # bars start here, so the names inside them are visible
players = load("players").set_index("id")


@st.cache_data
def race_table():
    """Top 10 by Elo at the start of every quarter, counting only players active in the last 12 months."""
    e = load("elo_monthly").sort_values("month")
    rows = []
    for d in pd.date_range(START, e.month.max(), freq="QS"):
        last = e[e.month <= d].groupby("id").tail(1)
        last = last[last.month >= d - pd.DateOffset(months=12)]
        top = last.nlargest(10, "elo")
        rows.append(top.assign(date=d, pos=range(1, len(top) + 1)))
    return pd.concat(rows, ignore_index=True)


race = race_table()
race["name"] = players.name.reindex(race.id).values
dates = sorted(race.date.unique())
@st.cache_data
def assign_colors(race):
    """Give players who share the board the most distinct colors possible (greedy graph coloring)."""
    together = defaultdict(lambda: defaultdict(int))
    for _, frame in race.groupby("date"):
        ids = list(frame.id)
        for a in ids:
            for b in ids:
                if a != b:
                    together[a][b] += 1
    colors = {}
    for pid in race.drop_duplicates("id").id:
        clash = [sum(n for other, n in together[pid].items() if colors.get(other) == c) for c in PALETTE]
        colors[pid] = PALETTE[clash.index(min(clash))]
    return colors


race_colors = assign_colors(race)

style.hero("Elo time machine", "Three decades<br>of greatness.",
           "Watch the top 10 players by Elo rating rise and fall, from the Sampras era to Alcaraz and Sinner.")
st.write("")


# ---------- Animated bar chart race ----------
def bars(d):
    f = race[race.date == d]
    return go.Bar(x=f.elo - BASE, base=BASE, y=f.pos, orientation="h",
                  marker_color=[race_colors[i] for i in f.id],
                  text=[f"{n}   {e:,.0f}" for n, e in zip(f.name, f.elo)],
                  textposition="inside", insidetextanchor="start",
                  textfont=dict(color="white", size=14), hovertemplate="%{text}<extra></extra>")


def year_label(d):
    return [dict(text=pd.Timestamp(d).strftime("%Y"), x=0.99, y=0.06, xref="paper", yref="paper",
                 showarrow=False, xanchor="right", font=dict(size=72, color="#d2d2d7"))]


key = lambda d: pd.Timestamp(d).strftime("%Y-%m-%d")
fig = go.Figure(
    data=[bars(dates[0])],
    frames=[go.Frame(data=[bars(d)], name=key(d), layout=go.Layout(annotations=year_label(d))) for d in dates])
style.clean(fig, 580)
fig.update_layout(
    annotations=year_label(dates[0]), margin=dict(l=0, r=0, t=10, b=90),
    updatemenus=[dict(type="buttons", showactive=False, direction="left", x=0, y=-0.08, xanchor="left",
                      buttons=[dict(label="▶  Play", method="animate",
                                    args=[None, dict(frame=dict(duration=500, redraw=True), fromcurrent=True,
                                                     transition=dict(duration=450, easing="linear-in-out"))]),
                               dict(label="❚❚  Pause", method="animate",
                                    args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False),
                                                       transition=dict(duration=0))])])],
    sliders=[dict(active=0, x=0.18, len=0.82, y=-0.04, currentvalue=dict(visible=False), pad=dict(t=0),
                  steps=[dict(method="animate", label=pd.Timestamp(d).strftime("%Y") if pd.Timestamp(d).month == 1 else "",
                              args=[[key(d)], dict(mode="immediate", frame=dict(duration=0, redraw=True),
                                                   transition=dict(duration=0))]) for d in dates])])
fig.update_xaxes(range=[BASE, 2600], showticklabels=False, showgrid=False)
fig.update_yaxes(autorange="reversed", showticklabels=False, showgrid=False)
st.plotly_chart(fig, config={"displayModeBar": False})
st.caption("Top 10 by overall Elo at the start of each quarter. Players appear only if they played "
           "in the previous 12 months, so retired players drop off.")

# ---------- Longest reigns ----------
style.section("Longest reigns at the top", "Total time spent as the Elo No. 1 since 1995.")
leaders = race[race.pos == 1]
reigns = leaders.groupby("id").size().sort_values(ascending=False).head(8)
cols = st.columns(4)
for i, (pid, quarters) in enumerate(reigns.items()):
    p = players.loc[pid]
    first, last = leaders[leaders.id == pid].date.agg(["min", "max"])
    cols[i % 4].markdown(style.card(f"#{i + 1}", p["name"], p.ioc, f"{quarters / 4:.1f} yrs", "as Elo No. 1",
                                    f"First {first:%Y} · last {last:%Y}"), unsafe_allow_html=True)

# ---------- Career arcs ----------
style.section("Career arcs", "Compare careers by Elo rating or official ATP ranking, by calendar year or by age.")
all_names = sorted(players.name.unique())
defaults = [n for n in ["Roger Federer", "Rafael Nadal", "Novak Djokovic", "Carlos Alcaraz", "Jannik Sinner"]
            if n in all_names]
pick = st.multiselect("Players", all_names, default=defaults, max_selections=8, label_visibility="collapsed")
c1, c2, _ = st.columns([1, 1, 2])
metric = c1.segmented_control("Measure", ["Elo rating", "ATP rank"], default="Elo rating") or "Elo rating"
mode = c2.segmented_control("Timeline", ["By year", "By age"], default="By age") or "By age"

name_to_id = players.reset_index().drop_duplicates("name").set_index("name")["id"]
birth = pd.Timestamp.today() - pd.to_timedelta(players.age * 365.25, unit="D")
history = load("elo_monthly") if metric == "Elo rating" else load("rank_monthly")
value_col = "elo" if metric == "Elo rating" else "rank"
value_fmt = "%{y:,.0f}" if metric == "Elo rating" else "No. %{y:.0f}"

fig = go.Figure()
for i, name in enumerate(pick):
    pid = name_to_id[name]
    h = history[history.id == pid]
    if mode == "By age":
        if pd.isna(birth.get(pid)):
            continue
        x, x_fmt = (h.month - birth[pid]).dt.days / 365.25, "Age %{x:.1f}"
    else:
        x, x_fmt = h.month, "%{x|%b %Y}"
    fig.add_trace(go.Scatter(x=x, y=h[value_col], mode="lines", name=name,
                             line=dict(color=PALETTE[i % len(PALETTE)], width=3),
                             hovertemplate=f"{name}<br>{x_fmt}: {value_fmt}<extra></extra>"))
style.clean(fig, 440)
fig.update_layout(showlegend=True, legend=dict(orientation="h", y=1.12, x=0))
fig.update_xaxes(title="Age" if mode == "By age" else None)
if metric == "ATP rank":
    fig.update_yaxes(type="log", autorange="reversed", tickvals=[1, 2, 5, 10, 20, 50, 100, 200, 500, 1000],
                     ticktext=["No. 1", "2", "5", "10", "20", "50", "100", "200", "500", "1000"])
st.plotly_chart(fig, config={"displayModeBar": False})
if metric == "ATP rank":
    st.caption("Official ATP ranking at the time of each match. Gaps mean no matches were played, "
               "for example during injuries.")

style.footer()