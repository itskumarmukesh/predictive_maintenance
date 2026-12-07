# Predictive Maintenance: Remaining Useful Life of Turbofan Engines (NASA C-MAPSS)

Predict how many flight cycles a jet engine has left before failure from its sensor history, so maintenance can be scheduled before a breakdown without wasting usable life.

**Status:** the FD001 pipeline is complete and evaluated once on the official test set. Next: FD002-FD004 (six flight conditions), a failure-warning classifier, sequence models, uncertainty and drift monitoring, and a second dataset.

## Result (FD001 test set, one prediction per engine at its last cycle)

| | RMSE | MAE | NASA score |
|---|---|---|---|
| Constant baseline | 43.1 | 35.9 | 33,629 |
| Age-only baseline | 36.8 | 28.0 | 23,170 |
| **Final model** | **11.5** | **8.8** | **210.0** |
| Validation estimate, made before looking at the test set | 12.2 | 8.6 | 243.5 (per 100 engines) |

Lower is better. The NASA score punishes late predictions (more life predicted than there is) more than early ones.

![True vs predicted RUL on the test engines](reports/figures/19_final_true_vs_predicted.png)

## Problem

Given the sensor and operating history of an engine up to its current cycle, estimate its Remaining Useful Life (RUL) in cycles. Too early wastes money, too late risks an in-service failure, so late errors are the dangerous ones.

## Data

NASA C-MAPSS turbofan degradation simulation, subset FD001 (100 training and 100 test engines, one operating condition, one fault mode). The files are not stored here: see `data/README.md` for the source, download date, licence note and the discrepancies found (NASA's readme swaps the engine counts of FD004). The data is simulated, not from real engines.

## Approach

- **Sensors:** 14 of the 21 sensors carry wear information; 7 are parked (constant inside a flight condition, or flickering by one display step).
- **Features, per cycle:** each sensor minus the engine's own starting level (mean of its first 10 readings), the raw sensor value, the cycle number, and the speed of change over the last 60 cycles. Every feature uses only the past (unit tests prove it).
- **Target:** RUL capped at 125 cycles, because early in life the sensors show no wear.
- **Model:** gradient boosting (scikit-learn), default settings.
- **Post-processing:** the average of the last 3 predictions, each moved forward in time by the cycles elapsed, which removes noise without adding lag.

## Validation: what I did to keep the numbers honest

- 5-fold split **by engine**, never by row.
- A scorer that mimics the test: cut-offs with at least 30 observed cycles and a true RUL between 7 and 145, every engine counting equally. The two baselines scored this way landed within about 2 RMSE of their real test scores.
- Decision rules fixed before looking (a change needs to be at least 0.3 RMSE better and better in all 5 folds), and the test set used once, after everything was frozen.
- Why splitting by engine matters: with a 30-cycle rolling average, a random row split reports RMSE 10.0, while the honest engine split gives 23.5.

## How the validation RMSE improved

| Step | RMSE |
|---|---|
| Random forest on raw sensors | 22.6 |
| + change from each engine's own starting level | 19.0 |
| + raw sensors | 17.5 |
| + cycle number | 16.3 |
| Gradient boosting instead of random forest | 15.6 |
| + smoothing the predictions over time | 13.9 |
| + speed-of-wear features (final) | 12.2 |

## What the data showed

- Sensors stay flat for roughly the first half of an engine's life, then drift, faster near the end.
- Engines start at different levels (unknown initial wear), so each engine's change from its own start matters more than the raw value alone.
- Two sensors (s9, s14) rise steeply near failure in about 6 of 10 engines and stay flat in the rest.
- With six flight conditions (FD002/FD004), sensor values jump by condition far more than by wear and must be normalised per condition.

## Where the model fails

- It is accurate near failure (RMSE about 6 in the last 30 cycles in validation) and weakest 31 to 100 cycles before failure, where it tends to be late.
- Engines that wear out quickly but have been observed for only 70 to 80 cycles still look healthy and get late predictions. The two largest test errors (engines 67 and 50) are exactly this case and produce roughly 30% of the NASA score.
- Predictions never exceed 125 by design, so engines with a true RUL above 125 are underestimated.

![Bias by engine lifetime](reports/figures/14_bias_vs_lifetime.png)

## Limitations

- Simulated data, one operating condition and one fault mode so far (FD001 only).
- Only 100 test engines: differences below about 1 RMSE between models are not meaningful.
- The validation slice (true RUL 7 to 145) was shaped by the range of the test labels; this is logged in `docs/journal.md`. No test predictions were used for any decision.
- Many comparisons were made on the validation data, so validation scores are slightly optimistic.
- No uncertainty estimates and no drift monitoring yet.

## Reproduce

1. Download `CMAPSSData.zip` (link in `data/README.md`) and unzip it into `data/raw/`.
2. Create the environment: Python <3.14.9: run `python --version`>, then `pip install -r requirements.txt`.
3. `python -m pytest -q` runs the 21 tests.
4. `python -m scripts.evaluate_fd001` reproduces the headline result (`RMSE 11.5 | MAE 8.8 | NASA score 210.0`).
5. Notebooks `01` to `19` in `notebooks/` tell the story in order; `docs/journal.md` is my learning log.

## Repository layout

    data/             data notes (raw files are not committed)
    notebooks/        the analysis, in order (01 data validation ... 19 final evaluation)
    src/              reusable code: loading, features, metrics, validation, pipeline
    tests/            unit tests (21)
    scripts/          one-command reproduction of the headline result
    reports/figures/  charts used in this README
    docs/journal.md   decisions, mistakes and lessons