"""Per-engine features that only look at the past, never at future cycles.

Rows must be in cycle order inside each engine (cycle 1, 2, 3, ...), as in the NASA files.
"""
import numpy as np
import pandas as pd

from src.cmapss import CORE_SENSORS


def _check_order(df):
    steps = df.groupby("unit")["cycle"].diff().dropna()
    assert (steps == 1).all(), "rows must be in cycle order, one row per cycle, inside each engine"


def smoothed_sensors(df, window, columns=CORE_SENSORS):
    """Average of each sensor over the engine's last `window` cycles (the current one included)."""
    _check_order(df)
    return df.groupby("unit")[columns].transform(lambda s: s.rolling(window, min_periods=1).mean())


def early_baseline(df, k=10, columns=CORE_SENSORS):
    """Each engine's own starting level: the average of its first k readings.

    Before cycle k only the readings seen so far are averaged, so no row ever
    uses a reading from its own future.
    """
    _check_order(df)
    position = df.groupby("unit").cumcount()                      # 0, 1, 2, ... inside each engine
    first_k_only = df[columns].where(position < k, 0.0, axis=0)    # readings after the first k become 0
    running_sum = first_k_only.groupby(df["unit"]).cumsum()
    counted = np.minimum(position + 1, k)                          # how many readings are in the sum
    return running_sum.div(counted, axis=0)


def delta_features(df, window, k=10, columns=CORE_SENSORS):
    """Smoothed sensors minus the engine's own starting level."""
    return smoothed_sensors(df, window, columns) - early_baseline(df, k, columns)


# Named recipes so every notebook builds exactly the same feature tables.
FEATURE_SETS = {
    "A raw sensors": lambda d: d[CORE_SENSORS],
    "B delta (k=10)": lambda d: delta_features(d, 1, 10),
    "E delta + raw": lambda d: pd.concat([delta_features(d, 1, 10).add_suffix("_delta"), d[CORE_SENSORS]], axis=1),
    "F delta + cycle": lambda d: delta_features(d, 1, 10).assign(cycle=d["cycle"]),
    "G delta + raw + cycle": lambda d: pd.concat(
        [delta_features(d, 1, 10).add_suffix("_delta"), d[CORE_SENSORS], d[["cycle"]]], axis=1
    ),
}

def slope_features(df, window=10, lag=20, columns=CORE_SENSORS):
    """How fast each smoothed sensor has been changing: its change over the last `lag` cycles, per cycle.

    The first `lag` cycles of an engine have no slope yet and get 0.
    """
    smooth = smoothed_sensors(df, window, columns)
    change = smooth.groupby(df["unit"]).diff(lag) / lag
    return change.fillna(0.0).add_suffix("_slope")


FEATURE_SETS["H1 G + slopes (lag 10)"] = lambda d: pd.concat([FEATURE_SETS["G delta + raw + cycle"](d), slope_features(d, 10, 10)], axis=1)
FEATURE_SETS["H2 G + slopes (lag 20)"] = lambda d: pd.concat([FEATURE_SETS["G delta + raw + cycle"](d), slope_features(d, 10, 20)], axis=1)
FEATURE_SETS["H3 G + slopes (lag 40)"] = lambda d: pd.concat([FEATURE_SETS["G delta + raw + cycle"](d), slope_features(d, 10, 40)], axis=1)
FEATURE_SETS["H4 G + slopes (lag 60)"] = lambda d: pd.concat([FEATURE_SETS["G delta + raw + cycle"](d), slope_features(d, 10, 60)], axis=1)
FEATURE_SETS["H5 G + slopes (lag 80)"] = lambda d: pd.concat([FEATURE_SETS["G delta + raw + cycle"](d), slope_features(d, 10, 80)], axis=1)
