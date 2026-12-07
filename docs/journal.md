## Phase 2A: one engine (2026-12-02)
**Did:** Moved the loading code into src/cmapss.py, plotted every varying sensor of engine 1 (192 cycles), ranked sensors by Spearman correlation with cycle.

**Saw:** Sensors are flat for about the first 100 cycles, then drift, faster near the end. Up: s2 s3 s4 s8 s11 s13 s15 s17. Down: s7 s9 s12 s14 s20 s21. s6 is constant inside engine 1 but has two values over the whole file.

**Surprised me:** s9 and s14 drift down in engine 1, yet their file-wide maxima (9244, 8293) are far above engine 1's, so other engines must differ.

**Lessons:** A warning (ConstantInputWarning) pointed to a real finding. Constant inside one engine does not mean constant overall. My guess about which sensor would show an offset label was wrong; plots beat guesses.

## Phase 2B: ten engines (2026-12-02)
**Did:** Built cycles_to_failure and life_pct for training engines; plotted 4 sensors for 10 random engines (fixed seed), smoothed, aligned at start and at failure.

**Saw:** Aligned at failure the engines share one degradation shape; aligned at start they fan out. s11 and s12 behave the same in all 10. s9 and s14 split engines into two groups (about 6 rise steeply, about 4 stay flat). Start levels differ across engines but end levels are similar. s6 = 21.60 appears mostly early in life.

**Lessons:** One engine can mislead (engine 1 was in the flat group). Align by time-to-failure to compare engines. cycles_to_failure and life_pct use the final cycle, so they are for plots and labels only, never model inputs. Rolling means look backwards only and must be computed per engine.

## Phase 2C: all 100 engines (2026-12-02)
**Did:** Computed the Spearman trend of each of 14 sensors against cycle inside every FD001 training engine (s6 parked), summarised it and drew a boxplot.

**Saw:** s11 s4 s15 s2 s3 s17 rise and s12 s7 s20 s21 fall in 98-100% of engines.
s8 and s13 rise in about 80%. s9 and s14 split (59% / 55% rising, 8% / 26% falling).
s8-s13 and s9-s14 look like twin sensors.

**Decisions:** Keep all 14 sensors for first models. Do not drop s9 / s14: very informative for the ~55-60% of engines where they rise steeply near failure. Decide what to drop by experiment (with/without), not by correlation alone. s6 parked.

**Lessons:** Per-engine statistics reveal disagreements that pooled numbers hide.

## Phase 2D addendum: sensors inside conditions (2026-12-02)
**Saw:** Inside every flight condition, s1, s5, s18 and s19 take a single value, so they only identify the condition. s10 (5 of 6 conditions) and s16 (1 of 6) flip between two neighbouring values one display step (0.01) apart, e.g. 1.02 / 1.03, like s6 in FD001. That is rounding flicker, not real movement (untested whether the flicker relates to wear).

**Decision:** Core sensor set of 14 for all subsets: s2 s3 s4 s7 s8 s9 s11 s12 s13 s14 s15 s17 s20 s21. Parked: s6, s10, s16 (flicker) and s1, s5, s18, s19 (constant inside conditions). Parked sensors can be re-tested later by experiment.

**Corrects:** Item 6 of the Phase 2 summary now reads: "s1, s5, s18, s19 carry no wear information (constant inside each flight condition); s6, s10, s16 flicker by one display step and are parked."

**Lessons:** I first mislabelled these sensors because I used min instead of max
across conditions. A bounds check (a sensor constant in every condition has at most 6 values) exposed it, and a per-condition table settled it.
 

## Phase 2 summary: what the data taught me (for the final report)
1. Engines run normally for about the first half of life, then degrade, faster near the end.
2. Aligned at failure, engines share one degradation shape; aligned at the start they do not (lifetimes 128-362 cycles).
3. Engines start at different levels (unknown initial wear), so change from an engine's own baseline may matter more than the raw value.
4. s11 s4 s15 s2 s3 s17 rise and s12 s7 s20 s21 fall consistently; s8/s13 mostly; s9/s14 split the fleet into two groups (about 6 in 10 rise steeply).
5. s8-s13 and s9-s14 look like twin sensors.
6. s1, s5, s18 are copies of the flight condition (one value per condition), so carry no wear information; s10, s16, s19 need checking; s6 is parked.
7. FD002/FD004 need per-condition normalization; FD001/FD003 have one condition.
8. Sensor readings are noisy, so smoothing is needed.
9. Shortest test histories (31 / 21 / 38 / 19 cycles) limit window length.
10. cycles_to_failure and life_pct must never be model inputs (leakage).

## Phase 3A: metrics and tests (2026-12-02)
**Did:** Wrote rmse, mae and nasa_score in src/metrics.py and five unit tests in tests/test_metrics.py. All 5 pass (python -m pytest -q).

**Break test:** <which tests failed when I changed 13.0 to 10.0 in the early cost>

**Lessons:** A metric with a bug corrupts every later result without any error, and tests with hand-checkable numbers are cheap insurance. RMSE and MAE cannot tell early from late; the NASA score can. Run tests from the project root with python -m pytest.

## Phase 3B: the RUL target (2026-12-02)
**Did:** Defined rul = last cycle - current cycle for training engines, drew true vs capped (125) RUL for the shortest, typical and longest engine, and counted how much data sits above caps 100 / 125 / 150.

**Saw:** Share of training rows above the cap: 51.0% / 38.9% / 27.2% (cap 100 / 125 / 150). Test engines with true RUL above the cap: 33 / 11 / 0 of 100. The 125 figure matched my own arithmetic: (20631 - 100 x 126) / 20631. Long-lived engines spend most of their life on the flat part of the capped target.

**Decisions:** Default cap 125, to be compared with 100 and 150 by grouped validation in Phase 5, never chosen from test counts. rul is a label, never an input.

**Lessons:** Training rows and test engines are different populations: 38.9% of
training rows have RUL above 125 but only 11% of test engines do, because test engines are cut off at a random point. Validation must mimic this.

## Test-set log (every look at test data or test labels)
- Phase 1: described RUL_FD001 (mean 75.5, range 7-145) and test lifetimes. Descriptive only.
- Phase 3B: counted test engines above RUL caps 100 / 125 / 150 (33 / 11 / 0). Descriptive only; the cap will be chosen by validation in Phase 5, not from these counts.

## Phase 3C: baselines (2026-12-02)
**Did:** Built two baselines (constant 86.8; age-only = mean life 206.3 minus current cycle, kept in [0, 125]) and scored them the official way: one prediction per FD001 test engine at its last cycle.

**Saw:**
| baseline | RMSE | MAE | NASA score | engines predicted late |
|---|---|---|---|---|
| constant | 43.1 | 35.9 | 33,629 | 50 |
| age only | 36.8 | 28.0 | 23,170 | 54 |
My prediction for the constant RMSE (43.1) was exact. I expected age-only near 44 (its unclipped error is average life minus the engine's own life); clipping to [0, 125] brought it down to 36.8.

**Lessons:** Predicting a number before running code is a good test of understanding: when it is exact I understand the code, when it is off I learn something (here, that the clip matters). Age alone leaves an RMSE near 37 because engine lifetimes differ by about 44 cycles. The NASA score is dominated by engines near failure that are predicted far from failure.

## Test-set log (add this line to the existing list)
- Phase 3C: scored the constant and age-only baselines on FD001 test at the last cycle (RMSE 43.1 / 36.8). Both use training data only and have no tuned settings.

## Phase 4A: why split by engine (2026-12-02)
**Did:** Compared a row-wise 5-fold split (shuffled KFold) with an engine-wise one (GroupKFold) using a random forest (50 trees) on the 14 raw core sensors, capped RUL target, all FD001 training rows.

**Saw:** Row-wise: all 100 engines appear in both training and validation in every fold. Engine-wise: 0. Mean RMSE: row-wise 18.2 (folds 18.0-18.4), engine-wise 18.8 (folds 18.2-19.9).

**Surprised me:** I expected a clear gap and got 0.6, smaller than the spread between engine-wise folds (1.7). My explanation, not yet tested: raw single-cycle readings are noisy, so neighbouring cycles are not near copies of each other. Row-wise folds look suspiciously uniform because each contains every engine; engine-wise folds show how much harder some groups of engines are.

**Decisions:** Always validate by engine (GroupKFold), whatever the leak size on one feature set. Report the mean and the fold spread.

**Lessons:** A small leak on one feature set says nothing about the next one. The safe habit costs nothing. My prediction was wrong, and the data corrected it.

## Phase 4B: smoothing and the leak (2026-12-02)
**Did:** Replaced raw core sensors by trailing averages over windows 1, 10 and 30 (past only, per engine) and compared row-wise and engine-wise validation (random forest, 50 trees, capped RUL, FD001).

**Saw:** Window 1 reproduces notebook 07 (18.2 / 18.8). Row-wise RMSE: 18.2, 12.9, 10.0.
Engine-wise RMSE: 18.8, 20.0, 23.5. Leak gap: 0.6, 7.1, 13.5. Fold spread at window 30: 2.0.

**Lessons:** The two validations gave opposite advice: row-wise says smoothing helps a lot, engine-wise says it hurts. Choosing by row-wise validation would have meant believing 10.0 while the honest error is 23.5. The leak grows with how much neighbouring rows resemble each other. My prediction that the gap would widen was right; I had not expected smoothing to hurt honest error.

## Phase 4C: tested features and baseline-relative features (2026-12-02)
**Did:** Moved the feature code into src/features.py with 5 tests (including "changing the future does not change the past") and cross_validate into src/validation.py. Tested delta features (smoothed sensor minus the engine's own starting level, the mean of its first 10 readings, computed causally) at windows 1 / 10 / 30.

**Saw:** pytest: 10 passed. Engine-wise RMSE absolute vs delta: 18.8 -> 15.1, 20.0 -> 15.1, 23.5 -> 16.7. Leak gap absolute vs delta: 0.6 -> 0.5, 7.1 -> 7.2, 13.5 -> 12.0.
Fold spread rose from 1.6 / 1.5 / 2.0 to 3.6 / 4.9 / 5.1. Row-wise RMSE with delta features: 14.6, 7.9, 4.7.

**What I got wrong:** I predicted the leak gap would shrink. It did not. My explanation mixed two mechanisms: engine offsets hurt honest error (removing them helped at every window), but the leak comes from near-duplicate neighbouring rows, and subtracting the same constant from every row of an engine cannot make neighbours less alike.

## Phase 4D: which features earn their place (2026-12-02)
**Did:** Compared six feature sets with engine-wise validation only (same 5 folds for every set; random forest, 50 trees, capped RUL, all FD001 training rows) and counted in how many folds each set beat set B.

**Saw:** Mean RMSE (best fold to worst fold): A raw 18.8 (18.2-19.9), B delta k=10 15.1 (13.4-17.0), C delta k=20 15.1 (13.7-16.5), D delta k=5 15.0 (13.8-16.6), E delta+raw 13.8 (12.7-15.3), F delta+cycle 14.1 (12.3-15.7). Folds better than B: C 3, D 4, E 5, F 5. A and B reproduced notebooks 07 and 09.

**What I got wrong:** I expected a longer baseline to fix the large fold spread. Baseline length 5 / 10 / 20 changed the mean by at most 0.1 and the shortest (noisiest) baseline was not worse, so noisy baselines are not the main cause. I also expected cycle to help most; adding the raw sensors helped more.

**Lessons:** The absolute level adds information beyond the change from the engine's own start: engines end at similar absolute levels, so it says how close to failure the engine is, while the delta says how far it has moved from its own start. Compare feature sets on the same folds and count fold wins instead of trusting small differences in the mean.

## Phase 4E: a validation that mimics the test (2026-12-02)
**Did:** Built score_like_test (cut-offs with >= 30 cycles and true RUL 7-145, every engine counts equally, NASA score per 100 engines) and out_of_fold_predictions in src/validation.py, with 3 tests (13 pass in total). Scored both baselines and five random-forest feature sets with 5 engine-wise folds.

**Saw:** RMSE / MAE / NASA per 100 (test-like validation): constant 41.4 / 35.2 / 23,711; age only 36.3 / 27.4 / 25,214; RF A 22.6 / 17.1 / 2,355; RF B 19.0 / 14.9 / 853; RF E 17.5 / 13.3 / 662; RF F 17.9 / 13.9 / 694; RF G 16.3 / 12.3 / 511 (worst fold 17.8). 13,419 of 20,631 rows count as test-like cut-offs; all 100 engines contribute (92 to 139 rows each).

**Protocol check:** The baselines scored this way land close to their real test scores in RMSE and MAE (41.4 vs 43.1, 36.3 vs 36.8; MAE 35.2 vs 35.9, 27.4 vs 28.0). The NASA score agrees less well and its ranking of the two baselines flipped (6% apart in validation), so I do not use it to choose between close options.

**Lessons:** All-rows scores are too flattering (E: 13.8 all-rows vs 17.5 test-like). Every feature step helped: delta (-16%), raw added (-8%), cycle added (-7%).

## Phase 5A: the RUL cap by validation (2026-12-02)
**Did:** Compared training-target caps 100 / 125 / 150 / none with feature set G, random forest (50 trees), 5 engine-wise folds and the test-like scorer (uncapped true RUL).

**Saw:** RMSE / worst fold / MAE / NASA per 100: cap 100: 19.0 / 20.0 / 14.1 / 516; cap 125: 16.3 / 17.8 / 12.3 / 511; cap 150: 18.0 / 19.5 / 13.2 / 957; no cap: 23.9 / 26.1 / 16.8 / 7,303. Cap 125 reproduced set G and beat every other cap in 5 of 5 folds.
Notebook 11 per-fold check: G beat E in 5 of 5 folds, by 0.9 to 1.6 RMSE.

**Decision:** cap = 125, chosen by validation (rule fixed beforehand: lowest mean RMSE, keep 125 on ties). No cap makes RMSE 47% worse and the NASA score 14 times worse.

**Lessons:** I worried the validation slice (true RUL up to 145) favoured caps of 150 or more. Cap 150 lost clearly (18.0), so 125 is not an artefact of the slice. Early-life RUL has no sensor signal, and asking the model to resolve it adds noise. Only four caps were
tried; the best may lie between 110 and 140, but those differences are probably within noise, so I stop at 125.

## Phase 5B: which model family? (2026-12-02)
**Did:** Compared Ridge (scaler inside a pipeline), random forest, extra trees and gradient boosting on identical features (set G), cap 125, folds and the test-like scorer. Added src/models.py, out_of_fold_model and a test (14 tests pass).

**Saw:** RMSE / worst fold / MAE / NASA per 100 / seconds: Ridge 20.9 / 22.5 / 17.4 / 867 / 0.4; random forest 16.3 / 17.8 / 12.3 / 511 / 13.8; extra trees 16.2 / 17.6 / 12.3 / 493 / 4.0; gradient boosting 15.6 / 17.2 / 11.7 / 481 / 15.6. The random forest reproduced the earlier 16.3. Gradient boosting beat it in 5 of 5 folds; extra trees in 4 of 5 (0.1 apart).

**Decision:** Gradient boosting is the model to improve. Extra trees ties with the random forest and is about 3.5 times faster, so it is a good fast reference. Ridge, a straight line, already gets from 36.3 (best baseline) to 20.9, but trees add another 4.6 to 5.3.

**Lessons:** Pipelines keep scaling inside the fold. Turn off early stopping when it holds out random rows of the same engines. Report run time next to accuracy. The winner of a many-model comparison looks a little better than it truly is, so I expect the test score to be slightly worse than 15.6.

## Phase 5C: where does the model fail? (2026-12-02)
**Did:** Cut the honest validation errors of the gradient boosting model (set G, cap 125) by true-RUL zone, by engine and by trajectory. Error = predicted - true; positive = late.

**Saw:** Overall bias 0.1, late share 51%. By zone (rows / bias / RMSE / late share / share of NASA cost): 7-30: 2400 / +1.4 / 5.9 / 57% / 3%; 31-60: 3000 / +4.5 / 12.7 / 62% / 23%; 61-100: 3998 / +7.0 / 17.8 / 65% / 47%; 101-145: 4021 / -10.9 / 18.3 / 25% / 28%. Correlation between engine lifetime and bias: -0.78. Short-lived engines (128-154 cycles) are predicted late by 14 to 25 cycles on average; the longest (362) early by 19. Six of the eight worst engines are short-lived with a late bias. In the worst engine (70, 137 cycles) the prediction stays near 125 until about cycle 55 while the true capped RUL leaves 125 at cycle 12; it meets the truth only in the last ~15 cycles.

**Lessons:** An average error of 0.1 hid a late bias 31-100 cycles before failure and an early bias beyond 100 (partly mechanical: true RUL goes to 145, predictions are capped at 125). The model is most accurate near failure (RMSE 5.9), and 70% of the NASA cost comes from the 31-100 zone. The model leans toward the average lifetime: late for fast-wearing engines, early for slow ones. Predictions are also noisy from cycle to cycle.

**Ideas, each tied to evidence:** (1) smooth the predictions over time (noise), which needs no retraining; (2) give the model the speed of wear (slope features) for the fast-wearing engines.

## Phase 5D: smoothing predictions over time (2026-12-02)
**Did:** Added src/postprocess.py (smooth_predictions: average of the engine's last k predictions, each moved forward to "now" by subtracting the cycles elapsed; past only; clipped to [0, 125]) with 3 tests (17 pass). Scored k = 1, 3, 5, 10, 20 on the honest
gradient boosting predictions (set G, cap 125).

**Saw:** RMSE / worst fold / MAE / NASA per 100: k=1 15.6 / 17.2 / 11.7 / 481; k=3 14.0 / 15.6 / 10.2 / 340; k=5 13.9 / 15.4 / 10.0 / 321; k=10 14.1 / 15.6 / 10.2 / 319; k=20 15.2 / 16.6 / 11.0 / 346. Every k beat k = 1 in 5 of 5 folds. Zones (k=1 -> k=10) RMSE: 7-30
5.9 -> 4.1; 31-60 12.7 -> 10.5; 61-100 17.8 -> 13.9; 101-145 18.3 -> 18.8 (worse; bias -10.9 -> -13.9). The bias in 31-100 hardly changed (+4.5 -> +5.2, +7.0 -> +6.4).

**Lessons:** Smoothing removes noise, not systematic bias. The time correction (subtract the elapsed cycles) matters: a plain moving average would add a late lag. A tiny difference between a re-run and an earlier result (NASA 480.7 vs 481.2) is worth explaining; likely cause: clipping predictions to [0, 125].

**Decisions:** smoothing window k = [3 or 5] by my rule (tie within 0.3 RMSE unless one wins all 5 folds head-to-head; smaller k on ties). Next: slope features for the fast-wearing engines.

## Phase 5E: speed-of-wear features (2026-12-02)
**Did:** Added slope_features (change of a 10-cycle smoothed sensor over the last `lag` cycles, per cycle; first `lag` cycles get 0; past only) to src/features.py with 2 tests (19 pass). Tested G + slopes at lags 10 / 20 / 40 with gradient boosting, smoothing k = 5.

**Saw:** RMSE raw / smoothed / worst fold / MAE / NASA / corr(life, bias): G 15.65 / 13.86 / 15.38 / 10.04 / 321 / -0.78; H1 (lag 10) 15.43 / 13.80 / 15.12 / 10.05 / 313 / -0.80; H2 (lag 20) 14.68 / 13.67 / 14.58 / 10.03 / 298 / -0.81; H3 (lag 40) 13.02 / 12.54 /
13.33 / 9.03 / 241 / -0.78. Folds better than G: 3, 4, 5. Only H3 meets the rule (>= 0.3 better and 5 of 5 folds). Longer lags keep helping.

**What I got wrong:** I bet that slopes would weaken the lifetime-bias correlation. It did not move, and the diagnostic itself was flawed: error = predicted - (lifetime - cycle), so any model that cannot know an engine's total life in advance has a negative
correlation between lifetime and average error. It measures remaining uncertainty and cannot reach zero. I also wrote a rule that excluded lag 40 on a worry rather than on evidence.

**Lessons:** Before using a diagnostic as a target, check that its ideal value is reachable. Zone bias and RMSE are better. A pre-registered rule (>= 0.3 and 5 of 5 folds) kept me from adopting H1 / H2 on small differences. Worries should be tested directly.

## Phase 5F: longer lags and the short-history check (2026-12-02)
**Did:** Tested slope lags 60 and 80 against 40 and broke the errors down by the number of observed cycles (30-40 / 41-80 / 81+). 310 of the 13,419 test-like rows have at most 40 observed cycles and 2,605 at most 80.

**Saw:** Smoothed RMSE / worst fold / MAE / NASA: G 13.86 / 15.38 / 10.04 / 321; H3 (lag 40) 12.54 / 13.33 / 9.03 / 241; H4 (lag 60) 12.18 / 13.18 / 8.57 / 238; H5 (lag 80) 12.72 / 13.79 / 8.99 / 286. Folds better than H3: H4 5, H5 2. RMSE by observed cycles (G / H3 / H4 / H5): 30-40: 13.8 / 13.6 / 13.7 / 13.8; 41-80: 19.5 / 18.2 / 18.6 / 20.1; 81+: 11.9 / 10.7 / 10.0 / 10.0.

**Decisions (rules fixed beforehand):** Rule 1: H4 beats H3 by 0.36 and wins 5 of 5 folds, so H4 (G + slopes, lag 60) is the frozen feature set; H5 is rejected. Rule 2: in the 30-40 bucket no set is worse than G by more than 0.1, so there is no penalty for short histories (my earlier worry about lag 40 was unfounded for FD001).

**Lessons:** A long lag helps where there is enough history (81+: 11.9 -> 10.0) and hurts where its slope is 0 (lag 80 in the 41-80 bucket: 20.1 vs 19.5 for G). The 41-80 bucket is the hardest (RMSE 18-20): at that age short- and long-lived engines still look alike, which no model can remove. The best of many comparisons looks a little better than it is, so I expect the test RMSE to be above 12.2.

## Phase 5G: light tuning, frozen configuration (2026-12-02)
**Did:** Tried 8 gradient boosting configurations on the frozen features H4 (smoothing k = 5) under a rule fixed beforehand (adopt only if >= 0.3 RMSE better AND 5 of 5 folds better than the default). Then re-checked the smoothing window on the default configuration.

**Saw:** Smoothed RMSE: default 12.18; fewer leaves 12.19; more leaves 12.32; bigger leaves (min 100) 12.12 (3 of 5 folds); L2 12.21; slow 12.18; fast 12.20; small trees + bigger leaves 12.13 (3 of 5 folds). None meets the rule; the whole range is 0.2 RMSE.
Smoothing window on the default: k=1 12.51, k=3 12.19, k=5 12.18, k=10 12.36; NASA 263 / 244 / 238 / 232.

**Decisions:** Keep the default configuration. k = 3 (k = 3 and k = 5 tie within 0.01; k = 3 beats k = 5 in 2 of 5 folds; the tie rule takes the smaller k). Frozen: features H4 (set G + slopes, lag 60), cap 125, gradient boosting (200 iterations, learning rate 0.05, 31 leaves, min 20 rows per leaf, no early stopping), k = 3.

**Lessons:** A flat tuning table means the settings are not the limit: more gain must come from information, not knobs. Smoothing helped 1.7 RMSE before slope features and 0.3 after: two fixes for the same problem (noise) overlap. I compared many options on the same validation data, so the validation score is slightly optimistic.

## Phase 5H: first official test evaluation (2026-12-02)
**Did:** Added src/pipeline.py (frozen settings, fit, predict) with 2 tests (21 pass in total). Trained on all 100 FD001 training engines and predicted each test engine at its last cycle: one evaluation, nothing changed afterwards.

**Saw:** Test set: RMSE 11.5, MAE 8.8, NASA score 210.0, against baselines 43.1 / 35.9 / 33,629 (constant) and 36.8 / 28.0 / 23,170 (age only). The validation estimate was 12.2 / 8.6 / 243.5 (NASA per 100 engines). 54 of 100 engines predicted late. Largest errors
(engine: last cycle, true, predicted, error): 67: 71, 77, 116.5, +39.5; 50: 74, 79, 105.9, +26.9; 73: 112, 131, 104.3, -26.7; 55: 113, 137, 112.6, -24.4; 25: 48, 145, 121.1, -23.9; 95: 89, 128, 105.9, -22.1.

**Lessons:** The validation protocol was honest: test and validation agree within noise. The two big late errors (engines 67 and 50) are short-lived engines (lives 148 and 153) seen for only 71 and 74 cycles: exactly the failure mode from the validation error
analysis. About 30% of the NASA score comes from those two engines. Engine 25's error (-23.9) is the cap: true RUL 145, predictions cannot exceed 125.
