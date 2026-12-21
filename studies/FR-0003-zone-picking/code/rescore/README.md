**English** · [Polski](README.pl.md)

# Recalculate the costs of saved routes

Run from `code/` after completing [both experiments](../README.md) with the .NET 11 SDK. The directories `reference/`, `reference/audit/`, `008-single/`, `013-multi/` and `data/` must contain the saved experiment files.

```powershell
$env:DOTNET_PROCESSOR_COUNT = '1'
dotnet build rescore -c Release -m:1 -o tmp/rescore -p:NuGetAudit=false
dotnet tmp/rescore/Rescore.dll tmp/rescore.csv
```

The CSV contains 40 single-phase pairs and 30 multi-phase pairs. `class` identifies the instance class, `scenario` identifies the run type and `id` is the index or seed. The tool recalculates both saved route costs for every phase and checks them against the experiment JSON. Use `verify.py` to check route feasibility.

- `lower` is the v10 routing bound for the saved control assignment. The tool recalculates it for single-phase runs with row 50 as the upper boundary. For multi-phase runs it reads the saved `reference_lower` for the FDGA-Soft assignment.
- `reference` and `candidate` are the original costs of the saved routes. The multi-phase reference is the CVRP control for 10 pairs and the `certskipv0` control for 20 pairs.
- `symmetric_ref` and `symmetric_f1` add two units per departure to row −50 in multi-phase runs. They are blank for single-phase runs.
- `two_stop_saving` is the sum of positive savings from reversing individual trips with exactly two items under the original multi-phase cost. It is populated for the 10 CVRP controls.
