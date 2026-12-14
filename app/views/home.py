import datetime as dt
import streamlit as st
import style
from data_utils import current_tour, load
from wiki import photo_url

TOUR = current_tour().upper()
AO_START = dt.date(2027, 1, 17)
MIN_MATCHES = 10   # favorites must have played this many tour-level matches in the latest season
# From the official entry lists (published December 2026). Add any later withdrawals here.
NOT_ENTERED = {"ATP": {"Jannik Sinner": "knee surgery"},
               "WTA": {"Madison Keys": "not on the entry list"}}[TOUR]
ABSENT_NOTE = {"ATP": "the only top-100 man missing from the official entry list",
               "WTA": "one of three top-100 women missing from the official entry list"}[TOUR]
EVENT = {"ATP": "Men's singles", "WTA": "Women's singles"}[TOUR]

players = load("players")
yearly = load("yearly")
backtest = load("backtest_slams.csv")
this_year = int(yearly.year.max())
season = yearly[yearly.year == this_year].set_index("id").matches
players["season_matches"] = players.id.map(season).fillna(0)
days = (AO_START - dt.date.today()).days

style.hero(f"Australian Open 2027 · {EVENT} · 17–31 January",
           'Who will win the<br><span class="grad">Australian Open?</span>',
           "We studied every professional match since 1990 to score each player's strength, "
           "then used it to predict how the tournament could unfold.",
           chips=[f"{days} days to go", "128 players", "Melbourne, Australia"])

# ---------- The favorites: entered, and active this season ----------
style.section("The favorites",
              "Ranked by strength score on hard courts, the surface used in Melbourne. A higher score means "
              "a stronger player, and the bar compares each player with the top favorite. "
              f"Only players with at least {MIN_MATCHES} tour-level matches in {this_year} are included.")
field = (players[players.active & (players.season_matches >= MIN_MATCHES) & ~players.name.isin(NOT_ENTERED)]
         .sort_values("elo_hard", ascending=False).head(7).reset_index(drop=True))
best, floor = field.elo_hard.iloc[0], 1800


def strength_bar(score):
    return max(0.0, min(1.0, (score - floor) / (best - floor)))


tiles = []
for i, p in field.iterrows():
    size = "big" if i == 0 else "wide" if i <= 2 else ""
    facts = f"{p.slam_titles} Grand Slam titles · wins {p.win_rate_hard:.0%} of matches on hard courts" if size else ""
    tiles.append(style.tile(size, f"Favorite No. {i + 1}", p["name"], f"{p.elo_hard:,.0f}", "Strength score",
                            facts, ioc=p.ioc, photo=photo_url(p["name"]) if size else None,
                            meter=strength_bar(p.elo_hard)))
absent = " ".join(f"Not in the field: <b>{n}</b> ({why}), {ABSENT_NOTE}." for n, why in NOT_ENTERED.items())
style.bento(tiles, note=absent)

# ---------- Does it work? ----------
top3 = (backtest.champ_rank <= 3).sum()
style.band("Does it actually work?", [
    (f"{top3} of {len(backtest)}", "In the last 20 Grand Slams, the eventual winner was in our top 3 before the tournament began."),
    (f"{backtest.match_acc.mean() * 10:.0f} in 10", "Grand Slam matches where the player we favored went on to win."),
    (f"{players.matches.sum() // 2 // 1000}k+", "professional matches studied, going back to 1990."),
])

# ---------- How it works ----------
style.section("How it works", "No tennis expertise needed. Three simple steps:")
steps = [("1", "Score every player",
          "Every win and loss since 1990 updates a player's strength score. Beating a top player earns "
          "far more than beating a newcomer."),
         ("2", "Predict each match",
          "For any two players, we compare their strength scores, their past meetings and how fit and "
          "in-form they are right now."),
         ("3", "Play it out 10,000 times",
          "We play the whole tournament on a computer 10,000 times. A player who wins 2,500 of them "
          "has a 25% chance of lifting the trophy.")]
cols = st.columns(3)
for col, (num, title, text) in zip(cols, steps):
    col.markdown(f'<div class="card"><div class="rank">Step {num}</div><div class="name">{title}</div>'
                 f'<div class="details">{text}</div></div>', unsafe_allow_html=True)

# ---------- FAQ ----------
style.section("Good questions")
with st.expander("What is a strength score?"):
    st.write("It's a rating that goes up when a player wins and down when they lose. How much it moves "
             "depends on the opponent: beating the world No. 1 is worth much more than beating someone "
             "ranked 300th. Chess has used the same idea, called an Elo rating, for decades.")
with st.expander(f"Why is it different from the official {TOUR} ranking?"):
    st.write(f"The {TOUR} ranking counts points from the last 12 months, which can drop sharply when a "
             "player is injured. The strength score measures how good a player actually is, based on "
             "who they've beaten, and we keep a separate score for each surface.")
with st.expander("If a player is the favorite, why might they still lose?"):
    st.write("Because winning a Grand Slam means winning seven matches in a row. Even a player with a "
             "strong chance in every single match can stumble once, and one bad day ends the tournament.")
with st.expander("When will you predict the actual winner?"):
    st.write("The official draw, showing who plays whom, is published a few days before the tournament. "
             "Once it's out, we'll simulate the real draw and show every player's chance of winning the title.")

# ---------- Explore ----------
style.section("Explore")
links = [("views/faceoff.py", "Face-off", ":material/sports_tennis:", "Pick any two players and see who's likely to win."),
         ("views/players.py", "Players", ":material/person:", f"Career stats, bios and rivals for {len(players):,} players."),
         ("views/time_machine.py", "Time machine", ":material/history:", "Watch 30 years of the world's best rise and fall."),
         ("views/track_record.py", "Track record", ":material/verified:", "How our predictions did at past Grand Slams.")]
cols = st.columns(4)
for col, (page, label, icon, desc) in zip(cols, links):
    with col:
        st.page_link(page, label=label, icon=icon)
        st.caption(desc)

style.footer()