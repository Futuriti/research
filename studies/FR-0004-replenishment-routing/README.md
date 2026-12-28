**English** · [Polski](README.pl.md)

# Should you refill a shelf that still holds enough for the next wave of orders?

Sometimes. If a worker is already heading down the aisle, taking a few extra cases along could save a return trip. But space on the cart is limited. Which delivery should go early and which can wait?

We tested that decision in 40 simulations of a warehouse with 450 storage locations. In every case, the worker could travel a shorter distance and still have stock in place for every scheduled pick.

| What we compared | Total distance across 40 simulations |
|---|---:|
| Shortest of four alternative plans for each simulation | 34,780 |
| Refill times and routes planned together | **34,254** |
| Distance saved | **526 units (1.51%)** |

Distances use the units in the [University of Bath dataset](https://doi.org/10.15125/BATH-00976). We gave the alternatives the benefit of hindsight, choosing the shortest of the four plans separately for each case after running the calculations. The comparison uses our reconstruction of a published method. We did not measure labor time in a working warehouse.

**Could the worker have traveled even less?** For each of the 40 cases, the program also calculated a lower bound. This is a distance below which the model says the worker cannot make all the required deliveries. In every case we found a plan that reached that bound within numerical tolerances.

## A hundred refills, one less trip

Take [simulation 125](results/ties.csv). Orders are grouped into 15 rounds of picking, called waves. Before each wave, a worker can take a cart out to restock the shelves. Every shelf selected for a refill is filled to capacity.

1. **In the first plan**, the worker makes a trip just for locations 212 and 213 before wave 4. The worker delivers 140 units to the first shelf and 35 to the second, then returns to base. The round trip covers 6 distance units.
2. **In the second plan**, the worker visits both shelves before wave 3. Shelf 212 holds 344 units. It still has 258, so it takes just 86 to fill it. If the worker waited until pickers had taken 54 units in that wave, the shelf would need 140. The second shelf still gets 35. Before wave 4, the cart can stay at base.
3. **After all 15 waves**, both plans have made 100 refills. The first takes 9 trips, the second 8. Total distance falls from 758 to 734 units. Of the 24 units saved, only 6 come from skipping that trip. Changes to the other routes account for the rest.

**The surprise?** Before wave 2, the worker travels 205 units instead of 32. Judging that wave alone would lead us to reject the better plan.

## Would it work in your warehouse?

Start by replaying a few days without changing anyone’s assignments. Record shelf stock and capacity, supplies available from reserve, the aisle layout and cart limits. Give the planner only the picking lists that were available at the time.

Compare distance for the same orders. Check whether workers could finish before each wave, how long it would take to put stock away and whether pickers would have to wait. The simulation assumes that future picks are known. In a working warehouse, a rush order could change the value of an early refill.

## Which routes did we compare?

The method [Çelik, Archetti and Süral published in 2022](https://doi.org/10.1016/j.ejor.2021.11.056) starts with a fixed order for visiting shelves. It then schedules deliveries and shortens each route. By that last step, it is too late to move a delivery to another wave. Our program can change both decisions together.

The authors reported group results for the large warehouse. We do not have their routes for each case. We therefore tested four versions of the method on exactly the same data, with identical limits on cart loads and route lengths.

| How we chose the alternative | Reduction in travel |
|---|---:|
| Each of the four rules tested separately | 2.34–3.32% |
| Best of the tied schedules for one rule | 1.96% |
| Best available plan in each simulation | 1.51% |

The second test explains part of the difference. Two schedules can give the same distance when the worker visits shelves in a fixed order. Once the worker can change that order, one schedule may be better. Choosing the more favorable schedule reduced our advantage from 2.71% to 1.96%. For the other three rules we kept one schedule each. **We do not know how far the gap would shrink if we explored every tie for all four rules.**

## How far does the guarantee extend?

After checking the limits in the files, we selected all 40 large cases in the group labeled 25 items per wave. We added the four rules and the tie comparisons later. Across the entire dataset we checked 620 plans for feasibility. For 94, including these 40, the calculations confirm the shortest distance within numerical tolerances. Shorter plans may still exist for the remaining 526.

Appendix C illustrates a trap. Even if you know exactly how many times each shelf needs a visit, you can still overestimate the shortest distance. In a small example, one way of grouping the visits gives 78 units of travel. Another takes just 74. Counting the visits alone cannot tell you which ones belong on the same trip.

## How can I check the result?

In the [table of 40 comparisons](results/ties.csv), sum the `best_four` and `joint` columns. Subtract the second total from the first and divide by the first total. That gives 526 / 34,780, or 1.51%. The [results guide](results/README.md) explains the other columns.

- [Research paper and proofs (PDF)](paper/SRRP-preprint.pdf)
- [Supplement with results for each case (PDF)](paper/SRRP-supplement.pdf)
- [Code, computation times and reproduction instructions](code/README.md)
- [University of Bath dataset, version 1 (2021)](https://doi.org/10.15125/BATH-00976)
- [Version 1.0.0 on GitHub](https://github.com/Futuriti/research/tree/FR-0004-v1.0.0/studies/FR-0004-replenishment-routing)
- [More studies from Futuriti Research](../../README.md)

**FR-0004** · **Futuriti Research** · [Przemysław Lepiarz](https://orcid.org/0009-0005-2458-2994) · research@futuriti.pl · 2026-12-28 · Preprint 1.0.0

[Hexagon 2612.10386v1](https://hexagonmath.org/2612.10386v1) · Published

## AI assistance

OpenAI Codex assisted with implementation, computation, verification and writing. Claude (Anthropic) reviewed successive versions, ran computations with the same model generator and proposed the first-cycle hypothesis in Appendix A, the matched 40-file comparison, the ordering variants and the tie analysis.

## Citation and rights

Çelik, M., Archetti, C. and Süral, H. (2021). [Dataset for “Inventory Routing in a Warehouse: The Storage Replenishment Routing Problem”](https://doi.org/10.15125/BATH-00976). University of Bath, v1, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The data ZIP is unchanged. No endorsement is implied. [Original article](https://doi.org/10.1016/j.ejor.2021.11.056).

Lepiarz, P. (2026). *Exact replenishment routing on a sparse warehouse benchmark*. Futuriti Research, FR-0004, preprint 1.0.0. [DOI 10.5281/zenodo.25719181](https://doi.org/10.5281/zenodo.25719181).

The [license notice](LICENSE.md) covers original code under [MIT](LICENSES/MIT.txt) and text and original results under [CC BY 4.0](LICENSES/CC-BY-4.0.txt). See the [citation metadata](CITATION.cff).
