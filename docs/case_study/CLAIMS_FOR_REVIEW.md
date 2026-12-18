# Claims that would benefit from an independent review (Codex)

DRAFT of 28 October 2026. For each claim in [`CASE_STUDY.md`](CASE_STUDY.md): what is claimed, what was already checked, and the cheapest way to
challenge it. "Re-run" means re-run on 28 October (see [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md)); "recorded" means read from an earlier result file.
The reviewer should not receive the competition data; everything below can be judged from code, result files and the restored caches.

**Original claims submitted for round 1, superseded where noted in the outcome section below.**

| # | Claim | Already checked | How to challenge it |
|---|---|---|---|
| 1 | **The corrector gains 15.8 s on January/July 2025 (216.77 to 200.99), main lane, 339,046 rows.** | Re-run, zero difference to the stored result; permuted-column control 217.03, second stage without ADS-B columns 216.90. | Read `pilot6_screen.py` for leakage: are the day folds (`crc32(date) % 4`) applied to the corrector *and* to anything it is fitted on? Does any ADS-B column use information after take-off + 2 min or the label? Is the permutation really within airport-day? |
| 2 | **Row 2 is the cleanest transfer statement: +16.0 s on February/June 2025, corrector fitted only on January/July.** | Re-run, zero difference. Base is the held-out ensemble for those months. | Is the February/June base really held out from the ensemble's training (check `ensemble_holdout_2_6` provenance)? Is "months never seen" true for the track features' normalisation or airport statistics? One pair, one direction only: is that enough for the word "transfer"? |
| 3 | **Held-out main-lane results (population B) and the all-row competition score (population A) are kept apart**, and the 306.9 vs 216.8 difference is explained by the fallback lane (51 % of squared error on January/July 2025). | Derived now from the restored table and equal to the recorded all-row figure (306.902). | Recompute the share from the tables; check that nowhere in the README, case study or `BUILD_2026.md` a population-B gain is presented as a leaderboard gain. The draft's translation (306.9 to 296.1) is arithmetic, not a measurement. |
| 4 | **The README headline ("15 to 30 seconds ... on months the model never saw") overstates.** Only row 2 is month-held-out with the full ensemble; row 5 (+29.7) is a day-fold result. | Fixed locally on 29 October; see the review outcome below. | Read the README sentence against the rows of the results table and propose wording. |
| 5 | **The six pre-registered rules were written before each run** and none was loosened afterwards. | The PREREG files carry dates; the daily-delay pilot shows a rule (4) failing and being reported. | Compare file modification and commit times of each `PREREG_*.md` with the matching result file; look for any rule changed after a failing run. The project is a git repository, so `git log -p` answers this. |
| 6 | **Pilot 14's own-month arm fails** (+1.96 s, rules 3 and 4; one airport, LTFM +4,185, carries it) and this is reported, not tuned away. | Re-run, same verdict. | Check that the case study reports the failing arm (row 4 uses the week-block number, 191.62 re-run, and quotes the day-fold 191.16 as recorded). Is picking week blocks for row 4 a choice made after seeing results? |
| 7 | **Gain by airport follows coverage only loosely** (Spearman 0.72 over ten airports; LIRF 68.5 % coverage gains more than LFPG 89.4 %). | Recorded coverage against recorded gains, computed now. | With ten points the correlation is weak evidence in either direction. Check the table in section 4 against `pilot_screen.json` and `pilot6_screen.json`. |
| 8 | **The 2026 file is a byte-identical rebuild** (SHA `acca1ea3...`), 661,713 main-lane rows corrected, fallback untouched, and it has no score. | Re-run now, hash identical. | Is "identical hash" a meaningful check, or can the recipe be identical while the inputs drifted (e.g. the base file)? `build_2026_final.py` reads which base file, and is that the file that was uploaded? |
| 9 | **Train/serve mismatch is immaterial on January/July 2025:** fitted over the old base and served over the sequence-net base, the corrector gains 15.57 s over the new base (matched fit 15.67 s), harm 0.10 s against a pre-registered 1.0 s limit. | Pre-registered (`PREREG_mismatch.md`) before the fits; rebuilt tables matched the stored held-out ensemble exactly; seed-13 sequence net passed the 0.5 s replication gate (224.37 against 224.55). New run, not yet reproduced a second time. | Read `pilot16_mismatch.py`: is the new base built exactly as the 2026 recipe at the validated weights? Are the five sequence nets really held out (fitted on months 2 to 6, 8 to 12)? Does the corrector in arm A ever see the new base in training? Remaining gap: 2026 weights (airport share 0.30), all-year training, 2026 inputs. |
| 10 | **The features are retrospective, not predictive** (track up to 2 minutes after take-off), so the work reconstructs a recorded time. | By reading `features_adsb.py` constants (`WINDOW_AFTER = 120`). | Confirm in the code that no column uses points later than take-off + 120 s; confirm the competition rules allowed tracks after take-off (the take-off time was an input of the task). |
| 11 | **Failed experiments teach what the table says** (e.g. more months dilute, reconciliation is an identity without gain, larger correctors overfit by up to 4.8 s). | Recorded numbers copied from result files, not re-run. | Spot-check five rows of section 5 against `experiments.csv` and the `results/` files; the wording of the "lesson" column is interpretation and can be disputed. |

## Outcome of the review, 29 October 2026

Full text: [`REVIEW_FINDINGS_codex.md`](REVIEW_FINDINGS_codex.md). Reviewed version archived in `freeze_v1/`; the cached pilot-result statistics the reviewer re-computed agreed with the records; the fallback ceiling was corrected. Round 2 (30 October, `review_round2/VERIFICATION_codex.md`) accepted the narrowing and asked for five wording fixes, done in the next freeze.

| # | Verdict | What changed in the case study |
|---|---|---|
| 1 | confirmed as the recorded seed-loss statistic; weakened as a score of the deployed two-seed average | metric paragraph added (averaged prediction 200.89, +15.88) |
| 2 | weakened: not an end-to-end holdout (blocker B1) | row 2 relabelled, indirect label path disclosed, same for row 3 |
| 3 | confirmed | none |
| 4 | historical criticism valid, already fixed locally | README headline and table qualified further; "per departure" replaced |
| 5 | weakened: advance timing not provable from git; pilot 8b stopping rule amended (blocker B3) | declared-rule paragraph rewritten, README "every change" softened |
| 6 | confirmed | week-block wording corrected (boundary days still neighbour training) |
| 7 | confirmed descriptively, causal reading weakened | wording changed |
| 8 | confirmed for the saved artifact | none |
| 9 | confirmed for the 2025 analogue at 0.25/0.20 weights, not an exact deployment test | row 6 label, "as deployed" removed |
| 10 | confirmed for the 18 new features, refuted as a cutoff for the complete predictor | limitation rewritten |
| 11 | outcomes mostly confirmed, explanations weakened; one wrong ceiling (fallback oracle 0.36 s, not under 0.1 s) | lessons reworded, erratum added to `PREREG_allrows.md` and `experiments.csv` |

Also adopted: the metric definition (blocker B2), the freeze inventory widened (W1), wrappers and logs retained in `repro/` (W2), the implementation-versus-registration notes (W5) and the conditional-interval limitation (W6).

## Things the review should not be asked to do

- Run the competition-era models or touch the restricted data. The inputs are issued to registered teams only; the reviewer works from code, result files and
  the aggregate caches.
- Judge the probe-era work (`research_700_probe/`), which the final submission excluded and the case study does not rely on.
- Approve publication. That stays with the owner.
