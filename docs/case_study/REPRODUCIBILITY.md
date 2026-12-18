# Reproducibility status of the case study

DRAFT of 28 October 2026. Companion to [`CASE_STUDY.md`](CASE_STUDY.md). Everything below was run on 28 October 2026 on the owner's Mac
(Python 3.9, no network needed after the restore step) unless it is listed as recorded only.
The three pilot re-runs call the pilot's own `main`/`fit` code, with `OUTPUT` pointed at a scratch folder so the stored result files stayed untouched.
The wrapper scripts and the run logs are kept in [`repro/`](repro/). Running the pilot scripts directly overwrites `results/pilot*_screen.json`.
The pilot scripts reuse any existing prediction cache, so a re-run proves a fit only if the cache was absent. The wrappers override only `OUTPUT`; they do not isolate the prediction caches, and the pilot 14 wrapper creates and removes placeholder files in the shared cache. What the 28 October evidence supports:
- **Pilots 6 and 14:** the retained logs contain a fit-completion line (`... seed 177: RMSE ...`) for every arm and seed (ten and eight lines; round 2 counted them). These lines are printed only after a fit, so they support new fits for those arms.
- **Pilot 7:** its log records only 133 s and seed summaries, which are printed whether or not a cache existed. The 16 `transfer_*` caches were written between 20:27 and 20:29 local time, consistent with fresh fits; file times are mutable, so this is weaker evidence than the fit-completion lines.
Neither is a control run with the caches removed (review W2 and round 2).

## What was re-run now, and how it compared

"Identical" means: the result file written by the re-run was compared with the stored result file of the original run, number by number
(`json`, every numeric field), and no field differed, not even in the last digit.

| Item | Command (repository root) | Result now | Against the stored record |
|---|---|---|---|
| Pilot 6, corrector over the held-out ensemble (case study row 1) | `pilot6_screen.main()`, run through a wrapper | 216.773463 -> 200.992130 on 339,046 rows; permuted-column control 217.034321; second stage without ADS-B columns 216.898454; all six rules pass | 45 numeric fields, 0 differences |
| Pilot 14, February/June, arm "cross" and week blocks (rows 2 and 4) | `pilot14_screen` stages, run through a wrapper | cross 209.611520 -> 193.585230; week blocks 191.621040; the same verdict as recorded (fails rules 3 and 4 for the own-month arm) | 58 numeric fields, 0 differences; 1 field not reproduced, see below |
| Pilot 7, cross-pair transfer with the weak base (row 3) | `pilot7_screen.fit()`, run through a wrapper | 220.2413 -> 205.0411 on 662,308 rows | 43 numeric fields, 0 differences |
| Track feature rebuild | `features_adsb.compute` over the 2025 track files | all 12 `ad_*` columns for all 339,046 rows match the stored table within an absolute tolerance of 1e-6, NaNs matching; `repro/repro_features.py` does not record the largest difference | within 1e-6, not shown exact |
| Unit tests | `python3 -B -m unittest discover -s tests` | 225 OK, 3 skipped | n/a |
| 2026 file, byte-identical rebuild | `python3 -u -B research_730_adsb_learner/build_2026_final.py table`, then `... build` | 670,790 rows, 661,713 main-lane rows corrected, fallback rows equal the base, all values finite; SHA-256 `acca1ea3c76e7adf2d80016aeaed9a9d18000f23944d4a45201a3c1029d093d5` | **identical to the SHA recorded in `BUILD_2026.md`**; correction mean -6.93 s, mean absolute 54.73 s, as recorded |
| Final competition file | `shasum -a 256` of the archived copy and of the object in the organisers' bucket | both `88d8a18e...`, the hash recorded on 13 October | identical |
| Pilot 16, mismatch test (new, 29 October) | `python3 -u -B research_730_adsb_learner/mismatch_prepare.py`, then `research_260/sequence_release_v47.py validate-prepare` and `validate-fit` (seed 13), `research_260/sequence_blend_weight_five.py fit --seeds 21 29 37 45`, then `research_730_adsb_learner/pilot16_mismatch.py` | see item 1 under "Unfinished or open"; no earlier record | new, not a reproduction |
| Example script | `python3 -u -B docs/case_study/example_one_day.py` | output below | new, no earlier record |

Scope limits of these re-runs, stated so that nothing reads stronger than it is:

- **Inputs were restored from the backup, not regenerated from raw data.** The stage-1 tables, the held-out ensemble predictions
  (`ensemble_baseline.parquet`) and the 2025 label tables came back from the project's backups into the git-ignored `.cache/`. The ensemble itself
  (its training and held-out predictions) was **not** retrained now. Rows 1 to 4 therefore verify the corrector and its evaluation given those
  predictions, not the ensemble's 216.77 itself.
- **Pilot 6 started from the restored feature table.** The 12 track columns were rebuilt separately from the tracks and match the table, but the
  pilot run itself did not consume the rebuilt columns. The 6 stand-readout columns (`sd_*`, from OSM stands) were **not** rebuilt.
- **Pilot 14:** one field of its stored result (`matched_crc32_day_folds_rmse_reported`, the 191.16 day-fold figure for February/June quoted in
  row 4) depends on a pilot-12 cache that is not in the backup. It was replaced by a placeholder, marked `NOT REPRODUCED` in the re-run file, and the
  placeholders were deleted afterwards. 191.16 is therefore "recorded", not "re-run".
- **The 2026 rebuild checks the build, not the quality.** A byte-identical file shows the recipe and inputs are intact. It says nothing on how good the
  predictions are: no 2026 labels exist outside the organiser.

## Recorded only, not re-run now

| Item | Where it is recorded |
|---|---|
| January/July ensemble held-out RMSE 216.77 and all-row 306.902 (the input of row 1; rows 2 and 4 use the separate February/June ensemble, 209.611520) | `experiments.csv`, `research_730_adsb_learner/results/` |
| Row 5, November/December 2025 (pilot 13) | `results/pilot13_screen.json`, `REPORT.md` |
| Pilots 9, 11, 12 (more training months), 15 and 15b (corrector size), stand-model pilots, fallback closure, daily-delay reconciliation | `results/`, `PREREG_*.md`, `experiments.csv` |
| Scores of v44 to v80 on the all-row 2026 population | organiser receipts, `results/upbeat-goblin_vNN.json` (re-read, not re-submitted; no submission is possible any more) |
| Per-airport coverage and gain tables | `results/pilot_screen.json`, `results/pilot6_screen.json` |

## Example output (aggregates only)

`python3 -u -B docs/case_study/example_one_day.py` for 9 January 2025, ten airports, 4,883 main-lane departures. Part A, rank correlation of
each track feature with the recorded taxi time among matched departures (excerpt; the full table is printed by the script):

```
feature                  EDDF     EDDM     EGLL     EHAM     LEBL     LEMD     LFPG     LIRF     LSZH     LTFM
share matched           99.6%   100.0%    99.4%    99.5%    99.5%    60.3%    72.7%    31.7%   100.0%     0.0%
ad_first_rel_s           0.57     0.71     0.27     0.82     0.49    -0.03    -0.05     0.13     0.31      n/a
ad_dist_m                0.48     0.53     0.26     0.83     0.52      nan      nan      nan     0.23      n/a
```

Part B, the same day in the out-of-fold predictions of pilot 6 (the corrector was fitted on other days of the same two months, never on this day):

```
airport   rows  RMSE base  RMSE +ADS-B   gain
EDDF       505      201.6        142.4   59.1
EHAM       592      177.5        117.0   60.5
LSZH       294      172.4        101.6   70.9
LFPG       589      210.7        212.6   -1.9
LTFM       675      240.6        235.4    5.2
all       4883      208.5        183.1   25.4
```

One day is a sample of one. The gain of 25.4 s is larger than the pooled +15.8 s, and the pooled figure is the one to quote. Part A's correlations are
not the corrector's gain, and no feature was selected for the example: all of them are printed.

## Unfinished or open

0. **Blocker B1 of the review: no end-to-end month holdout.** The corrector of row 2 is trained on January/July base predictions from an ensemble fitted on February/June labels; row 3 (single-LightGBM bases, both directions) has the same issue with reciprocal single-model bases. A clean test would fit and tune every base used to build the corrector's training set without the evaluation months, which means refitting the ensemble inside that split (hours per fit). Not run; rows 2 and 3 are described as corrector-level evaluations conditional on precomputed bases.

1. **Train/serve mismatch: measured on 29 October (pilot 16), 2025 only.** Run once, not yet reproduced a second time. The feature tables were rebuilt from the raw files and matched the stored held-out ensemble exactly (339,046 rows, ids, order, labels, schedule values); five held-out sequence nets were fitted (about 11 minutes each; seed 13 gave 224.37 against the recorded 224.55); then `pilot16_mismatch.py`. Result: new base 215.15, corrector over the old base served over the new base 199.59, fitted on the new base 199.49, harm 0.10 s (limit 1.0 s), six rules pass. Still unmeasured: the 2026 weights (airport share 0.30), all-year training and 2026 inputs.
2. **README headline and table** (fixed locally on 29 October, not committed). The headline now says "measured on held-out days or months" and names the conditional cross-month test (+16.0 s); the table lists the corrector's split per row. The public repository `prc2026-taxi-out-adsb` is built from here and still carries the old text until it is rebuilt and published.
3. **`BUILD_2026.md` "same recipe"** (fixed locally on 29 October, not committed). It now states that the corrector was fitted over the plain-network ensemble's held-out predictions and applied to the sequence-network base.
4. **Uncommitted edits** from the account rename (27 October): `CLAUDE.md`, `CODEX_HANDOFF_PROMPT.md`, `FABLE_RESEARCH_PROMPT.md`, `HANDOFF.md`, `README.md`,
   `make_public_repo_final.py`, `research_250/RELEASE_RUN.md`. Nothing was committed or pushed in this session.
5. **Housekeeping.** A temporary GitHub CLI login directory `~/.config/gh-prc` from 13 October still exists, and the tail of an organiser bucket key was printed
   in the 13 October session log. Both are the owner's to remove or rotate.
6. **The 2026 corrected file has no score** and cannot get one. Whether to submit or publish it is the owner's decision; nothing was uploaded (`"uploaded": false` in the build report).
