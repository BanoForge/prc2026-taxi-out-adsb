# What the top three teams did, and what this project lacks

Written 11 November 2026. Sources: the public READMEs of the three prize-winning teams in the challenge's GitHub organisation
([prc-data-challenge-2026](https://github.com/prc-data-challenge-2026)), read on that day, and this project's own result files.
Nothing of the other teams' code was run here. Every statement about another team is that team's own description, not a
measurement of this project.

## Where the challenge ended

| | Final ranking (organiser, four months) | Public leaderboard (January and July 2026, all rows) |
|---|---:|---:|
| 1st, charming-eel | 176.16 s | 214.75 s (final submission, own README) |
| 2nd, zesty-puzzle | 180.18 s | 221.46 s (own README) |
| 3rd, youthful-giraffe | 183.66 s | 223.31 s (best scored upload, own README) |
| this project, upbeat-goblin | not among the ten ranked teams; score not published | 245.046 s (v80, model score) |

The two columns are not on one scale. The gap that can be compared is the public leaderboard: about 30 s to the winner, about
22 s to third place.

![Public leaderboard score of this project by version, with the top three teams' scores](figures/score_timeline.svg)

## The main difference: where ADS-B enters the model

All three teams and this project used the same open source, the adsb.lol daily archives. The difference is the role it plays.

| | Top teams (own descriptions) | This project |
|---|---|---|
| Role of the track | the central input. The winner states that the moment the track leaves the stand is within 60 s of the recorded block time for 77 to 83 % of departures at well-covered airports, against about 20 % for the Network Manager clock. Second place reports 124 s RMSE on departures with an ADS-B ground clock and 208 s without | during the competition: hand-built layers at single airports (stand detectors at Munich and Amsterdam, partial-track corrections). As per-flight features of a learned model only after the close, in a second-stage corrector |
| Number of track features | about 190 per departure (winner): dwells, reception gaps, path still to go, the state on a time grid from 60 s to 3,600 s before take-off | 12 track columns and 6 stand columns |
| Matching a departure to an aircraft | three passes (winner): callsign confirmed by a runway transition, then the closest unused take-off transition within 120 s, then the same restricted to the aircraft type | one pass, by callsign in a window around take-off |
| Stand positions | learned from the parked position of arriving aircraft, completed with X-Plane layouts (winner) | OpenStreetMap stands; the arrival-based stand map was examined and deferred because of low coverage |

The post-competition corrector of this project confirms the direction: 15 to 30 s on the main lane from 18 columns
(case study, section 4). The top teams show how much further the same source carries when it is built into the model from the start.

![Squared-error gain of the corrector by airport, with the share of departures that match a track](figures/airport_gain.svg)

Coverage is the limit in this project: 0 % of departures match a track at Istanbul, 69 % at Rome, 78 % at Madrid, 89 % at Paris.
Matching passes that do not depend on the callsign are the most direct lever on the three partly covered airports. Istanbul stays
uncovered for everyone: the winner's README says the remaining error is "in places where there is no data".

## Other differences

| Topic | Top teams (own descriptions) | This project |
|---|---|---|
| Labels that are not taxi times | winner: every prediction is a mixture of three recording regimes (schedule copy, previous-day date, normal block time) with dedicated classifiers | a copy gate and Rome-specific rules; the copy pattern was checked at all ten airports and found to carry excess error only at Rome |
| Departures without a Network Manager clock | winner: 30 to 50 % of the squared error, addressed by regime classifiers and an aircraft turnaround from OPDI; second place: label-free rules and an ADS-B link by callsign | a separate fallback lane with 51 % of the squared error on January and July 2025; the corrector leaves it untouched, and the ADS-B test for this lane was closed (matched rows hold 0.5 % of the lane's error) |
| Model scale | winner: 160 neural network jobs on a GPU (ResNet, TabM, RealMLP, neighbour attention), XGBoost second stages; second place: a stacked GBM, neural and Kumo ensemble | 5 LightGBM, 3 CatBoost, 5 networks, 10 per-airport models, trained on a laptop |
| Additional sources | OPDI flight lists and ground events, METAR and ERA5 weather, X-Plane layouts, EUROCONTROL's monthly taxi-out aggregates of the scored months as a calibration (winner) | OpenStreetMap geometry; EUROCONTROL's daily and monthly figures were tested and failed this project's adoption rule |
| Use of the public leaderboard | winner: states that the best leaderboard upload was overfitted and that a different file was submitted as final; second place: leaderboard as a confirmation check with documented exceptions | single-row leaderboard probes were run with the organiser's consent, recorded in a ledger, and excluded from the final file |

## What this project has that is worth keeping

These points are not unique. The second and third teams document nested validation and a claim map of their own.

- A decision rule declared per experiment: better than a permutation control in every seed, positive in every month, still positive
  without the 100 most favourable rows, an airport-day bootstrap interval above zero, at least 0.3 s.
- Failed experiments kept with their numbers (case study, section 5).
- Two rounds of independent review that narrowed the claims; the findings are published next to the case study.
- A record of what was re-run and what is only recorded ([`REPRODUCIBILITY.md`](../case_study/REPRODUCIBILITY.md)).

## What would be tested next, in this order

None of this is done. Each item would need its own declared rule before the run.

1. Matching without the callsign (the winner's second and third pass), measured first as coverage at Rome, Madrid and Paris, then as gain.
2. The track state on a time grid before take-off as corrector columns, instead of 12 summary columns.
3. A regime mixture for the fallback lane, where half of this project's squared error sits.
