"""Stream prefix sensitivity check. Run from code/ after generating all streams."""
from pathlib import Path
from tempfile import TemporaryDirectory
import hashlib
import json
import shutil
import subprocess
import numpy as np


def prefix_digest(path):
    d = hashlib.sha256()
    with path.open("rb") as f:
        for _ in range(5):
            line = f.readline()
            if not line:
                raise ValueError(f"Short replay: {path}")
            d.update(line.rstrip(b"\r\n") + b"\n")
    return d.hexdigest()


def check(folder, name, mode, temp):
    stem = f"{name}-20261219"
    reference = folder / f"{stem}-101-{mode}.jsonl"
    original = json.loads(reference.with_suffix(".json").read_text())
    source = Path("data") / f"m-{stem}.bin"
    with source.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != original["sha256"]:
            raise ValueError("Unexpected input")
    trial = temp / "trial.bin"
    shutil.copyfile(source, trial)
    words = np.memmap(trial, mode="r+", dtype="<i4")
    skus, n, orders, zones, _, _, _, initial = map(int, words[:8])
    start = int(words[8+skus:8+skus+initial].sum()) + sum(original["phase_items"][:4])
    if not 0 < start < n:
        raise ValueError("Invalid reveal boundary")
    rows = words[8+skus+orders:].reshape(-1,5)[start:n]
    rows[:,1] = (rows[:,1]+1) % skus
    rows[:,2] = np.where(rows[:,2]==1, -1, 1)
    rows[:,3] = np.where(rows[:,3]==2, -2, 2)
    rows[:,4] = (rows[:,4]+1) % zones
    words.flush()
    del rows, words
    output = temp / "trial.jsonl"
    subprocess.run(["dotnet", "tmp/v10/F1.dll", str(trial), str(output), mode, "5"],
                   stdout=subprocess.DEVNULL, check=True)
    observed = prefix_digest(output)
    if observed != prefix_digest(reference):
        raise ValueError(f"Changed prefix: {name}, {mode}")
    print(f"{name},{mode},{start},{n-start},{observed}",flush=True)


if __name__ == "__main__":
    root = Path("013-multi")
    print("class,mode,visible_items,changed_items,prefix_sha256",flush=True)
    with TemporaryDirectory(dir="tmp") as work:
        for cls, policy in json.loads((root / "policy.json").read_text()).items():
            for alg in ("certskipv0", policy):
                check(root, cls, alg, Path(work))

