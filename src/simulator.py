from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import logit, expit

ROOT = Path(__file__).resolve().parent.parent
ROUNDS = ["R128", "R64", "R32", "R16", "QF", "SF", "F"]
STAGES = ["R2", "R3", "R4", "QF", "SF", "Final", "Champion"]
COND = ["form10", "winrate90", "elo_trend90", "matches14", "matches30",
        "minutes14", "minutes_tourney", "days_since_last", "withdrawals90"]


def reconstruct_draw(t):
    """Rebuild the 128-player bracket order from a tournament's actual results."""
    won = {(r.round, r.winner_id): r for r in t.itertuples()}

    def leaves(rnd, w, l):
        if rnd == 0:
            return [w, l]
        prev = ROUNDS[rnd - 1]
        a, b = won[(prev, w)], won[(prev, l)]
        return leaves(rnd - 1, a.winner_id, a.loser_id) + leaves(rnd - 1, b.winner_id, b.loser_id)

    final = t[t["round"] == "F"].iloc[0]
    return leaves(len(ROUNDS) - 1, final.winner_id, final.loser_id)


def load_snapshot(tag):
    players = pd.read_parquet(ROOT / f"data/processed/snapshot_{tag}_players.parquet").set_index("id")
    h2h = pd.read_parquet(ROOT / f"data/processed/snapshot_{tag}_h2h.parquet").set_index(["id", "opp"])
    return players, h2h


def entrant_table(draw_ids, players, entry):
    """Combine snapshot features with the official draw info (name, rank, points, optional age)."""
    t = players.reindex(draw_ids).copy()
    t.index.name = "id"
    t = t.fillna({"elo": 1500.0, "selo": 1500.0, "elo_trend90": 0.0, "matches14": 0,
                  "matches30": 0, "minutes14": 0, "withdrawals90": 0})
    e = entry.reindex(draw_ids)
    for col in ["name", "rank", "points"]:
        t[col] = e[col].values
    if "age" in e:
        t["age"] = np.where(e["age"].notna(), e["age"].values, t["age"].values)
    t["minutes_tourney"] = 0.0
    return t


def smooth(a, b):
    return (a + 1) / (a + b + 2) - 0.5


def prob_matrix(t, h2h, bundle, best_of=5, first_round=True):
    """P[i, j] = calibrated probability that player i beats player j."""
    n = len(t)
    i, j = [x.ravel() for x in np.meshgrid(np.arange(n), np.arange(n), indexing="ij")]
    A, B = t.iloc[i].reset_index(), t.iloc[j].reset_index()
    X = pd.DataFrame({
        "elo_diff": A.elo - B.elo,
        "selo_diff": A.selo - B.selo,
        "log_rank_diff": np.log(A["rank"]) - np.log(B["rank"]),
        "points_diff": A.points - B.points,
        "age_diff": A.age - B.age,
    })
    X["elo_diff_bo5"] = X.elo_diff * (best_of == 5)
    ab = h2h.reindex(list(zip(A.id, B.id)))
    ba = h2h.reindex(list(zip(B.id, A.id)))
    for col in ["h2h", "h2h_surface", "h2h_3y"]:
        X[col] = smooth(ab[col].fillna(0).values, ba[col].fillna(0).values)
    for f in COND:
        X[f + "_diff"] = A[f].values - B[f].values
    X["minutes_tourney_diff"] = 0.0
    if not first_round:
        X["days_since_last_diff"] = 0.0
    raw = bundle["model"].predict_proba(X[bundle["features"]])[:, 1]
    P = expit(logit(np.clip(raw, 1e-6, 1 - 1e-6)) * bundle["slope"]).reshape(n, n)
    P = (P + (1 - P.T)) / 2          # guarantee P[i, j] + P[j, i] = 1
    np.fill_diagonal(P, 0.5)
    return P


def simulate(P_first, P_later, n_sims=10_000, seed=0):
    """Play the bracket n_sims times; return each player's probability of reaching each stage."""
    rng = np.random.default_rng(seed)
    n = P_first.shape[0]
    alive = np.tile(np.arange(n), (n_sims, 1))
    reached = []
    for r in range(len(ROUNDS)):
        P = P_first if r == 0 else P_later
        a, b = alive[:, 0::2], alive[:, 1::2]
        alive = np.where(rng.random(a.shape) < P[a, b], a, b)
        reached.append(np.bincount(alive.ravel(), minlength=n) / n_sims)
    return np.array(reached).T   # shape (players, stages)