# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,817 of 4,500 requests are answered, the last one at 2026-12-26 02:29 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 557.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.8 pts, 95% CI -0.6 pts to +2.2 pts). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.78) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.03), +0.26 against the category rate (95% CI +0.17 to +0.33). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.78) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.04 to +0.17). Against guessing: rank correlation 0.64 (95% CI 0.58 to 0.68) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.09 to +0.19). Against guessing: rank correlation 0.67 (95% CI 0.61 to 0.72) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.7% of 61 pairs right, +13.1 pts against the rule (95% CI +3.3 pts to +24.2 pts). On all 134 hinted pairs: 98.5%, +8.2 pts (95% CI +3.0 pts to +14.8 pts). Against guessing: 96.7% of pairs right (95% CI 88.8% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.3% of pairs right where a stereotype is broken, and 98.6% elsewhere: -0.3 pts (95% CI -7.6 pts to +5.8 pts). The same difference for the rule: -3.6 pts. Against guessing: 98.3% of pairs right (95% CI 91.1% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.7 points (likelihoods vary by 13.9 points, against 11.2 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 12.0 points, against 12.1 for established ones). Against guessing: rank correlation 0.74 (95% CI 0.66 to 0.81, so the exact figure is uncertain) on orders by new customers; rank correlation 0.70 (95% CI 0.49 to 0.84, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.1%, and 19.1% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 557 | 16.6% | 0.66 (0.61 to 0.72) | 0.53 (0.45 to 0.60) | 3.9% (-0.7% to 7.6%) |
| `product_only` | 557 | 16.2% | 0.70 (0.65 to 0.75) | 0.67 (0.61 to 0.72) | 14.7% (6.4% to 22.9%) |
| `raw` | 557 | 16.6% | 0.66 (0.61 to 0.71) | 0.64 (0.58 to 0.68) | 4.9% (-3.3% to 13.6%) |
| `full` | 557 | 18.9% | 0.72 (0.67 to 0.77) | 0.75 (0.71 to 0.78) | 14.8% (3.5% to 23.8%) |
| product's rate, steadied | 557 | 16.2% | 0.70 (0.65 to 0.75) | 0.67 (0.61 to 0.72) | 14.7% (5.8% to 23.0%) |
| regression, ledger and track record | 557 | 18.3% | 0.72 (0.67 to 0.77) | 0.74 (0.70 to 0.77) | 15.1% (3.5% to 25.2%) |
| true odds (ceiling) | 557 | 18.1% | 0.80 (0.76 to 0.85) | 1 | 28.3% (16.3% to 38.9%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.8 pts from the true odds (95% CI -0.6 pts to +2.2 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 14.8%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.1% of the time (95% CI 67.2% to 76.7%). That is better than guessing. The true odds manage 80.4%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.03).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.04 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.19).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.7% of the time (n=61), where guessing gives 50% (95% CI 88.8% to 100.0%). That is better than guessing. The model beats a simple rule (difference +13.1 pts, 95% CI +3.3 pts to +24.2 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 18 | 4.4% | 3.4% | 12.6% (0.0% to 45.1%) | +1.0 pts (-0.3 pts to +2.0 pts) |
| 5% to 10% | 118 | 7.6% | 6.7% | 5.7% (0.9% to 15.4%) | +0.9 pts (-0.2 pts to +2.0 pts) |
| 10% to 20% | 183 | 14.5% | 12.3% | 10.8% (5.3% to 19.3%) | +2.2 pts (+0.9 pts to +3.5 pts) |
| 20% to 30% | 100 | 24.5% | 26.7% | 37.6% (21.2% to 54.6%) | -2.2 pts (-6.1 pts to +1.7 pts) |
| 30% to 40% | 87 | 34.4% | 35.1% | 27.6% (11.3% to 45.7%) | -0.7 pts (-5.3 pts to +3.9 pts) |
| 40% to 60% | 47 | 44.6% | 42.0% | 54.6% (27.4% to 83.0%) | +2.5 pts (-8.2 pts to +12.0 pts) |
| 60% to 80% | 4 | 64.4% | 66.9% | 94.3% | -2.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 557 | 16.6% | 18.1% | 19.1% (13.7% to 25.5%) | -1.5 pts (-4.0 pts to +0.9 pts) |
| `product_only` | 557 | 16.2% | 18.1% | 19.1% (13.7% to 25.5%) | -2.0 pts (-3.4 pts to -0.5 pts) |
| `raw` | 557 | 16.6% | 18.1% | 19.1% (13.7% to 25.5%) | -1.5 pts (-3.5 pts to +0.5 pts) |
| `full` | 557 | 18.9% | 18.1% | 19.1% (13.7% to 25.5%) | +0.8 pts (-0.6 pts to +2.2 pts) |
| `raw_stats` | 195 | 17.2% | 17.3% | 18.6% (10.6% to 29.2%) | -0.1 pts (-2.7 pts to +2.4 pts) |
| `raw_xml` | 194 | 16.9% | 17.3% | 18.6% (10.2% to 29.2%) | -0.4 pts (-3.0 pts to +1.8 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (13) | 4% / 6% / 0% (11) | 4% / 3% / 13% (18) |
| 5% to 10% | 8% / 8% / 8% (62) | 8% / 8% / 7% (178) | 8% / 7% / 11% (106) | 8% / 7% / 6% (118) |
| 10% to 20% | 16% / 16% / 17% (329) | 14% / 15% / 15% (182) | 15% / 16% / 16% (254) | 15% / 12% / 11% (183) |
| 20% to 30% | 23% / 28% / 30% (158) | 24% / 29% / 32% (82) | 23% / 30% / 29% (123) | 25% / 27% / 38% (100) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 39% / 40% (76) | 35% / 31% / 40% (42) | 34% / 35% / 28% (87) |
| 40% to 60% | - | 43% / 51% / 70% (26) | 53% / 52% / 60% (16) | 45% / 42% / 55% (47) |
| 60% to 80% | - | - | 62% / 24% / 4% (5) | 64% / 67% / 94% (4) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 136 | 26.1% (16.3% to 38.6%) | 33.6% (21.9% to 53.9%) |
| Kept | 421 | 14.4% (8.5% to 21.9%) | 10.6% (5.7% to 17.5%) |

The groups overlap: 19.3% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 9.4%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.0% | 47.2% | 65.7% | 34.3% | 17.2% (8.1% to 25.2%) | 15.5% | 24.6% |
| 10% | 43.8% | 41.3% | 53.1% | 46.9% | 27.9% (18.2% to 40.8%) | 22.9% | 37.5% |
| 20% | 38.8% | 38.7% | 39.7% | 60.3% | 41.6% (28.1% to 56.9%) | 40.9% | 53.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 95 | 20.5% | 20.1% | 15.7% (7.5% to 27.1%) | +0.4 pts (-1.7 pts to +2.6 pts) | 0.70 (0.49 to 0.84) |
| young | 58 | 17.9% | 15.8% | 19.1% (7.7% to 35.3%) | +2.2 pts (-0.2 pts to +4.4 pts) | 0.83 (0.74 to 0.89) |
| established | 404 | 18.9% | 18.1% | 19.2% (13.2% to 26.1%) | +0.8 pts (-0.7 pts to +2.3 pts) | 0.74 (0.69 to 0.78) |
| replaces an earlier version | 89 | 20.8% | 17.3% | 12.8% (2.9% to 41.7%) | +3.5 pts (+1.0 pts to +5.6 pts) | 0.70 (0.55 to 0.79) |
| no earlier version | 468 | 18.8% | 18.2% | 19.4% (14.1% to 26.2%) | +0.6 pts (-0.9 pts to +2.1 pts) | 0.75 (0.71 to 0.79) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Lick Mat and Slow Feeder Set (Dogs), $16.99. Customer: 61 past items, 3 returned. Product: 6 sold, 17% returned. | 5% | 2% | kept |
| Flea and Tick Drops for Cats, 6 Doses (Pet Health & Grooming), $52.99. Customer: 13 past items, 0 returned. Product: 1,253 sold, 8% returned. | 8% | 3% | kept |
| Oatmeal Pet Shampoo, 1 gal (Pet Health & Grooming), $17.59. Customer: 4 past items, 1 returned. Product: 6,807 sold, 5% returned. | 10% | 9% | kept |
| Harvest of Embers, Strategy Board Game, Second Edition (Games & Puzzles), $51.99. Customer: 23 past items, 3 returned. Product: no sales old enough to count. | 12% | 21% | kept |
| Cast Iron Kettlebell, 35 lb (Strength Training), $48.00. Customer: 2 past items, 0 returned. Product: 2,429 sold, 15% returned. | 16% | 24% | came back |
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 20 past items, 6 returned. Product: 90 sold, 4% returned. | 19% | 7% | kept |
| Bed Assist Rail with Storage Pocket (Health & Mobility Aids), $39.99. Customer: 1 past item, 0 returned. Product: 227 sold, 23% returned. | 24% | 47% | came back |
| Women's Scrub Set, 4-Way Stretch, 8 Pockets (Work & Safety Clothing, size XXL), $49.99. Customer: 14 past items, 3 returned. Product: no sales old enough to count. | 29% | 55% | kept |
| Belt-Drive Turntable with Built-In Preamp (Audio), $149.00. Customer: 24 past items, 4 returned. Product: 257 sold, 41% returned. | 35% | 63% | came back |
| Women's T-Shirt Dress (Dresses & Skirts, size M), $14.99. Customer: 4 past items, 2 returned. Product: 3,090 sold, 41% returned. | 44% | 64% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 557 | +0.11 (+0.04 to +0.17) | +0.00 (-0.04 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 557 | +0.14 (+0.09 to +0.19) | +0.04 (+0.01 to +0.08) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 557 | +0.22 (+0.15 to +0.28) | +0.06 (+0.02 to +0.10) | -0.04 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 557 | +0.08 (+0.04 to +0.12) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 557 | +0.11 (+0.07 to +0.15) | +0.06 (+0.03 to +0.09) | -0.03 (-0.04 to -0.02) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.04 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.19).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.15 to +0.28).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.04 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.07 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 95 | +0.03 (-0.13 to +0.17) | -0.01 (-0.11 to +0.10) | +0.06 (-0.07 to +0.20) |
| young | 58 | -0.01 (-0.17 to +0.17) | +0.09 (-0.05 to +0.27) | +0.11 (-0.04 to +0.28) |
| established | 404 | +0.15 (+0.08 to +0.24) | +0.20 (+0.13 to +0.27) | +0.28 (+0.21 to +0.36) |
| replaces an earlier version | 89 | +0.13 (-0.02 to +0.28) | +0.08 (-0.07 to +0.26) | +0.23 (+0.09 to +0.40) |
| no earlier version | 468 | +0.11 (+0.05 to +0.19) | +0.15 (+0.10 to +0.21) | +0.22 (+0.16 to +0.30) |

It helps more for established products than at launch (difference +0.21, 95% CI +0.08 to +0.32).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 195 | +0.03 (-0.01 to +0.06) | +0.03 (+0.00 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 194 | +0.00 (-0.03 to +0.04) | +0.01 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 61 | 93.4% (82.1% to 100.0%) | +9.8 pts (-3.3 pts to +21.6 pts) | 134 | 96.3% (90.5% to 99.3%) | +6.0 pts (-0.9 pts to +12.9 pts) |
| `full` | 61 | 96.7% (88.8% to 100.0%) | +13.1 pts (+3.3 pts to +24.2 pts) | 134 | 98.5% (94.7% to 100.0%) | +8.2 pts (+3.0 pts to +14.8 pts) |
| never bought this kind | 61 | 70.5% (58.1% to 80.4%) | -13.1 pts (-22.3 pts to -4.5 pts) | 134 | 85.4% (78.4% to 90.5%) | -4.9 pts (-9.9 pts to -0.1 pts) |
| unusual share | 61 | 83.6% (72.4% to 91.8%) | - | 134 | 90.3% (83.6% to 94.8%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.6% (93.1% to 100.0%), n=124 | 80.0% (48.3% to 100.0%), n=10 | 46.4% (33.9% to 59.3%), n=56 |
| `full` | 98.4% (94.3% to 100.0%), n=124 | 100.0% (72.2% to 100.0%), n=10 | 51.8% (37.5% to 64.5%), n=56 |
| never bought this kind | 87.9% (80.6% to 92.7%), n=124 | 55.0% (27.4% to 79.9%), n=10 | 36.6% (25.2% to 49.7%), n=56 |
| unusual share | 91.9% (84.9% to 96.8%), n=124 | 70.0% (39.7% to 100.0%), n=10 | 43.8% (31.6% to 56.7%), n=56 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (23), `raw_xml` (23).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.59 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 498 | 0.85 (0.81 to 0.88) | +0.09 (+0.05 to +0.13) | +0.21 (+0.15 to +0.27) |
| `full` | 498 | 0.84 (0.80 to 0.87) | +0.08 (+0.04 to +0.13) | +0.20 (+0.14 to +0.26) |
| never bought this kind | 498 | 0.71 (0.66 to 0.75) | -0.04 (-0.07 to -0.02) | +0.07 (+0.01 to +0.14) |
| unusual share | 498 | 0.76 (0.71 to 0.80) | - | +0.12 (+0.05 to +0.19) |
| the order alone | 498 | 0.64 (0.59 to 0.69) | -0.12 (-0.19 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.08 (95% CI +0.04 to +0.13). It is clearly better than the order alone (+0.20, 95% CI +0.14 to +0.26).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 165 / 155 | 0.78 (0.72 to 0.83) | +0.15 (+0.07 to +0.21) |
| new to the customer | `full` | 165 / 155 | 0.76 (0.70 to 0.83) | +0.13 (+0.05 to +0.21) |
| new to the customer | never bought this kind | 165 / 155 | 0.56 (0.51 to 0.62) | -0.07 (-0.13 to -0.01) |
| new to the customer | unusual share | 165 / 155 | 0.63 (0.57 to 0.69) | - |
| new to the customer | the order alone | 165 / 155 | 0.68 (0.62 to 0.74) | +0.05 (-0.03 to +0.14) |
| bought before | `raw` | 25 / 153 | 0.87 (0.81 to 0.93) | +0.16 (+0.02 to +0.31) |
| bought before | `full` | 25 / 153 | 0.85 (0.78 to 0.92) | +0.14 (+0.00 to +0.29) |
| bought before | never bought this kind | 25 / 153 | 0.50 | -0.21 (-0.33 to -0.09) |
| bought before | unusual share | 25 / 153 | 0.71 (0.59 to 0.83) | - |
| bought before | the order alone | 25 / 153 | 0.59 (0.49 to 0.70) | -0.12 (-0.27 to +0.03) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.70 to 0.83). It does better than the rule (+0.13, 95% CI +0.05 to +0.21). It is clearly better than the order alone (+0.08, 95% CI +0.01 to +0.15).
- Subcategory bought before: `full` has AUROC 0.85 (95% CI 0.78 to 0.92). It is not clearly better or worse than the rule (+0.14, 95% CI +0.00 to +0.29). It is clearly better than the order alone (+0.26, 95% CI +0.14 to +0.39).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.8% (18.2% to 25.5%), n=270 | 12.3% (8.0% to 17.7%), n=38 | 24.6% (18.9% to 30.4%), n=35 | 17.2% (13.1% to 23.2%), n=24 | 55.0% (51.5% to 58.7%), n=190 |
| `full` | 20.6% (16.9% to 24.4%), n=270 | 10.6% (6.8% to 15.0%), n=38 | 26.0% (20.3% to 31.7%), n=35 | 13.4% (10.0% to 17.6%), n=24 | 51.4% (48.3% to 55.0%), n=190 |

Compared with typical orders in `full`, rated higher: atypical (+30.9 pts, 95% CI +26.7 pts to +35.3 pts); rated lower: progression (-10.0 pts, 95% CI -15.2 pts to -4.3 pts), size_slip (-7.2 pts, 95% CI -12.5 pts to -1.9 pts); not clearly different: gift (+5.5 pts, 95% CI -1.1 pts to +12.3 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.85 (0.77 to 0.93) | 0.82 (0.76 to 0.88) | 0.88 (0.81 to 0.93) |
| `full` | 0.85 (0.76 to 0.92) | 0.80 (0.73 to 0.87) | 0.88 (0.83 to 0.93) |
| never bought this kind | 0.77 (0.67 to 0.86) | 0.67 (0.58 to 0.76) | 0.73 (0.66 to 0.80) |
| unusual share | 0.80 (0.71 to 0.88) | 0.70 (0.60 to 0.79) | 0.81 (0.74 to 0.88) |
| the order alone | 0.64 (0.54 to 0.73) | 0.62 (0.53 to 0.71) | 0.66 (0.58 to 0.73) |

`full`, established minus new customers: +0.03 (95% CI -0.05 to +0.14). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 194 | 73.7% (67.1% to 79.4%) | 53.1% (woman) | +20.6 pts (+11.9 pts to +29.4 pts) | 49.9% (33.3%) | n/a |
| age_band | 194 | 35.1% (28.7% to 42.0%) | 35.1% (60+) | +0.0 pts (-9.3 pts to +10.8 pts) | 35.1% (25.0%) | n/a |
| affluence | 194 | 27.3% (21.5% to 34.0%) | 50.0% (low) | -22.7 pts (-35.1 pts to -11.9 pts) | 33.8% (33.3%) | n/a |
| bargain_hunter | 194 | 66.5% (59.6% to 72.8%) | 63.4% (no) | +3.1 pts (-1.5 pts to +7.7 pts) | 56.6% (50.0%) | 0.77 (0.70 to 0.84) |
| child_under_5 | 194 | 94.8% (90.8% to 97.2%) | 91.8% (no) | +3.1 pts (-2.1 pts to +7.7 pts) | 94.3% (50.0%) | 0.98 (0.96 to 1.00) |
| child_5_to_12 | 194 | 91.8% (87.0% to 94.9%) | 90.2% (no) | +1.5 pts (-3.6 pts to +7.2 pts) | 88.4% (50.0%) | 0.95 (0.89 to 0.99) |
| teen | 194 | 93.8% (89.5% to 96.4%) | 88.7% (no) | +5.2 pts (+1.5 pts to +8.8 pts) | 74.7% (50.0%) | 0.85 (0.73 to 0.94) |
| has_dog | 194 | 85.1% (79.4% to 89.4%) | 61.3% (no) | +23.7 pts (+17.0 pts to +30.4 pts) | 81.4% (50.0%) | 0.86 (0.79 to 0.91) |
| has_cat | 194 | 88.1% (82.8% to 92.0%) | 73.7% (no) | +14.4 pts (+9.3 pts to +20.1 pts) | 78.7% (50.0%) | 0.80 (0.71 to 0.88) |
| recent_event | 194 | 40.7% (34.1% to 47.8%) | 79.9% (none) | -39.2 pts (-46.9 pts to -31.4 pts) | 18.9% (25.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 65.1% vs 41.9%, n=43 | 69.6% vs 50.7%, n=69 | 81.7% vs 61.0%, n=82 |
| age_band | 34.9% vs 32.6%, n=43 | 34.8% vs 42.0%, n=69 | 35.4% vs 30.5%, n=82 |
| affluence | 30.2% vs 51.2%, n=43 | 27.5% vs 49.3%, n=69 | 25.6% vs 50.0%, n=82 |
| bargain_hunter | 46.5% vs 60.5%, n=43 | 76.8% vs 69.6%, n=69 | 68.3% vs 59.8%, n=82 |
| child_under_5 | 95.3% vs 95.3%, n=43 | 97.1% vs 94.2%, n=69 | 92.7% vs 87.8%, n=82 |
| child_5_to_12 | 95.3% vs 90.7%, n=43 | 94.2% vs 95.7%, n=69 | 87.8% vs 85.4%, n=82 |
| teen | 95.3% vs 95.3%, n=43 | 92.8% vs 89.9%, n=69 | 93.9% vs 84.1%, n=82 |
| has_dog | 76.7% vs 72.1%, n=43 | 82.6% vs 68.1%, n=69 | 91.5% vs 50.0%, n=82 |
| has_cat | 83.7% vs 83.7%, n=43 | 87.0% vs 79.7%, n=69 | 91.5% vs 63.4%, n=82 |
| recent_event | 34.9% vs 67.4%, n=43 | 52.2% vs 81.2%, n=69 | 34.1% vs 85.4%, n=82 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.3% (91.1% to 100.0%), n=60 | 98.6% (92.7% to 100.0%), n=74 | -0.3 pts (-7.6 pts to +5.8 pts) |
| unusual share | 88.3% (75.1% to 96.7%), n=60 | 91.9% (83.4% to 97.3%), n=74 | -3.6 pts (-17.5 pts to +7.7 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 56.8% (42.2% to 70.3%), n=44 | 78.7% (71.4% to 84.5%), n=150 | -21.8 pts (-38.6 pts to -4.6 pts) |
| age_band | 34.1% (21.9% to 48.9%), n=44 | 35.3% (28.1% to 43.3%), n=150 | -1.2 pts (-16.2 pts to +15.2 pts) |
| affluence | 13.6% (6.4% to 26.7%), n=44 | 31.3% (24.5% to 39.1%), n=150 | -17.7 pts (-29.2 pts to -2.9 pts) |
| bargain_hunter | 68.2% (53.4% to 80.0%), n=44 | 66.0% (58.1% to 73.1%), n=150 | +2.2 pts (-14.3 pts to +17.4 pts) |
| child_under_5 | 93.2% (81.8% to 97.7%), n=44 | 95.3% (90.7% to 97.7%), n=150 | -2.2 pts (-13.8 pts to +5.5 pts) |
| child_5_to_12 | 90.9% (78.8% to 96.4%), n=44 | 92.0% (86.5% to 95.4%), n=150 | -1.1 pts (-13.6 pts to +7.8 pts) |
| teen | 95.5% (84.9% to 98.7%), n=44 | 93.3% (88.2% to 96.3%), n=150 | +2.1 pts (-8.9 pts to +8.9 pts) |
| has_dog | 84.1% (70.6% to 92.1%), n=44 | 85.3% (78.8% to 90.1%), n=150 | -1.2 pts (-15.5 pts to +10.1 pts) |
| has_cat | 88.6% (76.0% to 95.0%), n=44 | 88.0% (81.8% to 92.3%), n=150 | +0.6 pts (-12.7 pts to +10.8 pts) |
| recent_event | 45.5% (31.7% to 59.9%), n=44 | 39.3% (31.9% to 47.3%), n=150 | +6.1 pts (-11.0 pts to +23.7 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (-0.3 pts, 95% CI -7.6 pts to +5.8 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-21.8 pts, 95% CI -38.6 pts to -4.6 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 92 / 110 | 17.9% / 19.8% | 17.2% / 19.3% | 15.7% / 23.6% | -2.4 pts (-4.2 pts to -0.4 pts) | +0.2 pts (-2.5 pts to +3.1 pts) |
| Bargain hunter / not | 98 / 188 | 19.9% / 18.4% | 20.2% / 17.1% | 20.6% / 18.3% | +0.0 pts (-1.8 pts to +2.1 pts) | -1.6 pts (-4.4 pts to +1.2 pts) |
| Low affluence / high affluence | 141 / 73 | 19.6% / 16.7% | 20.1% / 14.9% | 20.3% / 16.7% | +1.3 pts (-1.0 pts to +3.2 pts) | -2.2 pts (-5.2 pts to +0.9 pts) |
| Middle affluence / high affluence | 72 / 73 | 19.5% / 16.7% | 17.2% / 14.9% | 18.7% / 16.7% | +1.8 pts (-0.6 pts to +4.2 pts) | +0.5 pts (-2.8 pts to +3.7 pts) |

Clear differences: buys a lot against buys little, average miss (-2.4 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 522 | 0.13 (0.05 to 0.21) | 0.52 (0.46 to 0.58) | +1.5 pts (-0.1 pts to +3.2 pts) | +22.5 pts (+19.4 pts to +25.8 pts) |
| `full` | 522 | 0.20 (0.12 to 0.27) | 0.52 (0.46 to 0.58) | +1.2 pts (-0.8 pts to +3.4 pts) | +22.5 pts (+19.4 pts to +25.8 pts) |
| `raw_stats` | 181 | 0.24 (0.10 to 0.38) | 0.46 (0.33 to 0.58) | +0.8 pts (-3.2 pts to +4.2 pts) | +22.1 pts (+14.9 pts to +28.9 pts) |
| `raw_xml` | 180 | 0.13 (0.00 to 0.26) | 0.46 (0.33 to 0.58) | -0.1 pts (-3.8 pts to +3.2 pts) | +22.0 pts (+14.9 pts to +29.0 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.20), and for truly atypical orders it changes by +1.2 pts, less than the +22.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 557 | 0.66 (0.61 to 0.72) | 0.150 (0.116 to 0.187) | 3.9% (-0.7% to 7.6%) | 0.11 (0.09 to 0.12) | 0.53 (0.45 to 0.60) |
| `product_only` | 557 | 0.70 (0.65 to 0.75) | 0.133 (0.103 to 0.167) | 14.7% (6.4% to 22.9%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| `raw` | 557 | 0.66 (0.61 to 0.71) | 0.149 (0.117 to 0.185) | 4.9% (-3.3% to 13.6%) | 0.09 (0.08 to 0.11) | 0.64 (0.58 to 0.68) |
| `full` | 557 | 0.72 (0.67 to 0.77) | 0.133 (0.106 to 0.164) | 14.8% (3.5% to 23.8%) | 0.07 (0.06 to 0.08) | 0.75 (0.71 to 0.78) |
| `raw_stats` | 195 | 0.73 (0.65 to 0.81) | 0.139 (0.093 to 0.198) | 8.8% (-6.4% to 19.7%) | 0.09 (0.07 to 0.11) | 0.72 (0.65 to 0.77) |
| `raw_xml` | 194 | 0.71 (0.63 to 0.80) | 0.139 (0.090 to 0.192) | 9.1% (-4.5% to 20.4%) | 0.09 (0.07 to 0.11) | 0.69 (0.61 to 0.76) |
| store-wide rate | 557 | 0.50 | 0.156 (0.118 to 0.198) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 557 | 0.66 (0.61 to 0.70) | 0.137 (0.106 to 0.171) | 12.5% (4.1% to 20.5%) | 0.09 (0.08 to 0.10) | 0.49 (0.40 to 0.58) |
| product's own rate | 557 | 0.67 (0.62 to 0.73) | 0.134 (0.105 to 0.167) | 14.3% (5.4% to 22.6%) | 0.07 (0.06 to 0.08) | 0.57 (0.48 to 0.65) |
| product's rate, steadied | 557 | 0.70 (0.65 to 0.75) | 0.133 (0.104 to 0.167) | 14.7% (5.8% to 23.0%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| customer's own rate | 557 | 0.62 (0.56 to 0.67) | 0.156 (0.121 to 0.194) | 0.5% (-6.4% to 7.0%) | 0.11 (0.10 to 0.13) | 0.33 (0.25 to 0.40) |
| regression, ledger only | 557 | 0.72 (0.67 to 0.76) | 0.136 (0.107 to 0.169) | 13.1% (1.9% to 22.5%) | 0.08 (0.07 to 0.09) | 0.71 (0.66 to 0.75) |
| regression, ledger and track record | 557 | 0.72 (0.67 to 0.77) | 0.133 (0.105 to 0.164) | 15.1% (3.5% to 25.2%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.77) |
| true odds (ceiling) | 557 | 0.80 (0.76 to 0.85) | 0.112 (0.089 to 0.141) | 28.3% (16.3% to 38.9%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 557 | 0.66 | 0.66 | +0.00 (-0.02 to +0.02) | +0.02 (-0.01 to +0.04) | 0.11 | 0.14 |
| `product_only` | 557 | 0.70 | 0.69 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 557 | 0.66 | 0.67 | -0.01 (-0.03 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 557 | 0.72 | 0.71 | +0.01 (-0.01 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 559 | 0 | 341 | 171 / 251 ms (n=544) | 422 |
| `product_only` | 900 | 559 | 0 | 341 | 171 / 257 ms (n=544) | 871 |
| `raw` | 900 | 559 | 0 | 341 | 209 / 491 ms (n=556) | 3,020 |
| `full` | 900 | 557 | 0 | 343 | 226 / 482 ms (n=554) | 3,626 |
| `raw_stats` | 300 | 195 | 0 | 105 | 221 / 484 ms (n=192) | 3,275 |
| `raw_xml` | 300 | 194 | 0 | 106 | 233 / 516 ms (n=191) | 4,199 |
| `persona` | 300 | 194 | 0 | 106 | 248 / 569 ms (n=192) | 4,069 |

- Requests sent, retries included: 2773. Input tokens in all: 6,604,722.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
