**English** · [Polski](README.pl.md)

[FR-0004 · 1.0.0](../README.md) · [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181)

# How to check the routes and calculations

## What do we check?

The comparison covers 40 files with IDs 120–159. LG uses the largest gap between stops in an aisle. RR uses a shortest tour following the approach of Ratliff and Rosenthal. The active variant considers locations that require refills. The demand variant first orders all locations with picks. Rerouted totals for these four variants are 35,208, 35,430, 35,075 and 35,309 units. For active LG the best tie gives 34,939 against 34,254 for the joint plan. Differences range from 1 to 38 per file.

For example 125 compare rerouted.routes in [125.json](../results/tie_runs/125.json) with routes in 125.json from [routes.zip](../results/routes.zip). Locations 212 and 213 have indices 211 and 212 in the arrays. An empty row means no trip.

Initial joint runs and three cutoff tests took a combined 1,997 s, with a further 119.24 s to recheck one case. Active LG scheduling took 544.9 s. These sums cover selected stages and exclude rerouting and tie analysis.

## Verification scope

- [Policy totals](../results/policy_totals.csv) cover the returned schedules and a separate local improvement of scheduling ties for active LG. These edits supply verifiable upper bounds. They need not exhaust all ties.
- [The tie experiment](../results/ties.csv) covers all 40 files. We check feasibility, agreement of visited sets, first-stage cost and the solver bound in each case. The plans and logs are in `results/tie_runs/`. Tie model times sum to 9,035 s, with up to two concurrent single-threaded jobs.
- Across the archive we verified 620 plans. Solver records show numerical optimality for 94 files. [Open-file gaps](../results/open_gaps.csv) use archived lower estimates.
- [LG+ calibration](../results/overlap.csv) covers all 17 shared small files. Twelve rounded gaps match. [Threshold tests](../results/thresholds.csv) do not identify the original implementation. The historical comparison is in the supplement. No warehouse labor savings or deployment effects were measured.

Expect 620 feasible plans, 94 matching solver records and 40 wins against active LG with favorable ties. The checks recompute costs and read numerical evidence from the logs.

For fresh solves install the [dependencies](../requirements.txt). See [model.py](model.py) for inventory and [routing.py](routing.py) for tours. [replay.py](replay.py) checks plans without the model generator. The full tie experiment can take several hours.

## Reproduction

Run these commands in a working copy of the study directory. Several checks regenerate and overwrite CSV tables under results/. The first uses only the Python 3.10+ standard library. The second enumerates the tours in the counterexample. Do not enable Python optimization when checking assertions.

```powershell
python -B code/check.py
python -B code/example.py
python -B code/public_audit.py
python -B code/revision.py
python -B code/sensitivity.py
python -B code/audit_ties.py
```

The check replays all 7,500 cycles against the original matrix, verifies load and inventory, checks the reserve sensitivity, enumerates tied orders from Section 7, checks both routing stages and reads the solver evidence. It does not rerun the MILP. JSON route costs and solver bounds use half-units. CSV costs are matrix units except for explicit tick fields. IDs in routes start at zero. The trace and appendix_e files use one-based slot numbers. IDs 120–159 denote the 40 sparse cases. IDs 570–579 identify the ten matched comparisons.

The following runs require SciPy 1.18.1 with NumPy. SCIP uses PySCIPOpt 6.4.0 and SCIP 10.1.1. Tests used Python 3.14.3. Set BLAS and OpenMP thread counts to one. The fresh runs write to tmp, except trace.py which rebuilds the trace. For the separate ten small cases run --ties with IDs 570 to 579. For the exact subset use each ID in optimal.csv without the ties flag. A time limit can leave a case unresolved on a different machine.

```powershell
python -B code/recheck.py tmp-123.json
python -B code/scip123.py
python -B code/solve.py 526
python -B code/solve.py 578 --ties
python -B code/trace.py
```

The exact formulation and control code are included. For the larger heuristic runs, the kit reproduces costs from the incumbent plans. It does not regenerate the full search history. The lower columns for open cases are archived diagnostics and are not independently certified by this kit.

The optional check of 238 source values requires running figure.py to create tmp/table3.csv before repeating public_audit.py. To verify Figure 8 and Table 3 use PyMuPDF and the [accepted manuscript](https://purehost.bath.ac.uk/ws/portalfiles/portal/227399764/Inventory_routing_in_a_warehouse_The_storage_replenishment_routing_problem.pdf). To extract Figures E.11–E.28 also obtain the [supplement](https://ars.els-cdn.com/content/image/1-s2.0-S0377221721010079-mmc1.pdf) as mmc1.pdf. Use PyMuPDF, NumPy and SciPy. Neither source PDF is redistributed. The paper generator requires ReportLab 5.2.0 and licensed Times New Roman files. Set FONT_DIR if these are outside the Windows Fonts directory.

```powershell
python -B code/figure.py paper.pdf
python -B code/appendix_e.py mmc1.pdf
python -B code/public_audit.py
python -B paper/build.py
python -B paper/build.py --supplement
```

For future matched results, code/compare.py accepts a CSV with path, sha256 and lgplus_cost for all 320 large files. It checks hashes and computes paired differences only. Establish equal objectives and feasibility first.

## Fresh paired experiment

The first audit block uses the standard library. For new solves use the [dependencies](../requirements.txt) and one thread per process. Run the following in a copy of the kit. The --collect option replaces paired records including solve times. Another solver version may select a different first-stage optimum. The thresholds script recomputes ten combinations per group. A skip flag of 1 suppresses first-cycle refills. A ceil flag of 1 rounds up. The control_witness.csv file retains only the original cycle-one convention.

```powershell
python -B code/sparse_lg.py
python -B code/sparse_lg.py --leftmost
python -B code/revision.py --collect
python -B code/order_experiment.py
python -B code/tie_search.py
python -B code/sensitivity.py --collect
python -B code/thresholds.py
python -B code/revision.py
```

To optimize ties for the fixed active LG order, run these commands in a fresh copy with the archived first-stage records. For IDs 121, 130, 136–139 and 147 the joint optimum supplies a lower bound and a feasible local edit supplies an upper bound. The limit is 10,800 s per file. The runner skips existing JSON files in tmp/tie_runs. Status 0 indicates optimality within solver tolerances. Compare cost columns in tmp/ties.csv with results/ties.csv. Timings can vary.

```powershell
python -B code/exact_batch.py
python -B code/audit_ties.py --runs tmp/tie_runs
```

[Study overview](../README.md) · [Results](../results/README.md)
