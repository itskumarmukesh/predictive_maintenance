"""Validation helpers: cross-validation by engine, and a scorer that mimics the official test."""
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor

from src.metrics import rmse

MIN_HISTORY = 30        # test engines have at least about 30 observed cycles (shortest in FD001: 31)
RUL_RANGE = (7, 145)    # true RUL at the cut-off of the FD001 test engines (looked at in Phase 1; logged)


def cross_validate(splitter, X, y, groups, n_trees=50):
    """Train a random forest on each training part and return the validation RMSE of every fold."""
    fold_scores = []
    for train_idx, val_idx in splitter.split(X, y, groups):
        model = RandomForestRegressor(n_estimators=n_trees, min_samples_leaf=5, n_jobs=-1, random_state=0)
        model.fit(X.iloc[train_idx], y.iloc[train_idx])
        pred = model.predict(X.iloc[val_idx])
        fold_scores.append(rmse(y.iloc[val_idx], pred))
    return fold_scores


def out_of_fold_predictions(splitter, X, y, groups, n_trees=50):
    """Predict every row with a model that never saw that row's engine.

    Returns (predictions, fold_id): one prediction and one fold number per row.
    """
    predictions = np.zeros(len(X))
    fold_id = np.zeros(len(X), dtype=int)
    for fold, (train_idx, val_idx) in enumerate(splitter.split(X, y, groups)):
        model = RandomForestRegressor(n_estimators=n_trees, min_samples_leaf=5, n_jobs=-1, random_state=0)
        model.fit(X.iloc[train_idx], y.iloc[train_idx])
        predictions[val_idx] = model.predict(X.iloc[val_idx])
        fold_id[val_idx] = fold
    return predictions, fold_id


def score_like_test(units, cycles, true_rul, predicted):
    """Score predictions the way the official test is scored, as far as validation allows.

    Only cut-off points that look like test cut-offs count: at least MIN_HISTORY cycles
    observed and a true RUL inside RUL_RANGE. Every engine counts equally, because each
    test engine contributes exactly one prediction. The NASA score is per 100 engines.
    """
    true_rul = np.asarray(true_rul, dtype=float)
    d = np.asarray(predicted, dtype=float) - true_rul
    cost = np.where(d < 0, np.exp(-d / 13.0) - 1.0, np.exp(d / 10.0) - 1.0)
    frame = pd.DataFrame({"unit": np.asarray(units), "sq": d ** 2, "abs": np.abs(d), "cost": cost})
    eligible = (np.asarray(cycles) >= MIN_HISTORY) & (true_rul >= RUL_RANGE[0]) & (true_rul <= RUL_RANGE[1])
    per_engine = frame[eligible].groupby("unit").mean()
    return {
        "RMSE": float(np.sqrt(per_engine["sq"].mean())),
        "MAE": float(per_engine["abs"].mean()),
        "NASA per 100": float(100 * per_engine["cost"].mean()),
    }

def out_of_fold_model(make_model, splitter, X, y, groups):
    """Like out_of_fold_predictions, but for any scikit-learn model.

    make_model() must return a fresh, untrained model every time it is called.
    Returns (predictions, fold_id): one prediction and one fold number per row.
    """
    predictions = np.zeros(len(X))
    fold_id = np.zeros(len(X), dtype=int)
    for fold, (train_idx, val_idx) in enumerate(splitter.split(X, y, groups)):
        model = make_model()
        model.fit(X.iloc[train_idx], y.iloc[train_idx])
        predictions[val_idx] = model.predict(X.iloc[val_idx])
        fold_id[val_idx] = fold
    return predictions, fold_id