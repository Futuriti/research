**English** · [Polski](README.pl.md)

# Single-phase stopping and postprocessing

The test uses the five archived files in each of M, M250, M10 and M3. It also generates one M instance for each seed from 20270101 through 20270112. Each seed resets the random generator independently. All methods for an instance read the same input file. The two samples support separate estimates for the benchmark and for independently seeded synthetic instances. [Instance generator and dependencies](../README.md) · [Results](../../results/trim.csv)

| Variant in CSV | Method |
|---|---|
| `skip_fill_cvrp` | FDGA-Skip fills the final batch to its order limit, then the original capacitated vehicle routing (CVRP) driver routes the items. |
| `skip_stop_cvrp` | The same FDGA-Skip stops after the first complete order that reaches the item quota. It uses the same CVRP driver. |
| `skip_stop_f1_route` | The same stopped allocation goes to the frozen F1 insertion and local route search. |
| `skip_stop_f1_repack` | F1 routes the same allocation, then calls Repack twice with the Exchange step disabled. Repack can change how items are grouped into routes. |
| `skip_stop_f1_exchange_repack` | F1 routes the same allocation, calls Repack, runs two Exchange passes and calls Repack again. Exchange may substitute same-size orders or stock items. |
| `f1_original` | The unmodified frozen F1 branch. M3 runs both `skipx2v0` and `edge24x2v18`. Other classes run `edge24x2v0`. |
| `f1_no_exchange` | The same F1 branch with Exchange disabled. Both Repack calls remain active. |
| `f1_no_exchange_no_repack` | The same F1 branch with Exchange and both Repack calls disabled. It keeps the branch's original scoring, including the M3 volume price in `edge24x2v18`. |

Compare the first two variants to measure the effect of stopping with CVRP fixed. Compare the next three steps in order to measure the effects of route search, Repack and Exchange on the stopped allocation. Compare F1 ablations within each value of `f1_branch`. In M3, the archived policy selects the better validated result of both original branches. The Exchange contrasts include any effect of the second Repack on the exchanged routes. The two Repack calls are common to both sides of each Exchange contrast.

The driver verifies the common FDGA-Skip prefix, the stopping rule and the fixed order and stock assignments in the routing-only variants. It checks every final route with the separate Python verifier. It also compares archived input hashes, distance and item counts against the [original single-phase results](../../results/single.csv). The CSV records each run separately. `cost` is total walking distance. `quota`, `items`, `excess_items` and `cost_per_item` show the effect of serving different item counts. `solver_peak_bytes` is the C# solver peak working set and excludes Python CVRP memory. `seconds` sums measured allocations and routing stages, including CVRP where applicable, and excludes validation.

Run from `code/` in the same PowerShell session after the single-phase experiment. Keep the regenerated inputs in `data/` and the supplied `../results/single.csv` in place. Choose a fresh local work directory for each run. The driver builds editable copies of the reference and F1 sources in that directory.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
& $py trim/run.py --work tmp/trim2 --output tmp/trim.csv
```

The run writes `tmp/trim.csv` after verification of all 271 solutions. The new input files, raw allocations, route files and intermediate CSV are in the work directory. The CSV includes input and route hashes. To check a route again, pass its input file and `route_file` to `verify.py`.

## Extension to M250, M10 and M3

The extension generates 12 fresh instances in each class and runs the same variants and checks on all 36 instances. It resets the random generator for each class and seed from 20270101 through 20270112. Classes can share input data when they use the same seed. For example, each fresh M and M250 pair differs only in the batch limit of 50 or 250 orders. Compare methods within each instance and report results separately by class. For policy comparisons in M3, use the same minimum-total-distance rule for the two complete F1 branches. [Extension results](../../results/extension.csv)

Run from `code/` with the same Python environment and a fresh work directory. The extension generates its inputs locally.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONHASHSEED = '1'
& $py -B trim/run.py --extend --work tmp/trim3 --output tmp/extension.csv
```

The run writes `tmp/extension.csv` after verification of all 324 solutions. It uses the same columns as `trim.csv`.
