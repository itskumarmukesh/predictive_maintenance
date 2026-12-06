import numpy as np
import pandas as pd
import pytest

from src.features import slope_features


def one_engine(values):
    return pd.DataFrame({"unit": 1, "cycle": range(1, len(values) + 1), "s2": values})


def test_slope_of_a_straight_line_is_its_slope():
    line = one_engine([3.0 * c for c in range(1, 31)])           # rises by 3 per cycle
    out = slope_features(line, window=1, lag=5, columns=["s2"])
    assert out["s2_slope"].iloc[:5].tolist() == [0.0] * 5        # no slope yet in the first lag cycles
    assert out["s2_slope"].iloc[5:].tolist() == pytest.approx([3.0] * 25)


def test_changing_the_future_does_not_change_the_past():
    rng = np.random.default_rng(0)
    original = one_engine(rng.normal(size=40))
    rewritten = original.copy()
    rewritten.loc[rewritten["cycle"] > 25, "s2"] += 100
    before = slope_features(original, window=5, lag=10, columns=["s2"]).loc[original["cycle"] <= 25, "s2_slope"]
    after = slope_features(rewritten, window=5, lag=10, columns=["s2"]).loc[rewritten["cycle"] <= 25, "s2_slope"]
    assert before.tolist() == pytest.approx(after.tolist())