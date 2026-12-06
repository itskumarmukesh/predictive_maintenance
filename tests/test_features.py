import numpy as np
import pandas as pd
import pytest

from src.features import delta_features, early_baseline, smoothed_sensors


def one_engine(values):
    return pd.DataFrame({"unit": 1, "cycle": range(1, len(values) + 1), "s2": values})


def test_rolling_average_values():
    out = smoothed_sensors(one_engine([10.0, 20.0, 30.0, 40.0, 50.0]), window=3, columns=["s2"])
    assert out["s2"].tolist() == pytest.approx([10, 15, 20, 30, 40])


def test_engines_do_not_mix():
    df = pd.DataFrame({"unit": [1, 1, 2, 2], "cycle": [1, 2, 1, 2], "s2": [10.0, 20.0, 1000.0, 2000.0]})
    out = smoothed_sensors(df, window=2, columns=["s2"])
    assert out["s2"].tolist() == pytest.approx([10, 15, 1000, 1500])


def test_early_baseline_values():
    out = early_baseline(one_engine([10.0, 20.0, 30.0, 40.0, 50.0, 60.0]), k=3, columns=["s2"])
    assert out["s2"].tolist() == pytest.approx([10, 15, 20, 20, 20, 20])


def test_changing_the_future_does_not_change_the_past():
    rng = np.random.default_rng(0)
    original = one_engine(rng.normal(size=30))
    rewritten = original.copy()
    rewritten.loc[rewritten["cycle"] > 5, "s2"] += 100          # rewrite everything after cycle 5

    builders = [
        lambda d: smoothed_sensors(d, 5, columns=["s2"]),
        lambda d: early_baseline(d, 10, columns=["s2"]),
        lambda d: delta_features(d, 5, 10, columns=["s2"]),
    ]
    for build in builders:
        before = build(original).loc[original["cycle"] <= 5, "s2"]
        after = build(rewritten).loc[rewritten["cycle"] <= 5, "s2"]
        assert before.tolist() == pytest.approx(after.tolist())


def test_rows_out_of_order_are_rejected():
    df = pd.DataFrame({"unit": [1, 1], "cycle": [2, 1], "s2": [1.0, 2.0]})
    with pytest.raises(AssertionError):
        smoothed_sensors(df, 2, columns=["s2"])