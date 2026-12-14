import math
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