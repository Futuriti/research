"""Exact independent-Poisson net-demand quantiles for ordinary VN2 pairs."""

import numpy as np
from scipy.special import gammaln, pdtr, pdtrc, xlogy
from scipy.stats import poisson


def _pmf(counts, rate):
    return np.exp(xlogy(counts, rate) - rate - gammaln(counts + 1))


def _arrival_stock(a, c, u, v):
    """Return the probabilities of R = 0, ..., a + c."""
    total = a + c
    if total == 0:
        return np.ones(1)

    # First-week stock max(a - X, 0), in ascending order. The mass
    # at zero includes the entire upper tail of X.
    first_stock = np.arange(a + 1)
    remaining = np.empty(a + 1)
    remaining[0] = pdtrc(a - 1, u) if a else 1.0
    remaining[1:] = _pmf(a - first_stock[1:], u)

    # Only Y < a + c can leave positive stock. Its other outcomes
    # contribute to the zero state through the survival function.
    second_demand = _pmf(np.arange(total), v)
    positive = np.convolve(remaining, second_demand[::-1])[a:]
    if c:
        zero = remaining @ pdtrc(c + first_stock - 1, v)
    else:
        zero = remaining[0] + remaining[1:] @ pdtrc(first_stock[1:] - 1, v)
    return np.concatenate(([zero], positive))


def _quantile(stock_mass, w, p, upper):
    # P(Z - R <= q) = sum_r P(R = r) P(Z <= q + r).
    stock = np.arange(stock_mass.size)
    lower = 0
    while lower < upper:
        middle = (lower + upper) // 2
        if stock_mass @ pdtr(middle + stock, w) >= p:
            upper = middle
        else:
            lower = middle + 1
    return lower


def _states(f, a, c, p):
    # The quantile of Z bounds that of Z - R because R is nonnegative.
    upper = np.asarray(poisson.ppf(p, f[:, 2]), dtype=np.int64) + 1
    for (u, v, w), available, inbound, limit in zip(f, a, c, upper, strict=True):
        available, inbound = int(available), int(inbound)
        stock_mass = _arrival_stock(available, inbound, u, v)
        optimal = _quantile(stock_mass, w, p, int(limit))
        yield stock_mass, optimal, available, inbound, u, v, w


def order(f, a, c, k):
    """Order for forecast rows (X, Y, Z) in zero-based VN2 round k."""
    if not 0 <= k < 6:
        raise ValueError("VN2 round must be between 0 and 5")
    p = 5 / 6 if k == 5 else 0.75
    return np.fromiter(
        (state[1] for state in _states(f, a, c, p)),
        dtype=np.int64,
        count=len(f),
    )


def _poisson_shortage(level, rate):
    """Compute E[(D - level)^+] for Poisson D, with no tail cutoff."""
    return rate * _pmf(level, rate) + (rate - level) * pdtrc(level, rate)


def _cost(stock_mass, w, q):
    level = np.arange(stock_mass.size) + q
    shortage = _poisson_shortage(level, w)
    # E[(level - Z)^+] = level - E[Z] + E[(Z - level)^+].
    return stock_mass @ (0.2 * (level - w + shortage) + shortage)


def _loss_bound(a, c, u, v):
    total = a + c
    delay = np.arange(c)
    timing = pdtrc(a + delay, u) @ pdtr(c - 1 - delay, v)
    mean = max(0.0, _poisson_shortage(total, u + v) + timing)
    whole = int(mean)

    # E|L - E[L]| = 2 E[(E[L] - L)^+]. For integer L the latter
    # expectation is a finite sum of CDF values. L <= j iff both
    # X <= a + j and X + Y <= a + c + j.
    first_mass = _pmf(np.arange(a + whole + 1), u)
    second_cdf = pdtr(np.arange(c, total + whole + 1), v)
    below_mean = 0.0
    for j in range(whole):
        below_mean += first_mass[: a + j + 1] @ second_cdf[: a + j + 1][::-1]
    below_mean += (mean - whole) * (first_mass @ second_cdf[::-1])
    return 1.2 * below_mean


def diagnostic(f, a, c, q):
    """Sum final-round model costs, the loss bound and order quantities."""
    optimal_cost = 0.0
    h86_cost = 0.0
    loss_bound = 0.0
    optimal_units = 0
    for state, h86 in zip(_states(f, a, c, 5 / 6), q, strict=True):
        stock_mass, optimal, available, inbound, u, v, w = state
        optimal_cost += _cost(stock_mass, w, optimal)
        h86_cost += _cost(stock_mass, w, int(h86))
        loss_bound += _loss_bound(available, inbound, u, v)
        optimal_units += optimal
    return {
        "optimal_cost": float(optimal_cost),
        "h86_cost": float(h86_cost),
        "loss_bound": float(loss_bound),
        "h86_units": float(np.sum(q)),
        "optimal_units": float(optimal_units),
    }
