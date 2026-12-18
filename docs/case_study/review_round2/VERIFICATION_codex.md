```text
$ python3 docs/case_study/freeze_review.py verify
freeze intact: 164 scope files, 64 cache files, git 510c05a61e
```

# Verification of Claude's revisions, 30 October 2026

**Verdict: the main case-study revisions substantially address the findings by narrowing the claims. B1 remains an unperformed end-to-end validation, now explicitly disclosed. B2 and B3 are addressed in the case study's explanation, but some companion-document wording and one reproduction claim still need correction.** The completed pilot16 result has not changed and remains supported within its stated 2025 analogue.

This is a verification of revisions against `../REVIEW_FINDINGS_codex.md`, not a new model experiment. All locations below are repository-relative with one-based line numbers. I preserved the original review, author documents, source, results and caches. This follow-up is deliberately in a new subdirectory outside the current nonrecursive freeze inventory, so adding it does not require replacing freeze v2. Nothing was trained, uploaded, published, committed or pushed. No restricted raw file in `data/` was read.

## Evidence integrity and scope

- The current freeze passes: **164 scope files, 64 cache files**, same HEAD `510c05a61e`.
- I read the v1 archive in memory and checked every archived file against `freeze_v1/FREEZE_MANIFEST_v1.json`: **152 of 152 match**, no missing files. The archived tracked diff also matches its recorded SHA-256.
- Every one of the **35 original frozen cache files is unchanged**. This includes the original pilot16 arrays/results dependencies and the final 2026 prediction file. There is no need to refit models or repeat the previous expensive calculations to verify documentation revisions.
- Relative to v1, 12 original scope files changed: HANDOFF, README, STATUS, CASE_STUDY, CLAIMS_FOR_REVIEW, CODEX_REVIEW_PROMPT, REPRODUCIBILITY, freeze_review.py, experiments.csv, BUILD_2026, PREREG_allrows and PREREG_matched_months. The only changed original Python source is the freeze helper; the modelling implementations and numerical result files are unchanged.
- Freeze v1 is dated 29 October 10:05:47 UTC; v2 is dated 29 October 20:49:56 UTC. The archived v1 permits an actual before/after comparison rather than relying on the author's response table.

## Original blockers

| Finding | Verification | Status |
|---|---|---|
| **B1: indirect evaluation-label path through the training base** | `CASE_STUDY.md:64,71-72` explicitly describes the January/July base being fitted on February/June labels and calls row 2 a corrector-level evaluation conditional on precomputed bases. It acknowledges the same construction for pilot7. `README.md:9-10` now carries the warning prominently. `REPRODUCIBILITY.md:79` says a clean test was not run. | **Disclosure resolved; empirical limitation remains open.** No claim of a new isolated holdout is justified. Minor split-description errors remain below. |
| **B2: seed-loss metric versus averaged predictions** | `CASE_STUDY.md:75` correctly defines the square root of the mean seed MSE, distinguishes averaged-prediction RMSE, and explains averaging-before-floor in deployment. The added values, 200.89, 193.50, 199.48 and 199.38, agree with the previous independent calculations. | **Resolved in the case study; incomplete in README and BUILD_2026.** The historical numerical results correctly remain unchanged. |
| **B3: registration timing and amended stopping decision** | `CASE_STUDY.md:54-57` states that Git cannot independently establish advance timing, identifies experiment-specific rule variants and explicitly describes pilot8b's reopened stopping decision. `README.md:58` also acknowledges the competition-era retroactive exception and timing limitation. | **Resolved by qualification for the main narrative.** This does not retrospectively establish the chronology. |

## Eleven-claim reconciliation

| Claim | Verification of the revision |
|---|---|
| **1. January/July +15.8 s** | **Addressed.** The value is retained and its actual metric is now defined at `CASE_STUDY.md:75`. No numerical correction or rerun is needed to retain that explicitly defined statistic. |
| **2. Cross-month +16.0 s** | **Addressed as a conditional result, not experimentally resolved.** The indirect label path is now clear in both the result table and explanation (`:64,71-72`). “Cleanest of the transfer tests” is still unnecessary evaluative language; the explicit caveat prevents it from being an unqualified clean-holdout claim. |
| **3. Populations A and B** | **Still supported.** `:25-35,80-82` retains the 2025 main-lane versus 2026 all-row distinction and marks the 306.9 -> 296.1 composition as derived. No changed scores or cache contents. |
| **4. README headline** | **Mostly addressed.** `README.md:9-10` removes “per departure” and prominently discloses the indirect label path. Its table still needs the metric definition and clearer split labels; see R1 and R3. |
| **5. Pre-registration discipline** | **Addressed by the qualification at `CASE_STUDY.md:57`.** Numerical failures have not been rewritten into passes. The old claim table should be explicitly labelled as the original review questions, since its rows still contain superseded assertions (`CLAIMS_FOR_REVIEW.md:9-19`). |
| **6. Pilot14 failure** | **Addressed.** The failure remains at `CASE_STUDY.md:94`; `:103` and the appended erratum in `PREREG_matched_months.md:37-39` correctly explain that neighbouring days can straddle block boundaries. The original plan is preserved rather than silently rewritten. |
| **7. Coverage and gain** | **Addressed.** `CASE_STUDY.md:77-78` replaces causal necessity with a descriptive association and acknowledges confounding. Spearman 0.72 matches the earlier verified value. |
| **8. 2026 artifact identity** | **Still supported.** The relevant cached artifact and base hashes are unchanged from v1. `BUILD_2026.md:9-11` now distinguishes the actual 0.35/0.30 weights from the 0.25/0.20 v47 replay gate. No claim of measured 2026 accuracy was added. |
| **9. Pilot16 mismatch** | **Addressed.** `CASE_STUDY.md:68` labels the 0.25/0.20 validation analogue; `:105-106` retains the untested full-2026 limitations. `BUILD_2026.md:11` is explicit too. The original models, output JSON and cached predictions have not changed. The measured penalty remains about 0.10 s, not zero. |
| **10. Retrospective timing** | **Addressed.** `CASE_STUDY.md:49,100` distinguishes the +120 s track cutoff from the full base's following-movement context. `README.md:48-51` correctly describes replacement of the plain networks and origin-grouped arrival tokens. |
| **11. Lessons from failures** | **Mostly addressed.** `CASE_STUDY.md:86-95` preserves failures, narrows seasonality and capacity interpretations, and corrects the fallback oracle ceiling. The directly linked older REPORT still carries the broad conclusions; see R5. |

## Additional original findings

| Original finding | Verification |
|---|---|
| **W1: freeze scope and review-file mismatch** | **Addressed as an inventory issue.** `CODEX_REVIEW_PROMPT.md:8-10` explains the original mistake; v2 includes the original review. `freeze_review.py:10-12,34,44-45` limits its completeness claim and adds the named holdout code and February/June evidence. I verified the v1 archive. This is still an explicit inventory, not a recursive dependency freeze: for example, pilot7's `stage1_leave_pair_out.parquet`, pilot6's control/stack0 arrays, and `research_290/stand_detector.py` are not pinned. The revised description does not claim otherwise. |
| **W2: evidence of fresh reproduction** | **Substantially strengthened.** Retained wrappers and logs now support a more precise conclusion, detailed below. They should be treated as historical evidence, not as wrappers that automatically isolate caches. |
| **W3: fallback ceiling** | **Resolved.** `PREREG_allrows.md:53-55`, `CASE_STUDY.md:91`, and the appended experiment-log entry all give about 0.36 s and identify it as an oracle bound from rounded inputs. The original erroneous entry is preserved with an explicit erratum. |
| **W4: sentence-level corrections** | **Mostly resolved.** The deployment weights, calibration qualification, retrospective horizon, causal coverage statement, and failure lessons have been corrected. Remaining items are listed below. |
| **W5: registration/implementation differences** | **Disclosed, but the new no-effect sentence is too strong.** `CASE_STUDY.md:109` states the differences correctly; see R4 for the remaining wording. |
| **W6: conditional bootstrap intervals** | **Resolved.** `CASE_STUDY.md:108` states that fitted errors are resampled without refitting, accounting for adaptive research choices, or resampling whole dates across airports. |

## Retained reproduction evidence: what it now proves

I parsed the JSON object printed in each retained log and compared it recursively to the stored result file, including nonnumeric verdict fields:

| Log | Numeric fields compared | Differences | Qualification |
|---|---:|---:|---|
| `repro/pilot6_repro.log` | 45 | 0 | All ten arm/seed fit-completion lines are present. |
| `repro/pilot14_repro.log` | 58 | 0 | All eight arm/seed fit-completion lines are present. The reported-only day-fold field is excluded; the raw log contains NaN where the stored result has 191.156260684753. |
| `repro/pilot7_repro.log` | 43 | 0 | The log records 133 s and seed summaries. These summaries alone do not distinguish fitting from cache reuse. |

For pilots6/14, the extra evidence materially resolves the previous uncertainty about whether the runs merely reused every prediction cache. `pilot5_screen.py:28-30,42-45` and `pilot14_screen.py:43-52,62-73` return before their completion log when a cache already exists. Therefore the supplied completion lines support new fits for all the named arms/seeds, conditional on the retained logs representing those code paths. This is ordinary local execution evidence; no claim of independently authenticated logging is needed.

For pilot7, `pilot7_screen.py:124` prints summaries regardless of cache hits. All 16 `transfer_*` cache modification times lie between 28 October **19:27:13 and 19:29:02 UTC**, matching the log's 20:27-20:29 Berlin-time account and duration. This supports the author's fresh-fit account, but mutable file times and runtime are weaker evidence than per-arm fit-completion messages. Use “consistent with fresh fits” for pilot7 rather than saying its log alone proves an empty cache.

The wrappers still override only `OUTPUT` (`repro_pilot6.py:7`, `repro_pilot7.py:7`, `repro_pilot14.py:10`); they do not isolate prediction caches. Pilot14 also creates and removes dummy files in the shared cache (`repro_pilot14.py:11-18`). I did not execute these wrappers. No fresh fit is required to verify the supplied historical logs.

## Remaining corrections

### R1. Medium: carry the metric definition into the README and build evidence

`README.md:28-37` presents the values simply as “Main-lane RMSE” and “Ensemble + ADS-B corrector”, without the new distinction between seed-loss aggregation and averaged predictions. `BUILD_2026.md:11,15` describes two seeds averaged and cites +15.8 s without defining the experiment metric. The case-study paragraph fixes B2 there, but readers of either companion document still receive the ambiguity that triggered B2.

Add a short note next to those numbers: “Validation values use sqrt(mean seed MSE); deployment averages raw corrections before applying the floor. These are different aggregations.” A link directly to the case-study metric paragraph is sufficient additional detail. No calculation or model change is necessary.

### R2. Medium: the supplied feature-check script does not establish exact equality

`REPRODUCIBILITY.md:19` still says all 12 features are “equal” and the comparison “exact”; `CASE_STUDY.md:52` repeats equality. The newly retained `repro/repro_features.py:18-22` checks `np.isclose(a, b, rtol=0, atol=1e-6, equal_nan=True)` and reports only how many entries exceed that tolerance. A pass cannot distinguish exact equality from nonzero differences up to 1e-6. No corresponding feature-rebuild log or maximum-absolute-difference record was retained in `repro/`.

This does not show that the features differ. It means the supplied method supports “matches within absolute tolerance 1e-6, with matching NaNs,” not exact equality. Narrow the text, or retain an existing exact-difference result if one exists. Do not rerun the full extraction solely to keep the word “exact”. This is a new evidence-specific qualification revealed by the retained wrapper.

### R3. Low: repair the remaining split descriptions

- `CASE_STUDY.md:103` and `README.md:39` say only row 2/the second row evaluates unseen months at the corrector level. The weaker-base pilot7 row also does that in both directions. Restore “with the full ensemble” to the sentence and keep the indirect-label qualification.
- `REPRODUCIBILITY.md:79` describes both rows 2 and 3 as a January/July-trained corrector over an ensemble. Row 3 uses single-LightGBM bases and both January/July -> February/June and the reverse direction (`pilot7_screen.py:42-57,109-118`). Say that the same indirect-label issue applies to reciprocal single-model bases in row 3.
- `README.md:34` still says “months never seen” despite the correctly added warning above. “January/July rows only; indirect base-label exposure” is precise without requiring the reader to reconcile the parenthetical with the caveat.
- `REPRODUCIBILITY.md:82` still calls +16.0 s “the one month-held-out test.” Prefer “the conditional cross-month test”; it is not an isolated end-to-end holdout.

These are documentation inconsistencies, not additional model failures.

### R4. Low: do not assert that the registration discrepancies have no effect

`CASE_STUDY.md:109` now says “neither changes a reported gain” about the 1 m/s versus 2 kt stop threshold and stand-status encoding. Merely documenting the implementation does not change stored numbers, but the sentence can be read as claiming that either implementation would give the same measured gain. No such counterfactual comparison was performed.

Replace it with: “The reported gains describe the implemented settings; their difference from a run using the registration's literal settings has not been measured.” This preserves the original review's conclusion that the discrepancies do not by themselves invalidate the results, without asserting a tested zero effect.

### R5. Low: mark the linked older report and original claim list as superseded

The README still links `research_730_adsb_learner/REPORT.md` as the “full account” of what the work settled (`README.md:60-62`). That document is unchanged and still claims universal six-rule consistency (`REPORT.md:34`), that the corrector learns best from its own months, that larger trees overfit, and that fallback cannot be fixed with tracks (`:47-50`), plus a steady gain over “whatever it corrects” (`:67`). Those are precisely the interpretations the revised case study narrows.

A dated banner pointing to the reviewed case study is enough; historical records need not be rewritten. Similarly, label `CLAIMS_FOR_REVIEW.md:7-19` “Original claims submitted for round 1, superseded where noted below.” Its appended outcome table is useful, but its opening still presents the old claims as descriptions of the current case study. Also narrow `CLAIMS_FOR_REVIEW.md:23` and the matching handoff summary's “every numerical claim ... agreed”: the original review found the fallback ceiling wrong. Say “the cached pilot-result statistics recomputed by the reviewer agreed; the fallback ceiling was corrected.”

## Disposition

The substantive narrative corrections are accepted, with the remaining edits above. B1 is correctly disclosed and stays open as an empirical question; neither a nested ensemble retraining nor a new submission is needed for a cautiously worded case study. B2 needs a brief companion-document note, and B3's historical limitation cannot be cured by editing a document or rebuilding a freeze. The additional logs improve the reproduction record without removing its stated dependence on supplied inputs and original base-training provenance.

No model tests or expensive experiments were rerun in this verification. Existing modelling code and numerical evidence match the previously reviewed state; the checks here were inventory/hash comparisons, archived-source diffs, log-to-result comparisons, and source inspection. No changes were made to the author's files or original review.
