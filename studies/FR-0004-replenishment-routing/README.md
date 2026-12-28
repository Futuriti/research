**English** · [Polski](README.pl.md)

# Exact replenishment routing on a sparse warehouse benchmark

Should visit dates and tours be planned jointly? Across 40 files with 450 storage slots, joint optimization gives a minimum of 34,254 within solver tolerances. We compare four rules for ordering slots. Each optimizes the dates and then computes a shortest tour for each selected set.

| Initial order and slot set | Rerouted cost → joint model |
|---|---|
| LG, active | 35,208 → 34,254 (−2.71%) |
| LG, demanded | 35,430 → 34,254 (−3.32%) |
| RR, active | 35,075 → 34,254 (−2.34%) |
| RR, demanded | 35,309 → 34,254 (−2.99%) |

LG means largest gap. RR uses a shortest tour in the tradition of Ratliff and Rosenthal. Active slots require replenishment over the horizon. Demanded slots include every position with a positive pick, following Section 4 of the source article.

**Tie breaking affects the result.** The table uses one optimal first-stage schedule for each comparison. The joint model improves 40 of 40 files under each rule. With active LG, selecting the most favorable optimal schedule lowers the comparator cost from 35,208 to **34,939**. Joint optimization saves 685 units (1.96%), with paired differences from 1 to 38.

Choosing the cheapest available plan per file in hindsight gives 34,780. The joint model saves 526 units (1.51%). We optimized scheduling ties for active LG only. The other three orders retain one schedule returned by the solver.

[Preprint](paper/SRRP-preprint.pdf) · [Supplement](paper/SRRP-supplement.pdf) · [Source](paper/manuscript.txt) · [All pairs](results/sensitivity.csv) · [Ties](results/ties.csv) · [Costs](results/instances.csv) · [Numerical optima](results/optimal.csv)

**FR-0004** · **Futuriti Research** · [Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · research@futuriti.pl · 2026-12-28 · Preprint 1.0.0

[DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181) · [FR-0004-v1.0.0](https://github.com/Futuriti/research/tree/FR-0004-v1.0.0/studies/FR-0004-replenishment-routing) · [Code](code/) · [Results](results/) · [Research highlights](https://github.com/Futuriti/research/blob/main/README.md)

Hexagon 2612.10386 · Awaiting moderator review

## Illustrative example from a small file

1. In i75-t03-09, slot 1 holds 39 units and starts with 26. The next three waves require 13, 11 and 15 units.
2. After two waves without a refill, 2 units would remain. The reconstructed policy delivers 37 before wave 3 and ends with 24.
3. The joint plan delivers 26 before wave 2 and ends with 13. Across all slots travel falls from 1,423 to 1,399. Several decisions changed, so the full reduction cannot be attributed to this visit alone.

**Warehouse pilot.** Record inventory, capacity, available receipts, pick lists known before planning, layout and cart limits. Compare plans on the same waves. Track travel distance, handling time, shortages and delays. Distance alone cannot establish a productivity gain.

## What do we minimize?

Before each of 15 waves the worker can refill selected slots to capacity. The joint model chooses visit dates and routes together. It checks stock before picking, reserve availability, vehicle load and tour length. Travel uses the file matrix without a separate handling charge. Translating distance into time requires a separate test.

After inspecting the file limits we selected all 40 large cases with a nominal 25 items per wave. We added the order and tie comparisons later. The best result over all scheduling ties for all four orders remains unknown. Solver bounds apply only to the specified model. The counterexample in Appendix C shows that summing tours of nested visit sets can overestimate the minimum. It does not identify any particular benchmark case where this occurred.

Initial joint runs and three cutoff tests took a combined 1,997 s, with a further 119.24 s to recheck one case. Active LG scheduling took 544.9 s. These sums cover selected stages and exclude rerouting and tie analysis.

## Verification scope

- [Policy totals](results/policy_totals.csv) cover the returned schedules and a separate local improvement of scheduling ties for active LG. These edits supply verifiable upper bounds. They need not exhaust all ties.
- [The tie experiment](results/ties.csv) covers all 40 files. We check feasibility, agreement of visited sets, first-stage cost and the solver bound in each case. The plans and logs are in `results/tie_runs/`. Tie model times sum to 9,035 s, with up to two concurrent single-threaded jobs.
- Across the archive we verified 620 plans. Solver records show numerical optimality for 94 files. [Open-file gaps](results/open_gaps.csv) use archived lower estimates.
- [LG+ calibration](results/overlap.csv) covers all 17 shared small files. Twelve rounded gaps match. [Threshold tests](results/thresholds.csv) do not identify the original implementation. The historical comparison is in the supplement. No warehouse labor savings or deployment effects were measured.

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

The first audit block uses the standard library. For new solves use the [dependencies](requirements.txt) and one thread per process. Run the following in a copy of the kit. The --collect option replaces paired records including solve times. Another solver version may select a different first-stage optimum. The thresholds script recomputes ten combinations per group. A skip flag of 1 suppresses first-cycle refills. A ceil flag of 1 rounds up. The control_witness.csv file retains only the original cycle-one convention.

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

## AI assistance

OpenAI Codex assisted with implementation, computation, verification and writing. Claude (Anthropic) reviewed successive versions, ran computations with the same model generator and proposed the first-cycle hypothesis in Appendix A, the matched 40-file comparison, the ordering variants and the tie analysis.

## Citation and rights

Çelik, M., Archetti, C. and Süral, H. (2021). [Dataset for “Inventory Routing in a Warehouse: The Storage Replenishment Routing Problem”](https://doi.org/10.15125/BATH-00976). University of Bath, v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data ZIP is unchanged. No endorsement is implied. [Original article](https://doi.org/10.1016/j.ejor.2021.11.056).

Lepiarz, P. (2026). *Exact replenishment routing on a sparse warehouse benchmark*. Futuriti Research, FR-0004, preprint 1.0.0. [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181).

The [license notice](LICENSE.md) covers original code under [MIT](LICENSES/MIT.txt) and text and original results under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See the [citation metadata](CITATION.cff).
