import numpy as np
import pytest

from src.postprocess import smooth_predictions


def test_perfect_predictions_stay_unchanged():
    cycles = np.arange(1, 21)
    true_rul = 20 - cycles                       # 19, 18, ..., 0
    smoothed = smooth_predictions([1] * 20, cycles, true_rul, k=5)
    assert smoothed.tolist() == pytest.approx(true_rul.tolist())


def test_noise_is_reduced():
    rng = np.random.default_rng(0)
    cycles = np.arange(1, 101)
    true_rul = 100 - cycles
    noisy = true_rul + rng.normal(0, 8, size=100)
    smoothed = smooth_predictions([1] * 100, cycles, noisy, k=10)
    assert np.std(smoothed - true_rul) < 0.6 * np.std(noisy - true_rul)


def test_changing_the_future_does_not_change_the_past():
    cycles = np.arange(1, 31)
    original = np.linspace(100, 70, 30)
    rewritten = original.copy()
    rewritten[10:] += 50                         # rewrite every prediction after cycle 10
    before = smooth_predictions([1] * 30, cycles, original, k=5)
    after = smooth_predictions([1] * 30, cycles, rewritten, k=5)
    assert before[:10].tolist() == pytest.approx(after[:10].tolist())