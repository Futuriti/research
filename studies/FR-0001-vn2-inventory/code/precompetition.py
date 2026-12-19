"""Replay historical episodes with shared training histories from the first 157 sales weeks."""

import numpy as np
import pandas as pd

from volatile import policy

ORIGINS = (53, 61, 69, 77, 85, 93, 105, 113, 121, 129, 137, 145)
H86_COSTS = (3676.4, 3629.0, 4201.4, 4374.8, 6273.4, 4260.8,
             4096.8, 3446.0, 3602.8, 4596.0, 5665.0, 3802.0)


def historical_benchmark(sales, flags, master, available, later, round_index):
    # All ISO years represented in the sales history have 52 weeks.
    weeks = sales.shape[1]
    observed = np.where(flags, sales, np.nan)
    calendar = np.arange(weeks) % 52
    factors = np.bincount(calendar, np.nanmean(observed, axis=0)) / np.bincount(calendar)
    adjusted = observed[:, -13:] / factors[calendar[-13:]]
    level = np.nansum(adjusted, axis=1) / np.maximum(1, flags[:, -13:].sum(axis=1))
    forecast = level * factors[np.arange(weeks, weeks + 4) % 52].sum()
    return np.rint((forecast - available - later).clip(0))


def h86(sales, flags, master, available, later, round_index):
    return policy(sales, flags, master, available, later, round_index, "shrink")


def window(method, origin, sales, flags, master, multiplier=1.1):
    level = sales[:, origin - 13:origin].mean(axis=1)
    inventory = np.ceil(level * multiplier)
    next_delivery = np.zeros_like(inventory)
    later_delivery = np.rint(level * multiplier)
    cost = np.zeros_like(inventory)
    for week in range(8):
        cutoff = origin + week
        available = inventory + next_delivery
        order = 0
        if week < 6:
            order = method(sales[:, :cutoff].copy(), flags[:, :cutoff].copy(), master.copy(),
                           available.copy(), later_delivery.copy(), week)
            if order.shape != inventory.shape or not np.all((order >= 0) & (order == np.rint(order))):
                raise ValueError(f"Invalid order at historical origin {origin}, round {week + 1}")
        net = available - sales[:, cutoff]
        inventory = net.clip(0)
        next_delivery, later_delivery = later_delivery, order
        if week >= 2:
            cost += inventory + 5 * (-net).clip(0)
    return float(cost.sum() / 5)


def verify_history(sales_file, data):
    week_zero = pd.read_csv(sales_file).set_index(["Store", "Product"])
    flags = data["in_stock"].loc[week_zero.index, week_zero.columns].to_numpy(dtype=bool)
    master = data["master"].loc[week_zero.index].reset_index().to_numpy(dtype=int)
    sales = week_zero.to_numpy(dtype=float)
    if sales.shape != (599, 157):
        raise ValueError(f"Unexpected pre-competition sales dimensions: {sales.shape}")

    costs = [window(h86, origin, sales, flags, master) for origin in ORIGINS]
    if tuple(costs) != H86_COSTS:
        raise ValueError(f"Historical H86 window costs differ: {costs}")
    baseline = [window(historical_benchmark, origin, sales, flags, master) for origin in ORIGINS]
    if round(float(np.mean(baseline)), 2) != 5372.53:
        raise ValueError(f"Historical benchmark mean differs: {np.mean(baseline):.2f}")
    print(f"12 historical windows: H86 mean {np.mean(costs):,.2f} EUR, "
          f"sample SD {np.std(costs, ddof=1):,.2f} EUR, "
          f"historical benchmark mean {np.mean(baseline):,.2f} EUR")

    # Table 2: these alternatives run ONLY on the first 157 weeks.
    from mix import policy as blend
    from combined import candidate
    from exactloss import policy as correct
    alternatives = {
        "H01": (historical_benchmark, (5372.53, 1650.16, 4229.50)),
        "H55": (lambda *a: blend(*a, "bayes"), (4335.68, 848.71, 3921.00)),
        "H74": (lambda *a: candidate(*a, "volatile", False), (4330.78, 847.12, 3909.40)),
        "H77": (lambda *a: correct(*a, "exact"), (4327.23, 850.60, 3910.40)),
        "H78": (lambda *a: correct(*a, "continuous"), (4312.57, 852.74, 3905.70)),
        "H86": (h86, (4302.03, 863.70, 3886.60)),
    }
    for label, (method, expected) in alternatives.items():
        values = np.asarray(baseline if label == "H01" else costs if label == "H86" else
                            [window(method, o, sales, flags, master) for o in ORIGINS])
        stats = np.round([values.mean(), values.std(ddof=1), values[[0,6]].mean()], 2)
        print(label, "mean / SD / spring:", stats)
        if tuple(stats) != expected:
            raise ValueError(f"{label} development statistics differ")
    margins = np.array(baseline) - costs
    print("Paired mean and median saving:", round(margins.mean(), 2), round(np.median(margins), 2))
    changes = []
    for origins, levels in [([52, 54, 104, 106], [.7, 1.1, 1.5]),
                            ([57, 65, 73, 81, 89, 97, 109, 117, 125, 133, 141, 149], [1.1])]:
        for level in levels:
            for origin in origins:
                pair = [window(method, origin, sales, flags, master, level)
                        for method in (historical_benchmark, h86)]
                changes.append(round(pair[0] - pair[1], 1))
    print("Sensitivity savings:", changes)
    if len(changes) != 24 or min(changes) != 18.0:
        raise ValueError("Sensitivity checks differ")

