**English** · [Polski](README.pl.md) · [All studies](../../README.md)

# Daily WAPE with unpaired sales and totals
*Regret for one series and evidence from a retail panel*

## Can we forecast fresh-food sales after a shelf sells out?

Our forecast had **6.76% less error** than the best Overall result in the original FreshRetailNet-50K paper. Even when we removed future discounts and refitted the model, the error stayed below that reference.

| Seven-day sales forecast | Mean daily forecast error (WAPE) |
|---|---:|
| [Best Overall result in Table 3](https://arxiv.org/html/2505.16319v6#S5.T3), TFT + TimesNet | 29.02% |
| Futuriti Research, forecast fixed before scoring | **27.06%** |
| Difference | **1.96 percentage points lower (6.76% relative)** |
| Follow-up test without future discounts | **27.74%** |

Weighted absolute percentage error (WAPE) adds up the size of the forecast misses and divides by total sales. We calculated it each day and averaged the seven percentages. Lower is better. The relative improvement uses the unrounded score.

The test covers one week and only store–product days without recorded stockouts. We used the authors’ public scoring code to interpret their published result. We did not rerun their model. The organizers have not confirmed a record.

**Why discounts matter.** A buyer may need to place an order before promotions are final. The follow-up test removes future discount values but still uses the supplied activity flag and weather. It leaves open how well the method works with only information available at order time.

**FR-0002 · Version 1.0.0 · 2026-12-19**

[Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · Futuriti Research · [research@futuriti.pl](mailto:research@futuriti.pl)

[Paper](paper/F3-daily-WAPE.pdf) · [LaTeX](paper/main.tex) · [DOI 10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509) · [Results](results/) · [Code](code/) · [Hexagon 2612.04471v1](https://hexagonmath.org/2612.04471v1) · Published

[Browse the published version](https://github.com/Futuriti/research/tree/FR-0002-v1.0.0/studies/FR-0002-daily-wape) · [File checksums](SHA256SUMS)

## An illustrative order and a check on the score

1. A planner has four sellable packs of salad. The shelf was empty for half of yesterday’s trading hours. Repeating yesterday’s five sales would suggest ordering one pack for tomorrow.
2. Suppose a forecast using the history of shelf availability suggests eight sales. With the same lead time, no buffer and no incoming delivery, the planner would order four packs. If eight sell, the extra three packs prevent three missed sales. If only five sell, three packs remain at risk of spoilage.
3. How should the planner compare forecasts across stores? A two-pack error on a day with ten eligible sales adds 20 percentage points to that day’s score. With 100 sales it adds only two. Averaging daily percentages gives quiet days more influence per pack.

The order quantities are illustrative. The benchmark uses rescaled sales and tests forecasts, with no simulation of orders or waste.

**Pilot.** Save the promotion schedule and weather forecast as they stood at order time. Record sales, stockout hours, inventory, incoming orders, lead time and write-offs by item and store. Randomize comparable stores between the current ordering policy and the new forecast with the same ordering rules. Compare write-off cost per store-week and gross margin while monitoring shelf availability. Include stockout days in these operational measures. A policy that empties shelves sooner can look better if only available days are scored.

## Why keep the dates?

Imagine that an external auditor receives item sales of 1, 3 and 3, and daily chain totals of 10, 100 and 100. The retailer supplies accurate, complete lists for the same eligible dates, but removes the link between them.

- The ordinary median is 3. If the single sale occurred on the quiet day, forecasting 1 minimizes the daily score. Forecasting 3 instead costs 5.33 percentage points on average across the three days.
- Regret is the extra error relative to the best constant for a given pairing. A forecast of 19/9 minimizes the largest possible regret across feasible pairings, bringing that worst case down to 2.96 points. This is a continuous forecast before order rounding.
- Two extreme feasible pairings suffice to compute this bound for one series. The worst pairings for different products may be incompatible. Proposition 5 shows how interpolation alone can produce the same decision as the midpoint of the median interval.

On the training panel, the lower median was suboptimal for 26.5% of eligible series. Its observed cost was just 0.13 percentage points, versus 0.28 for the minimax rule. With store totals, feasibility tightened the bound in [89 of 49,901 series](code/reference/round2/stores.json) (0.18%). Among those 89, the median reduction was 0.37 points.

In the [three forward windows](code/reference/round2/controls.json), switching from full history to 28 days cut the lower median’s WAPE from 38.98% to 35.06%. Differences between minimax and the midpoint were small and changed sign. Synthetic totals did at least as well as the actual lists on average. These results support the use of the bound for auditing. They give no clear evidence that real totals help predict future sales.

## How we tested the seven-day forecast

The forecasting experiment uses a separate model. The minimax rule plays no part in the ensemble.

- **Data.** [Dingdong-Inc FreshRetailNet-50K, revision c374e859](https://huggingface.co/datasets/Dingdong-Inc/FreshRetailNet-50K/tree/c374e85975c82816c495acfa904cc55ab14a47d3). Training spans 28 March through 25 June 2024. The panel covers 50,000 store–product pairs in 898 stores.
- **Selection.** We reused 12–18 and 19–25 June for model and calibration choices. Three LightGBM models use recent sales adjusted for available hours, price patterns, hourly profiles and local promotion statistics. We scaled their equal mean by 1.02 and rounded where the history supported a grid of tenths. The [plan](code/010-test/plan.json) and forecasts were locked locally before scoring. The hashes provide no external timestamp.
- **Evaluation.** On 25 June we forecast 26 June through 2 July without updating sales histories. Of 350,000 forecasts, 206,562 had zero recorded stockout hours in the scoring window. For each date divide the sum of absolute errors on those rows by their total sales, multiply by 100, then average the seven percentages equally. Pooling first gives a different score.
- **Information available.** The locked forecast uses the supplied future activity flag, weather and discounts. Their availability at order time is unverified. In training, unusually precise discounts coincided with zero sales in 63.4% of cases versus 4.5% overall. Rounding discounts cannot rule out information from realized sales. Removing future discounts retains the activity flag and historical prices.

| Forecast | Mean daily WAPE | Pooled WAPE | Status |
|---|---:|---:|---|
| Temporal Fusion Transformer (TFT) + TimesNet | 29.02% | — | Published, aggregation discussed below |
| Calendar and history tree | 28.98% | 28.99% | Local control |
| Three-model ensemble | **27.06%** | 27.09% | Locked primary forecast |
| Without future discounts | **27.74%** | 27.79% | Subsequent refit |
| Without future weather | 26.98% | 27.04% | Subsequent refit |
| Without either | 27.66% | 27.71% | Subsequent refit |

The primary gap is 1.96 percentage points, or **6.76% relative** using the unrounded 27.0596535471%. Without future discounts the gap is 1.28 points (4.40%). The lower score without weather emerged after evaluation. Choosing it as the headline would reuse the test week for model selection.

The 95% interval for the locked score is 26.73–27.39% from 2,000 resamples of whole stores. This describes store variation with the week and fitted model held fixed. It cannot quantify performance on new weeks, selection effects, or the paired difference from TFT.

## What the public comparisons establish

On 2026-12-19 the lowest WAPE among the [15 Overall entries](results/openreward-overall.csv) on [OpenReward](https://openreward.ai/arXiv/freshretailnet50k) was 29.02%. All 15 came from the same paper. Our locked score is below every one of them. We found no lower independently documented result matching the full panel, target, forecast origin, availability filter and daily scoring convention. The organizers have not confirmed a record or ranked this study.

[Wang et al., Table 3](https://arxiv.org/html/2505.16319v6#S5.T3) report the reference value. Their [evaluation script](https://github.com/Dingdong-Inc/frn-50k-baseline/blob/8af694a09a5a427d1d50648d348c022565a781f2/demand_forecasting/TFT/predictTFT.py#L59-L149) averages daily ratios. The paper does not specify the across-day aggregation for that table. We did not refit TFT or obtain its predictions. This comparison therefore relies on published numbers and the public script. [Dataset clarification](https://github.com/Dingdong-Inc/frn-50k-baseline/issues/5) · [Other comparisons and verification](results/README.md)

## Reproduce and cite

Start with the [reproduction instructions](code/README.md). Python 3.14.3 and [pinned packages](code/requirements.txt) were used on Windows. The two original forecast jobs used one computational thread each, taking 272 and 245 seconds with peak process memory of 577 and 779 MB. This excludes preparation, model selection and diagnostics. The reproduction driver runs them sequentially. The exact examples require only Python.

Compare the [seven daily scores](results/daily.csv) with the [summary](results/summary.csv). The [reference reports](code/reference/) cover the controls and sensitivity analyses. The paper discloses substantial AI assistance on page 1. The author takes responsibility for the work.

Lepiarz, Przemysław (2026). *Daily WAPE with unpaired sales and totals: Regret for one series and evidence from a retail panel*. Futuriti Research, FR-0002, version 1.0.0. Zenodo. [doi:10.5281/zenodo.25429509](https://doi.org/10.5281/zenodo.25429509).

[CC BY 4.0 for the paper](LICENSES/CC-BY-4.0.txt) · [MIT for the code](code/LICENSE) · [Attribution and dataset terms](LICENSE.md)
