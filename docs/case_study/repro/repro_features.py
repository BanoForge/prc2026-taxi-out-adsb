"""Rebuild the 12 label-free ADS-B columns for the Jan/Jul 2025 main-lane departures from the local track files and the
challenge data (as pilot_screen.build_table does) and compare them with the restored table_1_7.parquet."""
import glob, os, sys, time
from pathlib import Path
import numpy as np, pandas as pd
ROOT = Path(".")
os.chdir(ROOT); sys.path.insert(0, str(ROOT))
from research_730_adsb_learner import features_adsb as F
t0 = time.time()
rest = pd.read_parquet(ROOT / ".cache/research_730/table_1_7.parquet")
raw = pd.concat([pd.read_parquet(p, columns=["MVT_ID_mvt", "CALLSIGN_flt"]) for p in sorted(glob.glob(str(ROOT / "data/training_2025-0[17]-01_*.parquet")))], ignore_index=True).drop_duplicates("MVT_ID_mvt")
deps = rest[["MVT_ID_mvt", "ADEP_mvt", "MVT_TIME_UTC_mvt"]].merge(raw, on="MVT_ID_mvt", how="left")
files = sorted(glob.glob(str(ROOT.parent / "adsb-lol/tracks/2025-01-??.parquet")) + glob.glob(str(ROOT.parent / "adsb-lol/tracks/2025-07-??.parquet")))
print(f"{len(deps):,} departures, {len(files)} track days, restored columns present: {all(c in rest for c in F.MERKMALE)}", flush=True)
tracks = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
new = F.compute(deps, tracks)
bad = {}
for c in F.MERKMALE:
    a, b = rest[c].to_numpy(float), new.loc[rest.MVT_ID_mvt, c].to_numpy(float)
    same = np.isclose(a, b, rtol=0, atol=1e-6, equal_nan=True)
    if not same.all(): bad[c] = int((~same).sum())
print(f"rebuilt in {time.time()-t0:.0f} s; columns compared: {len(F.MERKMALE)}; columns with any difference: {len(bad)} {bad}")
print(f"matched share restored {rest.ad_matched.mean():.4f} rebuilt {new.ad_matched.mean():.4f}")
