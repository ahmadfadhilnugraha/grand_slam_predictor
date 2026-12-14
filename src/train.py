import os, sys
import joblib
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, log_loss
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

COND_RAW = ["form10", "winrate90", "elo_trend90", "matches14", "matches30",
            "minutes14", "minutes_tourney", "days_since_last", "withdrawals90"]
BASE = ["elo_diff", "selo_diff", "log_rank_diff", "points_diff", "age_diff", "elo_diff_bo5"]
H2H = ["h2h", "h2h_surface", "h2h_3y"]
COND = [f + "_diff" for f in COND_RAW]
FEATURES = BASE + H2H + COND


def smooth_h2h(a, b):
    return (a + 1) / (a + b + 2) - 0.5


def build_X(df):
    X = pd.DataFrame(index=df.index)
    X["elo_diff"] = df.a_elo - df.b_elo
    X["selo_diff"] = df.a_selo - df.b_selo
    X["log_rank_diff"] = np.log(df.a_rank) - np.log(df.b_rank)
    X["points_diff"] = df.a_points - df.b_points
    X["age_diff"] = df.a_age - df.b_age
    X["best_of_5"] = (df.best_of == 5).astype(int)
    X["elo_diff_bo5"] = X.elo_diff * X.best_of_5
    X["h2h"] = smooth_h2h(df.a_h2h, df.b_h2h)
    X["h2h_surface"] = smooth_h2h(df.a_h2h_surface, df.b_h2h_surface)
    X["h2h_3y"] = smooth_h2h(df.a_h2h_3y, df.b_h2h_3y)
    for f in COND_RAW:
        X[f + "_diff"] = df["a_" + f] - df["b_" + f]
    return X


def logreg():
    return make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), LogisticRegression(max_iter=2000))


def main():
    tour = (sys.argv[1] if len(sys.argv) > 1 else "atp").lower()
    df = pd.read_parquet(f"data/processed/{tour}/features.parquet")
    df = df[~df.walkover & ~df.team_event & (df.tourney_date >= "2000-01-01")].copy()
    X, y, d = build_X(df), df.a_won, df.tourney_date
    train = d < "2022-01-01"
    val = (d >= "2022-01-01") & (d < "2024-01-01")
    test = d >= "2024-01-01"
    slam = df.tourney_level.eq("G").values
    print(f"{tour.upper()}: train {train.sum():,} | validation {val.sum():,} | test {test.sum():,}\n")

    def rank_baseline(mask):
        r = df[mask].dropna(subset=["a_rank", "b_rank"])
        return ((r.a_rank < r.b_rank) == r.a_won.astype(bool)).mean()

    def report(name, yv, p, s):
        print(f"  {name:26} log loss {log_loss(yv, p):.4f}   accuracy {accuracy_score(yv, p > 0.5):.1%}"
              f"   Slam accuracy {accuracy_score(yv[s], p[s] > 0.5):.1%}")

    # 1. Compare feature groups on validation
    print(f"Validation (2022-2023), baseline 'higher rank wins': {rank_baseline(val):.1%}")
    yv, sv = y[val].values, slam[val.values]
    candidates = [("Elo only", ["elo_diff"], logreg()), ("Base", BASE, logreg()),
                  ("Base + H2H", BASE + H2H, logreg()), ("Base + condition", BASE + COND, logreg()),
                  ("All (logistic)", FEATURES, logreg()),
                  ("All (gradient boosting)", FEATURES + ["best_of_5"],
                   HistGradientBoostingClassifier(learning_rate=0.05, max_iter=300, random_state=42))]
    for name, cols, mdl in candidates:
        mdl.fit(X.loc[train, cols], y[train])
        p = mdl.predict_proba(X.loc[val, cols])[:, 1]
        report(name, yv, p, sv)
        if name == "All (logistic)":
            model, p_val = mdl, p

    # 2. Calibration slope, fitted on validation
    lp = logit(np.clip(p_val, 1e-6, 1 - 1e-6)).reshape(-1, 1)
    cal = LogisticRegression().fit(lp, y[val])
    slope = float(cal.coef_[0][0])
    print(f"\nCalibration slope: {slope:.3f}   intercept: {cal.intercept_[0]:.3f}")

    # 3. One-time test evaluation
    raw = model.predict_proba(X.loc[test, FEATURES])[:, 1]
    calibrated = expit(logit(np.clip(raw, 1e-6, 1 - 1e-6)) * slope)
    print(f"\nTest (2024-2026), baseline 'higher rank wins': {rank_baseline(test):.1%}")
    yt, stt = y[test].values, slam[test.values]
    report("Raw", yt, raw, stt)
    report("Calibrated", yt, calibrated, stt)

    # 4. What drives the predictions
    coef = pd.Series(model[-1].coef_[0], index=FEATURES).sort_values()
    print("\nCoefficients (standardized):\n" + coef.round(3).to_string())

    # 5. Save the three models
    os.makedirs(f"models/{tour}", exist_ok=True)
    joblib.dump({"model": model, "features": FEATURES, "slope": slope}, f"models/{tour}/match_model_pre2022.joblib")
    for mask, fname in [(d < "2026-01-01", "match_model_pre2026.joblib"), (d.notna(), "match_model.joblib")]:
        m = logreg().fit(X.loc[mask, FEATURES], y[mask])
        joblib.dump({"model": m, "features": FEATURES, "slope": slope}, f"models/{tour}/{fname}")
    print(f"\nSaved models to models/{tour}/")


if __name__ == "__main__":
    main()