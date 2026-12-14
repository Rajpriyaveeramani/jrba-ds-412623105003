import math
import sys
from statistics import NormalDist

import pandas as pd
from scipy import stats


def load_experiment(path="data/experiment.csv"):
    return pd.read_csv(path)


# AI-assisted (Claude), checked by me
def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    p1 = p_base
    p2 = p_base + mde
    p_bar = (p1 + p2) / 2
    z_a = NormalDist().inv_cdf(1 - alpha / 2)
    z_b = NormalDist().inv_cdf(power)
    n = ((z_a * math.sqrt(2 * p_bar * (1 - p_bar))
          + z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))) / mde) ** 2
    return math.ceil(n)


def srm_check(n_a, n_b):
    result = stats.chisquare([n_a, n_b])
    return round(result.pvalue, 4)


# AI-assisted (Claude), checked by me
def proportion_test(conv_a, n_a, conv_b, n_b):
    rate_a = conv_a / n_a
    rate_b = conv_b / n_b
    diff = rate_b - rate_a

    # z-test uses the POOLED rate
    p = (conv_a + conv_b) / (n_a + n_b)
    se_pooled = math.sqrt(p * (1 - p) * (1 / n_a + 1 / n_b))
    z = diff / se_pooled
    p_value = 2 * (1 - NormalDist().cdf(abs(z)))   # two-sided

    # confidence interval uses the UNPOOLED standard error
    se_unpooled = math.sqrt(rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b)
    ci_low = diff - 1.96 * se_unpooled
    ci_high = diff + 1.96 * se_unpooled

    return {
        "rate_a": round(rate_a, 4),
        "rate_b": round(rate_b, 4),
        "diff": round(diff, 4),
        "z": round(z, 3),
        "p_value": round(p_value, 4),
        "ci_low": round(ci_low, 4),
        "ci_high": round(ci_high, 4),
    }


def test_groups(df):
    a = df[df["group"] == "A"]
    b = df[df["group"] == "B"]
    return proportion_test(
        int(a["converted"].sum()), len(a),
        int(b["converted"].sum()), len(b),
    )


# AI-assisted (Claude), checked by me
def revenue_test(df):
    a = df[df["group"] == "A"]["revenue"]
    b = df[df["group"] == "B"]["revenue"]
    result = stats.ttest_ind(b, a, equal_var=False)   # Welch's t-test
    return {
        "mean_a": round(a.mean(), 2),
        "mean_b": round(b.mean(), 2),
        "t": round(result.statistic, 3),
        "p_value": round(result.pvalue, 4),
    }


# AI-assisted (Claude), checked by me
def segment_report(df, by="device"):
    segments = sorted(df[by].unique())
    k = len(segments)
    rows = {}
    for seg in segments:
        sub = df[df[by] == seg]
        a = sub[sub["group"] == "A"]
        b = sub[sub["group"] == "B"]
        res = proportion_test(
            int(a["converted"].sum()), len(a),
            int(b["converted"].sum()), len(b),
        )
        rows[seg] = {
            "users_a": len(a),
            "users_b": len(b),
            "rate_a_pct": round(res["rate_a"] * 100, 2),
            "rate_b_pct": round(res["rate_b"] * 100, 2),
            "diff_pts": round(res["diff"] * 100, 2),
            "p_value": res["p_value"],
            "p_bonferroni": round(min(1, res["p_value"] * k), 4),
        }
    return pd.DataFrame.from_dict(rows, orient="index")


# AI-assisted (Claude), checked by me
def main(argv=None):
    df = load_experiment()
    n_a = int((df["group"] == "A").sum())
    n_b = int((df["group"] == "B").sum())
    print(f"Users: A {n_a}, B {n_b} (SRM p-value {srm_check(n_a, n_b):.4f})")
    print(f"Needed per group for a 0.8-point lift from 4%: {sample_size_per_group(0.04, 0.008)}")
    r = test_groups(df)
    print(f"Conversion: A {r['rate_a'] * 100:.2f}%, B {r['rate_b'] * 100:.2f}%, "
          f"lift {r['diff'] * 100:+.2f} points "
          f"(95% CI {r['ci_low'] * 100:+.2f} to {r['ci_high'] * 100:+.2f})")
    print(f"z = {r['z']:.3f}, p-value = {r['p_value']:.4f}")
    rev = revenue_test(df)
    print(f"Revenue per user: A Rs {rev['mean_a']:.2f}, B Rs {rev['mean_b']:.2f} "
          f"(Welch p-value {rev['p_value']:.4f})")
    table = segment_report(df)
    print(table.to_string())
    return 0


if __name__ == "__main__":
    sys.exit(main())