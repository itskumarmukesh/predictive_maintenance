import numpy as np
import pandas as pd
from sklearn.model_selection import GroupKFold

from src.validation import out_of_fold_model


class CheckingModel:
    """A fake model that complains if it is asked to predict an engine it was trained on."""

    def fit(self, X, y):
        self.seen = set(X["unit"])
        return self

    def predict(self, X):
        assert self.seen.isdisjoint(set(X["unit"])), "a validation engine was in the training part"
        return np.zeros(len(X))


def test_out_of_fold_model_never_trains_on_validation_engines():
    X = pd.DataFrame({"unit": np.repeat(np.arange(1, 11), 5), "x": np.arange(50.0)})
    y = pd.Series(np.arange(50.0))
    predictions, fold_id = out_of_fold_model(CheckingModel, GroupKFold(n_splits=5), X, y, X["unit"])
    assert len(predictions) == 50
    assert sorted(set(fold_id)) == [0, 1, 2, 3, 4]