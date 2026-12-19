**English** · [Polski](README.pl.md) · [Study overview](../README.md)

# Reproduce VN2 H86

Przemysław Lepiarz · Futuriti Research · [FR-0001, v1.0.0](https://doi.org/10.5281/zenodo.25429311)

Code is licensed under MIT. Documentation and results are licensed under CC BY 4.0.

This package reproduces the H86 retrospective replay using the organizer's simulator.
It contains the H86 source, the replay script, and SHA-256 reference digests.

## Run

Use Python 3.14 and install the pinned dependencies in a clean environment.
The reference run used Python 3.14.3 on Windows with one computation thread.

1. Download the [organizer's VN2 archive](https://supchains.com/downloads/vn2-inventory-competition.zip) as `vn2.zip`.
2. From this package directory, run the following commands. Adjust the archive path as needed.

   ```sh
   python -m pip install -r requirements.txt
   python run.py --archive vn2.zip
   ```

The script checks the ZIP and original H86 source bytes against [checks.json](checks.json).
It extracts the verified archive to a temporary directory, calls the organizer's `vn2_play.play`
for H86 and the supplied benchmark, and removes the temporary files.
The organizer's player gives H86 the sales and availability through the previous round,
the product and store hierarchy, and the inventory state from H86's earlier decisions.

Add `--orders orders` to write the six verified H86 files to a new directory.
The files use UTF-8 with LF line endings. The script checks the LF SHA-256 digests and
the corresponding CRLF digests from the original Windows run.

## Expected results

| Policy | Setup, weeks 1–2 | Scored, weeks 3–8 |
|---|---:|---:|
| H86 | EUR 913.80 | EUR 3,669.00 |
| Organizer benchmark | EUR 913.80 | EUR 4,334.00 |

The six files contain 599 decisions each. These scores describe one public path after the competition.

Add `--history` to check the 12 historical episodes with disjoint outcome weeks and shared training histories using the 157 weeks
available before round 1. Each window uses the order lead time and cost rules of VN2,
with an initial inventory calculated from the prior 13 weeks. The H86 mean is EUR 4,302.03,
with a sample standard deviation of EUR 863.70. The historical benchmark mean is EUR 5,372.53.
These windows supported policy selection. This option also verifies all development rows in Table 2 and the 24 overlapping sensitivity comparisons. In this command, the development variants run only on pre-competition history.

## Data citation

Vandeput, N. (2025). *VN2 Inventory Planning Challenge*. Organized by Nicolas Vandeput
(SupChains). Sponsored by Flieber, Daybreak and SupChains.
[Competition page](https://supchains.com/vn2-inventory-competition/).

The organizer permits free data use and asks users to cite the competition.
The competition was hosted by [DataSource.ai](https://www.datasource.ai/en/home/data-science-competitions-for-startups/vn2-inventory-planning-challenge/description). Get the data and the organizer's scripts from the original archive.

The 13 CSV files and three Python scripts were byte-identical to [SupChains/VN2 v1.0.1](https://github.com/SupChains/VN2/tree/41058c56e6e981f97f2a584a563f51ae8434d6a3). See [Zenodo](https://doi.org/10.5281/zenodo.23265105) and the [version record](https://doi.org/10.5281/zenodo.23265416). The upstream data and documentation use CC BY 4.0 and upstream code uses MIT. The upstream GitHub release and the direct download have different packaging. The checks require the direct download.

## Revision analyses

Run `python revision.py --archive vn2.zip --out results` with a fresh output directory.
This repeats the six H86 order digest checks, compares all four-week benchmark orders with the organizer's player and runs the post-replay controls. The 17 coverage values are compared on the original development windows before the competition replay. The grid was specified after seeing the original result. There is no new holdout.

- `episodes.csv` gives 42 rows per origin, including the duplicated p = 0.750 check. Origin 157 is the public path. Three swap rows complete the forecast-by-order comparison against H86. They leave product 23 on H86 throughout. Holding is EUR, lost is units and last is order volume in round six.
- `summary.csv` combines the replay and the historical mean and sample SD. The selected coverage is 3.125 weeks. Replay cost is EUR 3,834 at that coverage and EUR 3,672.80 with pooled loss alone.
- `bootstrap.csv` gives paired differences from H86 on the replay. Resampling keeps the forecasts, orders and realized outcomes fixed.
- `service.csv` traces a post hoc comparison with 126 benchmark coverages from 3.625 to 3.750 weeks by 0.001. Match the replay lost-unit count as closely as possible, breaking ties by shorter coverage. The script separately interpolates between the endpoints. Neither calculation changes the policy.
- `seeds.csv` changes the Sobol scramble for the five pairs only. All other pair costs remain fixed.
- `diagnostics.json` includes terminal model costs on the same 594 states and forecast metrics on overlapping historical predictions. See the paper for definitions.

For a quick check using the supplied aggregate results, run `python check_results.py ../results` from the code directory. For regenerated outputs use `python check_results.py results`. This checks the H55 comparison, line segments and matched service without the VN2 archive. It cannot verify the original orders by itself.

The frozen modules are byte-preserved, including Polish comments and inactive experimental branches. Earlier exploratory searches are outside this reproduction package.

## Mathematical checks

Run `python check_math.py` to enumerate finite examples for the two identities,
compare the Poisson formula with direct sums, reproduce Figure 1 and test the
cost inequalities on independent and associated finite distributions. The checks also compare exact net-demand quantiles and diagnostic costs to direct summation. These are numerical checks.
The analytical proofs are in the manuscript. Code was developed with OpenAI Codex.
