import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


def load_weekly(path="data/weekly_orders.csv"):
    df = pd.read_csv(path, parse_dates=["week_start"])
    df["week_no"] = range(1, len(df) + 1)  # 1, 2, ... 104 = the trend
    return df


def time_split(df, test_weeks=16):
    # No shuffling: the model must not see weeks after the ones it predicts
    train = df.iloc[:-test_weeks]
    test = df.iloc[-test_weeks:]
    return train, test


def fit_model(train, formula=FORMULA):
    return smf.ols(formula, data=train).fit()


# AI-assisted (Claude), checked by me
def coef_table(results):
    ci = results.conf_int()
    table = pd.DataFrame({
        "coef": results.params,
        "ci_low": ci[0],
        "ci_high": ci[1],
        "p_value": results.pvalues,
    })
    return table.round(3)


def baseline_forecast(train, test):
    # Predict the mean of the last 8 training weeks for every test week
    value = train["orders"].iloc[-8:].mean()
    return pd.Series(value, index=test.index)


def mae(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs(actual - predicted))), 1)


def mape(actual, predicted):
    actual = np.asarray(actual, dtype=float)
    predicted = np.asarray(predicted, dtype=float)
    return round(float(np.mean(np.abs((actual - predicted) / actual)) * 100), 1)


# AI-assisted (Claude), checked by me
def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    row = pd.DataFrame({
        "week_no": [week_no],
        "festival": [festival],
        "ad_spend_k": [ad_spend_k],
        "discount_pct": [discount_pct],
    })
    frame = results.get_prediction(row).summary_frame(alpha=0.05)
    forecast = int(round(frame["mean"].iloc[0]))
    low = int(round(frame["obs_ci_lower"].iloc[0]))
    high = int(round(frame["obs_ci_upper"].iloc[0]))
    return forecast, low, high


# AI-assisted (Claude), checked by me
def main(argv=None):
    df = load_weekly()
    train, test = time_split(df)
    print(f"Train weeks: {len(train)}, test weeks: {len(test)} "
          f"(first test week {test['week_start'].iloc[0].date()})")

    model = fit_model(train)
    print(f"R-squared (training): {model.rsquared:.3f}")
    print(coef_table(model).to_string())

    model_pred = model.predict(test)
    base_pred = baseline_forecast(train, test)
    print(f"Test MAE:  model {mae(test['orders'], model_pred)}, "
          f"baseline {mae(test['orders'], base_pred)}")
    print(f"Test MAPE: model {mape(test['orders'], model_pred)}%, "
          f"baseline {mape(test['orders'], base_pred)}%")

    no_fest = fit_model(train, NO_FESTIVAL)
    print(f"ad_spend_k coefficient without festival: {no_fest.params['ad_spend_k']:.3f}")

    final = fit_model(df)
    forecast, low, high = what_if(final, 107, 1, 25, 15)
    print(f"Pongal 2026 forecast (week 107): {forecast} orders "
          f"(95% prediction interval {low} to {high})")

    os.makedirs("out", exist_ok=True)
    fig, ax = plt.subplots(figsize=(10, 4))
    ax.plot(df["week_start"], df["orders"], label="Actual orders")
    ax.plot(test["week_start"], model_pred, label="Model forecast")
    ax.plot(test["week_start"], base_pred, label="Baseline (mean of last 8 weeks)")
    ax.set_title("Weekly orders: actual vs forecast")
    ax.set_xlabel("Week")
    ax.set_ylabel("Orders")
    ax.legend()
    fig.tight_layout()
    fig.savefig("out/forecast.png")
    plt.close(fig)
    return 0


if __name__ == "__main__":
    sys.exit(main())