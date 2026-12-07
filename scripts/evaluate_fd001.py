"""Reproduce the headline FD001 result. Run from the project root: python -m scripts.evaluate_fd001"""
from src.cmapss import DATA_DIR, load_cmapss, load_rul
from src.metrics import mae, nasa_score, rmse
from src.pipeline import FINAL, fit_final_model, predict_last_cycle


def main():
    train = load_cmapss(DATA_DIR / "train_FD001.txt")
    test = load_cmapss(DATA_DIR / "test_FD001.txt")
    true_rul = load_rul(DATA_DIR / "RUL_FD001.txt")["rul"].to_numpy()

    model = fit_final_model(train)
    pred = predict_last_cycle(model, test).to_numpy()

    print("frozen settings:", FINAL)
    print(f"FD001 test, {len(pred)} engines at their last cycle")
    print(f"RMSE {rmse(true_rul, pred):.1f} | MAE {mae(true_rul, pred):.1f} | NASA score {nasa_score(true_rul, pred):.1f}")


if __name__ == "__main__":
    main()