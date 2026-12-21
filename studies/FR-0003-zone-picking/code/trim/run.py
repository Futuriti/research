"""Reproduce the paired single-phase stopping and postprocessing experiment."""

import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
from time import perf_counter

for name in (
    "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "DOTNET_PROCESSOR_COUNT",
):
    os.environ[name] = "1"
os.environ.setdefault("DOTNET_CLI_HOME", str(Path.cwd() / ".dotnet"))
os.environ["DOTNET_CLI_TELEMETRY_OPTOUT"] = "1"
os.environ["DOTNET_CLI_UI_LANGUAGE"] = "en-US"

TRIM = Path(__file__).resolve().parent
CODE = TRIM.parent
sys.path.insert(0, str(CODE))

from baseline import route as cvrp_route
from single import make
from test_single import modes
from verify import read_instance, require, verify

CLASSES = {
    "M": "medium",
    "M250": "medium-longbatch",
    "M10": "medium-fewzones",
    "M3": "medium-fewerzones",
}
NEW_SEEDS = range(20270101, 20270113)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def patch(path, before, after, count=1):
    code = path.read_text(encoding="utf-8-sig")
    require(code.count(before) == count, f"Unexpected frozen source in {path}")
    path.write_text(code.replace(before, after), encoding="utf-8")


def build(source, work, edit=None):
    stage = work / "src"
    stage.mkdir(exist_ok=True, parents=True)
    for path in source.iterdir():
        if path.suffix in {".cs", ".csproj"}:
            shutil.copyfile(path, stage / path.name)
    if edit:
        edit(stage)
    subprocess.run(
        ["dotnet", "build", str(stage), "-c", "Release", "-m:1",
         "-o", str(work / "bin"), "-p:NuGetAudit=false"],
        check=True,
    )
    return work / "bin" / "F1.dll"


def expose_reference_stop(stage):
    patch(
        stage / "Engine.cs",
        "while(ids.Count<cap && (!insert && width==0 || total<target)){",
        "while(ids.Count<cap && ((!insert && width==0 && !stopAtQuota) || total<target)){",
    )
    patch(stage / "Engine.cs", "readonly bool raw;", "readonly bool raw,stopAtQuota;")
    patch(
        stage / "Engine.cs",
        'insert=mode.StartsWith("ins");',
        'stopAtQuota=mode=="skipstopraw";\n        insert=mode.StartsWith("ins");',
    )


def expose_f1_ablations(stage):
    shutil.copyfile(TRIM / "Replay.cs", stage / "Replay.cs")
    patch(
        stage / "F1.csproj",
        "<OutputType>Exe</OutputType>",
        "<OutputType>Exe</OutputType>\n    <StartupObject>TrimReplay</StartupObject>",
    )
    patch(stage / "Engine.cs", "readonly bool raw;", "readonly bool raw,disableRepack;")
    patch(
        stage / "Engine.cs",
        'price=mode.Contains("v")',
        'disableRepack=mode.EndsWith(":no-repack");\n'
        '        if(disableRepack)mode=mode.Split(\':\')[0];\n'
        '        price=mode.Contains("v")',
    )
    patch(stage / "Engine.cs", "if(price>=0)Repack(result);",
          "if(price>=0 && !disableRepack)Repack(result);", count=2)


def dotnet(dll, *args):
    proc = subprocess.run(
        ["dotnet", str(dll), *map(str, args)],
        check=True, stdout=subprocess.PIPE, text=True,
    )
    stats = proc.stdout.splitlines()[-1].split()
    return float(stats[-2]), int(stats[-1])


def allocation(path):
    return json.loads(path.read_text(encoding="utf-8"))


def check_stopping(full, stop, offsets, quota, items):
    require(len(full) == len(stop) and full[:-1] == stop[:-1], "Prefix batches differ")
    final_orders, final_groups = stop[-1]
    require(final_orders == full[-1][0][:len(final_orders)], "Final order prefix differs")
    groups_by_zone = {int(items[group[0], 4]): group for group in full[-1][1]}
    for group in final_groups:
        zone = int(items[group[0], 4])
        require(group == groups_by_zone[zone][:len(group)], "Final stock prefix differs")
    last_size = int(offsets[final_orders[-1]+1] - offsets[final_orders[-1]])
    picked = sum(len(group) for _, groups in stop for group in groups)
    require(picked - last_size < quota <= picked, "Stop is not the first order at quota")


def assignments(batches):
    return [(orders, sorted(item for route in routes for item in route)) for orders, routes in batches]


def run_instance(instance, work, label, seed, index, executables, expected):
    ref, frozen, trim = executables
    work.mkdir(parents=True, exist_ok=True)
    input_hash = digest(instance)
    single, _, items, _, offsets, _, quota, *_ = read_instance(instance)
    require(single, f"Expected a single-phase input: {instance}")
    rows = []

    def record(variant, branch, path, seconds, peak, routing_seconds=0):
        result = verify(instance, path)
        cost, count = result["total_cost"], result["total_items"]
        rows.append({
            "class": label, "seed": seed, "index": index,
            "cohort": "original" if seed == 1 else "independent",
            "sha256": input_hash, "quota": quota, "variant": variant, "f1_branch": branch,
            "cost": cost, "items": count, "excess_items": count - quota,
            "orders": result["total_orders"], "cost_per_item": f"{cost/count:.9f}",
            "routes": sum(len(routes) for _, routes in allocation(path)),
            "seconds": f"{seconds + routing_seconds:.5f}",
            "cvrp_seconds": f"{routing_seconds:.5f}", "solver_peak_bytes": peak,
            "route_file": path.as_posix(), "route_sha256": digest(path), "verified": True,
        })
        return result

    raws = {}
    for stopping, mode in (("fill", "skipraw"), ("stop", "skipstopraw")):
        raw = work / f"{stopping}.raw"
        out = work / f"skip_{stopping}_cvrp.jsonl"
        seconds, peak = dotnet(ref, instance, raw, mode, 1)
        start = perf_counter()
        cvrp_route(instance, raw, out)
        elapsed = perf_counter() - start
        record(f"skip_{stopping}_cvrp", "", out, seconds, peak, elapsed)
        raws[stopping] = raw, seconds

    fill = allocation(raws["fill"][0])
    stop_raw, stop_seconds = raws["stop"]
    stop = allocation(stop_raw)
    check_stopping(fill, stop, offsets, quota, items)
    same = assignments(stop)
    require(assignments(allocation(work / "skip_stop_cvrp.jsonl")) == same,
            "CVRP changed the fixed assignment")
    for variant, polish in (
        ("skip_stop_f1_route", "route"),
        ("skip_stop_f1_repack", "repack"),
        ("skip_stop_f1_exchange_repack", "exchange"),
    ):
        out = work / f"{variant}.jsonl"
        seconds, peak = dotnet(trim, "replay", instance, stop_raw, out, polish)
        result = record(variant, "", out, stop_seconds + seconds, peak)
        if polish != "exchange":
            require(assignments(allocation(out)) == same, f"{variant} changed the fixed assignment")
        else:
            require(result["total_items"] == rows[1]["items"] and result["total_orders"] == rows[1]["orders"],
                    "Exchange changed the throughput")

    originals = []
    for branch in modes(CLASSES[label]):
        initial = None
        for variant, dll, mode in (
            ("f1_original", frozen, branch),
            ("f1_no_exchange", trim, branch.replace("x2", "")),
            ("f1_no_exchange_no_repack", trim, branch.replace("x2", "") + ":no-repack"),
        ):
            out = work / f"{variant}-{branch}.jsonl"
            seconds, peak = dotnet(dll, instance, out, mode, 1)
            result = record(variant, branch, out, seconds, peak)
            if variant == "f1_original":
                originals.append(result)
                throughput = result["total_items"], result["total_orders"]
            require(throughput == (result["total_items"], result["total_orders"]),
                    f"{branch} ablation changed throughput")
            if variant == "f1_no_exchange":
                initial = assignments(allocation(out))
            if variant == "f1_no_exchange_no_repack":
                require(assignments(allocation(out)) == initial, f"{branch} Repack changed assignment")

    if expected:
        best = min(originals, key=lambda row: row["total_cost"])
        require(
            (input_hash, rows[0]["cost"], rows[0]["items"], best["total_cost"], best["total_items"])
            == (expected["sha256"], int(expected["reference"]), int(expected["items_ref"]),
                int(expected["candidate"]), int(expected["items_f1"])),
            f"Frozen single-phase results differ for {instance}",
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=Path("data"))
    parser.add_argument("--extend", action="store_true",
                        help="Run the fresh M250, M10 and M3 instances only")
    parser.add_argument("--work", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    work = args.work or Path("tmp/trim3" if args.extend else "tmp/trim2")
    output_name = "extension.csv" if args.extend else "trim.csv"
    output = args.output or CODE.parent / "results" / output_name
    require(not any((work / name).exists() for name in ("reference", "frozen", "ablations")),
            "Use an empty working directory for a fresh run")
    ref = build(CODE / "reference" / "code", work / "reference", expose_reference_stop)
    frozen = build(CODE / "007-indeks" / "v6", work / "frozen")
    trim = build(CODE / "007-indeks" / "v6", work / "ablations", expose_f1_ablations)
    inputs = []
    if not args.extend:
        with (CODE.parent / "results" / "single.csv").open(newline="", encoding="utf-8") as file:
            original = {(row["class"], int(row["index"])): row for row in csv.DictReader(file)}
        for label, name in CLASSES.items():
            for index in range(5):
                instance = args.data / f"{name}-1-{index}.bin"
                inputs.append((instance, label, 1, index, original[name, index]))
    (work / "data").mkdir()
    for label in ("M250", "M10", "M3") if args.extend else ("M",):
        name = CLASSES[label]
        for seed in NEW_SEEDS:
            random.seed(seed)
            instance = work / "data" / f"{name}-{seed}-0.bin"
            make(name, instance)
            inputs.append((instance, label, seed, 0, None))
    require(len({digest(instance) for instance, *_ in inputs}) == len(inputs),
            "Input files must be distinct")

    partial = work / output_name
    with partial.open("w", newline="", encoding="utf-8") as file:
        writer = None
        for instance, label, seed, index, expected in inputs:
            rows = run_instance(instance, work / instance.stem, label, seed, index,
                                (ref, frozen, trim), expected)
            if writer is None:
                writer = csv.DictWriter(file, fieldnames=rows[0].keys())
                writer.writeheader()
            writer.writerows(rows)
            file.flush()
            print(f"{instance.stem}: verified {len(rows)} solutions", flush=True)
    shutil.copyfile(partial, output)


if __name__ == "__main__":
    main()
