import os, sys
import joblib
import numpy as np
import pandas as pd
import build_features as bf
import simulator as sim


def entry_info(t):
    r1 = t[t["round"] == "R128"]
    cols = ["id", "name", "rank", "points", "age"]
    return pd.concat([
        r1[["winner_id", "winner_name", "winner_rank", "winner_rank_points", "winner_age"]].set_axis(cols, axis=1),
        r1[["loser_id", "loser_name", "loser_rank", "loser_rank_points", "loser_age"]].set_axis(cols, axis=1),
    ]).set_index("id")


def main():
    tour = (sys.argv[1] if len(sys.argv) > 1 else "atp").lower()
    bf.configure(tour)
    bundle = joblib.load(f"models/{tour}/match_model_pre2022.joblib")
    m = bf.load_matches()
    slams = (m[(m.tourney_level == "G") & (m.tourney_date >= "2022-01-01")]
             .groupby("tourney_id")
             .agg(name=("tourney_name", "first"), start=("tourney_date", "min"), surface=("surface", "first"))
             .sort_values("start"))
    queue, snaps = list(slams.itertuples()), {}

    # One pass through history, capturing each Slam's entrants just before it starts
    for r in m.itertuples(index=False):
        while queue and r.tourney_date >= queue[0].start:
            s = queue.pop(0)
            t = m[m.tourney_id == s.Index]
            entry = entry_info(t)
            ids = list(entry.index)
            players = pd.DataFrame([{**bf.player_state(p, s.start, s.surface, "SNAP"), "id": p}
                                    for p in ids]).set_index("id")
            players["age"] = np.nan
            h2h = pd.DataFrame([{"id": p, "opp": o, **bf.h2h_wins(p, o, s.start, s.surface)}
                                for p in ids for o in ids if p != o]).set_index(["id", "opp"])
            snaps[s.Index] = (s, t, entry, players, h2h)
        bf.update(r.winner_id, r.loser_id, r.tourney_date, r.surface, r.tourney_id,
                  bf.match_load(r), r.walkover, r.retired)

    best_of = 5 if tour == "atp" else 3
    rows = []
    for s, t, entry, players, h2h in snaps.values():
        label = f"{s.name} {s.start.year}"
        if len(t) != 127:
            print(f"Skipping {label}: {len(t)} matches")
            continue
        draw = sim.reconstruct_draw(t)
        tab = sim.entrant_table(draw, players, entry)
        P1 = sim.prob_matrix(tab, h2h, bundle, best_of=best_of, first_round=True)
        P2 = sim.prob_matrix(tab, h2h, bundle, best_of=best_of, first_round=False)
        res = pd.DataFrame(sim.simulate(P1, P2), index=tab.index, columns=sim.STAGES)

        champ = t[t["round"] == "F"].iloc[0].winner_id
        pos = {pid: k for k, pid in enumerate(tab.index)}
        played = t[~t.walkover]
        pw = np.array([(P1 if r.round == "R128" else P2)[pos[r.winner_id], pos[r.loser_id]]
                       for r in played.itertuples()])
        rows.append({
            "slam": label, "champion": entry.loc[champ, "name"],
            "champ_prob": res.Champion[champ],
            "champ_rank": int(res.Champion.rank(ascending=False, method="min")[champ]),
            "favorite": entry.loc[res.Champion.idxmax(), "name"], "fav_prob": res.Champion.max(),
            "match_acc": (pw > 0.5).mean(), "match_logloss": -np.log(pw).mean(),
        })

    summary = pd.DataFrame(rows)
    print(summary.round(3).to_string(index=False))
    n = len(summary)
    print(f"\n{tour.upper()} champion was the model's favorite: {(summary.champ_rank == 1).sum()}/{n} "
          f"(expected {summary.fav_prob.sum():.1f})")
    print(f"Champion in the model's top 3: {(summary.champ_rank <= 3).sum()}/{n}")
    print(f"Average title probability given to the eventual champion: {summary.champ_prob.mean():.1%}")
    print(f"Average match accuracy {summary.match_acc.mean():.1%}, log loss {summary.match_logloss.mean():.3f}")
    os.makedirs(f"reports/{tour}", exist_ok=True)
    summary.to_csv(f"reports/{tour}/backtest_slams.csv", index=False)


if __name__ == "__main__":
    main()