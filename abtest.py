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