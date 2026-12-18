"""Re-run pilot 7's `fit` stage as recorded (restored stage-1 predictions and tables), result to the scratchpad."""
import os, sys, time
from pathlib import Path
ROOT = Path(".")
os.chdir(ROOT); sys.path.insert(0, str(ROOT))
from research_730_adsb_learner import pilot7_screen as M
M.OUTPUT = Path(sys.argv[1]); t0 = time.time(); M.fit(); print(f"finished in {time.time()-t0:.0f} s", flush=True)
