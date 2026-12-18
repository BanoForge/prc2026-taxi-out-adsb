# Taxi-out time prediction with ADS-B ground tracks

Predicting how long a departing aircraft taxis, from off-block to take-off, at ten European airports
(EDDF, EDDM, EGLL, EHAM, LEBL, LEMD, LFPG, LIRF, LSZH, LTFM). The project started as team
**upbeat-goblin**'s entry to the [PRC Data Challenge 2026](https://ansperformance.eu/) of the EUROCONTROL
Performance Review Commission and the OpenSky Network, and continued after the challenge closed on
14 October 2026 with one question: how much do open ADS-B ground tracks add to a strong tabular model?

**Answer: about 15 to 30 seconds of RMSE on main-lane departures**, measured on held-out days or months of 2025. The cross-month test (corrector fitted on January/July only, applied to
February/June) gains 16.0 seconds; it is not a fully isolated holdout, because the base predictions that trained the corrector came from an ensemble that had seen the February/June labels. Details and splits: [`docs/case_study/CASE_STUDY.md`](docs/case_study/CASE_STUDY.md).

![Main-lane RMSE with and without the ADS-B corrector on five 2025 evaluations](docs/showcase/figures/corrector_gain.svg)

## Start here

- **The case study** (problem, splits, results, what failed, limitations; reviewed twice by an independent model, its findings included):
  [`docs/case_study/CASE_STUDY.md`](docs/case_study/CASE_STUDY.md), with [`REPRODUCIBILITY.md`](docs/case_study/REPRODUCIBILITY.md).
- **How the top three teams did it, and what this project lacks:** [`docs/showcase/COMPARISON_top_teams.md`](docs/showcase/COMPARISON_top_teams.md).
- **Where the challenge ended:** the best model score of this project on the public leaderboard was 245.046 s; the winning team's
  public-leaderboard score was 214.7 s. This project is not among the ten ranked teams of the final ranking.
- **The frozen competition release:** [prc-data-challenge-2026/upbeat-goblin](https://github.com/prc-data-challenge-2026/upbeat-goblin).

## Results

Main-lane RMSE in seconds (departures with a Network Manager off-block clock, about 98 % of all rows),
on 2025 months. The ensemble is held out of every evaluated month; the corrector's split differs per row:

| Evaluated months | Corrector fitted on | Ensemble alone | Ensemble + ADS-B corrector | Gain |
|---|---|---:|---:|---:|
| January / July | other days of the same months | 216.8 | 201.0 | **+15.8** |
| February / June | January / July rows only (indirect base-label exposure, see note) | 209.6 | 193.6 | **+16.0** |
| February / June | week blocks of its own months | 209.6 | 191.6 | **+18.0** |
| November / December | other days of the same months | 194.4 | 164.7 | **+29.7** |
| Four months, one pair fitted, the other evaluated (weaker single-model base) | the other pair | 220.2 | 205.0 | **+15.2** |

The second row evaluates months the corrector was not fitted on, only at the corrector level and with indirect base-label exposure (see the note above); the weaker-base pilot 7 test in the case study does the same in both directions. The other full-ensemble rows are held-out days of months it did train on.

Validation values use the square root of the mean seed MSE; the deployed file averages raw corrections before applying the floor, a different aggregation (metric paragraph in [`docs/case_study/CASE_STUDY.md`](docs/case_study/CASE_STUDY.md), section 4).
During the challenge the best leaderboard score was 245.046 s RMSE (all rows of January and July 2026,
version v80). The leaderboard scores all rows, including the rare departures without an off-block clock,
so it is not on the same scale as the table above.

## How it works

Two stages.

1. **Base ensemble** (`main_model.py`, `research_250/`, `research_260/`): five LightGBM, three CatBoost and
   five neural networks, ten per-airport models and a reporting gate. In the 2026 file five origin-grouped
   sequence networks replace the five plain networks (the validation tables above use the plain-network base);
   arrival tokens are grouped by departure airport. It predicts the gap between the airport's block time and the
   Network Manager's off-block clock. A separate fallback lane handles departures without that clock.
2. **ADS-B corrector** (`research_730_adsb_learner/`): a residual LightGBM over the base's prediction.
   Twelve columns come from the aircraft's own ground track in the public
   [adsb.lol](https://adsb.lol) archive, matched by callsign (first and last ground point, speeds, stops,
   movement start, distance, gaps); six more come from a stand detector built on OpenStreetMap stands.

Changes were judged against rules declared in `PREREG*.md` in each research folder (the competition-era v80 receipt records one retroactive exception, and the available git history cannot prove that later plans preceded their runs; see section 3 of [`docs/case_study/CASE_STUDY.md`](docs/case_study/CASE_STUDY.md)): better in
every seed and every month, still better without the 100 most favourable flights, an airport-day bootstrap
interval above zero, and at least 0.3 s. Ideas that failed are kept with their numbers. The full account of
the ADS-B work, including fifteen tests and what they settled, is
[`research_730_adsb_learner/REPORT.md`](research_730_adsb_learner/REPORT.md).

## Repository layout

| Path | Contents |
|---|---|
| `main_model.py`, `neural_model.py`, `features_*.py`, `submission.py` | the base model, its features and the submission format checks |
| `research_*/` | one folder per question: code, pre-registrations, results (map: [`RESEARCH_INDEX.md`](RESEARCH_INDEX.md)) |
| `research_730_adsb_learner/` | the ADS-B features, the corrector pilots and the 2026 build |
| `adsb-lol/` | download and extraction of the adsb.lol daily archives |
| `geometry/` | OpenStreetMap airport geometry (ODbL) |
| `docs/case_study/` | the case study, its reproducibility record and the review findings |
| `docs/showcase/` | figures (built by `make_figures.py` from the committed result files) and the comparison with the top teams |
| `tests/` | unit tests (`python3 -B -m unittest discover -s tests`) |
## Reproducing

1. Python 3.9 with the pinned packages: `pip install -r requirements.txt`. On macOS import torch before the
   tree libraries (the scripts do).
2. The challenge data is **not included**; it is issued per team. See [`data/README.md`](data/README.md) and
   [`SETUP.md`](SETUP.md).
3. Tracks: `research_730_adsb_learner/fetch_months_loop.sh <YYYY-MM> ...` downloads and extracts the adsb.lol
   days (about 3.3 GB read per day, 12 MB kept).
4. The base ensemble: `research_250/release_pipeline.py` (about 8 hours on a laptop). The corrector and the
   2026 file: `research_730_adsb_learner/build_2026_final.py table`, then `build`.

Trained weights are not in the repository.

## Data and licences

Code: GPLv3 (`LICENSE`). ADS-B tracks: adsb.lol contributors, ODbL 1.0. Airport geometry: OpenStreetMap
contributors, ODbL 1.0. The challenge data belongs to its publishers and is not redistributed here.
