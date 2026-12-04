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
**Did:** Computed the Spearman trend of each of 14 sensors against cycle inside every
FD001 training engine (s6 parked), summarised it and drew a boxplot.

**Saw:** s11 s4 s15 s2 s3 s17 rise and s12 s7 s20 s21 fall in 98-100% of engines.
s8 and s13 rise in about 80%. s9 and s14 split (59% / 55% rising, 8% / 26% falling).
s8-s13 and s9-s14 look like twin sensors.

**Decisions:** Keep all 14 sensors for first models. Do not drop s9 / s14: very
informative for the ~55-60% of engines where they rise steeply near failure. Decide
what to drop by experiment (with/without), not by correlation alone. s6 parked.

**Lessons:** Per-engine statistics reveal disagreements that pooled numbers hide.

**Interview answers:**
1. Why compute the trend inside each engine instead of pooling all rows?
   Pooling mixes engines that start at different levels and live different lengths, so one engine's offset can look like a trend. Computing inside each engine shows whether a sensor behaves the same way engine after engine. It also exposed the s9 / s14 split, which a single pooled number would have hidden.
2. Why not drop s9 and s14 when engines disagree about them?
   For about 55-60% of engines they rise steeply near failure, the period where accurate predictions matter most, so dropping them throws away strong signal. Correlation is only a rough guide. The proper test is an experiment: train with and without them and compare validation error.