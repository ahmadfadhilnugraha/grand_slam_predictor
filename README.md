# 🎾 Courtcast: Grand Slam predictions

**Live app:** <your-link>

Courtcast predicts who will win tennis's biggest tournaments. It rates every men's professional player since 1990, predicts any match from strength, head-to-head record and current condition, then simulates the full 128-player draw 10,000 times to estimate each player's title chances.

## How well does it work?

Tested before each of the last 20 Grand Slams (2022–2026), using only matches played before each tournament began:

- **The eventual champion was in the model's top 3 in 19 of 20 Slams.**
- The champion received an average **25% title chance** beforehand, against under 1% for a random pick among 128 players.
- **Tournament-level calibration:** the favorites' title chances added up to about 7.2 expected wins; they won 6. The model's confidence matches reality.
- **72% of Grand Slam matches** called correctly.

## How it works

1. **Strength scores (Elo):** an overall and a surface-specific rating for every player, updated after each of ~118,000 tour-level matches since 1990.
2. **Match model:** logistic regression on 18 differences between the two players: strength (overall and surface), ranking, age, a best-of-5 interaction, head-to-head (overall, surface, last 3 years, smoothed for small samples) and current condition (form, 90-day win rate, matches and minutes played, days since last match, recent retirements and walkovers).
3. **Calibration:** temperature scaling (slope 0.887) to correct slight overconfidence, which matters because title odds multiply seven match probabilities together.
4. **Tournament simulation:** the real draw is played out 10,000 times with vectorized NumPy.

## Key findings

- **Surface strength is the strongest single predictor**, about twice as influential as overall strength.
- **Head-to-head and condition add only a little beyond Elo** (validation log loss 0.6130 → 0.6124), because Elo already absorbs most of their signal. Fatigue, rust and injury signs all point the expected way, with modest effects.
- **`matches30` is a hidden form signal:** players only keep playing if they keep winning, so recent match count reflects deep tournament runs (a selection effect).

## Honest evaluation

- **No leakage:** every feature uses only matches completed before the match being predicted; walkovers change no ratings.
- **Time-based splits:** train 2000–2021, validation 2022–2023 (all model decisions), test 2024–2026 (used once). Test: 65.1% accuracy (vs. 64.0% for "higher rank wins"), 71.4% at Slams, calibrated log loss 0.614.
- **The Slam backtest** uses a model trained only on data before 2022.

## Limitations

- **Elo adapts slowly to career changes.** The model made 37-year-old Djokovic the favorite at three Slams in 2024 (he won none) and underrated Alcaraz and Sinner before their breakthroughs. A minimum K-factor or recency weighting is the next experiment.
- Fatigue differences cancel out in the simulation, because match length isn't simulated.
- Players returning from long injuries keep a frozen rating.

## The dashboard

- **Home:** the Australian Open favorites, in plain language.
- **Face-off:** any two players compared side by side, with a win probability and a breakdown of why.
- **Players:** profiles for 950+ players, with Wikipedia bios, career charts and clickable rivals.
- **Time machine:** an animated race of the top 10 since 1995, plus career arcs by strength or ATP rank, by year or by age.
- **Track record:** the 20-Slam backtest, with champion photos.

## Run it yourself

1. Download the TennisMyLife data into `data/raw/tml/` (`python src/download_tml.py`)
2. `python src/build_features.py` → `python src/snapshot.py 2027-01-17 Hard` → `python src/backtest.py` → `python src/export_app_data.py`
3. `streamlit run app/streamlit_app.py`

## Data and credits

Match data from the [TennisMyLife (TML) database](https://stats.tennismylife.org), inspired by Jeff Sackmann's tennis datasets, used for non-commercial educational purposes. The raw data is not redistributed in this repo; the app contains only derived aggregates. Player bios and photos from Wikipedia.

**Author:** Ahmad Fadhil Nugraha · [LinkedIn](https://www.linkedin.com/in/ahmadfadhilnugraha/)