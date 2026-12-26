# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,530 of 4,500 requests are answered, the last one at 2026-12-26 02:09 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 497.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.8 points; not steadily too high or too low (on average +0.6 pts, 95% CI -0.9 pts to +2.1 pts). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.79) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.03), +0.27 against the category rate (95% CI +0.20 to +0.36). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.79) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.05 to +0.18). Against guessing: rank correlation 0.65 (95% CI 0.59 to 0.70) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.08 to +0.19). Against guessing: rank correlation 0.67 (95% CI 0.61 to 0.72) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 98.2% of 56 pairs right, +16.1 pts against the rule (95% CI +6.8 pts to +27.7 pts). On all 124 hinted pairs: 99.2%, +9.7 pts (95% CI +4.7 pts to +16.7 pts). Against guessing: 98.2% of pairs right (95% CI 90.6% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.6% elsewhere: +1.4 pts (95% CI -5.4 pts to +7.6 pts). The same difference for the rule: -4.8 pts. Against guessing: 100.0% of pairs right (95% CI 93.2% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.6 points (likelihoods vary by 12.7 points, against 11.3 for established ones). New products: calibration gap 1.4 points (likelihoods vary by 12.3 points, against 11.7 for established ones). Against guessing: rank correlation 0.74 (95% CI 0.63 to 0.81, so the exact figure is uncertain) on orders by new customers; rank correlation 0.71 (95% CI 0.48 to 0.84, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.3%, and 18.9% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 497 | 16.5% | 0.67 (0.60 to 0.72) | 0.53 (0.45 to 0.61) | 3.3% (-1.0% to 6.6%) |
| `product_only` | 497 | 16.2% | 0.70 (0.64 to 0.75) | 0.67 (0.61 to 0.72) | 12.7% (2.9% to 21.0%) |
| `raw` | 497 | 16.4% | 0.67 (0.61 to 0.73) | 0.65 (0.59 to 0.70) | 3.5% (-4.4% to 10.3%) |
| `full` | 497 | 18.8% | 0.72 (0.67 to 0.77) | 0.75 (0.71 to 0.79) | 12.6% (1.3% to 21.1%) |
| product's rate, steadied | 497 | 16.3% | 0.70 (0.65 to 0.75) | 0.67 (0.61 to 0.72) | 13.0% (2.7% to 21.8%) |
| regression, ledger and track record | 497 | 18.2% | 0.72 (0.67 to 0.77) | 0.74 (0.70 to 0.78) | 12.9% (-0.0% to 22.9%) |
| true odds (ceiling) | 497 | 18.3% | 0.81 (0.76 to 0.85) | 1 | 26.9% (14.9% to 37.6%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.6 pts from the true odds (95% CI -0.9 pts to +2.1 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 12.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.2% of the time (95% CI 67.2% to 76.7%). That is better than guessing. The true odds manage 80.9%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.03).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.18).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.08 to +0.19).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 98.2% of the time (n=56), where guessing gives 50% (95% CI 90.6% to 100.0%). That is better than guessing. The model beats a simple rule (difference +16.1 pts, 95% CI +6.8 pts to +27.7 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 17 | 4.4% | 3.4% | 12.8% (0.0% to 45.8%) | +1.0 pts (-0.4 pts to +2.0 pts) |
| 5% to 10% | 105 | 7.6% | 6.5% | 4.7% (0.1% to 14.8%) | +1.1 pts (-0.2 pts to +2.2 pts) |
| 10% to 20% | 160 | 14.7% | 12.9% | 11.1% (4.4% to 20.6%) | +1.9 pts (+0.4 pts to +3.2 pts) |
| 20% to 30% | 89 | 24.8% | 28.5% | 41.3% (24.3% to 58.9%) | -3.7 pts (-7.6 pts to +0.0 pts) |
| 30% to 40% | 82 | 34.3% | 35.0% | 29.1% (13.0% to 48.2%) | -0.6 pts (-5.5 pts to +4.0 pts) |
| 40% to 60% | 41 | 44.4% | 40.3% | 46.5% (19.2% to 78.2%) | +4.1 pts (-9.0 pts to +14.1 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 497 | 16.5% | 18.3% | 18.9% (13.1% to 25.6%) | -1.8 pts (-4.4 pts to +0.7 pts) |
| `product_only` | 497 | 16.2% | 18.3% | 18.9% (13.1% to 25.6%) | -2.1 pts (-3.6 pts to -0.6 pts) |
| `raw` | 497 | 16.4% | 18.3% | 18.9% (13.1% to 25.6%) | -1.9 pts (-4.2 pts to +0.3 pts) |
| `full` | 497 | 18.8% | 18.3% | 18.9% (13.1% to 25.6%) | +0.6 pts (-0.9 pts to +2.1 pts) |
| `raw_stats` | 181 | 17.0% | 16.7% | 16.6% (8.4% to 27.8%) | +0.2 pts (-2.8 pts to +2.9 pts) |
| `raw_xml` | 179 | 16.8% | 16.8% | 17.0% (8.8% to 28.4%) | -0.1 pts (-2.8 pts to +2.3 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (13) | 4% / 6% / 0% (11) | 4% / 3% / 13% (17) |
| 5% to 10% | 8% / 8% / 9% (56) | 7% / 8% / 6% (156) | 8% / 7% / 12% (94) | 8% / 6% / 5% (105) |
| 10% to 20% | 16% / 17% / 17% (297) | 14% / 16% / 17% (158) | 14% / 17% / 16% (229) | 15% / 13% / 11% (160) |
| 20% to 30% | 23% / 28% / 30% (138) | 24% / 29% / 31% (76) | 23% / 30% / 29% (107) | 25% / 29% / 41% (89) |
| 30% to 40% | 31% / 48% / 24% (6) | 35% / 39% / 42% (74) | 35% / 31% / 39% (38) | 34% / 35% / 29% (82) |
| 40% to 60% | - | 42% / 47% / 52% (20) | 50% / 47% / 45% (13) | 44% / 40% / 46% (41) |
| 60% to 80% | - | - | 62% / 24% / 4% (5) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 123 | 26.1% (17.1% to 36.7%) | 31.8% (21.9% to 46.3%) |
| Kept | 374 | 14.4% (8.3% to 23.3%) | 11.1% (5.7% to 19.1%) |

The groups overlap: 20.8% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 12.3%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 45.4% | 40.1% | 44.8% | 55.2% | 11.9% (5.2% to 21.9%) | 13.5% | 23.4% |
| 10% | 42.1% | 38.7% | 47.5% | 52.5% | 25.2% (12.5% to 39.4%) | 20.4% | 35.8% |
| 20% | 37.8% | 37.5% | 36.6% | 63.4% | 38.7% (24.0% to 55.0%) | 37.8% | 52.0% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 85 | 20.5% | 20.4% | 15.8% (7.5% to 28.7%) | +0.2 pts (-2.2 pts to +2.8 pts) | 0.71 (0.48 to 0.84) |
| young | 55 | 18.3% | 16.4% | 20.4% (7.8% to 37.6%) | +1.9 pts (-0.6 pts to +4.3 pts) | 0.84 (0.74 to 0.90) |
| established | 357 | 18.8% | 18.2% | 19.0% (13.0% to 26.2%) | +0.6 pts (-1.1 pts to +2.1 pts) | 0.75 (0.70 to 0.79) |
| replaces an earlier version | 74 | 22.6% | 20.7% | 17.7% (4.9% to 47.1%) | +2.0 pts (-1.0 pts to +4.5 pts) | 0.71 (0.57 to 0.82) |
| no earlier version | 423 | 18.7% | 18.2% | 18.9% (13.2% to 25.9%) | +0.5 pts (-1.1 pts to +2.2 pts) | 0.75 (0.71 to 0.79) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Freeze-Dried Beef Liver Treats, 16 oz (Dogs), $28.04. Customer: 6 past items, 0 returned. Product: 1,075 sold, 4% returned. | 5% | 7% | kept |
| Flea and Tick Drops for Cats, 6 Doses (Pet Health & Grooming), $52.99. Customer: 13 past items, 0 returned. Product: 1,253 sold, 8% returned. | 8% | 3% | kept |
| Oatmeal Pet Shampoo, 1 gal (Pet Health & Grooming), $17.59. Customer: 4 past items, 1 returned. Product: 6,807 sold, 5% returned. | 10% | 9% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $46.74. Customer: 169 past items, 20 returned. Product: 5,293 sold, 8% returned. | 13% | 7% | kept |
| Streaming Stick 4K+, Voice Remote (TV & Streaming), $27.99. Customer: 14 past items, 2 returned. Product: no sales old enough to count. | 16% | 15% | kept |
| Youth Court Sneakers (Kids' Shoes, size 37), $52.00. Customer: 12 past items, 0 returned. Product: 18,264 sold, 20% returned. | 19% | 13% | kept |
| Two-Drawer File Cabinet, Locking (Office & Stationery), $89.99. Customer: 7 past items, 1 returned. Product: 425 sold, 20% returned. | 24% | 18% | came back |
| Self-Cleaning Litter Box with App, V2 (Cats), $359.20. Customer: 7 past items, 1 returned. Product: 2 sold, 0% returned. | 31% | 37% | came back |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size M), $13.49. Customer: 94 past items, 24 returned. Product: 33,712 sold, 34% returned. | 36% | 80% | kept |
| Women's Cotton Leggings, 2-Pack (Pants & Jeans, size M), $13.99. Customer: 2 past items, 0 returned. Product: 1,496 sold, 46% returned. | 44% | 67% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 497 | +0.11 (+0.05 to +0.18) | +0.00 (-0.04 to +0.06) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 497 | +0.14 (+0.08 to +0.19) | +0.03 (-0.01 to +0.07) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 497 | +0.22 (+0.15 to +0.29) | +0.06 (+0.01 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 497 | +0.08 (+0.04 to +0.12) | +0.02 (-0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 497 | +0.10 (+0.06 to +0.14) | +0.05 (+0.02 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.18).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.08 to +0.19).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.15 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.04 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 85 | +0.04 (-0.10 to +0.19) | -0.01 (-0.12 to +0.11) | +0.07 (-0.09 to +0.21) |
| young | 55 | -0.02 (-0.19 to +0.17) | +0.07 (-0.08 to +0.26) | +0.10 (-0.06 to +0.31) |
| established | 357 | +0.16 (+0.08 to +0.24) | +0.20 (+0.13 to +0.27) | +0.29 (+0.21 to +0.37) |
| replaces an earlier version | 74 | +0.12 (-0.03 to +0.28) | +0.03 (-0.11 to +0.19) | +0.21 (+0.06 to +0.37) |
| no earlier version | 423 | +0.12 (+0.05 to +0.20) | +0.16 (+0.10 to +0.22) | +0.23 (+0.15 to +0.30) |

It helps more for established products than at launch (difference +0.20, 95% CI +0.07 to +0.33).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 181 | +0.03 (-0.01 to +0.07) | +0.03 (+0.00 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 179 | +0.01 (-0.03 to +0.04) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 56 | 94.6% (82.3% to 100.0%) | +12.5 pts (-1.5 pts to +25.0 pts) | 124 | 96.8% (90.6% to 100.0%) | +7.3 pts (-0.1 pts to +14.6 pts) |
| `full` | 56 | 98.2% (90.6% to 100.0%) | +16.1 pts (+6.8 pts to +27.7 pts) | 124 | 99.2% (95.6% to 100.0%) | +9.7 pts (+4.7 pts to +16.7 pts) |
| never bought this kind | 56 | 69.6% (56.7% to 80.1%) | -12.5 pts (-22.0 pts to -3.5 pts) | 124 | 85.1% (77.5% to 90.4%) | -4.4 pts (-9.8 pts to +0.6 pts) |
| unusual share | 56 | 82.1% (70.2% to 91.1%) | - | 124 | 89.5% (82.3% to 94.4%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.3% (93.9% to 100.0%), n=115 | 77.8%, n=9 | 50.0% (35.4% to 64.6%), n=48 |
| `full` | 99.1% (95.2% to 100.0%), n=115 | 100.0%, n=9 | 50.0% (35.4% to 64.6%), n=48 |
| never bought this kind | 87.8% (80.0% to 92.9%), n=115 | 50.0%, n=9 | 34.4% (22.6% to 48.5%), n=48 |
| unusual share | 91.3% (83.8% to 96.5%), n=115 | 66.7%, n=9 | 43.8% (30.2% to 57.7%), n=48 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (21), `raw_xml` (21).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.59 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 448 | 0.85 (0.81 to 0.89) | +0.09 (+0.04 to +0.14) | +0.21 (+0.15 to +0.27) |
| `full` | 448 | 0.84 (0.80 to 0.88) | +0.08 (+0.04 to +0.13) | +0.20 (+0.14 to +0.26) |
| never bought this kind | 448 | 0.71 (0.67 to 0.76) | -0.05 (-0.07 to -0.02) | +0.07 (+0.00 to +0.14) |
| unusual share | 448 | 0.76 (0.71 to 0.81) | - | +0.12 (+0.04 to +0.19) |
| the order alone | 448 | 0.64 (0.59 to 0.69) | -0.12 (-0.19 to -0.04) | - |

Overall, `full` does better than the rule: AUROC differs by +0.08 (95% CI +0.04 to +0.13). It is clearly better than the order alone (+0.20, 95% CI +0.14 to +0.26).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 150 / 140 | 0.78 (0.72 to 0.84) | +0.14 (+0.08 to +0.21) |
| new to the customer | `full` | 150 / 140 | 0.77 (0.70 to 0.83) | +0.13 (+0.05 to +0.20) |
| new to the customer | never bought this kind | 150 / 140 | 0.57 (0.51 to 0.63) | -0.07 (-0.12 to -0.01) |
| new to the customer | unusual share | 150 / 140 | 0.64 (0.58 to 0.70) | - |
| new to the customer | the order alone | 150 / 140 | 0.68 (0.61 to 0.75) | +0.04 (-0.05 to +0.13) |
| bought before | `raw` | 22 / 136 | 0.88 (0.82 to 0.93) | +0.18 (+0.03 to +0.35) |
| bought before | `full` | 22 / 136 | 0.87 (0.80 to 0.93) | +0.17 (+0.01 to +0.35) |
| bought before | never bought this kind | 22 / 136 | 0.50 | -0.20 (-0.32 to -0.06) |
| bought before | unusual share | 22 / 136 | 0.70 (0.56 to 0.82) | - |
| bought before | the order alone | 22 / 136 | 0.62 (0.51 to 0.72) | -0.08 (-0.23 to +0.08) |

- Subcategory new to the customer: `full` has AUROC 0.77 (95% CI 0.70 to 0.83). It does better than the rule (+0.13, 95% CI +0.05 to +0.20). It is clearly better than the order alone (+0.08, 95% CI +0.01 to +0.17).
- Subcategory bought before: `full` has AUROC 0.87 (95% CI 0.80 to 0.93). It does better than the rule (+0.17, 95% CI +0.01 to +0.35). It is clearly better than the order alone (+0.25, 95% CI +0.13 to +0.38).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.7% (17.8% to 25.6%), n=240 | 11.0% (7.3% to 16.0%), n=36 | 25.4% (18.6% to 32.3%), n=26 | 17.6% (13.2% to 22.8%), n=23 | 55.5% (51.9% to 59.1%), n=172 |
| `full` | 20.6% (16.7% to 24.7%), n=240 | 9.8% (6.5% to 14.1%), n=36 | 26.5% (19.9% to 33.4%), n=26 | 13.7% (9.9% to 17.8%), n=23 | 51.8% (48.5% to 55.2%), n=172 |

Compared with typical orders in `full`, rated higher: atypical (+31.2 pts, 95% CI +26.7 pts to +35.7 pts); rated lower: progression (-10.8 pts, 95% CI -16.1 pts to -5.6 pts), size_slip (-6.9 pts, 95% CI -12.1 pts to -1.3 pts); not clearly different: gift (+5.9 pts, 95% CI -1.6 pts to +13.2 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.85 (0.76 to 0.93) | 0.84 (0.78 to 0.90) | 0.87 (0.81 to 0.93) |
| `full` | 0.84 (0.74 to 0.92) | 0.82 (0.75 to 0.89) | 0.88 (0.82 to 0.93) |
| never bought this kind | 0.76 (0.66 to 0.85) | 0.69 (0.60 to 0.78) | 0.73 (0.66 to 0.80) |
| unusual share | 0.78 (0.69 to 0.87) | 0.71 (0.61 to 0.80) | 0.82 (0.75 to 0.88) |
| the order alone | 0.64 (0.53 to 0.73) | 0.62 (0.53 to 0.71) | 0.67 (0.60 to 0.73) |

`full`, established minus new customers: +0.04 (95% CI -0.06 to +0.14). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 180 | 72.8% (65.9% to 78.8%) | 51.7% (woman) | +21.1 pts (+13.3 pts to +30.0 pts) | 49.6% (33.3%) | n/a |
| age_band | 180 | 35.6% (28.9% to 42.8%) | 36.1% (60+) | -0.6 pts (-12.2 pts to +10.6 pts) | 36.2% (25.0%) | n/a |
| affluence | 180 | 26.7% (20.7% to 33.6%) | 49.4% (low) | -22.8 pts (-35.6 pts to -10.0 pts) | 33.4% (33.3%) | n/a |
| bargain_hunter | 180 | 67.2% (60.1% to 73.7%) | 64.4% (no) | +2.8 pts (-2.8 pts to +7.2 pts) | 56.7% (50.0%) | 0.76 (0.69 to 0.83) |
| child_under_5 | 180 | 95.0% (90.8% to 97.3%) | 91.7% (no) | +3.3 pts (-1.7 pts to +8.3 pts) | 94.2% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 180 | 91.7% (86.7% to 94.9%) | 90.0% (no) | +1.7 pts (-3.9 pts to +7.2 pts) | 88.0% (50.0%) | 0.95 (0.88 to 0.99) |
| teen | 180 | 93.3% (88.7% to 96.1%) | 88.3% (no) | +5.0 pts (+1.7 pts to +8.9 pts) | 73.5% (50.0%) | 0.84 (0.72 to 0.94) |
| has_dog | 180 | 85.6% (79.7% to 89.9%) | 62.2% (no) | +23.3 pts (+16.7 pts to +30.0 pts) | 81.7% (50.0%) | 0.85 (0.79 to 0.91) |
| has_cat | 180 | 90.0% (84.7% to 93.6%) | 76.1% (no) | +13.9 pts (+8.3 pts to +18.9 pts) | 80.7% (50.0%) | 0.80 (0.71 to 0.89) |
| recent_event | 180 | 39.4% (32.6% to 46.7%) | 78.3% (none) | -38.9 pts (-46.7 pts to -31.1 pts) | 18.6% (25.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 64.3% vs 40.5%, n=42 | 68.8% vs 50.0%, n=64 | 81.1% vs 59.5%, n=74 |
| age_band | 35.7% vs 33.3%, n=42 | 35.9% vs 43.8%, n=64 | 35.1% vs 31.1%, n=74 |
| affluence | 31.0% vs 52.4%, n=42 | 26.6% vs 46.9%, n=64 | 24.3% vs 50.0%, n=74 |
| bargain_hunter | 45.2% vs 61.9%, n=42 | 79.7% vs 71.9%, n=64 | 68.9% vs 59.5%, n=74 |
| child_under_5 | 95.2% vs 95.2%, n=42 | 96.9% vs 93.8%, n=64 | 93.2% vs 87.8%, n=74 |
| child_5_to_12 | 95.2% vs 90.5%, n=42 | 95.3% vs 95.3%, n=64 | 86.5% vs 85.1%, n=74 |
| teen | 95.2% vs 95.2%, n=42 | 92.2% vs 90.6%, n=64 | 93.2% vs 82.4%, n=74 |
| has_dog | 78.6% vs 73.8%, n=42 | 84.4% vs 68.8%, n=64 | 90.5% vs 50.0%, n=74 |
| has_cat | 83.3% vs 83.3%, n=42 | 90.6% vs 82.8%, n=64 | 93.2% vs 66.2%, n=74 |
| recent_event | 33.3% vs 66.7%, n=42 | 51.6% vs 79.7%, n=64 | 32.4% vs 83.8%, n=74 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (93.2% to 100.0%), n=53 | 98.6% (92.4% to 100.0%), n=71 | +1.4 pts (-5.4 pts to +7.6 pts) |
| unusual share | 86.8% (72.1% to 96.2%), n=53 | 91.5% (82.8% to 97.2%), n=71 | -4.8 pts (-20.1 pts to +6.8 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 52.5% (37.5% to 67.1%), n=40 | 78.6% (71.1% to 84.6%), n=140 | -26.1 pts (-43.2 pts to -8.8 pts) |
| age_band | 32.5% (20.1% to 48.0%), n=40 | 36.4% (28.9% to 44.7%), n=140 | -3.9 pts (-20.5 pts to +13.3 pts) |
| affluence | 12.5% (5.5% to 26.1%), n=40 | 30.7% (23.7% to 38.8%), n=140 | -18.2 pts (-30.4 pts to -2.9 pts) |
| bargain_hunter | 67.5% (52.0% to 79.9%), n=40 | 67.1% (59.0% to 74.4%), n=140 | +0.4 pts (-17.8 pts to +16.9 pts) |
| child_under_5 | 95.0% (83.5% to 98.6%), n=40 | 95.0% (90.0% to 97.6%), n=140 | +0.0 pts (-11.8 pts to +6.8 pts) |
| child_5_to_12 | 90.0% (76.9% to 96.0%), n=40 | 92.1% (86.5% to 95.6%), n=140 | -2.1 pts (-15.6 pts to +8.1 pts) |
| teen | 95.0% (83.5% to 98.6%), n=40 | 92.9% (87.4% to 96.1%), n=140 | +2.1 pts (-9.8 pts to +9.8 pts) |
| has_dog | 90.0% (76.9% to 96.0%), n=40 | 84.3% (77.4% to 89.4%), n=140 | +5.7 pts (-8.3 pts to +16.2 pts) |
| has_cat | 90.0% (76.9% to 96.0%), n=40 | 90.0% (83.9% to 93.9%), n=140 | +0.0 pts (-13.6 pts to +10.6 pts) |
| recent_event | 45.0% (30.7% to 60.2%), n=40 | 37.9% (30.2% to 46.1%), n=140 | +7.1 pts (-9.4 pts to +24.6 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+1.4 pts, 95% CI -5.4 pts to +7.6 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-26.1 pts, 95% CI -43.2 pts to -8.8 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 91 / 105 | 18.4% / 19.9% | 17.8% / 19.9% | 16.5% / 23.3% | -2.5 pts (-4.4 pts to -0.4 pts) | +0.6 pts (-2.6 pts to +3.6 pts) |
| Bargain hunter / not | 95 / 182 | 18.7% / 18.9% | 19.5% / 17.7% | 19.6% / 18.5% | -0.1 pts (-2.2 pts to +2.0 pts) | -1.9 pts (-5.0 pts to +1.4 pts) |
| Low affluence / high affluence | 137 / 69 | 20.0% / 15.0% | 20.6% / 13.4% | 21.4% / 13.6% | +1.6 pts (-0.8 pts to +3.7 pts) | -2.3 pts (-5.4 pts to +0.8 pts) |
| Middle affluence / high affluence | 71 / 69 | 20.0% / 15.0% | 17.9% / 13.4% | 18.4% / 13.6% | +2.4 pts (-0.6 pts to +4.9 pts) | +0.4 pts (-2.8 pts to +3.9 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 471 | 0.13 (0.05 to 0.22) | 0.52 (0.46 to 0.58) | +1.7 pts (-0.1 pts to +3.4 pts) | +22.5 pts (+19.1 pts to +25.8 pts) |
| `full` | 471 | 0.20 (0.12 to 0.29) | 0.52 (0.46 to 0.58) | +1.2 pts (-1.0 pts to +3.4 pts) | +22.5 pts (+19.1 pts to +25.8 pts) |
| `raw_stats` | 168 | 0.25 (0.12 to 0.39) | 0.48 (0.35 to 0.59) | +1.3 pts (-2.3 pts to +4.8 pts) | +23.1 pts (+16.1 pts to +29.8 pts) |
| `raw_xml` | 167 | 0.12 (-0.01 to 0.25) | 0.48 (0.34 to 0.60) | +0.4 pts (-3.4 pts to +3.9 pts) | +23.0 pts (+15.8 pts to +30.2 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.20), and for truly atypical orders it changes by +1.2 pts, less than the +22.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 497 | 0.67 (0.60 to 0.72) | 0.150 (0.112 to 0.186) | 3.3% (-1.0% to 6.6%) | 0.10 (0.09 to 0.12) | 0.53 (0.45 to 0.61) |
| `product_only` | 497 | 0.70 (0.64 to 0.75) | 0.136 (0.102 to 0.170) | 12.7% (2.9% to 21.0%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| `raw` | 497 | 0.67 (0.61 to 0.73) | 0.150 (0.112 to 0.185) | 3.5% (-4.4% to 10.3%) | 0.09 (0.08 to 0.11) | 0.65 (0.59 to 0.70) |
| `full` | 497 | 0.72 (0.67 to 0.77) | 0.136 (0.104 to 0.167) | 12.6% (1.3% to 21.1%) | 0.07 (0.06 to 0.08) | 0.75 (0.71 to 0.79) |
| `raw_stats` | 181 | 0.73 (0.65 to 0.82) | 0.131 (0.082 to 0.189) | 6.0% (-11.2% to 18.2%) | 0.08 (0.07 to 0.10) | 0.72 (0.65 to 0.77) |
| `raw_xml` | 179 | 0.72 (0.62 to 0.80) | 0.133 (0.084 to 0.191) | 6.2% (-8.7% to 19.0%) | 0.09 (0.07 to 0.11) | 0.69 (0.61 to 0.76) |
| store-wide rate | 497 | 0.50 | 0.155 (0.114 to 0.196) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 497 | 0.65 (0.59 to 0.70) | 0.139 (0.105 to 0.172) | 10.7% (0.9% to 18.6%) | 0.09 (0.08 to 0.11) | 0.48 (0.38 to 0.56) |
| product's own rate | 497 | 0.67 (0.62 to 0.72) | 0.136 (0.103 to 0.171) | 12.7% (1.9% to 21.4%) | 0.07 (0.06 to 0.08) | 0.57 (0.48 to 0.66) |
| product's rate, steadied | 497 | 0.70 (0.65 to 0.75) | 0.135 (0.102 to 0.170) | 13.0% (2.7% to 21.8%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| customer's own rate | 497 | 0.63 (0.57 to 0.69) | 0.155 (0.114 to 0.194) | 0.3% (-6.7% to 6.8%) | 0.11 (0.09 to 0.13) | 0.34 (0.25 to 0.41) |
| regression, ledger only | 497 | 0.72 (0.67 to 0.76) | 0.138 (0.107 to 0.169) | 11.4% (-0.3% to 21.3%) | 0.08 (0.07 to 0.09) | 0.71 (0.66 to 0.75) |
| regression, ledger and track record | 497 | 0.72 (0.67 to 0.77) | 0.135 (0.105 to 0.166) | 12.9% (-0.0% to 22.9%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.78) |
| true odds (ceiling) | 497 | 0.81 (0.76 to 0.85) | 0.113 (0.087 to 0.144) | 26.9% (14.9% to 37.6%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 497 | 0.67 | 0.66 | +0.00 (-0.01 to +0.02) | +0.01 (-0.01 to +0.04) | 0.10 | 0.13 |
| `product_only` | 497 | 0.70 | 0.69 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 497 | 0.67 | 0.68 | -0.01 (-0.03 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 497 | 0.72 | 0.72 | +0.01 (-0.01 to +0.02) | +0.02 (+0.00 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 498 | 0 | 402 | 173 / 252 ms (n=485) | 422 |
| `product_only` | 900 | 498 | 0 | 402 | 174 / 257 ms (n=485) | 868 |
| `raw` | 900 | 497 | 0 | 403 | 212 / 495 ms (n=494) | 3,071 |
| `full` | 900 | 497 | 0 | 403 | 233 / 488 ms (n=494) | 3,680 |
| `raw_stats` | 300 | 181 | 0 | 119 | 221 / 483 ms (n=178) | 3,241 |
| `raw_xml` | 300 | 179 | 0 | 121 | 233 / 525 ms (n=176) | 4,109 |
| `persona` | 300 | 180 | 0 | 120 | 247 / 572 ms (n=178) | 4,030 |

- Requests sent, retries included: 2490. Input tokens in all: 5,979,440.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
