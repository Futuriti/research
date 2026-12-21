**English** · [Polski](README.pl.md)

# Results audit

How much shorter were the simulated picking routes? In the paired local tests, F1 reduced the mean planned distance in all 14 classes. For distance per picked item, F1 saved 3.22–8.49% across the eight single-phase classes and 3.70–10.93% across the six multi-phase classes, compared with control routes that can be driven.

| M250, 101 phases, distance per unit | Reference → F1 |
|---|---:|
| Mean of ratios, published Table 30 | 23.95 → 23.097 (3.56% lower) |
| Ratio of sums, local control | 24.129 → 23.097 (4.28% lower) |

Each class has five paired inputs. The metric is distance in the benchmark's units. The public paper supplies class averages. The identity of the original paper inputs and the local inputs remains unconfirmed. Single-phase base and `longbatch` classes of the same size share generated records. Order and item counts vary between methods, so total distance, distance per picked item and backlog measures describe different outcomes.

For example, on the `medium-longbatch` multi-phase streams, F1 changed the control route cost per picked item from 24.129 to 23.097 and mean picked volume from 267,432.8 to 252,607.0 items. Mean age of orders still open after the last phase rose from 2.91 to 3.06 phases. A warehouse planner could replay their own authorised order and stock logs, then compare distance per item at a fixed service threshold. Track orders fulfilled and age of open orders alongside distance.

## Reproduce the tables

From this directory, run Python 3.9 or later. No third-party packages are needed.

```text
python check.py
python statistics_check.py
python contrasts.py
```

The first script checks that each class contains five paired runs and that the 101 phase records agree with each multi-phase total. It checks which method supplied the comparison in each pair and reproduces class means, relative and absolute improvements, sample standard deviations, wins, picked volumes, distance per item, age, first-100-phase totals, times and memory peaks. Distance per item divides the sum of feasible route costs by the sum of picked items. The 1% criterion requires the F1 class mean to be at least 1% below both the paper mean and the local comparison mean, with every timed run of both methods within the class limit. Multi-phase limits are 101 times the corresponding single-phase limits. The `large-fewzones` single-phase limit uses the faster published FDGA+CVRP time, while its paper cost reference uses DGA+CVRP.

## Files and meaning

- [single.csv](single.csv) and [multi.csv](multi.csv) preserve the experiment's paired result tables. Use `(class,index)` and `(class,seed)` as keys. The SHA-256 column identifies the common input in each pair. The `output` field in `single.csv` records the original relative path of the selected route file.
- [benchmarks.csv](benchmarks.csv) records the table, method, published distance and applied limit for each class. The multi-phase rows include the published cost per item.
- [l10-ordering.csv](l10-ordering.csv) records the same five L10 inputs. FDGA averages 273,649.6 before reordering the items and 273,631.6 after applying DGA ordering. `check.py` reproduces both means.
- [single-audit.csv](single-audit.csv) records order counts, selected mode and candidate attempt costs and times. Empty second-attempt fields indicate that only one variant ran.
- [multi-audit.csv](multi-audit.csv) records the original lower-bound sum even when it was insufficient for the 1% certificate. It also records first-100-phase distances, backlog, selected algorithms and archived solver and route digests.
- [multi-phases.csv](multi-phases.csv) records per-phase counts and costs. `route_bound_pass_ref` is the feasible control route cost from the pass that computed the bound. `route_cost_ref` is the feasible control route cost used for the reported service metrics.

For 20 of the 30 multi-phase pairs, the local comparison is a lower bound for routing the specific items and orders selected by the local FDGA-Soft port. The bound certifies that F1 beat every feasible routing of that fixed selection by at least 1% in those pairs. The other ten pairs use the local port with capacitated vehicle routing (CVRP). Their comparison rests on achieved routes. The certificate concerns the fixed selection and can coexist with different picked volumes or backlog. Age is measured after the last phase for outstanding orders. Timing excludes input generation and independent route validation. Reported memory peaks apply to measured processes or stages. In single-phase `large-fewzones`, the reference memory peak is from the FDGA run that preceded DGA item-order reconstruction.

The CSV audit checks recorded measurements. It uses stored bounds, digests and feasibility results. To regenerate inputs and verify route geometry, Cartesian coordinates, capacity and replenishment against the benchmark rules, use the [reproduction instructions](../code/README.md). For the proof and experimental protocol, see the [paper](../paper/paper.pdf).

Grosz and Schnaars report the comparison results in Appendices C and D of *New Heuristics for Large-Scale Joint Order Selection, Allocation, Batching, and Picking*, arXiv:2611.24529v1. [Published tables](https://arxiv.org/html/2611.24529v1#A3)

## Policy effects and uncertainty

- [statistics_check.py](statistics_check.py) recomputes [estimates.csv](estimates.csv), including the M250 decomposition, per-unit and per-order rates and approximate 95% confidence intervals. We use the delta method with Student's t quantiles for ratios and paired differences for age. Intervals are pointwise with no adjustment for multiple comparisons. The M10 age change interval includes zero. Comparison with rounded published rates is descriptive.
- [contrasts.py](contrasts.py) compares policies on common inputs. [trim.csv](trim.csv) includes 271 plans and [extension.csv](extension.csv) includes 324. Each of the four classes M, M250, M10 and M3 has 5 benchmark inputs and 12 separately seeded single-phase inputs. [Variant definitions](../code/trim/README.md). For each M3 input we choose the branch with the lower total cost under the complete F1 policy. The same branch is retained for ablations.
- Stop ends selection when the first complete order reaches the quota. SX adds order exchange between the two repacking calls. SXR also enables final unit reallocation. We give pointwise and Bonferroni-adjusted intervals for 14 per-unit comparisons. This family includes 8 single-phase comparisons of F1 against SX and 6 stream comparisons of F1 against SXR. The six stream comparisons share seeds. Bonferroni requires no independence and can be conservative here. Other measures fall outside this adjustment. With small samples and linearized ratios the 95% level is approximate.
- For M and M250 we compare 5 streams per class, each spanning 101 phases. [endogenous.csv](endogenous.csv), [endogenous_exchange.csv](endogenous_exchange.csv) and [multi.csv](multi.csv) use pick-dependent arrivals. [quota.csv](quota.csv) and [quota_exchange.csv](quota_exchange.csv) fix arrivals at 2500 units per replenishment. [fixed.csv](fixed.csv) and [fixed_exchange.csv](fixed_exchange.csv) use 2700. The latter creates at least 195 units of backlog per cycle for policies stopping at the quota. These files cover 140 runs beyond the main paired data. The script checks input hashes, initial phase costs and total orders released under common fixed arrivals.
- [quota_wide.csv](quota_wide.csv) contains five M250 runs with inflow 2500 and width 120 in place of 24. This exploratory comparison falls outside the family of 14 contrasts.
- [quota_fill.csv](quota_fill.csv) records 10 full-batch attempts with 2500 arrivals. M completed 101 phases per run. In M250 too few orders remained to form the next full batch after 63–67 phases. The final fields give full batches, orders left, units selected and batch limit in the interrupted phase. Costs cover only completed phases.
- [rescore.csv](rescore.csv) provides bounds and scores the same routes after removing the departure discount at row −50 in streams. The `Table 2 certificates` column in [check.py](check.py) counts 25 of 40 single-phase pairs and 20 of 30 multi-phase pairs. The original single-phase test used routes. The bounds provide a separate check.
- [fleet.csv](fleet.csv) covers the other 25 pairs. For each batch and zone we choose the cheaper of two routing options on the same units. [Comparison method](../code/fleet/README.md). The [table script](../paper/tables.py) joins costs with item and order counts.

## Future arrivals

[The prefix.csv file](prefix.csv) holds a separate result for each of the 12 runs. The first five decisions for seed 20261219 were unchanged after perturbing unrevealed products and stock locations. The test preserves order identifiers and lengths. Visible item count refers to the revealed stream prefix excluding additional stock. Run the [script](../code/prefix_check.py) with the [instructions](../code/README.md). The check did not change the selection rules.

