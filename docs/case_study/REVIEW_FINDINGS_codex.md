```text
$ python3 docs/case_study/freeze_review.py verify
freeze intact: 152 scope files, 35 cache files, git 510c05a61e
```

# Independent Codex review, 29 October 2026

The block above is the initial verifier's stdout, exit status 0. Stderr contained a Matplotlib unwritable-home/cache warning and a Dask `dask-expr` FutureWarning; neither was a freeze difference. The same verification passed again after the analysis, before this file was created.

Reviewed the local working tree, including its frozen uncommitted changes. Locations below are repository-relative, with one-based line numbers. No implementation, author document, result, experiment log, model, or prediction cache was edited. No training, track extraction, submission, network access, publication, commit, or push was performed. Restricted files in `data/` were not read or copied. Cached tables were read locally and only aggregate results are reported here.

## Blockers to the strongest claims

These are blockers to the indicated scientific statements, not a finding that the corrector has no value. They can be addressed by narrowing the claims; retaining the stronger transfer claim would require new validation, which I did not run.

| ID | Priority | Finding | Required disposition |
|---|---|---|---|
| B1 | High | **Confirmed:** row 2 is not an outer-held-out evaluation of the entire two-stage pipeline. The January/July base predictions used to train the corrector come from a base fitted on February/June labels. | Disclose this indirect label path and describe row 2 as corrector-level cross-month evaluation conditional on precomputed bases. A clean end-to-end claim needs base training predictions constructed without the outer evaluation labels. See claims 2 and 11. |
| B2 | Medium | **Confirmed:** the tables report the square root of mean seed MSE, while the described deployed corrector averages predictions. These are different estimands. | Define the reported metric explicitly, or add separately computed averaged-prediction scores and gates. Do not relabel the existing numbers as deployment-ensemble RMSE. See claims 1 and 9. |
| B3 | Medium | **Confirmed evidence gap:** Git does not establish that the registrations preceded their experiments. **Confirmed deviation:** pilot 8b's stopping decision was reopened after failure. | Remove the blanket assertion that every decision was demonstrably fixed in advance and unchanged. Distinguish declared registrations, numerical gates, and revised follow-up decisions. See claim 5. |

Wording corrections and reproducibility limitations that do not overturn the measured pilot16 result are listed separately after the eleven claims.

## Claim 1: January/July gain of 15.8 s

**Verdict: confirmed as the recorded seed-loss statistic; weakened as a score of the deployed two-seed average.**

The saved predictions reproduce 216.773463475881 -> 200.992130472487 on 339,046 main-lane rows, a gain of 15.781333003394 s. Row IDs and labels agree exactly between `table_1_7_stand.parquet` and `ensemble_baseline.parquet`. The reported controls, 217.034321 and no-ADS-B second stage 216.898454, agree with `research_730_adsb_learner/results/pilot6_screen.json:4-12` and the evaluated design in `pilot6_screen.py:23-50`.

The statistic at `pilot6_screen.py:41-46` is

```text
sqrt(mean_over_rows(mean_over_seeds((prediction_seed - y)^2)))
```

It is not `RMSE(mean_over_seeds(prediction_seed))`. From the two saved, individually floored OOF prediction arrays, the latter is **200.888527842712 s**, giving **15.884935633168 s** gain. The deployment path instead averages raw corrections and then floors once (`build_2026_final.py:89-97`). Averaging already floored OOF predictions does not exactly reproduce that order near the 300 s floor. Preserve the recorded experiment statistic, label it, and avoid claiming this review measured the exact deployment aggregation.

Leakage checks for this claim:

- The corrector uses whole UTC dates assigned to four folds, not random rows (`pilot6_screen.py:27-29`). There are 16, 16, 14 and 16 distinct dates in the four folds. `pilot5_screen.py:31-43` fits only learning-fold labels and learns airport categories only from those rows. There is no corrector-wide fitted numeric normalization.
- Unlike pilot 5, pilot 6's base is trained outside the entire January/July pair. The recorded candidate recipe names months 2,3,4,5,6,8,9,10,11,12; the code selects the complement of the outer pair (`research_250/release_worker.py:28-31,74-99`). Thus I found no analogous indirect held-day-label path through the base for pilot 6.
- The 18 new features are per-flight track/stand readouts. `features_adsb.py:106-110` selects input columns without `y` or departure block time. Its search bounds are take-off minus 5,400 s through take-off plus 120 s, inclusive (`:120-141`), and the stand detector receives only the bounded segment. There is no learned cross-day normalization of these features.
- `pilot_screen.py:87-95` jointly permutes all selected feature columns with one row permutation within each airport-date. Since a date belongs to only one fold, this permutation does not move features between corrector train and validation folds. It preserves the joint feature distribution and missingness within the airport-date, not merely each marginal distribution.
- This remains retrospective evaluation with neighbouring days in training and repeated reuse of January/July for research choices. The base can use other supplied movement rows from the held-out source files. That is feature-context sharing, not evidence that departure target labels are used. It is not a temporally embargoed or untouched final test.

Suggested wording: “On January/July 2025 main-lane rows, the square root of mean OOF squared error across two corrector seeds fell from 216.77 to 200.99 s; the corrector held out whole dates and the base held out both source months.”

## Claim 2: row 2 is the cleanest transfer statement

**Verdict: weakened; refuted if read as a fully isolated month holdout of the whole pipeline. B1.**

The arithmetic and direct corrector split are real. Cached arrays reproduce **209.611520131341 -> 193.585230448469**, a **16.026289682872 s** seed-loss gain on 323,262 rows. The mean of the two individually floored prediction arrays scores 193.503760704574 s. The February/June base predictions align with every evaluated main-lane ID and label.

The February/June base itself has appropriate outer-split provenance:

- `research_740_ensemble_holdout/make_run.py:24-38` sets outer months [2,6], inner months [3,9].
- `research_250/release_worker.py:53-72` chooses rounds on an inner split excluding the outer pair; `:79-99` fits on the other ten source months and predicts the outer pair.
- `.cache/ensemble_holdout_2_6/run.json` and `candidate/scores.json` agree: source months [1,3,4,5,7,8,9,10,11,12], 1,078 rounds, main RMSE 209.611520131341. The inherited fallback model does not enter these main-lane outputs (`release_common.py:223-259`).

However, the **corrector's training base** is a different ensemble:

```text
February/June labels
  -> base trained on all source months except January/July
  -> January/July p1 and residual targets (y_JanJul - p1_JanJul)
  -> fitted corrector
  -> February/June evaluated predictions
```

`pilot14_screen.py:77-83` uses `ensemble_baseline` for January/July and the separate [2,6] ensemble for February/June. Its `cross()` fits on those January/July `p1` values and residuals (`:42-50,89-96`). The September candidate's saved recipe confirms February and June were among its training months. A row's own base prediction being out of fold does not remove this indirect path into the second-stage fit.

This issue also exists in pilot 7 (`pilot7_screen.py:42-57,101-118`), and is explicitly acknowledged for the same construction in `PREREG_more_months.md:14-16`. No magnitude or direction of resulting bias is established here; it does not prove that the 16 s gain disappears. It does prevent calling row 2 a clean end-to-end transfer estimate.

The track features themselves do not introduce a separate month-fitted normalizer: they use fixed rules and OSM geometry; airport categories in the corrector come from training only (`pilot14_screen.py:34-39`).

Suggested wording: “A corrector fitted only on January/July rows improves February/June predictions by 16.03 s under the recorded metric. Evaluation-month labels were excluded from the base predicting those months, but were used in the separate base that produced the corrector's January/July training inputs. This is not an outer-held-out test of the entire pipeline.”

If stronger evidence is later requested, exclude February/June labels from **all** base fitting and tuning used to construct the corrector training set, generating the necessary training predictions inside that outer split. Refitting the expensive ensemble merely to repeat the existing split would not resolve B1.

## Claim 3: populations A and B stay separate

**Verdict: confirmed, with the seed-aggregation qualification above.**

`CASE_STUDY.md:25-35,60-79`, `README.md:28-42`, and `BUILD_2026.md:19-21` distinguish main-lane 2025 research scores from all-row 2026 competition scores. I found no statement in those passages that the post-competition 15.8 s should be subtracted from v80's leaderboard score.

Independent arithmetic from the saved January/July ensemble table and its recorded fallback SSE:

| Quantity | Recomputed |
|---|---:|
| Main rows / all rows | 339,046 / 344,419 |
| Fallback rows / row share | 5,373 / 1.560018% |
| Fallback SSE, recorded in `ensemble_baseline.json` | 16,508,456,233.2998 s² |
| Baseline all-row RMSE | 306.902243762314 s |
| All-row RMSE after substituting pilot6 mean seed MSE | 296.140067698420 s |
| Fallback share of SSE before / after | 50.888451% / 54.654386% |

This confirms the draft's 306.9 -> 296.1 arithmetic. It is a composition using recorded fallback SSE and mean seed losses, not a newly scored all-row averaged-prediction artifact. Fallback SSE was not regenerated from raw files.

The first-guess RMSE 428.167801 s, label standard deviation 476.246901 s, and median absolute error 176 s also reproduce from the main-lane cache. The selected v44-v80 scores agree with the local organiser-receipt JSON files; this is receipt inspection, not independent rescoring or live leaderboard verification.

## Claim 4: the README overstates “months the model never saw”

**Verdict: the historical criticism is valid; its description as an outstanding unchanged local sentence is refuted by the reviewed version.**

`CLAIMS_FOR_REVIEW.md:12` still says “Not changed; flagged.” The frozen `README.md:9-10,31-39` already says held-out days or months and gives the split for each result, consistent with `REPRODUCIBILITY.md:79`. Do not request that exact old edit again.

The remaining README problem is substantive: “months never seen” and the purported clean transfer row still need B1's qualification. Also replace “RMSE per departure” with “RMSE on main-lane departures”; RMSE is a population summary, not a per-flight error reduction. I did not inspect or publish the external public repository and make no claim about its current text.

## Claim 5: six rules fixed beforehand and never loosened

**Verdict: weakened for numerical-rule provenance; refuted as a blanket claim about all decisions remaining unchanged. B3.**

I compared the 18 `PREREG_*.md` files, all 17 stored pilot result JSON files, decision implementations for the focal pilots, and Git history. `git log -p` shows that **all 17 older registration files and all 16 older result files first entered Git in the same commit**, `b4949e4`, dated 25 October 2026 01:41:49 +02:00. The initial file additions already contain outcomes and addenda. Pilot16's registration, implementation, and result are untracked. There is no pre-outcome version in this available Git history against which to establish “written before.” File dates and statements inside a document are supporting evidence, not immutable proof. This is not evidence of fabrication.

Pilot16's filesystem chronology is consistent with the declared sequence: registration created/modified 29 October 00:59:27 UTC; validation-array manifest 01:01:42; seed-13 result 01:14:25; pilot16 result 02:03:02. That supports, but cannot independently prove, advance registration. The later freeze preserves the reviewed state, not the chronology before the run.

The stored numerical pass/fail outcomes follow their written criteria. In particular, pilots 8b, 10, 11, 12, 13 and 14 remain failures; I found no evidence in the available history of an original failed numerical gate being edited into a pass. However:

1. **Stopping decision reopened:** `PREREG_daily_reconcile_v2.md:22` says “Fail: it is dropped.” After the failure, `:24-30` instead allows confirmation on further months. Pilot10 proceeds under `PREREG_daily_reconcile_v3.md:3-9,23-26`. Numerical thresholds remain the same, but the original stopping decision did change after an observed failure. Disclose this as an amended continuation decision.
2. **Not one universal six-rule test:** daily reconciliation uses rule 6 “lambda above zero” (`PREREG_daily_reconcile.md:25-27`), whereas the stacker uses “beats base.” Later pilots compare new versus old models without permutation controls. Pilots 15/15b perform selection, with no confirmatory judgement when the default wins. `CASE_STUDY.md:54-56` should describe the pilot5/6/16 rules specifically, followed by experiment-specific variants.
3. **A changed tie policy between new tests:** pilot15 prefers the smaller configuration within 0.05 s (`PREREG_corrector_capacity.md:11-12`); pilot15b, written after pilot15, prefers the default (`PREREG_corrector_capacity_small.md:7-8`). This is declared, not a demonstrated retroactive alteration of pilot15. It did not affect the recorded winner, whose nearest alternative loses 0.339674 s.
4. The README's repository-wide “Every change” claim is too broad even beyond these pilots: the local v80 receipt explicitly names an “owner's retroactive exception” (`results/upbeat-goblin_v80.json`, `recipe`; also `STATUS.md:107-112`). The case study need not audit competition-era policy, but the README should not erase that qualification.

Suggested wording: “The experiment records declare decision rules and retain failures. Available Git history first records the older plans together with their outcomes, so advance timing cannot be independently established here. Pilot8b's stopping decision was amended to allow a further confirmation; its numerical acceptance thresholds were retained.”

## Claim 6: pilot14 fails on rules 3 and 4

**Verdict: confirmed under the recorded comparison; provenance and transfer qualifications remain.**

`pilot14_screen.py:56-71` implements days 1-7, 8-14, 15-21 and 22-end as four folds, jointly across the two months. This matches `PREREG_matched_months.md:12-15`. The frozen plan explicitly makes week blocks the judged arm and the old day-fold number reported only. Available Git history cannot establish when that choice was made relative to its outcome, but there is no evidence here of a hidden switch to report a passing alternative.

I recomputed from the cached cross and week-block prediction arrays:

- Cross 193.585230448469 s, own-month week blocks 191.621039836885 s; gain 1.964190611584 s.
- Gain without the best 100 rows: **-30.270091339923 s²/row**.
- Airport-day bootstrap interval: **[-86.365005129607, 1777.491135994665] s²/row**.
- LTFM contributes **70.421648%** of total SSE improvement; its per-row improvement is 4,184.681922 s². “Carries most of it” is accurate; it is not the only positive airport.

These reproduce `results/pilot14_screen.json:3-58`; the failure is correctly retained and the build command checks for a pass (`pilot14_screen.py:111-112`). The 191.156260684753 day-fold field remains recorded-only in this review, consistent with `REPRODUCIBILITY.md:33-35`.

Week blocks reduce close temporal overlap but do **not** ensure all neighbouring days are absent from training: days 7 and 8, for example, lie on opposite sides of a fold boundary. Correct that stronger sentence in `PREREG_matched_months.md:13` when the author next revises it. The cross comparator also inherits B1, so the comparison is not a clean end-to-end transfer experiment.

## Claim 7: coverage and airport gain are only loosely related

**Verdict: confirmed descriptively; causal interpretation weakened.**

The airport values in `CASE_STUDY.md:74-75` agree with `results/pilot_screen.json` (`coverage`) and `results/pilot6_screen.json` (`airports.*.vs_base`). Recomputing the unweighted Spearman correlation over the ten airports gives **0.721212121212**, as claimed. LIRF has lower coverage and higher gain than LFPG; EGLL's high coverage does not give it EHAM's gain.

Ten airports, different traffic/label distributions, track quality and baseline errors do not establish coverage as the causal determinant. “Coverage is necessary” is too absolute for a corrector that also learns from `p1`, hour, airport and missingness. The LTFM pooled gain is slightly negative, but an unmatched flight can still receive a useful learned correction. Suggested wording: “Higher coverage is associated with larger gains across these ten airports, but coverage alone does not explain their ranking.”

## Claim 8: byte-identical 2026 file, fallback untouched, no score

**Verdict: confirmed for the saved artifact and base comparison; the historical rebuild execution remains recorded evidence.**

I independently hashed and inspected the local output, without rerunning the builder:

```text
SHA-256: acca1ea3c76e7adf2d80016aeaed9a9d18000f23944d4a45201a3c1029d093d5
rows: 670790
main-lane rows: 661713
fallback rows: 9077
all predictions finite: true
fallback predictions exactly equal to the base by unique movement ID: true
```

These match `BUILD_2026.md:5-13` and `.cache/research_730/rebuild_2026/build_report.json`. Equality here was exact, stronger than the builder's `np.allclose` check (`build_2026_final.py:106-108`). “661,713 corrected” means the correction was applied to that population, not necessarily that every resulting value changed.

The input is `.cache/research_800/base_final_predictions.parquet` (`build_2026_final.py:36,98-102`). It is the four-month ensemble base, **not** v80 and **not** the final uploaded file with later hand-built layers. `BUILD_2026.md:19-21` makes that distinction. An identical final-output hash is strong evidence of output identity and prevents silent differences in the output bytes; it cannot establish predictive quality or prove that every historical input/intermediate was identical. The freeze additionally pins the current base. I did not repeat the 28 October rebuild or check the organiser bucket.

No score for this corrected file is supplied in the reviewed evidence, and the build report says `uploaded: false`. That supports “no measured 2026 performance,” not a guarantee of improvement over v80.

## Claim 9: completed pilot16 mismatch is immaterial on January/July

**Verdict: confirmed for the registered 2025 base analogue and metric; weakened if described as an exact deployment test.**

I independently recomputed both arm summaries from the saved sequence predictions and corrector prediction arrays, without calling fit or writing any pilot output. All **59 numeric fields inside the two stored arm objects** agreed within **2.19e-11** absolute difference; all nonnumeric verdict/rule fields agreed. This included per-airport and per-month gains, controls, best-100 removal, both bootstrap intervals, and the secondary arm. It is independent aggregation, not independent retraining.

| Quantity, recorded seed-loss metric | Primary w=0.25 | Secondary w=0.35 |
|---|---:|---:|
| Old base | 216.773463476 | 216.773463476 |
| New base | 215.152981550 | 214.729873706 |
| A: old-base fit, new-base serve | 199.586564882 | 199.228515229 |
| B: new-base fit and serve | 199.485219891 | 199.142630330 |
| A minus B | **0.101344991** | **0.085884899** |

The primary A gain over the new base is 15.566416667950 s, over permutation controls 15.845304804184 s. Gate G0 and all six rules pass; the registered 1.0 s materiality classification is unchanged. The primary harm bootstrap interval is **[3.634489799302, 79.791543654146] s²/row**: this supports a small positive cost, not zero cost. The materiality decision is based on the RMSE point estimate, not a formal predeclared equivalence test.

Specific implementation attacks:

1. **Does A train on the new base? No.** `pilot16_mismatch.py:49-60` uses `y - p_train` and learning-fold `p1 = p_train`. At the call site `:81-85`, A receives `old,new`; B receives `new,new`. No new-base value is an A training feature or target. The held-fold `p1` and additive prediction base are both replaced together.
2. **Are the sequence networks held out? Supported by code and saved provenance.** `sequence_release_v47.py:61,135-161` builds training arrays from the ten source months excluding January/July. Validation uses the training preprocessing (`:99-104,142-145`); `sequence_model.py:56-77,80-88` fits numeric scaling, category mappings and target normalization on training data. Seeds 21,29,37,45 use those same training arrays (`sequence_blend_weight_five.py:58-74`). The frozen manifest lists those ten training source files and the separate January/July validation files. All five prediction tables contain exactly the expected unique validation IDs. No expensive refit was attempted, so this is a provenance/code audit rather than a new execution proof.
3. **Seed-13 replication:** saved component RMSE 224.365325483715 versus 224.548812279854, difference -0.183486796139 s, within the code's 0.5 s gate (`sequence_release_v47.py:175-186`). It is approximate replication, not byte-identical model training.
4. **Blend construction:** `pilot16_mismatch.py:38-40` substitutes the neural residual, retains gate/schedule, then floors. Inserting the old neural residual reproduces the saved old base to 1.818989403546e-12 s. This matches `release_common.py:226-259` at the stored weights.
5. **It is not the full 2026 recipe:** `four_month_base.py:288` uses sequence weight 0.35 and airport weight 0.30; pilot16's primary uses 0.25 and stored airport share 0.20. Its secondary changes only the sequence share. This limitation is properly declared in `PREREG_mismatch.md:19-20,37` and `CASE_STUDY.md:103`, but contradicted by the stronger table label at `CASE_STUDY.md:67` and shorthand “as deployed.” All-year training and 2026 input shift remain outside the experiment.
6. **Rebuilt feature-table gate:** I additionally checked the saved rebuilt January/July table: row order, labels, `ersatz_s`, and `versp_min * 60` versus `ensemble_baseline.schedule` all agree exactly. The preparation script itself only enforces the ID set, labels and `ersatz_s` (`mismatch_prepare.py:52-63`); it reports but does not enforce order, and does not compare schedule. Its gate description should distinguish the script's checks from this additional review check.

For B2's alternative aggregation, averaging the two individually floored cached predictions gives A 199.482942811479, B 199.382937591062, harm **0.100005220417 s** at w=0.25. Thus that aggregation distinction does not overturn the small-mismatch conclusion. It still does not exactly reproduce the deployment's average-before-floor operation.

Suggested wording: “In the January/July 2025 validation analogue at sequence/airport weights 0.25/0.20, fitting on the old base and serving on the sequence base costs 0.101 s in the recorded metric relative to matching the training base. This is below the declared 1.0 s threshold. The full 2026 configuration remains untested.”

## Claim 10: retrospective features and the +120 s boundary

**Verdict: confirmed for the new ADS-B/stand inputs; refuted as a time cutoff for the complete predictor.**

`features_adsb.py:16,120-141` enforces the +120 s boundary before aircraft choice, segment choice, feature calculation and stand readout. Later track points cannot affect those 18 features. The existing boundary test at `tests/test_features_adsb.py:50-52` passes. The extractor may include airborne points inside the window; only selected quantities, such as stop detection and ground-pair distance, explicitly require on-ground status (`features_adsb.py:63-88`). “90 minutes before take-off” in `CASE_STUDY.md:49` omits the two minutes after it.

The **base prediction `p1` has a broader information horizon**. Sequence tensors use preceding and following movements within 90 minutes, including arrival block times (`sequence_features.py:3-8,44-51,62-80`), and the original tabular model also uses retrospective movement context. The origin-mode sequence groups arrivals by ADEP, not their arrival airport (`:36-40`); it is not exclusively local arrival congestion. Thus no claim that all model inputs were available at take-off +120 s is supported. This is a deployment-timing limitation, not a newly demonstrated departure-label leak.

The local saved organiser guidance describes a post-operations task, permits other-row context and open trajectory data, and records no such tactical restriction (`CODEX_HANDOFF_PROMPT.md:64-66,78-85`). This supports the retrospective interpretation. It is a repository transcription, not a live or independently authenticated rules check; merely having take-off time in the input would not itself prove permission for arbitrary later information. No external source was accessed for this local review.

Suggested wording: “The ADS-B/stand extractor uses points from 90 minutes before to two minutes after take-off. The complete base also uses retrospective movement context, including following movements; the system is not a predictor available two minutes after take-off.”

## Claim 11: failed experiments support their lessons

**Verdict: numerical outcomes mostly confirmed; broad explanations weakened, with one erroneous ceiling in supporting evidence.**

Spot checks against the records:

| Case-study item | Evidence and assessment |
|---|---|
| Learned arrival stands | `PREREG_arrival_stands.md:42-49` records 12,638/343,999 arrivals (3.7%), 66 accepted stands and 2.6% departure coverage. Deferred, not a failed fitted model. The broader “Every line has ... a result” should allow descriptive/deferred items. |
| Daily reconciliation | `results/pilot8_screen.json`, `pilot8b_screen.json`, `pilot10_screen.json`: -0.465823, +1.355484 and +0.270500 s, respectively, with the stated failures. “No gain” should be “no variant passed its acceptance criteria.” Pilot10 actually has positive estimated gain and a positive interval. The high correlation is recorded evidence, not a fresh identity check here. |
| More months | `results/pilot9_screen.json:5-12,61-69` confirms +1.475451 s and +1.727653 s in its two comparisons. Pilots11/12 confirm +0.509508/+0.416489 s pooled with January worse. `pilot13_screen.json:9-51,65-107` confirms -0.233424/-0.259598 s. These do not establish the general law “mixing seasons dilutes”: pilot9 helped, and the experiments mix base provenance, training population and seasons. |
| Month matching | The +1.964191 s result and rules 3/4 failure reproduce, as detailed in claim 6. It supports retaining the existing file under that rule, not a universal preference for either own-month or cross-month training. |
| Corrector capacity | `research_730_adsb_learner/results/pilot15_screen.json:3-12` and `research_730_adsb_learner/results/pilot15b_screen.json:3-12`: 600x63 wins among 11 unique tested configurations. Largest and smallest alternatives lose 4.754485 and 2.868913 s. Neither confirmatory stage ran. “Larger overfits” is a plausible interpretation of worse validation error; no training-error comparison here proves that mechanism. Say “larger configurations scored worse on this selection set.” |
| Fallback closure | `PREREG_allrows.md:38-51` distinguishes an invalid target definition from the later descriptive coverage audit. Restrict “tracks cannot reach it” to the current source and matching scheme. Its quoted numerical ceiling is wrong, as detailed below. |

The support for a causal seasonal explanation is additionally limited by the same indirect-label path as B1. Pilot5 uses globally generated day-OOF base predictions to train a second OOF stage on the same fold partition (`pilot5_screen.py:49-65`; `pilot_screen.py:62-80`): base models producing second-stage learning-fold inputs can have trained on the second-stage held fold. Pilots7/9 use reciprocal month-pair bases; pilot11 adds rows whose bases saw January/July; pilot12 pools bases whose training includes the opposite pair (`pilot12_screen.py:50-75`); pilot13 adds January/other-pair inputs whose base saw November/December. These designs are not nested outer validation. Pilot6, pilot16, and the separate own-pair arms do not have that particular cross-pair training-label path. Do not use the weaker designs to overrule the cleaner within-pair findings or infer a universal mechanism.

The case study may keep the observed failures and practical decisions. Suggested lesson: “These particular extra-month configurations did not meet the adoption criteria against the retained corrector. The results do not isolate seasonality from base provenance or establish that more data generally hurts.”

## Further findings and wording corrections

### W1. Confirmed: the freeze tool includes the requested review file

`CODEX_REVIEW_PROMPT.md:30` says this file is outside the freeze. It is not: `freeze_review.py:23-26` excludes only the manifest and diff, then collects `docs/case_study/*`. Creating this authorized review necessarily produces a “new, not in the freeze” finding. Do not repair or rebuild the freeze to hide it. The post-write verification reported exactly this new file, with all original hashes unchanged:

```text
$ python3 docs/case_study/freeze_review.py verify
scope_files: new, not in the freeze docs/case_study/REVIEW_FINDINGS_codex.md
```

Exit status 1 is explained solely by this inventory mismatch. There were no changed or missing original scope/cache files, HEAD movement, tracked-diff changes, Git-status changes, or environment changes reported.

The freeze is also narrower than the full evidence dependency graph. It does not pin `research_740_ensemble_holdout/make_run.py`, `research_250/release_worker.py`, February/June tables/predictions, or pilot14's cached corrector arrays (`freeze_review.py:25-40`). Those were available and inspected locally, but a passing initial freeze cannot certify their unchanged provenance. Describe the freeze as a specified inventory, not every dependency needed for every reviewed check.

### W2. Confirmed: cached replay is not independent fit reproduction

`REPRODUCIBILITY.md:5-6` names wrappers that are not retained in the repository. Changing only `OUTPUT` does not force a new fit: `pilot5_screen.py:28-30`, `pilot14_screen.py:43-45,62-64`, and `pilot16_mismatch.py:45-47` return cached predictions when files exist. `build_2026_final.py:47-49` similarly reuses the feature table. The review prompt correctly warns about this later (`CODEX_REVIEW_PROMPT.md:35-37`).

The 28 October record does not by itself establish whether all wrappers also isolated prediction caches. “Re-run, zero numerical differences” is therefore evidence of reproducible output from supplied inputs/caches, not independently established fresh model training. I did not infer that the author definitely skipped fits. Retain the wrappers or a log of cache isolation if that stronger claim is intended. This review explicitly performed cached aggregation only.

### W3. Confirmed: fallback oracle ceiling is about 0.36 s, not below 0.1 s

`PREREG_allrows.md:49-51` gives 410 matched rows with RMSE 432.1 s, then claims a perfect matched-row model is worth under 0.1 s overall. Those rounded inputs imply removable SSE `410 * 432.1^2 = 76,551,268.1 s²`. With 344,419 rows and baseline all-row RMSE 306.902243762314:

```text
306.902243762314
 - sqrt(306.902243762314^2 - 76551268.1 / 344419)
 = 0.362319461145 seconds
```

This is an oracle upper bound using rounded reported inputs, not an achievable model gain. It does not justify launching another experiment, but “below 0.1 s” is not the arithmetic ceiling and “too small” should not be justified by that number. The narrower case-study statement that matched rows hold about 0.5% of fallback SSE is consistent with those inputs.

### W4. Confirmed: remaining sentence-level corrections

| Location and existing wording | Narrower wording supported by the evidence |
|---|---|
| `CASE_STUDY.md:54`, “Decision rule, written before each run” | “Declared decision rules for the stacker pilots; advance timing is not independently established by the available Git history.” Explain the experiment-specific variants. |
| `CASE_STUDY.md:56`, permutation “breaks their link to the label” | “Breaks the within-airport-day row association while retaining day/airport-level association and the joint feature distribution.” |
| `CASE_STUDY.md:67`, “sequence-net base of the 2026 file” | “Held-out 2025 sequence-base analogue at sequence/airport weights 0.25/0.20.” |
| `CASE_STUDY.md:70-71`, “cleanest statement of transfer” | State the corrector-only transfer result and indirect base-training label path in B1. |
| `CASE_STUDY.md:71-72`, controls “confirm the gain is the track evidence and not extra model capacity” | “The fixed-capacity controls support incremental value of flight-aligned ADS-B/stand inputs under this split.” No universal causal attribution or outer-transfer claim. |
| `CASE_STUDY.md:75`, “Coverage is necessary” | “Coverage is associated with gain across these airports but is not sufficient to explain the differences.” |
| `CASE_STUDY.md:88`, “tracks cannot reach it” | “The current track source and matching scheme cover little of the observed fallback SSE.” |
| `CASE_STUDY.md:89`, “identity verified ... but no gain” | “The aggregate relationship was checked; no reconciliation variant met all adoption criteria.” |
| `CASE_STUDY.md:90`, “mixing seasons dilutes the corrector” | “These extra-month configurations failed adoption; seasonality is one possible explanation, not isolated by the tests.” |
| `CASE_STUDY.md:92`, “larger overfits by up to 4.8 s” | “Larger tested configurations had up to 4.75 s worse January/July selection RMSE.” |
| `CASE_STUDY.md:100`, rows “1, 4 and 5” are day-held-out | Include row 6, and distinguish date-hash folds from contiguous within-month blocks. |
| `README.md:48-50`, “plus five sequence networks ... at the same airport” | “For deployment, five origin-grouped sequence networks replace the five plain networks; arrival tokens are grouped by departure airport.” The table's plain-network bases should remain explicit. |
| `BUILD_2026.md:10`, “main lane equal to the scored v47 recipe” | “Same component substitution as v47, with subsequent sequence/airport blend weights 0.35/0.30.” The v47 replay gate tests 0.25/0.20, not the deployed weights. |
| `BUILD_2026.md:11`, mismatch “costs 0.10 s” | Add “in the 2025 0.25/0.20 validation analogue; the full 2026 configuration was not measured.” |
| `BUILD_2026.md:17`, “so the corrector behaves on 2026 as it did when validated” | “Aggregate correction magnitudes are of similar order; they do not establish comparable errors or calibration on 2026.” |
| `REPRODUCIBILITY.md:43`, 216.77/306.902 described as input of rows “1, 2, 4” | Those are the January/July ensemble statistics. Rows 2 and 4 use the separate February/June main-lane base, 209.611520 s. |

### W5. Confirmed: small registration/implementation discrepancies should be documented

`PREREG_pilot.md:21` says a stop is below 1 m/s, while `features_adsb.py:16,71` uses below 2 knots, approximately 1.029 m/s. `PREREG_stand.md:17` assigns status 0 for no stand or tracks; `features_adsb.py:20-21,37-40,114-116` assigns unmatched tracks 0 and an unmapped/missing stand 8. Neither discrepancy establishes a post-result threshold change or invalidates the reported gains. They do mean “exactly as registered” needs a documented implementation clarification. The frozen implementation should not be silently edited in response to this review.

### W6. Confirmed limitation: bootstrap intervals are conditional

`research_300/incremental.py:34-42` resamples airport-date blocks of already fitted OOF errors. It does not refit models, account for the adaptive sequence of research choices, or resample whole date blocks shared across airports. Thus the intervals describe variability under the chosen block scheme, conditional on fitted predictions. They are not a guarantee of future-year transfer or uncertainty intervals for the full model-development process. No additional bootstrap experiment is required to state that limit.

## Checks performed and remaining limits

- `python3 -B -m unittest discover -s tests`: **225 tests run, OK, 3 skipped**. This is not 225 executed tests plus three additional skips.
- Initial and pre-write freeze verification: **intact**, 152 scope files and 35 cache files, HEAD `510c05a61e`.
- Independent cache arithmetic: pilot6 primary score; pilot14 cross/week scores, failed robustness criteria and LTFM SSE contribution; pilot16 both bases and all 59 numeric arm-summary fields; seed-aggregation alternatives; population conversion; airport coverage/gain correlation.
- Independent artifact checks: 2026 output SHA-256, unique-ID alignment, finite values, lane counts and exact fallback equality; rebuilt January/July IDs/order/labels/first-guess/schedule alignment.
- Inspected code, saved manifests and candidate recipes for the two outer ensembles and five sequence nets. Inspected the available history of every registration/result pair. No source training, raw-label/track reconstruction, model serialization replay, or full 2026 build was repeated.
- Recomputed numbers do not authenticate the original model-fitting history. Six stand columns were not rebuilt. The missing pilot12 day-fold cache was not substituted. Official scores remain supported by local receipts only. No 2026 accuracy claim is available.

The retained evidence supports a substantial within-pair ADS-B corrector gain and a small measured pilot16 mismatch penalty in its stated 2025 analogue. It does not yet support the draft's strongest clean cross-month transfer and independently proven pre-registration claims.
