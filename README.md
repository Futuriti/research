**English** · [Polski](README.pl.md)

# Futuriti Research

Futuriti Research is the applied research team within Futuriti, the company behind xSale and Futuriti WMS. We combine operations research, combinatorial optimization and AI to solve real-world challenges in warehousing and e-commerce.

## Research highlights

### Warehouse order picking · 10.16% shorter routes in a warehouse model developed by Zalando researchers

Our algorithm reduced total travel distance by **10.16%** compared with the [best result Grosz and Schnaars reported in November 2026 for this benchmark](https://arxiv.org/pdf/2611.24529v1#page=27). We tested the medium warehouse model in a single picking phase, with up to 50 orders per batch.

Across five simulations, average travel distance fell from 61,215.6 to **54,998.8 distance units**, a saving of **6,216.8 units**. Travel distance per picked item also fell by **8.49%** compared with our reproduction of the published method.

**How does it work?** Imagine an e-commerce warehouse with hundreds of orders waiting for fulfillment. Our algorithm uses product locations to group orders for picking. For example, it can replace an order that requires a detour with one of the same size that a picker can collect along the planned route.

**What else did we discover?** Shorter routes do not always translate into higher warehouse productivity. In some simulations, part of the reduction came from completing fewer orders. A warehouse planner testing this approach should track distance per item, orders completed per hour and on-time dispatch together.

We conducted this independent study using synthetic data, without involvement from Zalando.

**FR-0003** · Published 2026-12-21

- [Read the study — Fewer picks or less travel per item? Evidence from zone picking](studies/FR-0003-zone-picking/)
- [Paper (PDF)](studies/FR-0003-zone-picking/paper/paper.pdf)
- [Code and reproduction instructions](studies/FR-0003-zone-picking/code/)
- [Results and verification](studies/FR-0003-zone-picking/results/)
- [Zenodo · DOI 10.5281/zenodo.25506010](https://doi.org/10.5281/zenodo.25506010)
- [Hexagon 2612.05659v1](https://hexagonmath.org/2612.05659v1) · Published

---

### Inventory optimization · 2.50% lower cost than the VN2 winner

In a replay of the VN2 Inventory Planning Challenge, our ordering policy achieved a total cost of **€3,669**, compared with the [winning entry’s €3,763.20](https://github.com/SupChains/VN2/blob/41058c56e6e981f97f2a584a563f51ae8434d6a3/README.md). That’s **€94.20 less** over six rounds. We ran the simulation after the competition closed, outside the official ranking.

**How much stock did we hold?** Across 599 store–product pairs, we averaged **1,950 units on hand at the end of each scored week**. The simulator charged €2,340 for holding stock and €1,329 for missed sales. The goal was to balance these costs. The minimum stock needed to maintain a given level of service remains an open question.

**What changes for a buyer?** A delivery due next week cannot recover a sale lost today. Our method estimates how much stock will still be on the shelf when the next order arrives. In the study’s example, that changes today’s order from six units to four. We also proved a sharp bound on the cost estimation error when a planner uses average lost sales for a fixed order.

**FR-0001** · Published 2026-12-19

- [Read the study — Forecasting and lost-sales projection in the VN2 inventory challenge](studies/FR-0001-vn2-inventory/)
- [Paper (PDF)](studies/FR-0001-vn2-inventory/paper/VN2-Lepiarz.pdf)
- [Code and reproduction instructions](studies/FR-0001-vn2-inventory/code/)
- [Results and cost breakdown](studies/FR-0001-vn2-inventory/results/summary.csv)
- [Zenodo · DOI 10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311)
- [Hexagon 2612.04469v1](https://hexagonmath.org/2612.04469v1) · Published

---

### Retail sales forecasting · 6.76% lower forecast error on FreshRetailNet-50K

Our seven-day forecast scored **27.06%** against **29.02%** for the [best Overall result in the original paper](https://arxiv.org/html/2505.16319v6#S5.T3). The gap was **1.96 percentage points**, a relative reduction of **6.76%**. The metric, mean daily weighted absolute percentage error (WAPE), measures the size of forecast errors relative to sales.

**What if promotions are still undecided?** When we retrained the model without future discounts, the error was **27.74%**, still below the published reference. We evaluated one week of sales on days without recorded stockouts. The comparison uses published scores and has no official ranking.

**What changes for a buyer?** A store that sold five packs of salad by noon and then ran out may have missed afternoon demand. A buyer can use the hours the shelf was stocked to adjust tomorrow’s order. A store pilot would track both unsold food and the time shelves remain empty.

**FR-0002** · Published 2026-12-19

- [Read the study — Daily WAPE with unpaired sales and totals](studies/FR-0002-daily-wape/)
- [Paper (PDF)](studies/FR-0002-daily-wape/paper/F3-daily-WAPE.pdf)
- [Code and reproduction instructions](studies/FR-0002-daily-wape/code/)
- [Results and comparisons](studies/FR-0002-daily-wape/results/)
- [Zenodo · DOI 10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509)
- [Hexagon 2612.04471v1](https://hexagonmath.org/2612.04471v1) · Published

---

## Citation and contact

Use the citation in the study’s README and include the version you evaluated. For questions about the research, contact Futuriti Research at [research@futuriti.pl](mailto:research@futuriti.pl).

## Licensing

This README is licensed under [CC BY 4.0](studies/FR-0001-vn2-inventory/LICENSES/CC-BY-4.0.txt). See each study for the licenses that cover its paper, code and results.
