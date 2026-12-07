"""The frozen FD001 prognostics pipeline: fit on training engines, predict RUL for any engine history."""
from sklearn.ensemble import HistGradientBoostingRegressor

from src.features import FEATURE_SETS
from src.postprocess import smooth_predictions

FINAL = {
    "features": "H4 G + slopes (lag 60)",
    "cap": 125,
    "smoothing_k": 3,
    "model_params": dict(max_iter=200, learning_rate=0.05, max_leaf_nodes=31, min_samples_leaf=20, l2_regularization=0.0),
}


def fit_final_model(train_df):
    """Train on every row of the training engines, with the RUL target capped."""
    rul = train_df.groupby("unit")["cycle"].transform("max") - train_df["cycle"]
    X = FEATURE_SETS[FINAL["features"]](train_df)
    y = rul.clip(upper=FINAL["cap"])
    model = HistGradientBoostingRegressor(**FINAL["model_params"], early_stopping=False, random_state=0)
    return model.fit(X, y)


def predict_rul(model, df):
    """Predict RUL at every cycle of every engine in df (smoothed, past only). One value per row."""
    raw = model.predict(FEATURE_SETS[FINAL["features"]](df))
    return smooth_predictions(df["unit"], df["cycle"], raw, FINAL["smoothing_k"], FINAL["cap"])


def predict_last_cycle(model, df):
    """One prediction per engine: its RUL at the last observed cycle. The index is the engine number."""
    out = df[["unit", "cycle"]].copy()
    out["pred"] = predict_rul(model, df)
    last = out.loc[out.groupby("unit")["cycle"].idxmax()]
    return last.set_index("unit")["pred"].sort_index()