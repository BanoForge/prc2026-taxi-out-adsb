"""Re-run pilot 6 exactly as recorded (research_730_adsb_learner/pilot6_screen.py), writing the result to the scratchpad."""
import os, sys, time
from pathlib import Path
ROOT = Path(".")
os.chdir(ROOT); sys.path.insert(0, str(ROOT))
from research_730_adsb_learner import pilot6_screen as M
M.OUTPUT = Path(sys.argv[1])
t0 = time.time(); M.main(); print(f"finished in {time.time()-t0:.0f} s", flush=True)
