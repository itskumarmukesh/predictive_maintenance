"""Metrics for RUL prediction.

Convention: d = predicted - true. A positive d is a LATE prediction (we think the
engine has more life left than it really has), which is the dangerous direction.
"""
import numpy as np


def rmse(y_true, y_pred):
    """Root mean squared error, in cycles. Big mistakes count extra."""
    errors = np.asarray(y_pred, dtype=float) - np.asarray(y_true, dtype=float)
    return float(np.sqrt(np.mean(errors ** 2)))


def mae(y_true, y_pred):
    """Mean absolute error, in cycles: the average size of the miss."""
    errors = np.asarray(y_pred, dtype=float) - np.asarray(y_true, dtype=float)
    return float(np.mean(np.abs(errors)))


def nasa_score(y_true, y_pred):
    """PHM08 asymmetric score (lower is better), summed over all engines.

    Early predictions (d < 0) cost exp(-d / 13) - 1.
    Late predictions (d >= 0) cost exp(d / 10) - 1.
    """
    d = np.asarray(y_pred, dtype=float) - np.asarray(y_true, dtype=float)
    early_cost = np.exp(-d[d < 0] / 13.0) - 1.0
    late_cost = np.exp(d[d >= 0] / 10.0) - 1.0
    return float(early_cost.sum() + late_cost.sum())