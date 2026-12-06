import pytest

from src.validation import score_like_test


def test_perfect_predictions_score_zero():
    cycles = list(range(1, 41))
    true_rul = [100 - c for c in cycles]
    scores = score_like_test([1] * 40, cycles, true_rul, true_rul)
    assert scores == {"RMSE": 0.0, "MAE": 0.0, "NASA per 100": 0.0}


def test_only_test_like_cutoffs_count():
    # row 1 has too little history, row 3 has a true RUL above 145: both are ignored
    scores = score_like_test([1, 1, 1], [10, 40, 50], [100, 100, 200], [0, 110, 0])
    assert scores["MAE"] == pytest.approx(10)
    assert scores["RMSE"] == pytest.approx(10)


def test_every_engine_counts_equally():
    # engine 1 has 10 eligible rows, each wrong by 10; engine 2 has 1 eligible row, wrong by 30
    units = [1] * 10 + [2]
    cycles = list(range(30, 40)) + [30]
    true_rul = [50] * 11
    predicted = [60] * 10 + [80]
    scores = score_like_test(units, cycles, true_rul, predicted)
    assert scores["MAE"] == pytest.approx((10 + 30) / 2)