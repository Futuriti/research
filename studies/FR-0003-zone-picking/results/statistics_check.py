"""Reproduce the paired estimates and verify estimates.csv.

Each row summarizes five complete control/F1 pairs. Means and pooled rates
use realized routes. The separate GS columns use a mean of run-level rates.
Published GS rates are rounded and the comparison is descriptive.

For a percent reduction p = 100(1 - prod(mean(X_j)**a_j)), linearize at the
sample means. For each pair i, set u_i = -100 * (1 - p/100) *
sum_j(a_j * (X_ij - mean(X_j)) / mean(X_j)). The approximate pointwise 95%
interval is p +/- t_(4,.975) * stdev(u_i) / sqrt(5). This keeps the covariance
within each pair, including between distance and the amount picked. For an
absolute change, replace u_i with the observed paired difference. These
intervals describe local input variability under the independent-pair
approximation. They do not address instance identity or multiple comparisons.
"""

import argparse
import csv
import io
from fractions import Fraction
from math import prod, sqrt
from statistics import mean, stdev

from check import ROOT, index, read, require


PAIR_COUNT = 5
T95_DF4 = 2.7764451051977987
# GS [2], Appendix D, minimum-total-cost row in each benchmark table.
GS_ORDER_RATE = {
    "24": "87.98",
    "26": "53.51",
    "28": "35.28",
    "30": "62.97",
    "32": "84.85",
    "34": "41.66",
}


def estimate_with_ci(name, estimate, pair_values):
    margin = T95_DF4 * stdev(pair_values) / sqrt(PAIR_COUNT)
    return {
        name: estimate,
        f"{name}_ci95_low": estimate - margin,
        f"{name}_ci95_high": estimate + margin,
    }


def percent_reduction(name, columns):
    # Positive exponent for numerator terms, negative for denominator terms.
    means = [mean(values) for values, _ in columns]
    ratio = prod(avg**power for avg, (_, power) in zip(means, columns))
    influence = [
        -100 * ratio * sum(
            power * (values[i] - avg) / avg
            for avg, (values, power) in zip(means, columns)
        )
        for i in range(PAIR_COUNT)
    ]
    return estimate_with_ci(name, 100 * (1 - ratio), influence)


def paired_change(name, ref, f1):
    differences = [candidate - control for control, candidate in zip(ref, f1)]
    return estimate_with_ci(name, mean(differences), differences)


def positive_ints(rows, column):
    result = [int(row[column]) for row in rows]
    require(all(x > 0 for x in result), f"Invalid {column}")
    return result


def summarize(source, rows, audit):
    scenario, cls = source["scenario"], source["class"]
    single = scenario == "single"
    control_cost = positive_ints(rows, "reference" if single else "route_cost_ref")
    f1_cost = positive_ints(rows, "candidate" if single else "cost_f1")
    items_ref = positive_ints(rows, "items_ref")
    items_f1 = positive_ints(rows, "items_f1")
    orders_ref = positive_ints(audit if single else rows, "orders_ref")
    orders_f1 = positive_ints(audit if single else rows, "orders_f1")
    costs = [(f1_cost, 1), (control_cost, -1)]
    result = {
        "scenario": scenario,
        "class": cls,
        "pairs": len(rows),
        "mean_cost_ref": mean(control_cost),
        "mean_cost_f1": mean(f1_cost),
        "gs_table": source["paper_table"],
        "gs_method": source["paper_method"],
        "gs_mean_cost": float(source["paper_cost"]),
    }
    result.update(percent_reduction("cost_reduction_pct", costs))
    for metric, ref, f1 in (
        ("item", items_ref, items_f1),
        ("order", orders_ref, orders_f1),
    ):
        result[f"mean_{metric}s_ref"] = mean(ref)
        result[f"mean_{metric}s_f1"] = mean(f1)
        result[f"pooled_cost_per_{metric}_ref"] = sum(control_cost) / sum(ref)
        result[f"pooled_cost_per_{metric}_f1"] = sum(f1_cost) / sum(f1)
        result.update(
            percent_reduction(
                f"pooled_cost_per_{metric}_reduction_pct",
                costs + [(ref, 1), (f1, -1)],
            )
        )
        if not single:
            rate_ref = mean(Fraction(cost, count) for cost, count in zip(control_cost, ref))
            rate_f1 = mean(Fraction(cost, count) for cost, count in zip(f1_cost, f1))
            gs = Fraction(
                source["paper_cost_per_item"]
                if metric == "item" else GS_ORDER_RATE[source["paper_table"]]
            )
            result.update({
                f"mean_run_cost_per_{metric}_ref": rate_ref,
                f"mean_run_cost_per_{metric}_f1": rate_f1,
                f"gs_mean_run_cost_per_{metric}": gs,
                f"gs_cost_per_{metric}_advantage": gs - rate_f1,
                f"gs_cost_per_{metric}_advantage_pct": 100 * (1 - rate_f1 / gs),
            })
    result.update(paired_change("orders_change_f1_minus_ref", orders_ref, orders_f1))
    result.update(
        percent_reduction("orders_reduction_pct", [(orders_f1, 1), (orders_ref, -1)])
    )
    if not single:
        age_ref = [float(row["mean_age_ref"]) for row in audit]
        age_f1 = [float(row["mean_age_f1"]) for row in audit]
        result["mean_final_age_ref"] = mean(age_ref)
        result["mean_final_age_f1"] = mean(age_f1)
        result.update(paired_change("final_age_change_f1_minus_ref", age_ref, age_f1))
    if cls == "medium-longbatch":
        # Move from control quantity to F1 quantity at the control rate, then
        # apply the F1 rate at the F1 quantity. Both terms divide by control cost.
        quantity_ratio = sum(items_f1) / sum(items_ref)
        result["m250_savings_quantity_pp"] = 100 * (1 - quantity_ratio)
        result["m250_savings_rate_pp"] = 100 * (
            quantity_ratio - sum(f1_cost) / sum(control_cost)
        )
    return result


def estimates():
    rows = []
    for scenario in ("single", "multi"):
        id_field = "index" if scenario == "single" else "seed"
        runs = index(read(scenario), ("class", id_field))
        audit = index(read(f"{scenario}-audit"), ("class", id_field))
        require(runs.keys() == audit.keys(), f"{scenario} audit key mismatch")
        for source in read("benchmarks"):
            if source["scenario"] != scenario:
                continue
            cls = source["class"]
            identities = sorted(
                (key for key in runs if key[0] == cls), key=lambda key: int(key[1])
            )
            require(len(identities) == PAIR_COUNT, f"{scenario} {cls} pair count")
            rows.append(summarize(
                source, [runs.pop(key) for key in identities],
                [audit.pop(key) for key in identities],
            ))
        require(not runs, f"{scenario} missing benchmark rows")
    require(len(rows) == 14, "Expected 14 configurations")
    return rows


def csv_text(rows):
    columns = list(dict.fromkeys(field for row in rows for field in row))
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=columns, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow({
            field: f"{float(value):.12g}" if isinstance(value, (float, Fraction)) else value
            for field, value in row.items()
        })
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--write", action="store_true", help="Regenerate estimates.csv")
    args = parser.parse_args()
    path = ROOT / "estimates.csv"
    expected = csv_text(estimates())
    if args.write:
        with path.open("w", encoding="utf-8", newline="\n") as stream:
            stream.write(expected)
    require(path.read_text(encoding="utf-8") == expected, "estimates.csv differs")
    print("Verified 14 configurations in estimates.csv")


if __name__ == "__main__":
    main()
