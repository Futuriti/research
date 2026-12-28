**English** · [Polski](README.pl.md)

[FR-0004 · 1.0.0](../README.md) · [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181)

# Results and verification

Each row of [ties.csv](ties.csv) identifies one of the 40 Bath files numbered 120–159. Sum the columns before computing the reduction.

| Column | Meaning |
|---|---|
| joint | Joint numerical optimum, 34,254 |
| returned | First active LG schedule after rerouting, 35,208 |
| favorable | Best tie for the fixed active LG order, 34,939 |
| best_four | Lowest of four available costs, 34,780 |

The reduction is 100 × (1 − joint total / comparator total). It is 1.96% against favorable and 1.51% against best_four. Only active LG has optimized ties. Positive saving means the joint route is shorter. CSV costs are matrix units. JSON tour costs use half-units.

[Logs and plans](tie_runs/) let readers compare the objective with the solver bound. [Four orders](sensitivity.csv) and [all cases](instances.csv) share identifiers. An evidence value of open means optimality is unresolved. [Gaps](open_gaps.csv) use archived estimates.

[Code and verification](../code/README.md) · [SHA-256](../SHA256SUMS)
