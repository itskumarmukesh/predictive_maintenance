"""Helpers for reading the NASA C-MAPSS turbofan files."""
from pathlib import Path

import pandas as pd

# This file is <root>/src/cmapss.py, so parents[0] is src/ and parents[1] is the project root.
ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "raw"

INDEX_COLS = ["unit", "cycle"]
SETTING_COLS = ["op1", "op2", "op3"]
SENSOR_COLS = [f"s{i}" for i in range(1, 22)]
COL_NAMES = INDEX_COLS + SETTING_COLS + SENSOR_COLS
CORE_SENSORS = ["s2", "s3", "s4", "s7", "s8", "s9", "s11", "s12", "s13", "s14", "s15", "s17", "s20", "s21"]

def load_cmapss(path):
    """Read one C-MAPSS train/test file into a DataFrame with named columns."""
    data = pd.read_csv(path, sep=r"\s+", header=None)
    assert data.shape[1] == len(COL_NAMES), f"{Path(path).name}: got {data.shape[1]} columns"
    data.columns = COL_NAMES
    return data


def load_rul(path):
    """Read one RUL file: one number per test engine, in engine order."""
    return pd.read_csv(path, sep=r"\s+", header=None, names=["rul"])