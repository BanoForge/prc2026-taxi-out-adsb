# Pre-registration: the corrector's train/serve base mismatch (pilot 16)

Written 29 October 2026 by Claude Code, before the held-out sequence-net fits and before any corrector run on a sequence-net base.
Nothing here uploads, publishes or changes the 2026 file.

## Question

The 2026 corrected file applies a corrector that was fitted over held-out predictions of the plain-network ensemble (the validated base of pilots 6 and 14,
"old base") to a base whose neural quarter is five origin-grouped sequence nets ("new base"). Does the corrector's gain survive that change of base?

## Population and split

January/July 2025 main lane, 339,046 rows (population B), the day folds of pilot 6 (`crc32(date) % 4`), seeds 177 and 277, 600 rounds, 63 leaves, the pilot 5/6 second-stage code
and columns (`p1`, `ersatz_s`, `stunde`, `ADEP_mvt` plus the 12 track and 6 stand columns).

Old base: `baseline` of `.cache/sequence_release_v47/validate/ensemble_baseline.parquet` (216.7735).
New base: the same stored held-out components with the neural residual replaced by the mean of five held-out origin sequence nets (seeds 13, 21, 29, 37, 45) fitted on months 2 to 6 and 8 to 12 by `research_260/sequence_release_v47.py`:
`max((1 - gate) * (ersatz_s + (1 - w) * non_neural_residual + w * seq) + gate * schedule, 300)`.
- Primary, `w = 0.25`: the v45 weights, with which the scored v47 recipe was reproduced (`four_month_base.py`, gate G2).
- Secondary, `w = 0.35`: the 2026 file's sequence weight. Its airport-model weight (0.30 against 0.20) cannot be reproduced from the stored components, so this arm is a partial analogue and is reported, not judged.

## Arms (each with the same day folds)

- **A, as deployed**: corrector fitted on the learning folds over the old base (residual `y - p1_old`, column `p1` = old base), applied to the held-out fold with `p1` = new base.
- **B, matched**: corrector fitted and applied over the new base.
- **A-control**: arm A with the 18 ADS-B columns permuted within airport-day (three permutations, as pilot 6).
- Reference: pilot 6 (old/old), +15.78 s, already recorded.

## Decision rules, fixed before any fit

Primary arm (`w = 0.25`):
1. Gate G0: the five held-out sequence nets and the stored components reproduce a new-base RMSE lower than the old base's 216.77 (the sequence nets help on January/July), otherwise the comparison has no meaning and the run is reported as such.
2. Arm A passes the six rules of pilots 5 and 6 against its permutation controls and against the new base (every seed beats the control, both months positive, positive without the best 100 rows, airport-day bootstrap interval above zero, at least 0.3 s, beats the base).
3. The mismatch is called **material** if RMSE(A) exceeds RMSE(B) by more than 1.0 s (about 6 % of the 15.8 s gain), **not material** if by 1.0 s or less. Nothing between is rounded either way.
4. Whatever the outcome, the case study replaces the unmeasured sentence about the mismatch with the measured A and B figures and states which population they are on.

Not judged: the effect on the 2026 file (no labels), the airport-model weight, any other base. No second pass with other weights or seeds if the result is unwelcome.
