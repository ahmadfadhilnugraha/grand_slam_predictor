import glob, os, re
from collections import defaultdict, deque
import numpy as np
import pandas as pd

RAW_DIR = "data/raw/tml"
OUT_PATH = "data/processed/features.parquet"
ROUND_ORDER = {"R128": 1, "R64": 2, "R32": 3, "R16": 4, "RR": 4, "QF": 5, "SF": 6,
               "BR": 6, "3rd/4th": 6, "F": 7}
EXCLUDED_EVENTS = r"Laver Cup|Next Gen"   # exhibition / non-standard scoring
TEAM_EVENTS = r"Davis Cup|World Team Cup|World Team Championship|United Cup|ATP Cup"


def load_matches():
    files = sorted(f for f in glob.glob(f"{RAW_DIR}/*.csv")
                   if re.fullmatch(r"\d{4}\.csv", os.path.basename(f))
                   and int(os.path.basename(f)[:4]) >= 1990)
    m = pd.concat([pd.read_csv(f, low_memory=False) for f in files], ignore_index=True)
    m = m.dropna(subset=["winner_id", "loser_id"])
    m = m[~m.tourney_name.str.contains(EXCLUDED_EVENTS, case=False, na=False)].copy()
    for col in ["winner_id", "loser_id", "tourney_id", "tourney_level"]:
        m[col] = m[col].astype(str)
    m["tourney_date"] = pd.to_datetime(m.tourney_date.astype(str), format="%Y%m%d")
    m["surface"] = m.surface.fillna("Unknown")
    m["round_order"] = m["round"].map(ROUND_ORDER).fillna(0)
    score = m.score.astype(str)
    m["walkover"] = score.str.contains("W/O", case=False)
    m["retired"] = score.str.contains("RET", case=False)
    m["team_event"] = (m.tourney_level == "D") | m.tourney_name.str.contains(
        TEAM_EVENTS, case=False, na=False)
    return m.sort_values(["tourney_date", "tourney_id", "round_order", "match_num"]).reset_index(drop=True)


# ---------- Running state for every player ----------
def k_factor(n):
    return 250 / (n + 5) ** 0.4

def expected(a, b):
    return 1 / (1 + 10 ** ((b - a) / 400))

elo, elo_n = defaultdict(lambda: 1500.0), defaultdict(int)
selo, selo_n = defaultdict(lambda: 1500.0), defaultdict(int)   # keyed by (player, surface)
last10 = defaultdict(lambda: deque(maxlen=10))                 # last 10 results (1/0)
recent = defaultdict(deque)        # (date, won, minutes) in the last 90 days
elo_hist = defaultdict(deque)      # (date, elo) in the last 90 days
withdrawals = defaultdict(deque)   # (date,) of retirements / walkovers in the last 90 days
last_played = {}
tourney_minutes = {}               # player -> (tourney_id, minutes played so far)
h2h_hist = defaultdict(list)       # (id1, id2) -> [(date, surface, winner_id)]


def prune(q, d, days=90):
    while q and (d - q[0][0]).days > days:
        q.popleft()


def player_state(p, d, s, t):
    for q in (recent[p], elo_hist[p], withdrawals[p]):
        prune(q, d)
    rec, n90 = recent[p], len(recent[p])
    tid, tmin = tourney_minutes.get(p, (None, 0))
    return {
        "elo": elo[p], "selo": selo[(p, s)], "elo_n": elo_n[p], "selo_n": selo_n[(p, s)],
        "form10": np.mean(last10[p]) if last10[p] else np.nan,
        "matches90": n90,
        "winrate90": sum(x[1] for x in rec) / n90 if n90 else np.nan,
        "elo_trend90": elo[p] - elo_hist[p][0][1] if elo_hist[p] else 0.0,
        "matches14": sum((d - x[0]).days <= 14 for x in rec),
        "matches30": sum((d - x[0]).days <= 30 for x in rec),
        "minutes14": sum(x[2] for x in rec if (d - x[0]).days <= 14),
        "minutes_tourney": tmin if tid == t else 0,
        "days_since_last": (d - last_played[p]).days if p in last_played else np.nan,
        "withdrawals90": len(withdrawals[p]),
    }


def h2h_wins(p, o, d, s):
    won = [g for g in h2h_hist[tuple(sorted((p, o)))] if g[2] == p]
    return {"h2h": len(won),
            "h2h_surface": sum(g[1] == s for g in won),
            "h2h_3y": sum((d - g[0]).days <= 1095 for g in won)}


def update(w, l, d, s, t, minutes, walkover, retired):
    if walkover or retired:
        withdrawals[l].append((d,))
    if walkover:
        return   # no tennis played: no Elo, form or fatigue change
    p = expected(elo[w], elo[l])
    for player, won in ((w, 1), (l, 0)):
        elo_hist[player].append((d, elo[player]))
        last10[player].append(won)
        recent[player].append((d, won, minutes))
        last_played[player] = d
        tid, tmin = tourney_minutes.get(player, (None, 0))
        tourney_minutes[player] = (t, (tmin if tid == t else 0) + minutes)
    kw, kl = k_factor(elo_n[w]), k_factor(elo_n[l])
    elo[w] += kw * (1 - p)
    elo[l] -= kl * (1 - p)
    elo_n[w] += 1; elo_n[l] += 1
    ps = expected(selo[(w, s)], selo[(l, s)])
    kws, kls = k_factor(selo_n[(w, s)]), k_factor(selo_n[(l, s)])
    selo[(w, s)] += kws * (1 - ps)
    selo[(l, s)] -= kls * (1 - ps)
    selo_n[(w, s)] += 1; selo_n[(l, s)] += 1
    h2h_hist[tuple(sorted((w, l)))].append((d, s, w))


def main():
    m = load_matches()
    print(f"{len(m):,} matches loaded")

    records = []
    for r in m.itertuples(index=False):
        w, l, d, s, t = r.winner_id, r.loser_id, r.tourney_date, r.surface, r.tourney_id
        rec = {"tourney_date": d, "tourney_id": t, "tourney_name": r.tourney_name,
               "tourney_level": r.tourney_level, "surface": s, "round": r.round,
               "best_of": r.best_of, "walkover": r.walkover, "team_event": r.team_event,
               "w_id": w, "l_id": l, "w_name": r.winner_name, "l_name": r.loser_name,
               "w_rank": r.winner_rank, "l_rank": r.loser_rank,
               "w_points": r.winner_rank_points, "l_points": r.loser_rank_points,
               "w_age": r.winner_age, "l_age": r.loser_age}
        # Features are recorded BEFORE the state is updated with this match's result
        for prefix, p, o in (("w_", w, l), ("l_", l, w)):
            rec.update({prefix + k: v for k, v in player_state(p, d, s, t).items()})
            rec.update({prefix + k: v for k, v in h2h_wins(p, o, d, s).items()})
        records.append(rec)
        minutes = 0 if pd.isna(r.minutes) else r.minutes
        update(w, l, d, s, t, minutes, r.walkover, r.retired)

    # Randomly assign who is player A and player B
    df = pd.DataFrame(records)
    swap = np.random.default_rng(42).random(len(df)) < 0.5
    w_cols = [c for c in df.columns if c.startswith("w_")]
    out = df.drop(columns=w_cols + ["l_" + c[2:] for c in w_cols])
    ab = {}
    for c in w_cols:
        base = c[2:]
        ab["a_" + base] = np.where(swap, df["l_" + base], df[c])
        ab["b_" + base] = np.where(swap, df[c], df["l_" + base])
    out = pd.concat([out, pd.DataFrame(ab)], axis=1)
    out["a_won"] = (~swap).astype(int)

    os.makedirs("data/processed", exist_ok=True)
    out.to_parquet(OUT_PATH, index=False)
    usable = out[~out.walkover & ~out.team_event]
    print(f"Saved {len(out):,} rows ({len(usable):,} usable for training). "
          f"Player A won {out.a_won.mean():.1%}")

    final = out[(out.tourney_name == "US Open") & (out["round"] == "F")].tail(1)
    cols = ["a_name", "b_name", "a_elo", "b_elo", "a_h2h", "b_h2h", "a_form10", "b_form10",
            "a_minutes_tourney", "b_minutes_tourney", "a_won"]
    print(final[cols].T)


if __name__ == "__main__":
    main()