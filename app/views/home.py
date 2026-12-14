import datetime as dt
import streamlit as st
import style
from data_utils import load

AO_START = dt.date(2027, 1, 17)
WITHDRAWN = {"Jannik Sinner": "knee surgery"}

players = load("players")
backtest = load("backtest_slams.csv")
days = (AO_START - dt.date.today()).days

style.hero("Australian Open 2027 · Melbourne",
           "The title race<br>is wide open.",
           "Two-time champion Jannik Sinner is out after knee surgery. "
           f"Here's who the model rates strongest on hard courts, {days} days before the first ball.")
style.html("".join(f'<span class="pill">Not playing: {n} ({why})</span> ' for n, why in WITHDRAWN.items()))

style.section("The contenders", "Ranked by hard-court Elo, the strongest predictor in the model.")
top = (players[players.active & ~players.name.isin(WITHDRAWN)]
       .sort_values("elo_hard", ascending=False).head(6).reset_index(drop=True))
cols = st.columns(3)
for i, p in top.iterrows():
    details = (f"{p.slam_titles} Slam titles · {p.titles} titles · "
               f"{p.win_rate_hard:.0%} career win rate on hard courts")
    cols[i % 3].markdown(style.card(f"#{i + 1}", p["name"], p.ioc, f"{p.elo_hard:,.0f}",
                                    "Hard-court Elo", details), unsafe_allow_html=True)

style.section("A model with a track record", "Tested on every Grand Slam since 2022, before each one began.")
top3 = (backtest.champ_rank <= 3).sum()
c1, c2, c3 = st.columns(3)
c1.markdown(style.stat(f"{top3}/{len(backtest)}", "Slam champions ranked in the model's top 3"), unsafe_allow_html=True)
c2.markdown(style.stat(f"{backtest.match_acc.mean():.0%}", "of Slam matches called correctly"), unsafe_allow_html=True)
c3.markdown(style.stat(f"{players.matches.sum() // 2 // 1000}k+", "matches analyzed since 1990"), unsafe_allow_html=True)

style.section("How it works")
steps = [("01", "Rate every player", "Elo ratings for overall and surface-specific strength, updated after every match since 1990."),
         ("02", "Predict every match", "A calibrated model adds head-to-head records and current condition: form, fatigue and rust."),
         ("03", "Play the tournament", "The full 128-player draw is simulated 10,000 times to estimate each player's title chances.")]
cols = st.columns(3)
for col, (num, title, text) in zip(cols, steps):
    col.markdown(f'<div class="card"><div class="rank">{num}</div><div class="name">{title}</div>'
                 f'<div class="details">{text}</div></div>', unsafe_allow_html=True)

style.footer()