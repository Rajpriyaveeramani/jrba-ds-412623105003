import os
import sqlite3
import sys

import matplotlib
matplotlib.use("Agg")  # draw charts without opening a window
import matplotlib.pyplot as plt
import pandas as pd

ZONES = ["Tamil Nadu", "Other South", "Rest of India"]


def load_raw(path):
    return pd.read_csv(path, dtype=str, keep_default_na=False)


# AI-assisted (Claude), checked by me
def clean_orders(raw):
    df = raw.copy()  # copy, so the input is not changed

    # R1: remove spaces at the start and end of every value
    for col in df.columns:
        df[col] = df[col].str.strip()

    # R2: category in Title case, payment in UPPER case
    df["category"] = df["category"].str.title()
    df["payment"] = df["payment"].str.upper()

    # R3: unit_price "Rs 1,250" -> 1250
    df["unit_price"] = (
        df["unit_price"]
        .str.replace("Rs", "", regex=False)
        .str.replace(",", "", regex=False)
        .str.strip()
        .astype(int)
    )

    # R4: dates are YYYY-MM-DD or DD-MM-YYYY; read each format separately
    d1 = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
    d2 = pd.to_datetime(df["order_date"], format="%d-%m-%Y", errors="coerce")
    df["order_date"] = d1.fillna(d2)

    # R5: Yes/No -> 1/0
    df["delivered_late"] = (df["delivered_late"].str.lower() == "yes").astype(int)
    df["returned"] = (df["returned"].str.lower() == "yes").astype(int)

    # R6: drop repeated order_id, keep the first
    df = df.drop_duplicates(subset="order_id", keep="first")

    # R7: quantity must be a whole number of at least 1
    qty = pd.to_numeric(df["quantity"], errors="coerce")
    keep = qty.notna() & (qty >= 1) & (qty % 1 == 0)
    df = df[keep].copy()
    df["quantity"] = qty[keep].astype(int)

    # R8: revenue column, original 12 columns first, index reset
    df["revenue"] = (df["quantity"] * df["unit_price"]).astype(int)
    df = df[list(raw.columns) + ["revenue"]].reset_index(drop=True)
    return df


# AI-assisted (Claude), checked by me
def kpis(df):
    orders = len(df)
    revenue = int(df["revenue"].sum())
    per_customer = df["customer_id"].value_counts()
    return {
        "orders": orders,
        "customers": int(df["customer_id"].nunique()),
        "revenue": revenue,
        "aov": round(revenue / orders, 2),
        "repeat_customer_pct": round((per_customer >= 2).mean() * 100, 1),
        "late_pct": round(df["delivered_late"].mean() * 100, 1),
        "return_pct": round(df["returned"].mean() * 100, 1),
    }


# AI-assisted (Claude), checked by me
def late_rate_table(df):
    by_zone = df.groupby(["courier", "zone"])["delivered_late"].mean().mul(100).unstack()
    table = by_zone[ZONES].copy()
    table["All"] = df.groupby("courier")["delivered_late"].mean() * 100
    table.columns.name = None
    return table.round(1).sort_index()


def run_queries(df, sql_path="queries.sql"):
    """Load df into an in-memory SQLite table called orders and run every '-- name:' query in sql_path."""
    con = sqlite3.connect(":memory:")
    table = df.copy()
    table["order_date"] = table["order_date"].dt.strftime("%Y-%m-%d")
    table.to_sql("orders", con, index=False)
    results, name, lines = {}, None, []
    for line in open(sql_path, encoding="utf-8").read().splitlines() + ["-- name: END"]:
        if line.strip().lower().startswith("-- name:"):
            if name and "".join(lines).strip():
                results[name] = pd.read_sql_query("\n".join(lines), con)
            name, lines = line.split(":", 1)[1].strip(), []
        else:
            lines.append(line)
    con.close()
    return results


# AI-assisted (Claude), checked by me
def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    path = argv[0] if argv else "data/orders.csv"

    raw = load_raw(path)
    df = clean_orders(raw)
    k = kpis(df)

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {len(df)}")
    print(f"Revenue: Rs {k['revenue']}")
    print(f"Average order value: Rs {k['aov']:.2f}")
    print(f"Repeat customers: {k['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {k['late_pct']:.1f}%")

    os.makedirs("out", exist_ok=True)

    out = df.copy()
    out["order_date"] = out["order_date"].dt.strftime("%Y-%m-%d")
    out.to_csv("out/orders_clean.csv", index=False)

    monthly = df.groupby(df["order_date"].dt.strftime("%Y-%m"))["revenue"].sum()
    fig, ax = plt.subplots(figsize=(9, 4))
    monthly.plot(kind="bar", ax=ax)
    ax.set_title("Revenue by month")
    ax.set_xlabel("Month")
    ax.set_ylabel("Revenue (Rs)")
    fig.tight_layout()
    fig.savefig("out/monthly_revenue.png")
    plt.close(fig)

    late = late_rate_table(df)
    fig, ax = plt.subplots(figsize=(8, 4))
    late.T.plot(kind="bar", ax=ax)
    ax.set_title("Late deliveries by zone and courier")
    ax.set_xlabel("Zone")
    ax.set_ylabel("Late %")
    plt.setp(ax.get_xticklabels(), rotation=0)
    fig.tight_layout()
    fig.savefig("out/late_by_courier.png")
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())