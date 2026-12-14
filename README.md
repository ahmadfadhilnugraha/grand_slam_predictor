# 🎾 Courtcast: Grand Slam predictions

**Live app:** https://courtcast.streamlit.app/
*(If the app is asleep, click "Yes, get this app back up" and wait about 30 seconds.)*

Courtcast predicts who will win tennis's biggest tournaments, for both the **men's (ATP)** and **women's (WTA)** tours. It rates every professional player since 1990, predicts any match from strength, head-to-head record and current condition, then simulates the full 128-player draw 10,000 times to estimate each player's title chances.

Use the **ATP | WTA** switch in the top-right corner to change tours. Each tour has its own color theme, blue for the men and pink for the women, and links can be shared directly, for example `?tour=wta`.

## How well does it work?

Tested before each of the last 20 Grand Slams (2022–2026), using only matches played before each tournament began:

| | ATP | WTA |
|---|---|---|
| Champion in the model's top 3 | **19 of 20** | **14 of 20** |
| Average title chance given to the eventual champion | 25.0% | 14.6% |
| Favorite won the title (expected from its probabilities) | 6 (7.2) | 7 (4.7) |
| Grand Slam matches called correctly | 72.0% | 70.2% |

A random pick among 128 players would give each one under 1%. The "expected" column is a tournament-level calibration check: adding up the favorites' title chances gives the number of titles the model *expected* them to win. For the men it's very close; for the women, favorites won slightly more often than expected (see Limitations).

## How it works

1. **Strength scores (Elo):** an overall and a surface-specific rating for every player, updated after each tour-level match since 1990 (about 118,000 ATP and 98,000 WTA matches).
2. **Match model:** logistic regression on 18 differences between the two players: strength (overall and surface), ranking, age, a best-of-5 interaction, head-to-head (overall, surface, last 3 years, smoothed for small samples) and current condition (form, 90-day win rate, recent matches and workload, days since last match, recent retirements and walkovers).
3. **Calibration:** temperature scaling corrects slight overconfidence (slope 0.887 for ATP, 0.922 for WTA). This matters because title odds multiply seven match probabilities together, so small errors compound.
4. **Tournament simulation:** the real draw is played out 10,000 times with vectorized NumPy.

## Key findings

**Both tours**
- **Head-to-head records add little or nothing beyond Elo**, because Elo already absorbs most of their signal. ATP validation log loss: 0.6130 → 0.6124 with H2H. WTA: 0.6168 → 0.6170 (slightly worse).
- **Recent match count is a hidden form signal:** players only keep playing if they keep winning, so many recent matches reflects deep tournament runs (a selection effect).

**The tours differ**
- **Surface matters more for men; overall strength matters more for women.** ATP coefficients: surface Elo 0.50 vs. overall 0.25. WTA: overall 0.48 vs. surface 0.31.
- **Current condition helps more for women** (WTA validation log loss 0.6168 → 0.6152), than for men (0.6130 → 0.6130).
- **For women, *how* you win matters.** Holding the number of recent matches fixed, needing more sets to win them predicts worse results (−0.18), while more matches predicts better ones (+0.22). Straight-set wins are a sign of strength; repeated three-setters are a warning sign.
- **An assumption that didn't hold:** I expected women's Grand Slam matches to be clearly harder to call because they're best of 3. In fact, Slam match accuracy is almost the same (70.8% vs. 71.4% on the test set). What's harder to predict for women is winning seven matches in a row.

## Honest evaluation

- **No leakage:** every feature uses only matches completed before the match being predicted; walkovers change no ratings.
- **Time-based splits:** train 2000–2021, validation 2022–2023 (all model decisions), test 2024–2026 (used once).
- **Test results:** ATP 65.1% accuracy (vs. 64.0% for "higher rank wins"), 71.4% at Slams, calibrated log loss 0.614. WTA 65.6% (vs. 63.4%), 70.8% at Slams, log loss 0.612.
- **The Slam backtest** uses models trained only on data before 2022.

## Limitations

- **Elo adapts slowly to career changes.** The ATP model made 37-year-old Djokovic the favorite at three Slams in 2024 (he won none) and underrated Alcaraz and Sinner before their breakthroughs.
- **Ratings freeze during long absences.** Serena Williams' single comeback match in 2026 left her 2022-era rating nearly intact. The app requires at least 10 tour-level matches in the latest season to count as a favorite; an inactivity decay is the planned model fix.
- **Grass is the hardest surface to call for women.** Three straight Wimbledon champions (2022–2024) were extreme long shots, since grass ratings rest on the shortest season.
- **Dominance may be underrated.** WTA favorites won 7 Slams against 4.7 expected, mostly during Iga Swiatek's peak. With 20 tournaments this may be chance.
- **Fatigue differences cancel out in the simulation,** because match length isn't simulated.
- **Rankings in player snapshots can be stale** for inactive players; draw-day simulations use the official entry rankings instead.

## Engineering notes

- **One pipeline, two tours.** Every script takes a tour argument (`atp` or `wta`). Each tour has its own file pattern, team events (Davis Cup vs. Billie Jean King Cup) and workload measure.
- **Workload: minutes for men, sets for women.** WTA match durations are missing before 2016, so women's fatigue features count sets, which can be read from every score.
- **A bug caught by a spot check:** WTA player IDs are numeric, and pandas read some ID columns as decimals (`320760.0`). Each player was silently split into a "winner" and a "loser" identity, which showed up as Aryna Sabalenka rated below a beginner before the 2026 US Open final. Normalizing the IDs fixed every women's rating.
- **Licensing:** the raw match data is not redistributed; the app ships only derived aggregates.

## The dashboard

- **Home:** the Australian Open favorites in plain language, filtered by the official entry list and recent activity.
- **Face-off:** any two players side by side, with head-to-head, a win probability and a breakdown of why.
- **Players:** profiles for every player with 30+ matches, with Wikipedia bios, career charts and clickable rivals.
- **Time machine:** an animated race of the top 10 since 1995, plus career arcs by strength or ranking, by year or by age.
- **Track record:** the 20-Slam backtest, with champion photos.

## Run it yourself

```bash
pip install -r requirements.txt
python src/download_tml.py
for tour in atp wta; do
  python src/build_features.py $tour
  python src/train.py $tour
  python src/snapshot.py $tour 2027-01-17 Hard
  python src/backtest.py $tour
  python src/export_app_data.py $tour
done
streamlit run app/streamlit_app.py
```

## Project structure

```
├── app/                      # Streamlit dashboard
│   ├── streamlit_app.py      # entry point, navigation, tour switch
│   ├── style.py              # design system and color themes
│   ├── views/                # Home, Face-off, Players, Time machine, Track record
│   ├── assets/               # logo and icon
│   └── data/atp, data/wta    # derived data per tour
├── src/                      # download, features, training, snapshots, backtest, export, simulator
├── notebooks/                # exploration
└── models/, reports/         # trained models and backtest results per tour
```

## Data and credits

Match data from the [TennisMyLife (TML) database](https://stats.tennismylife.org), inspired by Jeff Sackmann's tennis datasets, used for non-commercial educational purposes. Player bios and photos from Wikipedia.

**Author:** Ahmad Fadhil Nugraha · [LinkedIn](https://www.linkedin.com/in/ahmadfadhilnugraha/)