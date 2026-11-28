"""Little stats helpers so the notebook isn't a wall of formulas."""
import numpy as np
from scipy import stats


def two_prop_ztest(conv_a, n_a, conv_b, n_b, alpha=0.05):
    pa, pb = conv_a / n_a, conv_b / n_b
    pooled = (conv_a + conv_b) / (n_a + n_b)
    se_pooled = np.sqrt(pooled * (1 - pooled) * (1 / n_a + 1 / n_b))
    z = (pb - pa) / se_pooled
    p = 2 * (1 - stats.norm.cdf(abs(z)))
    se = np.sqrt(pa * (1 - pa) / n_a + pb * (1 - pb) / n_b)  # unpooled for the CI
    zc = stats.norm.ppf(1 - alpha / 2)
    diff = pb - pa
    return {"p_a": pa, "p_b": pb, "diff": diff, "ci": (diff - zc * se, diff + zc * se), "z": z, "p_value": p}


def required_sample_size(p_base, mde_abs, alpha=0.05, power=0.8):
    """Per-group n for a two-sided two-proportion test."""
    p2 = p_base + mde_abs
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    pbar = (p_base + p2) / 2
    num = (za * np.sqrt(2 * pbar * (1 - pbar)) + zb * np.sqrt(p_base * (1 - p_base) + p2 * (1 - p2))) ** 2
    return int(np.ceil(num / mde_abs ** 2))


def bootstrap_diff(a, b, stat=np.mean, n_boot=5000, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    out = np.empty(n_boot)
    for i in range(n_boot):
        out[i] = stat(rng.choice(b, len(b))) - stat(rng.choice(a, len(a)))
    return out


def cuped(y, x):
    """CUPED adjustment: y - theta * (x - mean(x)). x must be pre-experiment."""
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    return y - theta * (x - x.mean()), theta
