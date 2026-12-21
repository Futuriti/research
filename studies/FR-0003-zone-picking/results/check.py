"""Reproduce the benchmark tables from the accompanying CSV files."""

import csv
import re
import statistics
from collections import defaultdict
from decimal import Decimal
from math import isclose, isfinite
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read(name):
    with (ROOT / f"{name}.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def key(row, id_column):
    return row["class"], int(row[id_column])


def index(rows, columns):
    result = {}
    for row in rows:
        identity = tuple(row[column] for column in columns)
        require(identity not in result, f"Duplicate row {identity}")
        result[identity] = row
    return result


def values(rows, column, convert=int):
    return [convert(row[column]) for row in rows]


def average(rows, column, convert=int):
    return statistics.mean(values(rows, column, convert))


def is_digest(value):
    return re.fullmatch(r"[a-f0-9]{64}", value) is not None


def validate_run(row, audit, limit, ref_cost, f1_cost, identity):
    require(is_digest(row["sha256"]), f"{identity} input digest")
    require(isclose(float(audit["limit_seconds"]), limit), f"{identity} time limit")
    for field in (ref_cost, f1_cost, "items_ref", "items_f1", "peak_ref", "peak_f1"):
        require(int(row[field]) > 0, f"{identity} {field}")
    for field in ("orders_ref", "orders_f1"):
        require(int(audit[field]) > 0, f"{identity} {field}")
    for field in ("seconds_ref", "seconds_f1"):
        time = float(row[field])
        require(isfinite(time) and time >= 0, f"{identity} {field}")


def validate_single(row, extra, source, identity):
    require(Decimal(row["paper"]) == Decimal(source["paper_cost"]), f"{identity} paper cost")
    modes = ["edge24x2v0"]
    if row["class"].endswith("fewerzones"):
        modes = ["skipx2v0", "edge24x2v18"]
    attempts = [int(extra[f"cost_attempt_{i}"]) for i in range(1, len(modes) + 1)]
    elapsed = [float(extra[f"seconds_attempt_{i}"]) for i in range(1, len(modes) + 1)]
    best = min(range(len(attempts)), key=attempts.__getitem__)
    require(attempts[best] == int(row["candidate"]), f"{identity} winner cost")
    require(extra["algorithm_f1"] == modes[best], f"{identity} winner mode")
    require(isclose(sum(elapsed), float(row["seconds_f1"]), abs_tol=1e-5), f"{identity} attempt time")


def validate_multi(row, extra, phases, identity):
    require([int(p["phase"]) for p in phases] == list(range(101)), f"{identity} phase indices")
    for field in ("binary_sha256", "route_sha256_ref", "route_sha256_f1"):
        require(is_digest(extra[field]), f"{identity} {field}")
    require(row["bounded"] in ("True", "False"), f"{identity} comparison type")
    bounded = row["bounded"] == "True"
    lower = sum(values(phases, "lower_ref"))
    require(lower == int(extra["reference_lower"]) and lower > 0, f"{identity} bound sum")
    require(int(row["comparison"]) == (lower if bounded else int(row["route_cost_ref"])),
            f"{identity} comparison cost")
    require(extra["algorithm_ref"] == ("certskipv0" if bounded else "Soft+CVRP"),
            f"{identity} control mode")
    require((100 * int(row["cost_f1"]) <= 99 * lower) == bounded,
            f"{identity} bound selection")
    for field in ("route_cost_ref", "cost_f1", "items_ref", "items_f1", "orders_ref", "orders_f1"):
        counts = values(phases, field)
        require(all(count >= 0 for count in counts) and sum(counts) == int(row[field]),
                f"{identity} {field} phase sum")
    for p in phases:
        lo = int(p["lower_ref"])
        route = int(p["route_cost_ref"])
        bound_pass = int(p["route_bound_pass_ref"])
        require(0 <= lo <= min(route, bound_pass), f"{identity} phase {p['phase']} bound")
        if bounded:
            require(route == bound_pass, f"{identity} phase {p['phase']} reference route")
    for field, summary in (("route_cost_ref", "route_cost100_ref"), ("cost_f1", "cost100_f1")):
        require(sum(values(phases[:100], field)) == int(extra[summary]), f"{identity} first 100 phases")
    for suffix in ("ref", "f1"):
        require(int(extra[f"open_orders_{suffix}"]) >= 0, f"{identity} open orders")
        require(0 <= float(extra[f"mean_age_{suffix}"]) <= int(row[f"max_age_{suffix}"]),
                f"{identity} open order age")


def reduction(candidate, reference):
    return 100 * (1 - candidate / reference)


def table(headers, rows):
    print("| " + " | ".join(headers) + " |")
    print("| " + " | ".join("---" for _ in headers) + " |")
    for row in rows:
        print("| " + " | ".join(map(str, row)) + " |")
    print()


def report(scenario, benchmarks, phase_groups):
    single = scenario == "single"
    id_column = "index" if single else "seed"
    ref_cost = "reference" if single else "route_cost_ref"
    f1_cost = "candidate" if single else "cost_f1"
    grouped = defaultdict(list)
    for row in read(scenario):
        grouped[row["class"]].append(row)
    audits = index(read(f"{scenario}-audit"), ("class", id_column))
    rescored = index((r for r in read("rescore") if r["scenario"] == scenario), ("class", "id"))
    require(set(grouped) == set(benchmarks), f"{scenario} class set")
    cost_rows, service_rows, timing_rows, sensitivity_rows = [], [], [], []
    passed = 0
    for cls, source in benchmarks.items():
        rows = sorted(grouped[cls], key=lambda row: int(row[id_column]))
        ids = range(5) if single else range(20261219, 20261224)
        require(values(rows, id_column) == list(ids), f"{cls} {scenario} run IDs")
        limit = float(source["limit_seconds"])
        extras = []
        first100_items = [0, 0]
        for row in rows:
            identity = key(row, id_column)
            extra = audits.pop((cls, row[id_column]))
            extras.append(extra)
            # Multi-phase service counts are in the primary CSV.
            validate_run(row, extra | row, limit, ref_cost, f1_cost, identity)
            if single:
                validate_single(row, extra, source, identity)
            else:
                phases = phase_groups.pop(identity)
                validate_multi(row, extra, phases, identity)
                first100_items[0] += sum(values(phases[:100], "items_ref"))
                first100_items[1] += sum(values(phases[:100], "items_f1"))
        paper = Decimal(source["paper_cost"])
        candidate = Decimal(sum(values(rows, f1_cost))) / len(rows)
        route = Decimal(sum(values(rows, ref_cost))) / len(rows)
        comparison_column = ref_cost if single else "comparison"
        comparison = Decimal(sum(values(rows, comparison_column))) / len(rows)
        scores = values(rows, f1_cost)
        gaps = [b - a for b, a in zip(values(rows, comparison_column), scores)]
        route_gaps = [b - a for b, a in zip(values(rows, ref_cost), scores)]
        max_ref = max(values(rows, "seconds_ref", float))
        max_f1 = max(values(rows, "seconds_f1", float))
        in_time = max(max_ref, max_f1) <= limit + 1e-8
        passed += in_time and candidate <= Decimal("0.99") * min(paper, comparison)
        certificates = 0
        for row, extra in zip(rows, extras):
            res = rescored.pop((cls, row[id_column]))
            lower = int(res["lower"])
            require(res["reference"] == row[ref_cost] and res["candidate"] == row[f1_cost],
                    f"{cls} rescored costs")
            require(0 <= lower <= int(res["reference"]), f"{cls} bound")
            if not single:
                require(lower == int(extra["reference_lower"]), f"{cls} stream bound")
            certificates += 100 * int(res["candidate"]) <= 99 * lower
        cost_rows.append((cls, f"{paper:.1f}", f"{comparison:.1f}", f"{route:.1f}", f"{candidate:.1f}",
                          f"{paper - candidate:.1f}", f"{reduction(candidate, paper):.2f}%",
                          f"{reduction(candidate, comparison):.2f}%", f"{reduction(candidate, route):.2f}%",
                          f"{statistics.stdev(scores):.1f}", f"{statistics.stdev(gaps):.1f}",
                          f"{statistics.stdev(route_gaps):.1f}", f"{sum(x > 0 for x in gaps)}/5", f"{certificates}/5"))
        items_ref, items_f1 = (average(rows, field) for field in ("items_ref", "items_f1"))
        orders_ref, orders_f1 = (average(extras if single else rows, field)
                                   for field in ("orders_ref", "orders_f1"))
        actual_ref = float(route) / items_ref
        actual_f1 = float(candidate) / items_f1
        service_rows.append((cls, f"{items_ref:.1f}", f"{items_f1:.1f}", f"{orders_ref:.1f}",
                             f"{orders_f1:.1f}", source["paper_cost_per_item"] or "-", f"{actual_ref:.3f}",
                             f"{actual_f1:.3f}", f"{reduction(actual_f1, actual_ref):.2f}%"))
        timing_rows.append((cls, f"{average(rows, 'seconds_ref', float):.2f}",
                            f"{average(rows, 'seconds_f1', float):.2f}", f"{max_ref:.2f}", f"{max_f1:.2f}",
                            source["limit_seconds"], f"{max(values(rows, 'peak_ref')) / 2**20:.1f}",
                            f"{max(values(rows, 'peak_f1')) / 2**20:.1f}", "yes" if in_time else "no"))
        if not single:
            age_ref, age_f1 = (average(extras, field, float) for field in ("mean_age_ref", "mean_age_f1"))
            sensitivity_rows.append((cls, f"{average(extras, 'route_cost100_ref'):.1f}",
                                     f"{average(extras, 'cost100_f1'):.1f}",
                                     f"{first100_items[0] / len(rows):.1f}", f"{first100_items[1] / len(rows):.1f}",
                                     f"{age_ref:.2f}", f"{age_f1:.2f}",
                                     max(values(rows, "max_age_ref")), max(values(rows, "max_age_f1")),
                                     f"{average(extras, 'open_orders_ref'):.1f}",
                                     f"{average(extras, 'open_orders_f1'):.1f}"))
    require(not rescored, f"{scenario} unused rescore rows")
    require(not audits, f"{scenario} unused audit rows")
    print(f"## {scenario} - {passed}/{len(benchmarks)} classes meet the 1% and time targets\n")
    table(("Class", "Paper", "Comparison", "Control routes", "F1 routes", "Paper - F1",
           "vs paper", "vs comparison", "vs control routes", "SD F1", "SD comparison - F1",
           "SD control routes - F1", "Original wins", "Table 2 certificates"), cost_rows)
    table(("Class", "Items control", "Items F1", "Orders control", "Orders F1", "Paper cost/item",
           "Control route cost/item", "F1 cost/item", "Cost/item reduction"), service_rows)
    table(("Class", "Mean s control", "Mean s F1", "Max s control", "Max s F1", "Limit s", "Peak MiB control",
           "Peak MiB F1", "In time"), timing_rows)
    if sensitivity_rows:
        table(("Class", "First 100 phases control routes", "First 100 phases F1", "First 100 phases items control",
               "First 100 phases items F1", "Mean age control",
               "Mean age F1", "Max age control", "Max age F1", "Open orders control", "Open orders F1"),
              sensitivity_rows)


def main():
    benchmarks = index(read("benchmarks"), ("scenario", "class"))
    phase_groups = defaultdict(list)
    for row in read("multi-phases"):
        phase_groups[key(row, "seed")].append(row)
    for scenario in ("single", "multi"):
        subset = {cls: row for (mode, cls), row in benchmarks.items() if mode == scenario}
        report(scenario, subset, phase_groups)
    require(not phase_groups, "Unused phase rows")
    l10 = index((r for r in read("single") if r["class"] == "large-fewzones"), ("index", "sha256"))
    ordering = read("l10-ordering")
    for row in ordering:
        base = l10.pop((row["index"], row["sha256"]))
        require(row["dga_ordering"] == base["reference"], "L10 reordered cost")
    require(not l10, "Incomplete L10 data")
    print(f"L10 FDGA {average(ordering, 'fdga'):.1f}, DGA ordering {average(ordering, 'dga_ordering'):.1f}")


if __name__ == "__main__":
    main()
