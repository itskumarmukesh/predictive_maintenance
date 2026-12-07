import numpy as np
import pandas as pd
import pytest

from src.cmapss import COL_NAMES
from src.pipeline import fit_final_model, predict_last_cycle, predict_rul


def fake_engines(n_engines, length, seed):
    rng = np.random.default_rng(seed)
    rows = []
    for unit in range(1, n_engines + 1):
        for cycle in range(1, length + 1):
            rows.append([unit, cycle] + list(rng.normal(size=len(COL_NAMES) - 2)))
    return pd.DataFrame(rows, columns=COL_NAMES)


def test_one_prediction_per_engine_in_engine_order():
    model = fit_final_model(fake_engines(6, 80, seed=0))
    out = predict_last_cycle(model, fake_engines(3, 70, seed=1))
    assert out.index.tolist() == [1, 2, 3]


def test_prediction_does_not_depend_on_the_future():
    model = fit_final_model(fake_engines(6, 80, seed=0))
    full = fake_engines(3, 70, seed=1)
    cut = 45
    truncated = full[full["cycle"] <= cut]
    from_full = predict_rul(model, full)[(full["cycle"] == cut).to_numpy()]
    from_truncated = predict_last_cycle(model, truncated).to_numpy()
    assert from_truncated.tolist() == pytest.approx(from_full.tolist())