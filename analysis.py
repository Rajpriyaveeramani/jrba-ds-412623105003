import pandas as pd


def load_raw(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)