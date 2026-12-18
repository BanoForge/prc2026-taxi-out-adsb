"""Train/serve mismatch test, step 1 (PREREG_mismatch.md): rebuild the feature tables the sequence-net validation needs.

The corrector is fitted over held-out predictions of the plain-network ensemble (v45) and served in 2026 over a sequence-network
base. Testing that on January/July 2025 needs held-out sequence-net predictions, which the backup does not hold. They are
produced by research_260/sequence_release_v47.py (validate-prepare, then five fits), whose inputs are the feature tables
months_*.parquet of the September release run. This script rebuilds those tables from the raw 2025 files the way
research_250/release_common.dataset does, without its manifest check (the repository code has changed since September),
and gates the result on the stored held-out ensemble: the January/July main-lane rows must equal ensemble_baseline.parquet
in ids, order, labels and schedule values.

Run from the repository root:  python3 -u -B research_730_adsb_learner/mismatch_prepare.py
Writes .cache/mismatch_release/data/months_*.parquet (git-ignored). Pass --release .cache/mismatch_release to the sequence stages.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import numpy as np
import pandas as pd
import main_model as H
from research_250 import candidate_features as B
from research_300.heavy_lock import heavy_work

OUT = ROOT / ".cache/mismatch_release/data"
ENSEMBLE = ROOT / ".cache/sequence_release_v47/validate/ensemble_baseline.parquet"
SPLITS = {"months_2_3_4_5_6_8_9_10_11_12": [2, 3, 4, 5, 6, 8, 9, 10, 11, 12], "months_1_7": [1, 7]}


def build(months):
    files = [next(iter(sorted((ROOT / "data").glob(f"training_2025-{m:02d}-01_*.parquet")))) for m in months]
    frame = B.baue(files, H.MG.alle())
    keep = list(dict.fromkeys(H.MERKMALE_HAUPT + H.MERKMALE_RUECK + B.NEW_COLUMNS + ["MVT_ID_mvt", "MVT_TIME_UTC_mvt", "y"]))
    frame = frame[[c for c in keep if c in frame]].copy()
    assert frame.MVT_ID_mvt.is_unique and frame.y.notna().all()
    return frame


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, months in SPLITS.items():
        path = OUT / f"{name}.parquet"
        if path.exists():
            print(f"{name} exists", flush=True)
            continue
        with heavy_work(f"mismatch test: feature table {name}"):
            frame = build(months)
        temporary = path.with_name(path.name + ".partial")
        frame.to_parquet(temporary, index=False)
        temporary.replace(path)
        print(f"{name}: {len(frame):,} rows, {frame.hat_aobt.eq(1).sum():,} main-lane", flush=True)
    valid = pd.read_parquet(OUT / "months_1_7.parquet", columns=["MVT_ID_mvt", "y", "ersatz_s", "hat_aobt"])
    valid = valid[valid.hat_aobt.eq(1)].reset_index(drop=True)
    e = pd.read_parquet(ENSEMBLE, columns=["MVT_ID_mvt", "y", "ersatz_s"])
    same_ids = len(valid) == len(e) and set(valid.MVT_ID_mvt) == set(e.MVT_ID_mvt)
    aligned = valid.set_index("MVT_ID_mvt").loc[e.MVT_ID_mvt]
    gate = {"rows_rebuilt": int(len(valid)), "rows_stored": int(len(e)), "same_ids": bool(same_ids),
            "same_order": bool(np.array_equal(valid.MVT_ID_mvt.to_numpy(), e.MVT_ID_mvt.to_numpy())),
            "max_abs_y": float(np.abs(aligned.y.to_numpy() - e.y.to_numpy()).max()),
            "max_abs_ersatz": float(np.abs(aligned.ersatz_s.to_numpy() - e.ersatz_s.to_numpy()).max())}
    print("GATE", gate, flush=True)
    if not (same_ids and gate["max_abs_y"] == 0 and gate["max_abs_ersatz"] < 1e-6):
        raise SystemExit("GATE failed: rebuilt January/July rows differ from the stored held-out ensemble")


if __name__ == "__main__":
    main()
