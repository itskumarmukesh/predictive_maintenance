# Data source and provenance
Dataset: CMAPSS Jet Engine Simulated Data (NASA Prognostics Center of Excellence)
Landing page: https://data.nasa.gov/dataset/cmapss-jet-engine-simulated-data
Download: https://data.nasa.gov/docs/legacy/CMAPSSData.zip
Date downloaded: 2026-10-24
License: none specified on the NASA portal (publicly accessible). Cite the paper below.
Citation: A. Saxena, K. Goebel, D. Simon, N. Eklund, "Damage Propagation
Modeling for Aircraft Engine Run-to-Failure Simulation", PHM08, Denver CO, 2008.

Files: train_FD00x.txt, test_FD00x.txt, RUL_FD00x.txt for x = 1..4, plus NASA's readme.txt and the paper PDF.

Columns (space-separated, no header): 1 unit, 2 cycle, 3-5 operational settings, 6-26 sensor measurements (21 sensors; to be verified by counting in Phase 1).

## Known discrepancies
- NASA's readme lists FD004 as 248 train / 249 test engines. The files contain 249 train / 248 test, and RUL_FD004.txt has 248 values (one per test engine), so the readme's two numbers appear swapped. We trust the files.
- NASA's readme column list ends at "sensor measurement 26". The files have 26 columns in total: unit, cycle, 3 operational settings and 21 sensors.

## Validation results (notebook 01_data_validation)
- All 8 train/test files load with 26 columns, no missing values, no duplicate rows.
- Every engine's cycles run 1..N with no gaps, in all 8 files.
- FD001: test lifetimes (last cycle + true RUL) match train lifetimes (mean 206.5 vs 206.3, median 199 vs 199).
- FD001 has 7 constant columns (op3, s1, s5, s10, s16, s18, s19); s6 has two values.
- Shortest observed test history (cycles): FD001 31, FD002 21, FD003 38, FD004 19.
- Row counts (train / test): FD001 20631 / 13096, FD002 53759 / 33991, FD003 24720 / 16596, FD004 <your train rows> / <your test rows>.