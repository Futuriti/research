**English** · [Polski](README.pl.md)

# Compare cart routes for a fixed assignment

Run from the experiment `code/` directory after reproducing the results in [the main instructions](../README.md). Use the .NET 11 SDK and the Python environment with NumPy.

```powershell
$env:DOTNET_PROCESSOR_COUNT = '1'
dotnet build fleet -c Release -m:1 -o tmp/fleet -p:NuGetAudit=false
dotnet tmp/fleet/Fleet.dll tmp/fleet.csv tmp/fleet-routes
& $py fleet/verify_fleet.py tmp/fleet.csv tmp/fleet-routes
```

In the 15 single-phase cases from M3, L10 and L3, the tool uses the saved control orders, batches, zones and physical items. It takes items in the order stored in the control routes, calls the frozen v10 route builder, and applies repacking twice with no item exchange or prescribed cart count. For the ten multi-phase cases from M3 and L10, it checks that the saved CVRP and `certskipv0` plans have the same batch and zone assignments in every phase. It then compares their saved routes.

The tool chooses the cheaper plan in each batch and zone under the original cost, including the two-unit discount for departures to row −50 in streams. Ties keep the CVRP control. The CSV gives the original control cost, the cost of using the alternative everywhere, the cost of the selected combination and the saved F1 cost. `groups_winner_more_carts` counts all groups in which the strictly cheaper plan uses more carts. `groups_replaced_more_carts` counts cases where that plan also replaces the control. The Python check uses `verify.py` to validate all 25 sets of output routes against the original inputs and the CSV.
