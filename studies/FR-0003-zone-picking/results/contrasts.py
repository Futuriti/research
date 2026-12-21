"""Compute paired contrasts for the single-phase and stream experiments."""

from collections import defaultdict
from math import sqrt
from statistics import mean, stdev

if __package__:
    from .check import index, is_digest, read, require
else:
    from check import index, is_digest, read, require


CLASSES = {
    "M": "medium",
    "M250": "medium-longbatch",
    "M10": "medium-fewzones",
    "M3": "medium-fewerzones",
}
STREAM_CLASSES = ("M", "M250")
TRIM = (
    "skip_fill_cvrp", "skip_stop_cvrp", "skip_stop_f1_route",
    "skip_stop_f1_repack", "skip_stop_f1_exchange_repack",
    "f1_no_exchange_no_repack", "f1_no_exchange", "f1_original",
)
SINGLE_CONTROL = "skip_stop_f1_exchange_repack"
STREAM_CONTROL = "exchange_r"
# Two-sided Student t quantiles at 1 - .05/2 and 1 - .05/(2*14).
T95 = {5: 2.776445105197793, 12: 2.200985160091639}
T_BONFERRONI = {5: 6.138039862471105, 12: 3.688669571373638}


def singles():
    """Return each (class, sample size) cell with variants aligned by input."""
    archived = index(read("single"), ("class", "index"))
    archived_hashes = {r["sha256"] for r in archived.values()}
    cells = defaultdict(lambda: defaultdict(list))
    for file, count in (("trim", 271), ("extension", 324)):
        rows = read(file)
        require(len(rows) == count, f"{file}: expected {count} rows")
        for r in rows:
            cls, cohort = r["class"], r["cohort"]
            seed, instance = int(r["seed"]), int(r["index"])
            require(cls in CLASSES, f"{file}: unknown class {cls}")
            if cohort == "original":
                require(file == "trim" and seed == 1 and instance in range(5),
                        f"{file}: invalid archived run ID for {cls}")
                cell, run_id = (cls, 5), instance
            else:
                require(cohort == "independent" and (cls == "M") == (file == "trim")
                        and seed in range(20270101, 20270113) and instance == 0,
                        f"{file}: invalid independent run ID for {cls}")
                cell, run_id = (cls, 12), seed
            require(r["verified"] == "True" and int(r["items"]) >= int(r["quota"]) > 0
                    and int(r["cost"]) > 0 and int(r["orders"]) > 0,
                    f"{file}: invalid solution for {cell}, run {run_id}")
            cells[cell][run_id].append(r)

    result = {}
    seen = set()
    for cls, name in CLASSES.items():
        # This is the branch order used by the frozen solver on ties.
        branches = ("skipx2v0", "edge24x2v18") if cls == "M3" else ("edge24x2v0",)
        expected = {(v, "") for v in TRIM[:5]} | {(v, b) for v in TRIM[5:] for b in branches}
        for n in (5, 12):
            cell = cls, n
            by_run = cells[cell]
            ids = range(5) if n == 5 else range(20270101, 20270113)
            require(set(by_run) == set(ids), f"{cell}: incomplete run IDs")
            variants = {v: [] for v in TRIM}
            for run_id in ids:
                context = f"{cell}, run {run_id}"
                rows = index(by_run[run_id], ("variant", "f1_branch"))
                require(rows.keys() == expected, f"{context}: incomplete variant/branch set")
                hashes = {r["sha256"] for r in rows.values()}
                require(len(hashes) == 1, f"{context}: variant input hashes differ")
                digest = next(iter(hashes))
                require(is_digest(digest) and digest not in seen, f"{context}: invalid or reused input hash")
                seen.add(digest)
                require(len({r["quota"] for r in rows.values()}) == 1, f"{context}: inconsistent quota")
                for group in ([(v, "") for v in TRIM[1:5]],
                              *[[(v, b) for v in TRIM[5:]] for b in branches]):
                    counts = {(rows[k]["items"], rows[k]["orders"]) for k in group}
                    require(len(counts) == 1, f"{context}: throughput changed under postprocessing")

                branch = min(branches, key=lambda b: int(rows["f1_original", b]["cost"]))
                fill, f1 = rows[TRIM[0], ""], rows["f1_original", branch]
                if n == 5:
                    source = archived[name, str(run_id)]
                    require((digest, fill["cost"], f1["cost"], fill["items"], f1["items"])
                            == (source["sha256"], source["reference"], source["candidate"],
                                source["items_ref"], source["items_f1"]),
                            f"{context}: archived results differ")
                else:
                    require(digest not in archived_hashes, f"{context}: reused archived input")
                for v in TRIM:
                    variants[v].append(rows[v, branch if v in TRIM[5:] else ""])
            result[cell] = variants
    return result


def _stream_index(rows, columns):
    names = {CLASSES[c] for c in STREAM_CLASSES}
    return index((r for r in rows if r["class"] in names), columns)


def streams():
    """Return each (class, arrival scenario) cell with arms aligned by seed."""
    archive = _stream_index(read("multi"), ("class", "seed"))
    audits = _stream_index(read("multi-audit"), ("class", "seed"))
    phase_zero = _stream_index((r for r in read("multi-phases") if r["phase"] == "0"),
                               ("class", "seed"))
    require(archive.keys() == audits.keys() == phase_zero.keys(), "Stream archive: unmatched run IDs")
    schema = {
        "endogenous": ("", ("stop", "no_reassign")),
        "fixed": ("2700", ("fill", "stop", "no_reassign", "f1")),
        "quota": ("2500", ("stop", "f1")),
    }
    run_ids = {(CLASSES[c], str(s)) for c in STREAM_CLASSES for s in range(20261219, 20261224)}
    require(archive.keys() == run_ids, "Stream archive: unexpected seeds")
    digests = {r["sha256"] for r in archive.values()}
    require(len(digests) == len(run_ids) and all(map(is_digest, digests)), "Stream archive: invalid input hashes")
    result = {}
    first_cost = {}
    released = {}
    for scenario, (rate, base_arms) in schema.items():
        combined = {}
        for file, arms in ((scenario, base_arms), (f"{scenario}_exchange", ("exchange", "exchange_r"))):
            rows = index(read(file), ("class", "seed", "arm"))
            require(rows.keys() == {(*k, arm) for k in run_ids for arm in arms},
                    f"{file}: incomplete or unexpected run IDs")
            combined.update(rows)
        if scenario == "endogenous":
            for key, source in archive.items():
                audit, phase = audits[key], phase_zero[key]
                for arm, suffix, cost in (("fill", "ref", "route_cost_ref"), ("f1", "f1", "cost_f1")):
                    combined[(*key, arm)] = {
                        "class": key[0], "seed": key[1], "sha256": source["sha256"], "arm": arm,
                        "phases": "101", "arrivals_per_step": "", "cost": source[cost],
                        "items": source[f"items_{suffix}"], "orders": source[f"orders_{suffix}"],
                        "open": audit[f"open_orders_{suffix}"], "mean_age": audit[f"mean_age_{suffix}"],
                        "max_age": source[f"max_age_{suffix}"], "first_cost": phase[cost],
                        "seconds": source[f"seconds_{suffix}"],
                    }

        arms = ("stop", "exchange", "exchange_r", "f1")
        if scenario != "quota":
            arms += ("fill", "no_reassign")
        for cls in STREAM_CLASSES:
            groups = {arm: [] for arm in arms}
            for name, seed in sorted(k for k in run_ids if k[0] == CLASSES[cls]):
                totals = set()
                for arm in arms:
                    key = name, seed, arm
                    row = combined[key]
                    context = f"{scenario}, {cls}, seed {seed}, {arm}"
                    phase_cost = int(row["first_cost"])
                    require(row["sha256"] == archive[name, seed]["sha256"], f"{context}: wrong input hash")
                    require(row["phases"] == "101" and row["arrivals_per_step"] == rate,
                            f"{context}: wrong arrival rule")
                    require(0 < phase_cost <= int(row["cost"]) and int(row["items"]) > 0
                            and int(row["orders"]) > 0 and int(row["open"]) >= 0
                            and 0 <= float(row["mean_age"]) <= int(row["max_age"]),
                            f"{context}: invalid solution totals")
                    require(phase_cost == first_cost.setdefault(key, phase_cost),
                            f"{context}: first-phase cost differs across arrival rules")
                    totals.add(int(row["orders"]) + int(row["open"]))
                    groups[arm].append(row)
                if rate:
                    require(len(totals) == 1, f"{scenario}, {cls}, seed {seed}: unequal released orders")
                    released[scenario, cls, seed] = totals.pop()
                    if scenario == "quota":
                        require(released[scenario, cls, seed] < released["fixed", cls, seed],
                                f"{cls}, seed {seed}: lower arrival rate did not release fewer orders")
            result[cls, scenario] = groups

    # Compare Fill only on a complete cohort. Partial prefixes are kept
    # exclusively for checking when a further full batch became infeasible.
    full = index(read("quota_fill"), ("class", "seed"))
    require(full.keys() == run_ids, "Quota Fill: incomplete run IDs")
    for cls in STREAM_CLASSES:
        rows = []
        for name, seed in sorted(k for k in run_ids if k[0] == CLASSES[cls]):
            r = full[name, seed]
            require(r["arm"] == "fill" and r["arrivals_per_step"] == "2500"
                    and r["sha256"] == archive[name, seed]["sha256"]
                    and int(r["first_cost"]) == first_cost[name, seed, "fill"],
                    f"Quota Fill: invalid input or first phase for {name} {seed}")
            n = int(r["phases"])
            cap = 50 if cls == "M" else 250
            require(0 < n <= 101 and int(r["orders"]) % cap == 0
                    and int(r["items"]) >= n * 2500, "Invalid full-batch prefix")
            if n == 101:
                require(int(r["orders"]) + int(r["open"]) == released["quota", cls, seed],
                        "Quota Fill: unequal releases")
                rows.append(r)
            else:
                require(int(r["capacity"]) == cap and 0 <= int(r["remaining_orders_next"]) < cap
                        and 0 <= int(r["picked_next"]) < 2500, "Invalid Fill shortfall")
        if len(rows) == 5:
            result[cls, "quota"]["fill"] = rows
    return result


def effect(a, b, unit="items"):
    """Return percent reduction from a to b, pointwise and family intervals, and strict wins."""
    x = index(a, ("sha256",))
    y = index(b, ("sha256",))
    require(x.keys() == y.keys(), "Paired contrast input hashes differ")
    n = len(x)
    require(n in T95, f"Paired contrast size must be 5 or 12, got {n}")
    keys = sorted(x)
    cols = []
    for arm, field, power in ((x, "cost", -1), (y, "cost", 1), (x, unit, 1), (y, unit, -1)):
        values = [int(arm[k][field]) for k in keys]
        require(min(values) > 0, f"Paired contrast requires positive {field}")
        cols.append((values, mean(values), power))
    ratio = (cols[1][1] / cols[3][1]) / (cols[0][1] / cols[2][1])
    # Each input contributes all four terms, preserving their covariance.
    contributions = [-100 * ratio * sum(power * (values[i] / avg - 1) for values, avg, power in cols)
                     for i in range(n)]
    standard_error = stdev(contributions) / sqrt(n)
    point = 100 * (1 - ratio)
    margin = T95[n] * standard_error
    family_margin = T_BONFERRONI[n] * standard_error
    wins = sum(int(y[k]["cost"]) * int(x[k][unit]) < int(x[k]["cost"]) * int(y[k][unit])
               for k in keys)
    return point, point - margin, point + margin, point - family_margin, point + family_margin, wins


def _report(label, a, b, unit="items", family=False):
    point, low, high, family_low, family_high, wins = effect(a, b, unit)
    interval = f"95% pointwise [{low:.3f}, {high:.3f}]"
    if family:
        interval += f", 95% Bonferroni [{family_low:.3f}, {family_high:.3f}]"
    print(f"{label} per {unit}: {point:.3f}% {interval}, wins {wins}/{len(a)}")


def main():
    single_cells, stream_cells = singles(), streams()
    wide = read("quota_wide")
    matched = stream_cells["M250", "quota"]
    require(len(wide) == 5, "M250 width: expected five runs")
    by_seed = index(wide, ("seed",))
    for base in matched["f1"]:
        row = by_seed[base["seed"],]
        require(row["arm"] == "wide" and row["class"] == base["class"]
                and row["sha256"] == base["sha256"] and row["phases"] == "101"
                and row["arrivals_per_step"] == "2500"
                and 2500 * 101 <= int(row["items"]) <= 2505 * 101
                and int(row["open"])+int(row["orders"]) == int(base["open"])+int(base["orders"]),
                "M250 width: inconsistent run")
    for label, rows in [("F1", matched["f1"]), ("SXR", matched["exchange_r"]), ("wide", wide)]:
        rate = sum(int(r["cost"]) for r in rows) / sum(int(r["items"]) for r in rows)
        print(f"M250 quota {label}: {rate:.6f} per unit, "
              f"{mean(int(r['orders']) for r in rows):.1f} orders, "
              f"{mean(float(r['seconds']) for r in rows):.2f} s")
        if rows is not wide:
            _report(f"M250 quota wide vs {label}", rows, wide)
    for r in read("quota_fill"):
        print("Quota Fill:", r["class"], r["seed"], "completed phases", r["phases"])
    for (cls, n), groups in single_cells.items():
        _report(f"{cls} n={n}: SX vs Stop CVRP", groups["skip_stop_cvrp"], groups[SINGLE_CONTROL])
        _report(f"{cls} n={n}: SX vs Stop repacked", groups["skip_stop_f1_repack"], groups[SINGLE_CONTROL])
        for arm in TRIM[:-1]:
            _report(f"{cls} n={n}: F1 vs {arm}", groups[arm], groups["f1_original"],
                    family=arm == SINGLE_CONTROL)
    for (cls, scenario), groups in stream_cells.items():
        for unit in ("items", "orders"):
            for arm in groups:
                if arm != "f1":
                    _report(f"{cls} {scenario}: F1 vs {arm}", groups[arm], groups["f1"],
                            unit, family=unit == "items" and arm == STREAM_CONTROL)
            for arm in ("exchange", "exchange_r"):
                _report(f"{cls} {scenario}: {arm} vs stop", groups["stop"], groups[arm], unit)


if __name__ == "__main__":
    try:
        main()
    except FileNotFoundError as error:
        raise SystemExit(f"Required results file missing: {error.filename}") from error
