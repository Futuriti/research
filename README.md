# Futuriti Research

Futuriti Research is the applied research team within Futuriti, the company behind xSale and Futuriti WMS. We combine operations research, combinatorial optimization and AI to solve real-world challenges in warehousing and e-commerce.

We publish papers, experimental results and, where applicable, the code needed to reproduce them. Each study explains which operational decision it addresses and what evidence supports its findings.

## Research index

| Published | ID | Study | Main result | Business application | Paper / DOI | Hexagon ID |
|---|---|---|---|---|---|---|
| 2026-12-19 | FR-0002 | [Daily WAPE with unpaired sales and totals](studies/FR-0002-daily-wape/) | On FreshRetailNet-50K (Overall, seven days from one forecast date), mean daily weighted absolute percentage error was **27.06%** versus [29.02% for TFT + TimesNet](https://arxiv.org/html/2505.16319v6#S5.T3), a **6.76% relative reduction** on the unrounded score. Without future discounts it was **27.74%**. The comparison covers rows without recorded stockouts and has no organizer confirmation. | A fresh-food buyer can use recent sales, hours in stock and planned promotions to adjust tomorrow’s order after an early sellout. For example, a store could order four packs of salad instead of one. A pilot should track write-off costs and shelf availability before attributing any savings to the forecast. | [PDF](studies/FR-0002-daily-wape/paper/F3-daily-WAPE.pdf) / [10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509) | 2612.04471 (in moderation) |
| 2026-12-19 | FR-0001 | [Forecasting and lost-sales projection in the VN2 inventory challenge](studies/FR-0001-vn2-inventory/) | In a local replay of six public VN2 rounds, H86 reduced combined holding and lost-sales costs from EUR 3,834 to EUR 3,669, a **4.30% reduction**. The [comparison policy](studies/FR-0001-vn2-inventory/#method-and-evidence) used 3.125 weeks of stock coverage selected on historical data. H86 lost 1,329 units versus 1,931 for the comparison policy. | A retail planner placing weekly orders with a two-week lead time can use recent sales, stock availability and incoming deliveries to adjust order quantities. For example, the planner can reduce an order when stock will remain after a late delivery. A pilot could compare holding costs and lost sales across similar stores while tracking product availability. | [PDF](studies/FR-0001-vn2-inventory/paper/VN2-Lepiarz.pdf) / [10.5281/zenodo.25429311](https://doi.org/10.5281/zenodo.25429311) | 2612.04469 (in moderation) |

Dates use YYYY-MM-DD. Each study title links to its folder. The last two columns link to the paper, its DOI and the Hexagon record when available. A dash (—) means that no link is available.

**Main result** reports the previous and new values, the percentage improvement and the source of the comparison. For a verified world-leading result, the entry names the benchmark and variant, gives the date through which we checked published results and states whether the organizer confirmed the record.

**Business application** describes who makes the decision, what data they use and how the method changes their work. It identifies a measurable business outcome and distinguishes pilot proposals from observed results.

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
