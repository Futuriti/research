**English** · [Polski](README.pl.md)

[FR-0004 · 1.0.0](../README.md) · [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181)

# How to check the routes and calculations

Use a working copy of the FR-0004 folder. Run the commands from the directory containing code, data and results. The six checks require only Python 3.10 or later. Leave -O off. Several checks regenerate CSV tables.

```powershell
python -B code/check.py
python -B code/example.py
python -B code/public_audit.py
python -B code/revision.py
python -B code/sensitivity.py
python -B code/audit_ties.py
```

Expect 620 feasible plans, 94 matching solver records and 40 wins against active LG with favorable ties. The checks recompute costs and read numerical evidence from the logs.

For fresh solves install the [dependencies](../requirements.txt). See [model.py](model.py) for inventory and [routing.py](routing.py) for tours. [replay.py](replay.py) checks plans without the model generator. The full tie experiment can take several hours.

```powershell
python -B code/exact_batch.py
python -B code/audit_ties.py --runs tmp/tie_runs
```

[Full instructions and optional source checks](../README.md) · [Results](../results/README.md)
