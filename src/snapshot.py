import os, sys
import pandas as pd
import build_features as bf

cutoff = pd.Timestamp(sys.argv[1])
surface = sys.argv[2] if len(sys.argv) > 2 else "Hard"
tag = cutoff.strftime("%Y%m%d")

m = bf.load_matches()
past = m[m.tourney_date < cutoff]
for r in past.itertuples(index=False):
    minutes = 0 if pd.isna(r.minutes) else r.minutes
    bf.update(r.winner_id, r.loser_id, r.tourney_date, r.surface, r.tourney_id,
              minutes, r.walkover, r.retired)

cols = ["date", "id", "name", "rank", "points", "age"]
long = pd.concat([
    past[["tourney_date", "winner_id", "winner_name", "winner_rank", "winner_rank_points", "winner_age"]].set_axis(cols, axis=1),
    past[["tourney_date", "loser_id", "loser_name", "loser_rank", "loser_rank_points", "loser_age"]].set_axis(cols, axis=1),
]).sort_values("date")
latest = long.groupby("id").last()
active = latest[latest.date >= cutoff - pd.Timedelta(days=365)]

rows = []
for pid, info in active.iterrows():
    state = bf.player_state(pid, cutoff, surface, "SNAPSHOT")
    state.update({"id": pid, "name": info["name"], "rank": info["rank"], "points": info["points"],
                  "age": info["age"] + (cutoff - info["date"]).days / 365.25})
    rows.append(state)
players = pd.DataFrame(rows).sort_values("selo", ascending=False)

ids = set(active.index)
h2h_rows = []
for (p1, p2) in list(bf.h2h_hist.keys()):
    if p1 in ids and p2 in ids:
        for p, o in ((p1, p2), (p2, p1)):
            h2h_rows.append({"id": p, "opp": o, **bf.h2h_wins(p, o, cutoff, surface)})
h2h = pd.DataFrame(h2h_rows)

os.makedirs("data/processed", exist_ok=True)
players.to_parquet(f"data/processed/snapshot_{tag}_players.parquet", index=False)
h2h.to_parquet(f"data/processed/snapshot_{tag}_h2h.parquet", index=False)
print(f"Snapshot {cutoff.date()} on {surface}: {len(players)} active players, {len(h2h)} H2H records")
print(players[["name", "rank", "elo", "selo", "form10", "days_since_last", "age"]].head(10).round(1).to_string(index=False))