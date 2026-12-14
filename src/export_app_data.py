import os, shutil, sys
import pandas as pd
import build_features as bf

TOUR = (sys.argv[1] if len(sys.argv) > 1 else "atp").lower()
OUT = f"app/data/{TOUR}"
ACTIVE_SINCE = "2026-01-01"
MIN_MATCHES = 30
SURFACES = ["Hard", "Clay", "Grass"]
LEGENDS = {"atp": ["Novak Djokovic", "Rafael Nadal", "Roger Federer"],
           "wta": ["Serena Williams", "Venus Williams", "Justine Henin"]}


def main():
    bf.configure(TOUR)
    m = bf.load_matches()

    # Replay history to get final ratings and an Elo history for every player
    elo_rows = []
    for r in m.itertuples(index=False):
        bf.update(r.winner_id, r.loser_id, r.tourney_date, r.surface, r.tourney_id,
                  bf.match_load(r), r.walkover, r.retired)
        if not r.walkover:
            elo_rows.append((r.tourney_date, r.winner_id, bf.elo[r.winner_id]))
            elo_rows.append((r.tourney_date, r.loser_id, bf.elo[r.loser_id]))

    # One row per player per match
    played = m[~m.walkover]
    def side(me, op, won):
        return played.assign(id=played[f"{me}_id"], name=played[f"{me}_name"],
                             ioc=played[f"{me}_ioc"], hand=played[f"{me}_hand"],
                             ht=played[f"{me}_ht"], age=played[f"{me}_age"], rank=played[f"{me}_rank"],
                             opp_id=played[f"{op}_id"], opp_name=played[f"{op}_name"], won=won)
    long = pd.concat([side("winner", "loser", 1), side("loser", "winner", 0)], ignore_index=True)
    long = long.sort_values(["tourney_date", "round_order"])
    counts = long.groupby("id").size()
    long = long[long.id.isin(counts[counts >= MIN_MATCHES].index)]

    # Player summary table
    g, last = long.groupby("id"), long.groupby("id").last()
    players = pd.DataFrame({
        "name": last["name"], "ioc": last["ioc"], "hand": last["hand"], "height": last["ht"],
        "last_rank": last["rank"], "last_match": g.tourney_date.max(),
        "first_year": g.tourney_date.min().dt.year, "matches": g.size(), "wins": g.won.sum(),
    })
    players["age"] = last["age"] + (pd.Timestamp.today() - players.last_match).dt.days / 365.25
    players["win_rate"] = players.wins / players.matches
    for s in SURFACES:
        by_surface = long[long.surface == s].groupby("id").won
        players[f"win_rate_{s.lower()}"] = by_surface.mean()
        players[f"matches_{s.lower()}"] = by_surface.size()
    finals_won = long[(long["round"] == "F") & (long.won == 1) & ~long.team_event]
    players["titles"] = finals_won.groupby("id").size().reindex(players.index, fill_value=0)
    players["slam_titles"] = (finals_won[finals_won.tourney_level == "G"].groupby("id").size()
                              .reindex(players.index, fill_value=0))
    players["elo"] = [bf.elo[p] for p in players.index]
    for s in SURFACES:
        players[f"elo_{s.lower()}"] = [bf.selo[(p, s)] for p in players.index]
    players["active"] = players.last_match >= ACTIVE_SINCE

    # Elo history (monthly) and career peak
    eh = pd.DataFrame(elo_rows, columns=["date", "id", "elo"])
    eh = eh[eh.id.isin(players.index)]
    eh["month"] = eh.date.dt.to_period("M").dt.to_timestamp()
    elo_monthly = eh.groupby(["id", "month"]).elo.last().reset_index()
    rank_monthly = (long.dropna(subset=["rank"])
                .assign(month=lambda d: d.tourney_date.dt.to_period("M").dt.to_timestamp())
                .groupby(["id", "month"])["rank"].last().reset_index())
    peak = eh.loc[eh.groupby("id").elo.idxmax()].set_index("id")
    players["peak_elo"], players["peak_date"] = peak.elo, peak.date

    # Win rate by year, recent matches (active players), biggest rivals
    yearly = (long.assign(year=long.tourney_date.dt.year).groupby(["id", "year"])
              .agg(matches=("won", "size"), wins=("won", "sum")).reset_index())
    recent = (long[long.id.isin(players.index[players.active])].groupby("id").tail(10)
              [["id", "tourney_date", "tourney_name", "surface", "round", "opp_id", "opp_name", "won", "score"]])
    rivals = (long.groupby(["id", "opp_id"])
              .agg(opp_name=("opp_name", "last"), played=("won", "size"), wins=("won", "sum"))
              .reset_index().sort_values("played", ascending=False).groupby("id").head(8))

    active_ids = set(players.index[players.active])
    pairs = long[long.id.isin(active_ids) & long.opp_id.isin(active_ids)]
    recent_cut = long.tourney_date.max() - pd.Timedelta(days=1095)
    h2h_full = (pairs.assign(won_3y=pairs.won & (pairs.tourney_date >= recent_cut))
                .groupby(["id", "opp_id", "surface"])
                .agg(played=("won", "size"), wins=("won", "sum"), wins_3y=("won_3y", "sum"))
                .reset_index())
    

    os.makedirs(OUT, exist_ok=True)
    players.reset_index().to_parquet(f"{OUT}/players.parquet", index=False)
    elo_monthly.to_parquet(f"{OUT}/elo_monthly.parquet", index=False)
    h2h_full.to_parquet(f"{OUT}/h2h_full.parquet", index=False)
    rank_monthly.to_parquet(f"{OUT}/rank_monthly.parquet", index=False)
    yearly.to_parquet(f"{OUT}/yearly.parquet", index=False)
    recent.to_parquet(f"{OUT}/recent.parquet", index=False)
    rivals.to_parquet(f"{OUT}/rivals.parquet", index=False)

    # Assets for the match predictor and the track-record page
    shutil.copy(f"models/{TOUR}/match_model.joblib", f"{OUT}/match_model.joblib")
    for kind in ["players", "h2h"]:
        shutil.copy(f"data/processed/{TOUR}/snapshot_20270117_{kind}.parquet", f"{OUT}/snapshot_{kind}.parquet")
    shutil.copy(f"reports/{TOUR}/backtest_slams.csv", f"{OUT}/backtest_slams.csv")

    print(f"{TOUR.upper()}: {len(players):,} players exported ({players.active.sum()} active since {ACTIVE_SINCE})\n")
    top = players[players.active].sort_values("elo", ascending=False).head(10)
    print(top[["name", "elo", "elo_hard", "titles", "slam_titles", "win_rate"]].round(2).to_string(index=False))
    legends = players[players.name.isin(LEGENDS[TOUR])]
    print("\n", legends[["name", "titles", "slam_titles", "win_rate", "peak_elo"]].round(2).to_string(index=False))


if __name__ == "__main__":
    main()