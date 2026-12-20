**English** · [Polski](README.pl.md) · [All studies](../../README.md)

# Forecasting and lost-sales projection in the VN2 inventory challenge

## Can a store spend less on inventory and missed sales?

In a replay of the VN2 Inventory Planning Challenge, our ordering policy cost **2.50% less than the competition winner’s published total**. We ran the simulation after the contest closed, when the winning score was already public. The organizer did not rank this replay.

| Six weekly ordering decisions across 599 store–product pairs | Total cost |
|---|---:|
| [VN2 winner](https://github.com/SupChains/VN2/blob/41058c56e6e981f97f2a584a563f51ae8434d6a3/README.md), Bartosz Szabłowski | EUR 3,763.20 |
| Futuriti Research, H86 | **EUR 3,669.00** |
| Difference | **EUR 94.20 lower (2.50%)** |

The simulator charges for stock left on the shelf and sales missed when an item runs out. We have only the winner’s total, so we cannot tell which stores accounted for the gap or whether it would persist in another season.

**What we proved.** A planner can simplify the calculation by replacing uncertain lost sales before delivery with their average. For a fixed order quantity, we proved a sharp upper bound on the resulting cost overestimate. “Sharp” means that some demand patterns reach the bound. It does not tell us how much a store might lose by choosing a different order quantity.

**FR-0001 · Version 1.0.0 · 2026-12-19**

[Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · Futuriti Research · [research@futuriti.pl](mailto:research@futuriti.pl)

[Paper](paper/VN2-Lepiarz.pdf) · [LaTeX source](paper/main.tex) · [Code and instructions](code/README.md) · [Results](results/summary.csv) · [DOI 10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311) · [Licenses](LICENSE.md)

For the exact files used in the paper, [download the version 1.0.0 ZIP](https://zenodo.org/records/25429311/files/FR-0001-v1.0.0.zip?download=1) or [browse the tagged study](https://github.com/Futuriti/research/tree/FR-0001-v1.0.0/studies/FR-0001-vn2-inventory). The ZIP includes the paper, source code, aggregate results and checksums.

[Hexagon 2612.04469v1](https://hexagonmath.org/2612.04469v1) · Published

## How a store can lose sales and still have stock left

Imagine you sell an item online. You have two units, three more are due next week and any order you place today arrives at the start of week three. Customers who find the item unavailable buy elsewhere.

| Week | Stock after deliveries | Units requested | Units sold | Sales lost (units) | Stock left |
|---|---:|---:|---:|---:|---:|
| 1 | 2 | 4 | 2 | 2 | 0 |
| 2 | 3 | 1 | 1 | 0 | 2 |

Adding both weeks together gives five units available and five requested. That calculation predicts an empty shelf. Following deliveries week by week shows why **two units remain**. The three units arriving in week two came too late for two customers in week one.

Suppose you want six units on the shelf at the start of week three. The combined estimate tells you to order six today. The weekly estimate tells you to order four. This example illustrates the decision with known demand. In practice, the planner has to forecast it.

## What to test in a store

Show buyers both suggested quantities alongside current stock, expected delivery dates and recent sales. First run the recommendations without changing orders. Then compare similar stores in a pilot, using actual holding costs and lost margins. Track availability alongside cost so that lower inventory does not hide a drop in service. If customers accept backorders, the calculation must also account for orders still owed.

## Research question

When a replenishment takes two weeks, how much does a better forecast save, and how much does the timing of stock already in transit matter? The VN2 simulator scores six weekly decisions for 599 store-product pairs. A unit left on the shelf costs EUR 0.20 per week. A lost unit costs EUR 1. Only weeks 3–8 count.

## Method and evidence

H86 updates seasonal forecasts from released sales, availability and product group shares. It subtracts the expected pre-arrival loss from a three-week demand target on 594 pairs. It uses 256 scenarios on five pairs for product 23. The policy sees only the sales and availability columns available at each decision.

| Policy | Mean over 12 development episodes | Public replay | Replay units lost |
|---|---:|---:|---:|
| Organizer, four weeks | EUR 5,372.53 | EUR 4,334.00 | 1,078 |
| Benchmark, 3.125 weeks | EUR 4,704.03 | EUR 3,834.00 | 1,931 |
| H86 | EUR 4,302.03 | EUR 3,669.00 | 1,329 |
| H86 with pooled loss only | EUR 4,310.98 | EUR 3,672.80 | 1,276 |

The shorter benchmark was selected on development history after the original replay. Against this benchmark H86 saved EUR 165 on the public sequence. The extra timing term saved EUR 3.80 relative to pooling. Replacing the benchmark forecast on 594 pairs saved EUR 226.60 with the H86 ordering rule. These comparisons change different inputs and cannot be added.

In a separate [post hoc service comparison](results/service.csv), 3.675 weeks of benchmark coverage matched H86 at 1,329 lost units and cost EUR 4,041.40. H86 held 1,862 fewer unit-weeks of inventory, saving EUR 372.40. The match used the realized outcome and does not define a target for future orders.

The study is retrospective. The [organizer's archive](https://supchains.com/downloads/vn2-inventory-competition.zip), checked on 19 December 2026, reports an official winning cost of EUR 3,763.20. The organizer did not rank this replay. The winning total gives no paired uncertainty estimate. Repeated historical selection, censored sales and one public path limit generalization. The scenario and coverage analyses were run after the original H86 score was known.

## How much does the mix of stores matter?

We resampled the 67 stores 10,000 times, comparing both policies on the same stores in each draw. The middle 95% of the [resampled savings](results/bootstrap.csv) ranged from **a EUR 61 loss to a EUR 442.21 saving** against the 3.125-week benchmark. The range crosses zero. A different mix of stores could reverse the result. This check measures sensitivity to the store mix on the same sales history. It cannot tell us how the policy will perform next season.

## Verification

Use the [SupChains download](https://supchains.com/downloads/vn2-inventory-competition.zip) and follow [the commands](code/README.md). The input CSV files and scripts match [SupChains/VN2 v1.0.1](https://github.com/SupChains/VN2/tree/41058c56e6e981f97f2a584a563f51ae8434d6a3). [Zenodo data record](https://doi.org/10.5281/zenodo.23265416). The upstream data, simulator and individual orders are excluded. The code checks the direct ZIP digest and the six H86 order files against [the reference hashes](code/checks.json).

The original verification used one CPU thread on an Intel Core i7-13700H, 2.51 seconds and 156 MiB peak working set. That measurement excludes training-history experiments and post-replay controls. The latter use 12 episodes, a public replay, two sets of 10,000 paired resamples and 200 Sobol scrambles. The [replay checks](results/replay.txt), [numerical checks](results/math.txt), [episode totals](results/episodes.csv), [paired ranges](results/bootstrap.csv), [diagnostics](results/diagnostics.json) and [seed results](results/seeds.csv) document the reference run. No formal proof assistant was used. OpenAI Codex generated most of the manuscript and assisted with development and verification. Reviews by Anthropic Claude informed the revisions.

## License and citation

The paper, figures, documentation and results use [CC BY 4.0](LICENSES/CC-BY-4.0.txt). The code uses the [MIT License](LICENSES/MIT.txt). See [scope and attribution](LICENSE.md) and [citation metadata](CITATION.cff).

Lepiarz, P. (2026). *Forecasting and lost-sales projection in the VN2 inventory challenge*. Futuriti Research, FR-0001, version 1.0.0. [https://doi.org/10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311).

Data attribution follows N. Vandeput (2025), [VN2 Inventory Planning Challenge](https://supchains.com/vn2-inventory-competition/), organized by SupChains and sponsored by Flieber, Daybreak and SupChains. [Dataset DOI](https://doi.org/10.5281/zenodo.23265105).
