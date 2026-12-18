"""Small reproducible example: what a departure's ADS-B ground track says about its taxi time.

For one day and a few airports, the main-lane departures (those with a Network Manager off-block clock) are matched to the
public adsb.lol ground tracks by callsign, with the code the ADS-B corrector itself uses
(research_730_adsb_learner/features_adsb.py). No model is trained in part A.

  python3 -u -B docs/case_study/example_one_day.py [YYYY-MM-DD] [ICAO ...]      (defaults: 2025-01-09 and all ten airports)

Run from the repository root. Inputs:
  * ../adsb-lol/tracks/<day>.parquet and the day before: adsb.lol daily archives (ODbL, adsb.lol contributors), reduced to
    airport tracks by adsb-lol/extract_tracks.py. Public.
  * data/training_<year>-<month>-01_*.parquet: the challenge's movement and flight tables. Restricted to registered teams and
    not redistributable. Only aggregates are printed; nothing is written.
  * Part B only, and only for a January or July 2025 day: the out-of-fold predictions of pilot 6
    (.cache/research_730/stack_ens_stack_s*.npy, written by research_730_adsb_learner/pilot6_screen.py) and the held-out
    ensemble predictions (.cache/sequence_release_v47/validate/ensemble_baseline.parquet). Skipped when they are absent.

Part A prints, per airport, the rank (Spearman) correlation of each label-free track feature with the recorded taxi time
y = TAXITIME_SEC_mvt = MVT_TIME - BLOCK_TIME. All features are printed; none is selected. A correlation with y is not the
corrector's gain, which is measured on the base's error: part B shows that, for the same day, from the cached folds.
"""
import glob
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore", message="An input array is constant")   # airports with no variation in a feature print n/a or nan
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from research_730_adsb_learner import features_adsb as F  # noqa: E402

TRACKS = ROOT.parent / "adsb-lol/tracks"
CACHE = ROOT / ".cache/research_730"
ENSEMBLE = ROOT / ".cache/sequence_release_v47/validate/ensemble_baseline.parquet"
COLUMNS = ["MVT_ID_mvt", "PHASE_mvt", "ADEP_mvt", "CALLSIGN_flt", "MVT_TIME_UTC_mvt", "AOBT_3_flt", "TAXITIME_SEC_mvt"]
SHOW = [c for c in F.MERKMALE if c != "ad_matched"]
ALL_AIRPORTS = ["EDDF", "EDDM", "EGLL", "EHAM", "LEBL", "LEMD", "LFPG", "LIRF", "LSZH", "LTFM"]


def rmse(x):
    return float(np.sqrt(np.mean(np.square(x)))) if len(x) else float("nan")


def part_a(deps):
    print(f"\nPART A: {len(deps)} main-lane departures; Spearman rho of each track feature with y, matched departures only")
    header = f"{'feature':20s}" + "".join(f"{a:>9s}" for a in sorted(deps.ADEP_mvt.unique()))
    print(header)
    groups = {a: g[g.ad_matched.eq(1)] for a, g in deps.groupby("ADEP_mvt")}
    print(f"{'matched departures':20s}" + "".join(f"{len(groups[a]):9d}" for a in sorted(groups)))
    print(f"{'share matched':20s}" + "".join(f"{deps[deps.ADEP_mvt.eq(a)].ad_matched.mean():9.1%}" for a in sorted(groups)))
    print(f"{'sd of y (s)':20s}" + "".join(f"{groups[a].TAXITIME_SEC_mvt.std():9.1f}" for a in sorted(groups)))
    for column in SHOW:
        cells = []
        for a in sorted(groups):
            g = groups[a]
            cells.append(f"{g[column].corr(g.TAXITIME_SEC_mvt, method='spearman'):9.2f}" if g[column].notna().sum() > 30 else f"{'n/a':>9s}")
        print(f"{column:20s}" + "".join(cells))


def part_b(deps, day):
    files = sorted(CACHE.glob("stack_ens_stack_s*.npy"))
    table_file = CACHE / "table_1_7_stand.parquet"
    if not files or not table_file.exists() or not ENSEMBLE.exists() or day[5:7] not in ("01", "07") or day[:4] != "2025":
        print("\nPART B skipped (needs a January or July 2025 day and the cached pilot 6 folds).")
        return
    table = pd.read_parquet(table_file, columns=["MVT_ID_mvt", "y"])
    base = pd.read_parquet(ENSEMBLE, columns=["MVT_ID_mvt", "baseline"]).baseline.to_numpy(float)
    stack = np.mean([np.load(f) for f in files], axis=0)
    table["p_base"], table["p_stack"] = base, stack
    d = deps[["MVT_ID_mvt", "ADEP_mvt", "ad_matched"]].merge(table, on="MVT_ID_mvt", how="inner")
    print(f"\nPART B: the same day in pilot 6's out-of-fold predictions ({len(files)} seed file(s) averaged; the corrector was fitted on other days of the same two months, never on this day)")
    print(f"{'airport':8s} {'rows':>5s} {'RMSE base':>10s} {'RMSE +ADS-B':>12s} {'gain':>6s} {'matched rows only: base':>24s} {'+ADS-B':>8s}")
    for a, g in d.groupby("ADEP_mvt"):
        m = g[g.ad_matched.eq(1)]
        print(f"{a:8s} {len(g):5d} {rmse(g.p_base - g.y):10.1f} {rmse(g.p_stack - g.y):12.1f} {rmse(g.p_base - g.y) - rmse(g.p_stack - g.y):6.1f} "
              f"{rmse(m.p_base - m.y):24.1f} {rmse(m.p_stack - m.y):8.1f}")
    print(f"{'all':8s} {len(d):5d} {rmse(d.p_base - d.y):10.1f} {rmse(d.p_stack - d.y):12.1f} {rmse(d.p_base - d.y) - rmse(d.p_stack - d.y):6.1f}")
    print("base = the ensemble's held-out prediction (trained without January/July 2025); +ADS-B = base plus the corrector's residual.\n"
          "One day is a small sample and the pooled gain is smaller than this day's: the verified numbers are the pooled ones in\n"
          "docs/case_study/CASE_STUDY.md. Airports with weak track coverage (LFPG, LEMD, LTFM) gain little or nothing.")


def main(day, airports):
    previous = (pd.Timestamp(day) - pd.Timedelta(days=1)).strftime("%Y-%m-%d")
    files = [TRACKS / f"{d}.parquet" for d in (previous, day)]
    missing = [str(f) for f in files if not f.exists()]
    if missing:
        sys.exit(f"missing track files: {missing} (fetch with adsb-lol/fetch_days.py)")
    month_file = sorted(glob.glob(str(ROOT / f"data/training_{day[:7]}-01_*.parquet")))
    if not month_file:
        sys.exit(f"no challenge file for {day[:7]} in data/ (restricted input, see data/README.md)")
    raw = pd.read_parquet(month_file[0], columns=COLUMNS).drop_duplicates("MVT_ID_mvt")
    when = pd.to_datetime(raw.MVT_TIME_UTC_mvt, utc=True)
    deps = raw[raw.PHASE_mvt.eq("DEP") & raw.ADEP_mvt.isin(airports) & when.dt.strftime("%Y-%m-%d").eq(day)
               & raw.AOBT_3_flt.notna() & raw.TAXITIME_SEC_mvt.notna()].reset_index(drop=True)
    tracks = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    deps = deps.join(F.compute(deps, tracks), on="MVT_ID_mvt")
    print(f"day {day}; airports {', '.join(airports)}; {int(tracks.airport.isin(airports).sum()):,} track points in the two day files")
    part_a(deps)
    part_b(deps, day)


if __name__ == "__main__":
    arguments = sys.argv[1:]
    main(arguments[0] if arguments else "2025-01-09", arguments[1:] or ALL_AIRPORTS)
