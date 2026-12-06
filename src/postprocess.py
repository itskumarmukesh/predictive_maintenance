"""Post-processing of predictions. Everything here looks only at the past, never at the future."""
import numpy as np
import pandas as pd


def smooth_predictions(units, cycles, predicted, k, cap=125):
    """Average an engine's last k predictions, after moving each one forward to 'now'.

    A prediction made j cycles ago said "RUL = p"; j cycles later the same engine has
    about p - j left. Averaging p - j over the last k cycles reduces noise without
    adding the lag that a plain moving average would. Results stay between 0 and cap.
    """
    frame = pd.DataFrame({"unit": np.asarray(units), "cycle": np.asarray(cycles), "pred": np.asarray(predicted, dtype=float)})
    steps = frame.groupby("unit")["cycle"].diff().dropna()
    assert (steps == 1).all(), "rows must be in cycle order, one row per cycle, inside each engine"
    shifted = [frame.groupby("unit")["pred"].shift(j) - j for j in range(k)]
    smoothed = pd.concat(shifted, axis=1).mean(axis=1)          # missing early values are skipped
    return np.clip(smoothed.to_numpy(), 0, cap)