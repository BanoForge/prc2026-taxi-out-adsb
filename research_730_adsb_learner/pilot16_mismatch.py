"""Pilot 16 (PREREG_mismatch.md): the corrector fitted over the old base, served over the sequence-net base.
Needs the five held-out sequence nets from research_260/sequence_release_v47.py (validate stage, seeds 13 21 29 37 45).
Run from the repository root:  python3 -u -B research_730_adsb_learner/pilot16_mismatch.py
"""
import json
from pathlib import Path
import sys
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lightgbm as lgb
import numpy as np
import pandas as pd
from research_730_adsb_learner import pilot_screen as P
from research_730_adsb_learner import pilot5_screen as S
from research_300 import incremental as I
from research_300.heavy_lock import heavy_work

CACHE, ROOT = P.CACHE, P.ROOT
OUTPUT = ROOT / "research_730_adsb_learner/results/pilot16_mismatch.json"
VALIDATE = ROOT / ".cache/sequence_release_v47/validate"
SEQ_SEEDS = (13, 21, 29, 37, 45)
PRIMARY_W, SECONDARY_W = 0.25, 0.35
OLD_BASE_RMSE = 216.7734634758806
MATERIAL_HARM_S = 1.0


def load_components():
    rows = pd.read_parquet(VALIDATE / "ensemble_baseline.parquet")
    residuals = []
    for seed in SEQ_SEEDS:
        pred = pd.read_parquet(VALIDATE / f"validate_origin_{seed}_predictions.parquet").set_index("MVT_ID_mvt")
        assert set(pred.index) == set(rows.MVT_ID_mvt), f"seed {seed}: ids differ from the stored ensemble"
        residuals.append(pred.loc[rows.MVT_ID_mvt, "residual"].to_numpy(float))
    return rows, np.mean(residuals, axis=0)


def blend(rows, seq, w):
    ersatz, tree, gate, schedule = (rows[c].to_numpy(float) for c in ("ersatz_s", "non_neural_residual", "gate", "schedule"))
    return np.maximum((1 - gate) * (ersatz + (1 - w) * tree + w * seq) + gate * schedule, 300.)


def stage2_serve(table, fold, features, seed, p_train, p_serve, label):
    """Fit on the learning folds over residual y - p_train, apply to the held fold with column p1 = p_serve."""
    cache = CACHE / f"mismatch_{label}_s{seed}.npy"
    if cache.exists():
        return np.load(cache)
    pred = np.zeros(len(table))
    resid = table.y.to_numpy(float) - p_train
    for k in range(P.FOLDS):
        learn, held = table[fold != k].copy(), table[fold == k].copy()
        learn["p1"], held["p1"] = p_train[fold != k], p_serve[fold == k]
        cats = pd.unique(learn.ADEP_mvt.astype(str))
        learn["ADEP_mvt"] = pd.Categorical(learn.ADEP_mvt.astype(str), categories=cats)
        held["ADEP_mvt"] = pd.Categorical(held.ADEP_mvt.astype(str), categories=cats)
        with heavy_work(f"pilot 16 {label} seed {seed} fold {k}", log=P.log):
            model = lgb.LGBMRegressor(objective="l2", n_estimators=S.ROUNDS, learning_rate=.03, num_leaves=63, min_child_samples=100,
                                      subsample=.8, subsample_freq=1, colsample_bytree=.8, verbose=-1, n_jobs=8, random_state=seed)
            model.fit(learn[features], resid[fold != k])
            pred[fold == k] = np.maximum(p_serve[fold == k] + model.predict(held[features]), 300)
    np.save(cache, pred)
    P.log(f"{label} seed {seed}: RMSE {np.sqrt(np.mean((pred - table.y) ** 2)):.3f}")
    return pred


def main():
    table = pd.read_parquet(CACHE / "table_1_7_stand.parquet")
    rows, seq = load_components()
    assert np.array_equal(rows.MVT_ID_mvt.to_numpy(), table.MVT_ID_mvt.to_numpy()) and np.allclose(rows.y.to_numpy(), table.y.to_numpy())
    old = rows.baseline.to_numpy(float)
    y = table.y.to_numpy(float)
    replay = float(np.abs(blend(rows.assign(), rows.old_neural_residual.to_numpy(float), PRIMARY_W) - old).max())
    date = pd.to_datetime(table.MVT_TIME_UTC_mvt, utc=True).dt.strftime("%Y-%m-%d")
    fold = date.map(lambda d: zlib.crc32(d.encode()) % P.FOLDS).to_numpy()
    table["_day"] = table.ADEP_mvt.astype(str) + "|" + date
    airport = table.ADEP_mvt.astype(str).to_numpy()
    month = pd.to_datetime(table.MVT_TIME_UTC_mvt, utc=True).dt.month.to_numpy()
    rmse = lambda l: float(np.sqrt(np.mean(l)))
    report = {"prereg": "research_730_adsb_learner/PREREG_mismatch.md", "rows": int(len(y)),
              "old_base_replay_max_abs_s": replay, "old_base_rmse": rmse((old - y) ** 2), "arms": {}}
    for w in (PRIMARY_W, SECONDARY_W):
        new = blend(rows, seq, w)
        tag = f"w{int(round(w * 100))}"
        a = {s: stage2_serve(table, fold, S.STAGE2_BASE + S.AD18, s, old, new, f"{tag}_serve") for s in P.SEEDS}
        b = {s: stage2_serve(table, fold, S.STAGE2_BASE + S.AD18, s, new, new, f"{tag}_matched") for s in P.SEEDS}
        loss = lambda p: (p - y) ** 2
        base_l, a_l, b_l = loss(new), np.mean([loss(a[s]) for s in P.SEEDS], axis=0), np.mean([loss(b[s]) for s in P.SEEDS], axis=0)
        arm = {"weight": w, "new_base_rmse": rmse(base_l), "serve_A_rmse": rmse(a_l), "matched_B_rmse": rmse(b_l),
               "gain_A_vs_new_base_s": rmse(base_l) - rmse(a_l), "gain_B_vs_new_base_s": rmse(base_l) - rmse(b_l),
               "harm_A_minus_B_rmse_s": rmse(a_l) - rmse(b_l),
               "harm_mse_per_row_95": I.block_bootstrap(a_l - b_l, table._day.to_numpy()),
               "new_base_vs_old_base_s": report["old_base_rmse"] - rmse(base_l)}
        if w == PRIMARY_W:
            ctrl_l, per_seed = [], {}
            for s in P.SEEDS:
                cs = []
                for k in P.CONTROLS:
                    ctrl = P.permute_within(table, S.AD18, table._day, 11000 + k)
                    cs.append(loss(stage2_serve(ctrl, fold, S.STAGE2_BASE + S.AD18, s, old, new, f"{tag}_serve_control_{k}")))
                ctrl_l += cs
                per_seed[s] = float(np.mean([c.mean() for c in cs]) - loss(a[s]).mean())
            ctrl = np.mean(ctrl_l, axis=0)
            diff = ctrl - a_l
            arm.update(control_rmse=rmse(ctrl), gain_A_vs_control_s=rmse(ctrl) - rmse(a_l), per_seed_mse_gain=per_seed,
                       months={str(m): float(diff[month == m].mean()) for m in (1, 7)},
                       without_best_100=float(np.sort(diff)[:-100].mean()),
                       airport_day_bootstrap_95=I.block_bootstrap(diff, table._day.to_numpy()),
                       airports={x: {"rows": int((airport == x).sum()), "A_vs_new_base_mse": float((base_l - a_l)[airport == x].mean()),
                                     "B_vs_new_base_mse": float((base_l - b_l)[airport == x].mean())} for x in sorted(set(airport))})
            rules = {"G0_sequence_base_beats_old_base": arm["new_base_vs_old_base_s"] > 0,
                     "1_every_seed_beats_control": all(v > 0 for v in per_seed.values()),
                     "2_both_months_positive": all(v > 0 for v in arm["months"].values()),
                     "3_without_best_100_positive": arm["without_best_100"] > 0,
                     "4_airport_day_interval_above_zero": arm["airport_day_bootstrap_95"][0] > 0,
                     "5_gain_vs_control_at_least_0_3_s": arm["gain_A_vs_control_s"] >= 0.3,
                     "6_A_beats_new_base": arm["gain_A_vs_new_base_s"] > 0}
            arm["rules"], arm["verdict_A"] = rules, "pass" if all(rules.values()) else "fail"
            arm["mismatch"] = "material" if arm["harm_A_minus_B_rmse_s"] > MATERIAL_HARM_S else "not material"
        report["arms"][tag] = arm
    OUTPUT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
