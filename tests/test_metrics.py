import math

import pandas as pd
import pytest

from src.metrics import mae, nasa_score, rmse


def test_perfect_predictions_have_zero_error():
    y = [10, 50, 100]
    assert rmse(y, y) == 0
    assert mae(y, y) == 0
    assert nasa_score(y, y) == 0


def test_rmse_and_mae_on_a_small_example():
    y_true = [10, 20, 30]
    y_pred = [12, 18, 36]  # errors: +2, -2, +6
    assert mae(y_true, y_pred) == pytest.approx(10 / 3)
    assert rmse(y_true, y_pred) == pytest.approx(math.sqrt(44 / 3))


def test_nasa_score_for_a_single_engine():
    assert nasa_score([50], [60]) == pytest.approx(math.exp(10 / 10) - 1)  # 10 cycles late
    assert nasa_score([50], [40]) == pytest.approx(math.exp(10 / 13) - 1)  # 10 cycles early


def test_late_predictions_cost_more_than_early_ones():
    assert nasa_score([50], [60]) > nasa_score([50], [40])


def test_rmse_and_mae_do_not_care_about_direction_but_accept_pandas():
    late = pd.Series([60])
    early = pd.Series([40])
    truth = pd.Series([50])
    assert rmse(truth, late) == rmse(truth, early)
    assert mae(truth, late) == mae(truth, early)