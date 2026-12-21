"""Verify the selected routes and their CSV costs from the experiment directory."""

import argparse
import csv
import os
from pathlib import Path
import sys

for setting in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[setting] = "1"

sys.path.insert(0, str(Path.cwd()))
from verify import verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("routes", type=Path)
    args = parser.parse_args()

    classes = ("medium-fewerzones", "large-fewzones")
    expected = {
        (name, "single", index)
        for name in (*classes, "large-fewerzones")
        for index in range(5)
    } | {
        (name, "multi", seed)
        for name in classes
        for seed in range(20261219, 20261224)
    }

    with args.report.open(encoding="utf-8", newline="") as report:
        for row in csv.DictReader(report):
            name, scenario, index = row["class"], row["scenario"], int(row["id"])
            key = (name, scenario, index)
            if key not in expected:
                raise ValueError(f"Unexpected or duplicate result {key}")
            expected.remove(key)

            single = scenario == "single"
            stem = f"{name}-1-{index}" if single else f"m-{name}-{index}"
            result = verify(Path("data") / (stem + ".bin"), args.routes / (stem + ".jsonl"))
            if (not result["feasible"] or result["mode"] != scenario
                or len(result["phase_costs"]) != (1 if single else 101)
                or result["total_cost"] != int(row["fleet"])):
                raise ValueError(f"Route and CSV cost differ for {stem}")
            print(f"{stem}: {result['total_cost']}", flush=True)

    if expected:
        raise ValueError(f"Missing results: {sorted(expected)}")
    print("Validated 25 route files.")


if __name__ == "__main__":
    main()
