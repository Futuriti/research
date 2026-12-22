**English** · [Polski](README.pl.md) · [All studies](https://github.com/Futuriti/research/blob/main/README.md)

# Fewer picks or less travel per item? Evidence from zone picking

## Does a shorter route mean more efficient picking?

The carts travelled less per unit in this simulation. Part of the reduction in total distance came from ending a batch once the quota was reached. A planner should therefore check how many orders remain open at carrier cutoff.

| One phase, up to 50 orders per batch (M) | Mean distance |
|---|---:|
| [Grosz and Schnaars, FDGA-Skip with CVRP, Table 7](https://arxiv.org/pdf/2611.24529v1#page=27) | 61,215.6 |
| Futuriti Research, F1 | 54,998.8 |
| Difference | 6,216.8 less (10.16%) |

We reproduced the published mean on five synthetic inputs from the [Grosz–Schnaars generator](https://github.com/puenka/multiphase-batching-heuristics/tree/e169a73d1f360a497f78d585b31f06e5d2c122a4), based on the [Zalando researchers’ model](https://arxiv.org/abs/2401.04563v2). The control groups orders by distance and then solves a capacitated vehicle routing problem (CVRP). On paired local inputs, distance per unit fell from 22.694 to 20.767 (8.49%). This study is independent of Zalando and uses no operational data from the company.

**What happened to service?** F1 completed fewer orders than the batch-filling control in all six stream settings. In M and M250 other policies stopping at the quota showed a similar drop. In M250 with pick-dependent arrivals, F1 completed 5,640.2 fewer orders on average than the filling control (5.54%). At the control rate, fewer units account for 58% of the total distance difference.

[English preprint, 15 pages](paper/paper.pdf) · [Results](results/README.md) · [Code](code/README.md)

**FR-0003 · Version 1.0.0 · 2026-12-21**

[DOI 10.5281/zenodo.25506010](https://doi.org/10.5281/zenodo.25506010) · [GitHub version](https://github.com/Futuriti/research/tree/FR-0003-v1.0.0/studies/FR-0003-zone-picking) · [Download ZIP](https://zenodo.org/records/25506010/files/FR-0003-v1.0.0.zip?download=1)

[Hexagon 2612.05659v1](https://hexagonmath.org/2612.05659v1) · Published

Przemysław Lepiarz · [ORCID](https://orcid.org/0009-0005-2458-2994) · Futuriti Research · [research@futuriti.pl](mailto:research@futuriti.pl)

## Which copy should the picker take?

An illustrative example from Figure 1. Two identical units sit in different aisles in the same zone.

1. A cart travels from the conveyor to aisle 8, row 20 and back. The trip costs 56 distance units. The cart holds 880 out of 1000 volume units. It needs one more item of volume 60.
2. The unit in aisle 1, row 4 is closer to the conveyor. The picker travels 4 units into the aisle and back. Total distance rises to 64.
3. The copy in aisle 8, row 18 lies on the planned route. Picking it brings the load to 940 and keeps distance at 56.

The eight units saved in this example illustrate one choice. With 2700 incoming units per phase, allowing F1 to switch stock locations reduced distance per unit by 0.10% in M and 0.82% in M250 on average.

A wave planner could use current stock locations and the planned trip to choose the second copy. In a pilot, replay both decisions with identical order release times, deliveries, cart availability and shipping cutoffs. Make orders at risk of delay mandatory. Compare distance per shipped unit, completed orders, late dispatches and the 95th percentile of planning time. No customer site was measured.

## How much remains after accounting for quantity?

F1 uses the queue from the fast distance greedy algorithm (FDGA). Its insertion variant prices detours for up to 24 orders. Other variants fill a batch and can defer some orders afterwards. F1 exchanges equal-size orders and improves routes. With multiple phases it can also change the physical units selected.

Development used seeds 771 and 772. We fixed the total-distance criterion and time limits before testing. The breakdown of savings, component tests and arrival scenarios are exploratory. We used seed 1 for five single-phase instances per class and seeds 20261219–20261223 for streams. Some classes share data. Eight single-phase means reproduce the corresponding FDGA rows in the paper. This strongly suggests common inputs, although the original hashes are unavailable. In streams, picks determine subsequent arrivals.

| Original feasible local controls, 70 pairs | Distance reduction across 14 classes |
|---|---:|
| Per picked unit | 3.22–10.93% |
| Per completed order | 3.36–10.93% |

The ranges include large classes L, where we did not test a stopped control with exchange. We divide total distance by total units or orders. The published comparison uses the mean of run-level ratios. Table 3 gives approximate 95% confidence intervals. Estimates are uncertain with five pairs per class. In single-phase M250, distance per unit fell by 7.23% and total distance by 16.77%. Fewer picks account for 61% of the latter change.

In 25 of 40 single-phase pairs and 20 of 30 streams, F1 beat a lower bound on distance for the control's fixed assignment of units to batches and zones by at least 1%. Rerouting within that assignment cannot close the total distance gap. For the other 25 pairs, stronger control routing left a per-unit advantage of 2.12–3.70% across five settings.

## What changes when orders can be exchanged?

On 12 separately seeded inputs in each of four medium settings, we compared F1 with a simpler rule. The planner stops once the item quota is reached, exchanges a costly order for one of the same size and improves the routes. In base M, F1 saved 1.45% per unit against this policy. The Bonferroni-adjusted interval across 14 comparisons is 0.66–2.23%. The intervals for M250, M10 and M3 include zero.

**Which plan works better with fixed arrivals?** On the same five streams with 2500 incoming units per phase, we also let the control switch stock locations. At a limit of 50 orders per batch, F1 reduced distance per unit by 4.48%. At 250 orders, F1 travelled 0.95% farther per unit. The input files differed only in their batch limits. The ranking depends on the limit.

In M, F1 travelled 14.19% less per completed order than a policy that fills batches, but completed 1975.4 fewer orders on average. In M250, the full-batch rule ran short of orders after 63–67 phases. An inflow of 2700 units against the quota of 2500 deliberately stresses the queue. Neither test measures dispatch punctuality. In single-phase L3, computation took 844.55 s on average for F1 versus 84.02 s for the control.

In five M250 streams with 2500 incoming units, expanding the candidate list from 24 to 120 increased distance per unit by 0.54%. This test leaves the reversal unexplained.

## Verification

The [data and code manifest](EVIDENCE.sha256) identifies the computational inputs. The [full checksum list](SHA256SUMS) also covers the paper and instructions.

1. Run `python results/check.py`, `python results/statistics_check.py` and `python results/contrasts.py` from the study directory. The [audit](results/README.md) recomputes means, dispersion and budget checks from CSV files.
2. To generate data and routes, follow the [Windows instructions](code/README.md). We used an Intel Core i7-13700H, one thread per run and at most two concurrent runs. [Time limits](results/benchmarks.csv) cover the entire run. The reference comes from the [2026 paper](https://arxiv.org/abs/2611.24529v1) and the [authors' code](https://github.com/puenka/multiphase-batching-heuristics/tree/e169a73d1f360a497f78d585b31f06e5d2c122a4).
3. Install Tectonic 0.17.0 and run the following in a copy of the package. The [script](paper/build.py) generates the chart and tables from the CSVs and compiles the [paper source](paper/paper.tex). The first build may download TeX packages.

```text
python -m pip install reportlab==5.1.3
python paper/build.py
```

In a clean environment we verified the stored routes for 70 pairs and recomputed bounds for 3030 control phases. We repeated optimization for 20 medium-family single-phase pairs and five M stream pairs. OpenAI Codex contributed to algorithm development, implementation, testing, validation and writing. [Terms of use](LICENSE.md).

## Citation

Lepiarz, Przemysław (2026). *Fewer picks or less travel per item? Evidence from zone picking*. Futuriti Research, FR-0003, v1.0.0, 2026-12-21. [DOI 10.5281/zenodo.25506010](https://doi.org/10.5281/zenodo.25506010). [Citation metadata](CITATION.cff).
