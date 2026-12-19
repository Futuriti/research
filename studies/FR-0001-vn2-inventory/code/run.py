"""Verify and replay Futuriti Research's H86 policy on the VN2 archive."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parent
POLICY = ROOT / "h86"
ARCHIVE_ROOT = "vn2-inventory-competition"


def require_equal(label, actual, expected):
    if actual != expected:
        raise ValueError(f"{label}: expected {expected}, got {actual}")


def replay(dataset, checks, destination, history):
    sys.path.insert(0, str(dataset))
    from vn2_benchmark import policy as benchmark
    from vn2_play import load_policy, play
    from vn2_simulate import load, score, setup, summarize, week_date

    h86 = load_policy(POLICY / "policy86.py")
    data = load(dataset / "Data")
    orders, states = play(h86, data)
    require_equal("H86 round count", len(orders), 6)
    output = {}
    for week, (order, expected) in enumerate(zip(orders, checks["orders"], strict=True), 1):
        require_equal(f"Round {week} rows", len(order), 599)
        name = f"Week {week} - {week_date(week)} - Order.csv"
        require_equal(f"Round {week} filename", name, expected["file"])
        csv_bytes = order.to_frame().to_csv(lineterminator="\n").encode("utf-8")
        lf = hashlib.sha256(csv_bytes).hexdigest()
        crlf = hashlib.sha256(csv_bytes.replace(b"\n", b"\r\n")).hexdigest()
        require_equal(f"{name} LF SHA-256", lf, expected["lf"])
        require_equal(f"{name} CRLF SHA-256", crlf, expected["crlf"])
        output[name] = csv_bytes
        print(f"Round {week}: {len(order)} orders, LF SHA-256 {lf}")

    _, benchmark_states = play(benchmark, data)
    for label, result, expected in (
        ("H86", states, 3669.0),
        ("Organizer benchmark", benchmark_states, 4334.0),
    ):
        weekly = summarize(result)
        require_equal(f"{label} setup", setup(weekly), 913.8)
        require_equal(f"{label} score", score(weekly), expected)
        print(f"{label}: {score(weekly):,.2f} EUR scored, {setup(weekly):,.2f} EUR setup")

    import numpy as np
    played = [summarize(path).loc[3:8] for path in (states, benchmark_states)]
    for frame, expected in zip(played, [(11700,1329), (16280,1078)], strict=True):
        totals = tuple(int(frame[c].sum()) for c in ("End Inventory", "Lost Sales"))
        require_equal("Replay unit-weeks and units missed", totals, expected)
        print("End stock, lost sales:", totals)
    weekly_gain = np.round(played[1]["Cost"].to_numpy()-played[0]["Cost"].to_numpy(), 1)
    require_equal("Weekly savings", weekly_gain.tolist(), [209.6,197.4,97.4,-71.,84.6,147.])
    print("Weekly savings in EUR:", weekly_gain)
    if history:
        from precompetition import verify_history

        verify_history(data["folder"] / "Week 0 - 2024-04-08 - Sales.csv", data)

    if destination:
        destination.mkdir(parents=True)
        for name, csv_bytes in output.items():
            (destination / name).write_bytes(csv_bytes)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path, help="organizer's unmodified ZIP")
    parser.add_argument("--orders", type=Path, help="new directory for the six verified H86 files")
    parser.add_argument("--history", action="store_true", help="also check the 12 pre-competition windows")
    args = parser.parse_args()

    if not __debug__:
        parser.error("run without -O or PYTHONOPTIMIZE so that policy assertions are active")
    if args.orders and args.orders.exists():
        parser.error("--orders must name a new directory")
    for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
        os.environ[name] = "1"
    sys.dont_write_bytecode = True

    try:
        checks = json.loads((ROOT / "checks.json").read_text(encoding="utf-8"))
        with args.archive.open("rb") as stream:
            require_equal("Organizer ZIP SHA-256", hashlib.file_digest(stream, "sha256").hexdigest(), checks["archive"])
            stream.seek(0)
            for name, expected in checks["policy"].items():
                require_equal(name, hashlib.sha256((POLICY / name).read_bytes()).hexdigest(), expected)
            print("Organizer ZIP and H86 source SHA-256 checks passed.")
            with ZipFile(stream) as archive, TemporaryDirectory(prefix="vn2-h86-") as work:
                # The exact archive bytes were checked before extraction or execution.
                archive.extractall(work)
                replay(Path(work) / ARCHIVE_ROOT, checks, args.orders, args.history)
    except (OSError, ValueError, ImportError) as error:
        parser.exit(1, f"Verification failed: {error}\n")


if __name__ == "__main__":
    main()

