import pandas as pd


def load_raw(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


def clean_orders(raw):
    df = raw.copy()   # keeps the input unchanged
    # R1: strip spaces from every value
    for col in df.columns:
        df[col] = df[col].str.strip()

    # R2: Title case for category, UPPER case for payment
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    return df