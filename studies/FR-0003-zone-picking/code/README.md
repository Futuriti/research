**English** · [Polski](README.pl.md)

# Reproduce the F1 warehouse batching experiments

This package contains the experiment drivers, four solver source trees, the synthetic input generators and the route validator. It regenerates 40 single-phase pairs and 30 multi-phase pairs. Run in the `code/` directory of a writable copy of the complete package to keep generated files separate from the source files. [Paper](../paper/paper.pdf) · [Results and field definitions](../results/README.md)

## Environment

Use 64-bit Windows, PowerShell 7.4 or later, Python 3.14.3 and .NET SDK 11.0.101. The Python drivers read the Windows peak working set. Run the commands from `code/` in one PowerShell session. Use one job at a time. The large multi-phase runs can take several hours.

```powershell
$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $true
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:DOTNET_PROCESSOR_COUNT = '1'
$env:PYTHONHASHSEED = '1'
$env:PYTHONUTF8 = '1'
$env:PYTHONPATH = Join-Path $PWD 'sources/gs'
$env:DOTNET_CLI_HOME = Join-Path $PWD '.dotnet'
$env:DOTNET_CLI_TELEMETRY_OPTOUT = '1'

python -m venv .venv
$py = Join-Path $PWD '.venv/Scripts/python.exe'
& $py -m pip install -r requirements.txt
& $py -m pip check
New-Item -ItemType Directory -Force data,tmp | Out-Null
```

The original run used protobuf 7.37.1. The setup above pins protobuf 6.33.1 to match the OR-Tools dependency and generated definitions. Compare the reproduced costs and input hashes with the supplied CSVs. The routing solver is OR-Tools. A Gurobi installation is unnecessary.

## Single-phase experiment

```powershell
dotnet build reference/code -c Release -m:1 -o tmp/ref -p:NuGetAudit=false
dotnet build reference/lazy -c Release -m:1 -o tmp/lazy -p:NuGetAudit=false
dotnet build 007-indeks/v6 -c Release -m:1 -o tmp/v6 -p:NuGetAudit=false

& $py baseline.py medium medium-longbatch medium-fewzones medium-fewerzones large large-longbatch
if (@(0..4 | Where-Object { !(Test-Path "data/large-fewzones-1-$_.bin") }).Count) {
    & $py single.py 1 5 large-fewzones
}
& $py -c "from pathlib import Path; from baseline import run; run(Path('data/large-fewzones-1-0.bin'), 'fullraw'); run(Path('data/large-fewzones-1-1.bin'), 'fullraw')"
& $py baseline_lazy.py large-fewzones large-fewerzones
& $py audit.py large-fewzones
& $py test_single.py
& $py report_single.py --check
```

The control uses Skip for medium classes and the fast distance greedy algorithm (FDGA) for large classes. The lazy FDGA is used for indices 2–4 of `large-fewzones` and 0–4 of `large-fewerzones`. The DGA audit reconstructs the original order of items passed to the capacitated vehicle routing solver for `large-fewzones`. The hash seed fixes Python set order for that check. The single-phase report uses the DGA audit result for this class. To compare the two Skip implementations for medium classes, run the additional control below.

```powershell
& $py audit.py medium medium-longbatch medium-fewzones medium-fewerzones
```

The candidate driver runs both frozen variants for each class with three zones. It selects the lower validated cost and adds both run times. The independent validator checks the generated inputs and route files before the report records the pair.

## Multi-phase experiment

```powershell
dotnet build 013-multi/v10 -c Release -m:1 -o tmp/v10 -p:NuGetAudit=false
$policy = Get-Content 013-multi/policy.json -Raw | ConvertFrom-Json
foreach ($name in $policy.PSObject.Properties.Name) {
    & $py test_multi.py 013-multi v10 $name ($policy.$name)
}
& $py report_multi.py --check
```

The driver uses the variant from [the frozen policy](013-multi/policy.json) and runs each class on seeds 20261219–20261223 for 101 phases. The first phase uses the initial stock. Each of the next 100 phases receives as many items as that method picked in the preceding phase. The driver uses the routing lower bound for the FDGA-Soft allocation when the candidate cost is at most 99% of that bound. Otherwise it runs the control with capacitated vehicle routing.

After route validation, you can rerun the frozen v10 bound calculation on the saved control allocations. The replay compares each phase and the total with the saved values and uses the existing order and item selections.

```powershell
dotnet build replay -c Release -m:1 -o tmp/replay -p:NuGetAudit=false
dotnet tmp/replay/Replay.dll
```

## Results and resuming a run

- Expect 40 rows in `008-single/pairs.csv` and 30 rows in `013-multi/pairs.csv`, excluding headers. Compare by class and index or seed with [the single-phase CSV](../results/single.csv) and [the multi-phase CSV](../results/multi.csv). Use input hashes, validated costs and item and order counts where available. Time, memory and generated file paths can vary across runs.
- Resume with the same input directory and binaries. The single-phase drivers skip completed JSON reports. Keep each report with its route file and keep `tmp/*.raw` for the DGA audit. If the run left incomplete or inconsistent files, start again in a clean copy. The `test_single.py` driver waits for its reference reports, so complete the baseline steps first.
- The multi-phase driver uses completed reports only when the input, executable and routes match their stored hashes. To resume, rerun the multi-phase loop with the same `tmp/v10/F1.dll`. Rebuilds can change its hash. If it changes, run in a clean copy with a new output directory.
- The [single-phase freeze](008-single/freeze.sha256) and [multi-phase freeze](013-multi/freeze.sha256) preserve the original source hashes. The latter also records the original DLL hash for provenance. Build the DLL locally.

## Sources and licenses

The benchmark uses synthetic instances from the included generators. The published baseline is in Grosz and Schnaars, arXiv:2611.24529, appendices C and D. The bundled upstream Python modules are the subset imported by the DGA audit at revision `e169a73d1f360a497f78d585b31f06e5d2c122a4`. See the MIT notice for the upstream modules and benchmark adaptations. [Paper](https://arxiv.org/abs/2611.24529) · [Upstream source](https://github.com/puenka/multiphase-batching-heuristics/tree/e169a73d1f360a497f78d585b31f06e5d2c122a4) · [MIT notice](LICENSE-GS)

## Future arrival check

After regenerating all streams, run the command below and compare the rows with the [recorded check](../results/prefix.csv). The script changes a temporary copy of the input. For each class and both variants, it changes product codes, coordinates and zones beyond the prefix revealed by the end of the fifth phase. It preserves order lengths and identifiers. It uses seed 20261219 and compares digests of the first five route records after normalizing line endings.

```powershell
& $py prefix_check.py
```

Before the first phase the program knows all order lengths and uses the total order count to reconstruct identifiers for tie-breaking. This check cannot exclude effects of those metadata.

## Policy and arrival sensitivity

After the main tests, keep the generated inputs, routes and reports. In the same session, run the [stopping and ablation study](trim/README.md), [bounds and symmetric rescoring](rescore/README.md) and [cart-count sensitivity test](fleet/README.md). Start each procedure in `code/` with the `$py` variable set above.

These commands test arrivals in M and M250. They create working copies of v10. Keep Python optimizations off to retain all assertions.

```powershell
& $py fixed_arrivals.py
& $py fixed_arrivals.py --endogenous
& $py fixed_arrivals.py --quota
& $py fixed_arrivals.py --exchange
& $py fixed_arrivals.py --endogenous --exchange
& $py fixed_arrivals.py --quota --exchange
& $py fixed_arrivals.py --quota --fill
& $py fixed_arrivals.py --wide
```

Each command writes to `tmp/<name>/<name>.csv`. Compare with the file of the same name in [results](../results/README.md). Match class, seed, variant, input hash, cost and counts. Times may differ.

| Scenario | Arrivals after each of the first 100 phases | Arms without `--exchange` |
|---|---|---|
| `fixed` | 2700 units | Fill, Stop, F1 without reallocation, F1 |
| `endogenous` | Units picked | Stop, F1 without reallocation. Fill and F1 are in [multi.csv](../results/multi.csv) |
| `quota` | 2500 units | Stop, F1 |

The `--exchange` flag appends `_exchange` to the scenario name and runs two Stop variants. Both use one exchange pass with a pool of up to 192 candidates per batch. The `exchange_r` variant also uses up to two reallocation passes. F1 uses these same settings. In the fixed scenarios the program changes how many units are revealed in both solver and validator. Every run covers 101 phases.

The `--quota --fill` command separately checks full-batch feasibility. [quota_fill.csv](../results/quota_fill.csv) includes attempts that lack enough orders for the next full batch before the quota is reached. The validator scores only completed phases in such attempts. If any of the 5 runs ends before phase 101, the entire class is excluded from the Fill comparison at that inflow.

Optionally, `--class-name medium` or `--class-name medium-longbatch` restricts computation to one class and appends its name to the working directory. To obtain the complete file concatenate both sets of rows under a single header.

The `--wide` flag runs M250 alone at a fixed inflow of 2500 units. It changes the width from 24 to 120. Compare `tmp/quota_wide/quota_wide.csv` with [quota_wide.csv](../results/quota_wide.csv). Use `--seeds` followed by a list to run a subset. Its directory has the first seed as a suffix.

F1 code uses MIT. [Terms for code and publications](../LICENSE.md).

