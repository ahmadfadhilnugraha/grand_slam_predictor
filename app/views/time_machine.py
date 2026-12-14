import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import style
import numpy as np
from data_utils import current_tour, load

TOUR = current_tour().upper()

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

era = {"ATP": "from the Sampras era to Alcaraz and Sinner",
       "WTA": "from Steffi Graf and Monica Seles to Swiatek and Sabalenka"}[TOUR]
style.hero("Elo time machine", "Three decades<br>of greatness.",
           f"Watch the top 10 players by strength score rise and fall, {era}.")

# ---------- Follow a player ----------
race_names = sorted(race.name.dropna().unique())
c1, _ = st.columns([1, 2])
follow = c1.selectbox("Follow a player", ["Nobody"] + race_names, index=0,
                      help="The player you pick is highlighted in orange whenever they're in the top 10.")


# ---------- Animated bar chart race ----------
def bars(d):
    f = race[race.date == d]
    highlight = f.name == follow
    colors = [style.ORANGE if h else style.RANK_BLUES[pos - 1] for pos, h in zip(f.pos, highlight)]
    text_colors = ["#ffffff" if (h or pos <= 7) else style.INK_ON_LIGHT for pos, h in zip(f.pos, highlight)]
    return go.Bar(x=f.elo - BASE, base=BASE, y=f.pos, orientation="h", marker_color=colors,
                  text=[f"{n}   {e:,.0f}" for n, e in zip(f.name, f.elo)],
                  textposition="inside", insidetextanchor="start",
                  textfont=dict(color=text_colors, size=14), hovertemplate="%{text}<extra></extra>")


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
                                    args=[None, dict(frame=dict(duration=600, redraw=True), fromcurrent=True,
                                                     transition=dict(duration=500, easing="cubic-in-out"))]),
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
st.caption("Top 10 by overall strength score (Elo) at the start of each quarter. Players appear only if they "
           "played in the previous 12 months, so retired players drop off.")

# ---------- Longest reigns ----------
style.section("Longest reigns at the top", "Total time spent as the No. 1 by strength score since 1995.")
leaders = race[race.pos == 1]
reigns = leaders.groupby("id").size().sort_values(ascending=False).head(8)
cols = st.columns(4)
for i, (pid, quarters) in enumerate(reigns.items()):
    p = players.loc[pid]
    first, last = leaders[leaders.id == pid].date.agg(["min", "max"])
    cols[i % 4].markdown(style.card(f"#{i + 1}", p["name"], p.ioc, f"{quarters / 4:.1f} yrs", "at No. 1",
                                    f"First {first:%Y} · last {last:%Y}"), unsafe_allow_html=True)

# ---------- Career arcs ----------
style.section("Career arcs", "Compare careers by strength score or official ATP ranking, by calendar year or by age.")
all_names = sorted(players.name.unique())
default_names = {"ATP": ["Roger Federer", "Rafael Nadal", "Novak Djokovic", "Carlos Alcaraz", "Jannik Sinner"],
                 "WTA": ["Serena Williams", "Justine Henin", "Iga Swiatek", "Aryna Sabalenka", "Coco Gauff"]}[TOUR]
defaults = [n for n in default_names if n in all_names]
pick = st.multiselect("Players", all_names, default=defaults, max_selections=8, label_visibility="collapsed")
c1, c2, _ = st.columns([1, 1, 2])
metric = c1.segmented_control("Measure", ["Strength score", f"{TOUR} rank"], default="Strength score") or "Strength score"
mode = c2.segmented_control("Timeline", ["By year", "By age"], default="By age") or "By age"

name_to_id = players.reset_index().drop_duplicates("name").set_index("name")["id"]
birth = pd.Timestamp.today() - pd.to_timedelta(players.age * 365.25, unit="D")
is_elo = metric == "Strength score"
history = load("elo_monthly") if is_elo else load("rank_monthly")
value_col, value_fmt = ("elo", "%{y:,.0f}") if is_elo else ("rank", "No. %{y:.0f}")

fig = go.Figure()
labels = []   # (x, y, text, color) for the end-of-line name tags
for i, name in enumerate(pick):
    pid, color = name_to_id[name], style.SERIES[i % len(style.SERIES)]
    h = history[history.id == pid]
    if h.empty:
        continue
    if mode == "By age":
        if pd.isna(birth.get(pid)):
            continue
        x, x_fmt = (h.month - birth[pid]).dt.days / 365.25, "Age %{x:.1f}"
    else:
        x, x_fmt = h.month, "%{x|%b %Y}"
    fig.add_trace(go.Scatter(x=x, y=h[value_col], mode="lines", name=name, line=dict(color=color, width=3),
                             hovertemplate=f"{name}<br>{x_fmt}: {value_fmt}<extra></extra>"))
    labels.append((x.iloc[-1], h[value_col].iloc[-1], name.split()[-1], color))

# Nudge labels down when two would overlap
if labels:
    to_num = (lambda v: v.timestamp() / 86400 / 365.25) if mode == "By year" else float
    to_y = (lambda v: float(v)) if is_elo else (lambda v: float(np.log10(v)))
    xs, ys = [to_num(l[0]) for l in labels], [to_y(l[1]) for l in labels]
    x_gap = (max(xs) - min(xs) or 1) * 0.08
    y_gap = (max(ys) - min(ys) or 1) * 0.06 if is_elo else 0.08
    for i, (x, y, text, color) in enumerate(labels):
        clashes = sum(1 for j in range(i) if abs(xs[j] - xs[i]) < x_gap and abs(ys[j] - ys[i]) < y_gap)
        fig.add_annotation(x=x, y=y if is_elo else np.log10(y), text=f"<b>{text}</b>", showarrow=False, xanchor="left", xshift=8,
                           yshift=-22 * clashes, font=dict(color=color, size=13),
                           bgcolor="rgba(255,255,255,0.95)", bordercolor=color, borderwidth=1.5, borderpad=4)
style.clean(fig, 460)
fig.update_layout(margin=dict(l=0, r=90, t=10, b=0))
fig.update_xaxes(title="Age" if mode == "By age" else None)
if not is_elo:
    fig.update_yaxes(type="log", autorange="reversed", tickvals=[1, 2, 5, 10, 20, 50, 100, 200, 500, 1000],
                     ticktext=["No. 1", "2", "5", "10", "20", "50", "100", "200", "500", "1000"])
st.plotly_chart(fig, config={"displayModeBar": False})
if not is_elo:
    st.caption(f"Official {TOUR} ranking at the time of each match. Gaps mean no matches were played, "
               "for example during injuries.")

style.footer()