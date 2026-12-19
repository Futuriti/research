**English** · [Polski](README.pl.md) · [Study overview](../README.md)

# FR-0002 · Evidence and comparison notes

[Paper](../paper/F3-daily-WAPE.pdf) · [DOI](https://doi.org/10.5281/zenodo.25429509) · [Reproduction instructions](../code/README.md)

## Recalculate the scores

1. In [daily.csv](daily.csv), sum the seven eligible row counts. They total 206,562. Take the unweighted mean of each score column to recover the corresponding daily WAPE in [summary.csv](summary.csv). The signed weighted percentage error (WPE) uses forecast minus sales in the numerator. The pooled column weights dates by eligible sales.
2. Check the original [holdout](../code/reference/010-test/result.json) and [bootstrap](../code/reference/010-test/diagnostics.json). In the [refit report](../code/reference/revision/scores.json) use origin 90 and keys full, d, w and dw for the full model and removal of future discounts, weather or both. The primary score was 27.0596535471%, or 27.7445261388% without future discounts.
3. For an independent check from the raw inputs, run the supplied pipeline. Its [SQL validator](../code/verify.py) reconstructs the join by date, store and product. Repeating the primary pipeline in a separate directory reproduced all 15 [SHA-256 digests](../code/reference/010-test/locked.json), including four forecast arrays. SQL agreed to eight decimal places in percentage units. This replay used the same host and does not repeat the search for a model.
4. For the mathematical checks see [exact enumeration](../code/reference/round2/exact.json), [training sensitivity](../code/reference/sensitivity.json), [store totals](../code/reference/round2/stores.json) and [paired controls](../code/reference/round2/controls.json). The exact enumeration includes 1,037 feasible pairs of lists, of which 478 exclude reverse order.

## Comparison scope on 2026-12-19

[OpenReward data](https://api.openreward.ai/v1/environments/arXiv/freshretailnet50k/leaderboard) contained 53 rows. We retained the 15 labelled Overall and sorted them by increasing absolute error. [The resulting table](openreward-overall.csv) includes the source version for every entry. The remaining rows describe subsets. The 29.02% TFT + TimesNet value also appears in [Table 3 of version 6](https://arxiv.org/html/2505.16319v6#S5.T3).

We looked for seven fixed-origin daily forecasts over the entire 50,000-series panel, evaluated against observed sales on eligible rows from 26 June to 2 July 2024. The following figures cannot establish a lower score under those conditions.

| Source | Reported figure | Reason for separate treatment |
|---|---:|---|
| [Retail forecasting project](https://thanh-tai-435.github.io/projects/retail-forecasting.html) | About 26.4% | The page does not establish exact dates, panel coverage, target, filtering or aggregation. A [related repository](https://github.com/thanh-tai-435/TimeSeriesMrSu/blob/main/DoAnTimeSeries/fresh50k_forecasting/README.md) describes a 10% sample and imputed weekly totals. We cannot connect that protocol to the quoted figure with certainty. |
| [Simulation study, Table 2](https://arxiv.org/html/2501.11996v4#S5.T2) | 26% | Pooled simulation with an imputed target. |
| [Azar, Tables 4–5](https://www.mdpi.com/2411-5134/11/5/89) | 32.79% and 29.36% | Recursive forecasts on all rows and pooled results on available rows. |
| [Chen and Jin, pp. 336–337](https://jtie.stekom.ac.id/index.php/jtie/article/download/594/371#page=13) | 29.27% | Seven next-day forecasts update their histories and pool errors. |
| [Vertical Event LM](https://huggingface.co/saminbbkhan/vertical-event-lm-freshretail) | 29.48% | Evaluation covers only 2,000 series. |
| [FreshRetailNet-LT](https://huggingface.co/spaces/Dingdong-Inc/FreshRetailNet-LT-Leaderboard) | Separate leaderboard | Different data and evaluation period. |

The date is a search cutoff. Published sources can omit details and the list may be incomplete. The benchmark authors have not adjudicated this comparison.
