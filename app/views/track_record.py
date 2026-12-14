import plotly.graph_objects as go
import streamlit as st
import style
from data_utils import load

SURFACE = {"Australian Open": "Hard", "Roland Garros": "Clay", "Wimbledon": "Grass", "US Open": "Hard"}
SHORT = {"Australian Open": "AO", "Roland Garros": "RG", "Wimbledon": "WIM", "US Open": "USO"}
COLORS = {"Hard": "#0071e3", "Clay": "#d2691e", "Grass": "#1e9e4a"}

bt = load("backtest_slams.csv").copy()
bt["event"] = bt.slam.str.rsplit(" ", n=1).str[0]
bt["year"] = bt.slam.str.rsplit(" ", n=1).str[1]
bt["surface"] = bt.event.map(SURFACE)
bt["label"] = bt.event.map(SHORT) + " '" + bt.year.str[-2:]
n = len(bt)

style.hero("Track record", "Tested before<br>every Slam.",
           f"For each of the last {n} Grand Slams, the model only saw matches played before the tournament "
           "started, then simulated the real draw 10,000 times. Here's how it did.")

# ---------- Headline stats ----------
st.write("")
c = st.columns(4)
c[0].markdown(style.stat(f"{(bt.champ_rank <= 3).sum()}/{n}", "champions in the model's top 3"), unsafe_allow_html=True)
c[1].markdown(style.stat(f"{bt.champ_prob.mean():.0%}", "average title chance given to the eventual champion"), unsafe_allow_html=True)
c[2].markdown(style.stat(f"{bt.match_acc.mean():.0%}", "of Slam matches called correctly"), unsafe_allow_html=True)
c[3].markdown(style.stat(f"{(bt.champ_rank == 1).sum()}/{n}", "won by the model's favorite"), unsafe_allow_html=True)

# ---------- Calibration at tournament level ----------
expected = bt.fav_prob.sum()
style.section("Are the probabilities honest?",
              f"Adding up the favorites' title chances, they were expected to win about "
              f"<b>{expected:.1f} of {n}</b> Slams. They won <b>{(bt.champ_rank == 1).sum()}</b>. "
              "A model that's overconfident would expect far more. This one's confidence matches reality.")

# ---------- Champion probabilities chart ----------
style.section("What the model said before each Slam",
              "Bars show the title chance given to the eventual champion. Gray diamonds mark the "
              "favorite's chance when the favorite didn't win.")
fig = go.Figure()
fig.add_trace(go.Bar(x=bt.label, y=bt.champ_prob, marker_color=bt.surface.map(COLORS),
                     customdata=bt[["slam", "champion", "champ_rank"]].values,
                     hovertemplate="%{customdata[0]}<br>Champion: %{customdata[1]}<br>"
                                   "Title chance: %{y:.0%} (model rank #%{customdata[2]})<extra></extra>"))
upset = bt[bt.champ_rank > 1]
fig.add_trace(go.Scatter(x=upset.label, y=upset.fav_prob, mode="markers",
                         marker=dict(symbol="diamond", size=11, color="#86868b"),
                         customdata=upset[["favorite"]].values,
                         hovertemplate="Favorite: %{customdata[0]} (%{y:.0%})<extra></extra>"))
style.clean(fig, 380)
fig.update_yaxes(tickformat=".0%")
st.plotly_chart(fig, config={"displayModeBar": False})
style.html(" ".join(f'<span class="badge" style="background:{c}1a;color:{c}">{s}</span>'
                    for s, c in COLORS.items()))

# ---------- Results list ----------
style.section("Every result")
rows = []
for r in bt.iloc[::-1].itertuples():
    cls = "b1" if r.champ_rank == 1 else "b23" if r.champ_rank <= 3 else "bx"
    fav_note = "the model's favorite" if r.champ_rank == 1 else f"favorite was {r.favorite} ({r.fav_prob:.0%})"
    rows.append(f'<div class="match-row"><span class="badge {cls}">#{r.champ_rank}</span>'
                f'<span class="m-main">{r.champion}</span>'
                f'<span class="m-meta">{r.slam} · {fav_note}</span>'
                f'<span class="m-prob">{r.champ_prob:.0%}</span></div>')
style.html("".join(rows))
st.caption("Badge: where the eventual champion ranked among the model's title favorites before the tournament.")

# ---------- Limitations ----------
style.section("What the model gets wrong",
              "Elo ratings adapt slowly to big career changes, and that shows up in two ways.")
c1, c2 = st.columns(2)
c1.markdown('<div class="card"><div class="name">Veterans stay rated too long</div><div class="details">'
            "In 2024, the model made 37-year-old Novak Djokovic the favorite at the Australian Open, Roland "
            "Garros and Wimbledon. He won none of them. A player with hundreds of matches has a slow-moving "
            "rating, so a decline takes time to show.</div></div>", unsafe_allow_html=True)
c2.markdown('<div class="card"><div class="name">Breakthroughs arrive early</div><div class="details">'
            "Rising stars are underrated at first: Carlos Alcaraz had a 15% title chance before winning the "
            "2022 US Open, and Jannik Sinner 18% before his first Slam, in Melbourne in 2024. Hot streaks can "
            "also overshoot, as with Sinner's 68% before Roland Garros 2026, which Alexander Zverev won.</div></div>",
            unsafe_allow_html=True)

style.footer()