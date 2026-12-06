"""Model recipes: each entry builds a fresh, untrained model."""
from sklearn.ensemble import ExtraTreesRegressor, HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

MODELS = {
    # The scaler is fitted inside each fold on the training part only (no leakage from scaling).
    "Ridge": lambda: make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
    "Random forest": lambda: RandomForestRegressor(n_estimators=50, min_samples_leaf=5, n_jobs=-1, random_state=0),
    "Extra trees": lambda: ExtraTreesRegressor(n_estimators=50, min_samples_leaf=5, n_jobs=-1, random_state=0),
    # Early stopping would hold out random rows of the same engines (a small row-wise leak), so it is off.
    "Gradient boosting": lambda: HistGradientBoostingRegressor(
        max_iter=200, learning_rate=0.05, early_stopping=False, random_state=0
    ),
}