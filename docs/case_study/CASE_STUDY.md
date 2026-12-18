# Case study: what open ADS-B ground tracks add to a taxi-out model

Public copy of the reviewed text (freeze v4 of 2 November 2026; first written 28 October 2026, revised after the independent review ([`REVIEW_FINDINGS_codex.md`](REVIEW_FINDINGS_codex.md); round 2: [`review_round2/VERIFICATION_codex.md`](review_round2/VERIFICATION_codex.md)). The earlier frozen versions stay in the private working repository. Companion files: [`REPRODUCIBILITY.md`](REPRODUCIBILITY.md) (what was re-run, with
output), [`CLAIMS_FOR_REVIEW.md`](CLAIMS_FOR_REVIEW.md) (claims that need an independent check), [`example_one_day.py`](example_one_day.py).

Tags used for every number: **[re-run 28 Oct]** the code was run again for this draft and the result file matched the recorded one
field by field; **[run 29 Oct]** a new run of the pre-registered mismatch test (pilot 16), not yet reproduced a second time; **[recorded]** taken from a result file of an earlier run, not re-run now; **[derived]** arithmetic on recorded numbers.

## 1. The problem

A departing aircraft's taxi-out time is the time from the airport's recorded off-block moment to take-off. The PRC Data Challenge 2026
(EUROCONTROL's Performance Review Commission with the OpenSky Network, which reports taxi-out as a performance indicator) asked for it per
departure at ten European airports, learned from the 2,085,047 departures of 2025 and scored by RMSE on January and July 2026.
The take-off time is part of the input, so the task is to infer the airport's recorded block time. The practical reading is
reconstruction: where the airport's record and the Network Manager's off-block clock disagree, which one is right, and by how much?
This is a retrospective estimate, not a forecast made before take-off.

Two facts shape everything below.
- For 98.5 % of the scored departures (339,551 of 344,841) the flight table carries a Network Manager off-block clock (`AOBT_3_flt`), so
  `MVT_TIME - AOBT_3` is a first guess and only the difference to the airport's block time must be predicted (the *main lane*).
  The other 1.5 % (5,290 rows, the *fallback lane*) have no such clock.
- The error is heavy-tailed. On the main-lane rows of January/July 2025 the label has a standard deviation of 476 s, the first guess a
  median absolute error of 176 s (20.5 % of rows within a minute), and the worst 1 % of rows carry 45 % of its squared error. [derived from the restored table, 28 Oct]

## 2. Two populations that must not be mixed

| | A. Competition score | B. Research results |
|---|---|---|
| Rows | all 344,841 departures of January and July **2026**, main and fallback lane | main-lane departures only, **2025** months |
| Labels | hidden; the organiser computes RMSE | known (2025 files) |
| Models | trained on 2025 | trained without the evaluated months (ensemble), corrector by the split stated in each row |
| Use | what the leaderboard showed | all ADS-B research after the competition |

The two RMSEs are not on one scale. On January/July 2025 the fallback rows are 1.6 % of rows but 51 % of the ensemble's squared error, so the
all-row RMSE of the same predictions is 306.9 s against 216.8 s on the main lane (the recorded all-row figure of the held-out ensemble is 306.902). [derived, equal to the recorded value]

## 3. Baseline and approach

**Baseline.** A tabular ensemble predicts the main-lane residual `y - (MVT_TIME - AOBT_3)`: 5 LightGBM, 3 CatBoost, 5 neural networks, 10 per-airport
LightGBM and a gate for block times copied from the schedule; a separate lane for fallback rows. On population B (January/July 2025, 339,046 rows,
ensemble trained without those months): first guess alone 428.2 s, **ensemble 216.8 s**. [first guess: derived now; ensemble: recorded and used as input by the re-runs]

**Competition result.** Hand-built layers on open ADS-B tracks (stand detectors, partial-track corrections), Rome rules and re-tuned blend weights took the all-row score from 266.9 s
(v47) to **245.046 s (v80)** on population A; the share of each is not separable from the scores. Selected milestones, all from the organiser's score receipts in `results/` [re-read 28 Oct]:
v44 272.334, v45 269.475, v46 268.239, v47 266.942, v61 258.940, v62 258.600, v67 256.086, v75 249.391, v77 246.384, v80 245.046.
The four-month final file of the last phase carries no published score.

**After the competition: a learned corrector** (`research_730_adsb_learner/`). Per departure, 12 label-free columns from the aircraft's own
adsb.lol ground track (matched by callsign at the airport from 90 minutes before to 2 minutes after take-off: first and last ground point, speeds, stops,
movement start, distance, gaps) plus 6 columns from a stand detector on OpenStreetMap stands. A residual LightGBM (600 rounds, 63 leaves, learning
rate 0.03, two seeds averaged) learns `y - base` from these, `base`, the first guess, the hour and the airport. Matched share on January/July 2025:
79.7 % of main-lane rows. [rebuilt from tracks 28 Oct: all 12 columns for all 339,046 rows match the stored table within an absolute tolerance of 1e-6, NaNs matching]

**Declared decision rule (stacker pilots 5, 6 and 16).** A change counts only if it (1) beats a permutation control in every seed, (2) is positive in every
month, (3) stays positive after removing the 100 most favourable rows, (4) has an airport-day block-bootstrap 95 % interval above zero,
(5) gains at least 0.3 s RMSE, (6) beats the base. Controls permute the ADS-B columns jointly within each airport-day, which breaks the link between a flight and its own track while keeping that day's joint feature distribution.
Other pilots use variants of this rule (daily reconciliation judges a blend weight above zero as rule 6; later comparisons of a new against an old model have no permutation control; pilots 15 and 15b are selections). What the record establishes is limited: the rules are written in `PREREG_*.md`, but the available git history first records the older plans together with their outcomes in one commit (25 October), so *advance timing cannot be independently verified*. Numerical failures were kept, not turned into passes; one stopping decision was amended after a failure (pilot 8b's "fail: it is dropped" became a confirmation on further months, with the numerical thresholds unchanged).

## 4. Verified results on population B (main lane, RMSE in seconds)

| # | Evaluation | Rows | Split | Base | With corrector | Gain | Status |
|---|---|---:|---|---:|---:|---:|---|
| 1 | January/July 2025 | 339,046 | corrector fitted on other days of the same months (`crc32(date) % 4` day folds); ensemble held out | 216.77 | 200.99 | **+15.8** | [re-run 28 Oct] |
| 2 | February/June 2025, corrector fitted only on January/July rows | 323,262 | corrector fitted on all January/July rows, applied to February/June; the February/June base is outer-held-out, but the January/July base that trains the corrector was fitted on February/June labels (see below) | 209.61 | 193.59 | **+16.0** | [re-run 28 Oct] (pilot 14, arm "cross") |
| 3 | four months, trained on one pair, applied to the other | 662,308 | both directions; **weaker base** (a single 91-feature LightGBM, left-pair-out) | 220.24 | 205.04 | +15.2 | [re-run 28 Oct] (pilot 7) |
| 4 | February/June, corrector fitted on its own months | 323,262 | contiguous week blocks | 209.61 | 191.62 | +18.0 | [re-run 28 Oct]; day folds give 191.16 [recorded] |
| 5 | November/December 2025, own months | 320,397 | day folds | 194.38 | 164.66 | +29.7 | [recorded] (pilot 13) |
| 6 | January/July 2025, corrector fitted over the old base, served over a held-out sequence-net base (analogue of the 2026 base at sequence/airport weights 0.25/0.20) | 339,046 | as row 1; five held-out sequence nets replace the neural quarter | 215.15 | 199.59 | +15.6 | [run 29 Oct] (pilot 16) |

Rows 1, 2, 4, 5 and 6 use the production-strength ensemble as base (rows 1, 2, 4, 5 with the plain-network quarter, row 6 with the sequence nets); row 3 does not. Row 1 is *held-out days*, not held-out months, and day folds put
neighbouring days into training; row 4 shows the effect of that choice on February/June (191.16 with day folds, 191.62 with week blocks). Row 2 is the
one of the transfer tests but **not an end-to-end holdout**: the January/July base predictions that train the corrector come from an ensemble fitted on February/June labels, so those labels reach the corrector indirectly. The bias this causes is not measured, and the same construction holds for row 3 (pilot 7). The accurate description is a corrector-level cross-month evaluation, conditional on precomputed bases; a clean test would build the corrector's training predictions without any February/June label. The fixed-capacity controls support the incremental value of flight-aligned ADS-B and stand inputs under this split: on row 1, the same second stage without the ADS-B columns is
216.90 (base 216.77) and permuted columns give 217.03. [recorded, re-run 28 Oct]

**Metric.** The gains above use the square root of the mean over rows of the seed-mean squared error, the statistic the pilots record. The RMSE of the seed-averaged prediction is slightly lower: row 1 200.89 (+15.88), row 2 193.50 (+16.11), row 6 as served 199.48 and matched 199.38 (difference 0.10). The deployed file averages raw corrections and floors once, so neither number is exactly the deployed aggregation. [re-computed 29 Oct, matches the reviewer's figures]

Where it helps (row 1, MSE gain per row): EHAM 12,819; LSZH 12,121; EDDF 10,923; EDDM 10,734; LEBL 9,604; EGLL 5,865; LIRF 5,538; LEMD 2,084;
LFPG 1,311; LTFM -64. Gains are largest at the five airports where 98 to 99 % of rows match a track, nil where none do (LTFM) and small at LEMD (77.9 % matched) and LFPG (89.4 %). Coverage goes with gain across these ten airports (Spearman 0.72) but does not rank them: EGLL matches 98.7 % and gains about half of EHAM; LIRF (68.5 %) gains more than LFPG. With ten airports and different traffic, track quality and base errors, this says nothing about cause. [recorded]

**Translation to the all-row scale (derived, not measured).** The corrector leaves fallback rows unchanged. Applying row 1 to January/July 2025 gives all-row
RMSE 306.9 -> 296.1 s (fallback share of squared error 51 % -> 55 %). The 2026 file built by the same code (four-month base plus this corrector,
670,790 rows, 661,713 main-lane rows corrected) has **no score**: no 2026 label exists outside the organiser.

## 5. What did not work, and what it taught

Each line has a written plan where one was made (`research_730_adsb_learner/PREREG_*.md`, with the timing caveat of section 3) and a result in `experiments.csv`; the first item is a deferred, descriptive audit [recorded].

| Test | Outcome | Lesson |
|---|---|---|
| Learn stand positions from arriving aircraft | deferred: parked positions exist for 3.7 % of arrivals, 2.6 % of departures covered | coverage decides before accuracy does |
| ADS-B columns for fallback rows | void as registered (the first guess is undefined there); later closed: 410 of 5,373 rows match a track and hold 0.5 % of the lane's squared error; a perfect model on those rows would be worth about 0.36 s overall (the registration's "under 0.1 s" was an arithmetic error, corrected 29 Oct) | the current track source and matching scheme reach little of the fallback tail, which sits in a few records without callsigns |
| Daily delay reconciliation (EUROCONTROL's published daily figure) | aggregate relationship checked (correlation 0.99989), no variant met all adoption criteria: -0.47 s (all airports), +1.36 s without Rome (rule 4 fails), +0.27 s on three more months (under 0.3 s) | a checked relationship is not a gain; the post-hoc "without Rome" idea had to be registered as its own test and failed it |
| More training months, near or far (pilots 9, 11, 12, 13) | five months instead of two: +1.5 s on the weak base, still behind the two-month result on the ensemble; adding months to the ensemble-based corrector: +0.5 s and +0.4 s with January worse (-147, -93 MSE per row); adding January or all months for November/December: -0.23 s and -0.26 s | these extra-month configurations failed adoption; seasonality is one possible explanation, not isolated by the tests (base provenance and training population changed as well) |
| Corrector fitted on its own months, February/June (pilot 14) | +1.96 s, fails rules 3 and 4: one airport (LTFM, +4,185) carries it | a pooled gain can be one airport's extremes |
| Corrector size (11 configurations) | the default 600 x 63 is best; larger configurations scored up to 4.75 s worse on January/July (the selection set), smaller up to 2.87 s worse | stop tuning |
| Rome's schedule-copy logic at the other nine airports (competition era) | the block time equals the schedule within a minute on 7 to 21 % of departures at every airport, but those rows carry excess error only at Rome (error share 2.85 times row share, at most 1.3 elsewhere) | a label quirk is local until shown otherwise |

## 6. Limitations

- **Retrospective, not predictive.** The ADS-B and stand features use the track up to two minutes after take-off. The base also uses retrospective movement context, including the 90 minutes of following movements and arrival block times of the sequence nets, so the complete system is not a predictor available two minutes after take-off. It reconstructs a recorded time; it does not forecast one.
- **Coverage.** Track match is 79.7 % of main-lane rows in the 2025 training months and 75.5 % to 84.5 % per 2026 month. By airport (2025): 0 % at LTFM, 68.5 % LIRF, 77.9 % LEMD, 89.4 % LFPG, 97.8 to 98.9 % at the other six. The stand readout reaches 9 % of rows.
- **The fallback lane is untouched** and holds half the squared error on January/July 2025.
- **Splits.** Rows 1, 5 and 6 hold out whole dates (hashed day folds) of months the corrector trained on; row 4 holds out contiguous week blocks, which still have neighbouring days on both sides of a block boundary. Rows 2 and 3 test unseen months only at the corrector level (row 2 with the full ensemble, one direction, one pair of months; row 3 with single-LightGBM bases, both directions): see the end-to-end caveat in section 4.
- **One year.** All validation is 2025. For 2026 the evidence is label-free: the correction is -6.9 s on average (mean absolute 54.7 s) against -7.5 s (47.2 s) out of fold in 2025. [recorded]
- **Train/serve mismatch, measured on 2025 only.** The corrector is fitted over the held-out predictions of the plain-network ensemble, but the 2026 file serves it over a base whose neural quarter is five sequence networks. On January/July 2025 (row 6) the sequence base alone is 215.15 (old base 216.77); the corrector fitted on the old base and served over the new gives 199.59, fitted on the new base itself 199.49: serving over the new base costs 0.10 s, below the 1.0 s threshold set in advance, and all six rules pass against permutation controls (+15.85 s over control). [run 29 Oct]
  Not covered: the 2026 file also uses the sequence weight 0.35 and an airport-model weight of 0.30 (a partial analogue at sequence weight 0.35 costs 0.09 s), models trained on all twelve months, and 2026 inputs. Those stay unmeasured.
- **Single track source** (adsb.lol receivers), matched by the callsign in the challenge's flight table.
- **Intervals are conditional.** The airport-day block bootstrap resamples already fitted out-of-fold errors. It does not refit models, does not account for the sequence of research choices made on these months, and does not resample whole dates across airports.
- **Implementation against registration.** The track feature code treats a speed below 2 knots (about 1.03 m/s) as a stop, where the pilot registration says 1 m/s; unmatched tracks get stand status 0 and an unmapped stand 8, where the stand registration assigns 0 to both. Neither is shown to have been changed after a result. The reported gains describe the implemented settings; their difference from a run with the registration's literal settings has not been measured, and "exactly as registered" is not accurate.

## 7. Inputs and licences

Code GPLv3. adsb.lol daily archives ODbL (attribution "adsb.lol contributors"). OpenStreetMap geometry ODbL. The challenge files are issued per team and are
not redistributed; the example prints aggregates only.

## 8. Small example

`python3 -u -B docs/case_study/example_one_day.py` (needs the team's challenge files and two adsb.lol day files; runs in well under a minute). It prints, for one day
at all ten airports, how each track feature correlates with the taxi time and, for January/July days, what the corrector did that day. The recorded output
for 9 January 2025 is in `REPRODUCIBILITY.md`; on that day the corrector gains 25.4 s overall, from +70.9 s at LSZH to -1.9 s at LFPG, which is larger than the pooled +15.8 s.
