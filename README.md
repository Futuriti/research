# Futuriti Research

Futuriti Research is the applied research team within Futuriti, the company behind xSale and Futuriti WMS. We combine operations research, combinatorial optimization and AI to solve real-world challenges in warehousing and e-commerce.

## Results at a glance

| | [FR-0001 · VN2](studies/FR-0001-vn2-inventory/) | [FR-0002 · FreshRetailNet-50K](studies/FR-0002-daily-wape/) |
|---|---|---|
| Problem | How much stock should a store order? | How much fresh food will a store sell? |
| What we measured | Cost of holding stock and missing sales | Sales forecast error (mean daily WAPE) |
| Published reference | [VN2 winner](https://github.com/SupChains/VN2/blob/41058c56e6e981f97f2a584a563f51ae8434d6a3/README.md) · EUR 3,763.20 | [Best Overall result in Table 3](https://arxiv.org/html/2505.16319v6#S5.T3) · 29.02% |
| Futuriti Research | **EUR 3,669** | **27.06%** |
| Relative improvement | **2.50% lower cost** (EUR 94.20) | **6.76% lower error** (1.96 percentage points) |
| How we tested it | Retrospective replay of six rounds after the competition closed | One seven-day forecast, scored on days without recorded stockouts |

The VN2 replay was outside the official ranking. For FreshRetailNet, we compared our forecast with the published score. Both figures describe benchmark performance. Measuring savings in stores would require a field trial.

## Research index

| Published | ID | Study | Main result | Business application | Paper / DOI | Hexagon ID |
|---|---|---|---|---|---|---|
| 2026-12-19 | FR-0002 | [Daily WAPE with unpaired sales and totals](studies/FR-0002-daily-wape/) | Our forecast still scored **27.74%** when we removed future discounts. This matters when a buyer must order before promotions are final. The test covered one week. | A fresh-food buyer can use recent sales, hours in stock and planned promotions to adjust tomorrow’s order after an early sellout. For example, a store could order four packs of salad instead of one. A pilot should track write-off costs and shelf availability before attributing any savings to the forecast. | [PDF](studies/FR-0002-daily-wape/paper/F3-daily-WAPE.pdf) / [10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509) | 2612.04471 (in moderation) |
| 2026-12-19 | FR-0001 | [Forecasting and lost-sales projection in the VN2 inventory challenge](studies/FR-0001-vn2-inventory/) | Our replay cost **EUR 94.20 less** than the winning entry. We also proved a sharp bound on how much a shortcut in estimating lost sales can distort the cost of a fixed order. | A retail planner placing weekly orders with a two-week lead time can use recent sales, stock availability and incoming deliveries to adjust order quantities. For example, the planner can reduce an order when stock will remain after a late delivery. A pilot could compare holding costs and lost sales across similar stores while tracking product availability. | [PDF](studies/FR-0001-vn2-inventory/paper/VN2-Lepiarz.pdf) / [10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311) | 2612.04469 (in moderation) |

## How to read a study

Each solved problem has a permanent folder under `studies/`, named with a public identifier and a short title, such as `FR-0001-short-title`. Start with the study’s README.

| Material | What it contains |
|---|---|
| `README.md` | Research question, authors, publication date, method, main finding, limitations, business example and citation |
| `paper/` | Paper and supplementary material, or a link in the README if the paper is hosted elsewhere |
| `results/` | Measurements, reference results, comparison tables and validation evidence |
| `code/` | Implementation and reproduction instructions when code is needed and can be shared |

For computational studies, the README identifies the data source, benchmark version, evaluation metric, computing budget and steps to verify the result. If the data cannot be redistributed, the study explains how to obtain them and which checks remain possible.

## From a benchmark to a business decision

Each entry describes a decision that a warehouse or e-commerce team could make. The study distinguishes measured results from expected business benefits.

For example, a warehouse supervisor might group orders that share picking locations. A benchmark can measure walking distance per item while holding cart capacity and order deadlines fixed. To estimate labor savings, the supervisor would also need to measure picking time and late orders during a warehouse pilot.

## Citation and contact

Use the citation in the study’s README and include the version you evaluated. For questions about the research, contact Futuriti Research at [research@futuriti.pl](mailto:research@futuriti.pl).

## Licensing

This README is licensed under [CC BY 4.0](studies/FR-0001-vn2-inventory/LICENSES/CC-BY-4.0.txt). See each study for the licenses that cover its paper, code and results.
