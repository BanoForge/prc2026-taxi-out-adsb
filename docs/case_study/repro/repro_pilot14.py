"""Re-run pilot 14's `test` stage as recorded, result to the scratchpad. The recorded script also reads pilot 12's cached
day-fold predictions (four_pair_26_s*.npy) for one number that is REPORTED, NOT JUDGED; they are not in the backup, so NaN
placeholders are supplied for the run, removed afterwards, and that single field is marked not reproduced."""
import json, os, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(".")
os.chdir(ROOT); sys.path.insert(0, str(ROOT))
from research_730_adsb_learner import pilot14_screen as M
out = Path(sys.argv[1]); M.OUTPUT = out
n = len(M.tables()[1]); dummies = [M.CACHE / f"four_pair_26_s{s}.npy" for s in M.P.SEEDS]
assert not any(d.exists() for d in dummies)
for d in dummies: np.save(d, np.full(n, np.nan))
t0 = time.time()
try:
    M.test()
finally:
    for d in dummies: d.unlink(missing_ok=True)
r = json.loads(out.read_text()); r["feb_jun_judged"]["matched_crc32_day_folds_rmse_reported"] = "NOT REPRODUCED (placeholder cache)"
out.write_text(json.dumps(r, indent=2) + "\n"); print(f"finished in {time.time()-t0:.0f} s", flush=True)
