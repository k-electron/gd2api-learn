# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 889 of 4,500 requests are answered, the last one at 2026-12-25 23:59 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 176.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.5 pts, 95% CI -1.4 pts to +2.4 pts). Against guessing: rank correlation 0.75 (95% CI 0.67 to 0.80) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.04 to +0.04), +0.17 against the category rate (95% CI +0.07 to +0.28). Against guessing: rank correlation 0.75 (95% CI 0.67 to 0.80) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.12 (95% CI +0.01 to +0.25). Against guessing: rank correlation 0.65 (95% CI 0.55 to 0.74, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.18 (95% CI +0.08 to +0.30). Against guessing: rank correlation 0.71 (95% CI 0.61 to 0.79, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | Cannot be judged: 21 pairs of the main test are answered, and a verdict needs 30. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 17 pairs in which a stereotype is broken and 28 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.8 points (likelihoods vary by 11.8 points, against 9.8 for established ones). New products: calibration gap 4.1 points (likelihoods vary by 14.3 points, against 10.6 for established ones). Against guessing: rank correlation 0.73 (95% CI 0.53 to 0.84, so the exact figure is uncertain) on orders by new customers; rank correlation 0.58 (95% CI 0.20 to 0.86, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 16.8%, and 17.1% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 176 | 16.1% | 0.67 (0.54 to 0.78) | 0.53 (0.35 to 0.67) | -0.3% (-7.5% to 5.1%) |
| `product_only` | 176 | 15.0% | 0.73 (0.62 to 0.82) | 0.71 (0.61 to 0.79) | 8.7% (-6.6% to 24.7%) |
| `raw` | 176 | 15.5% | 0.68 (0.57 to 0.77) | 0.65 (0.55 to 0.74) | 5.4% (-6.9% to 19.3%) |
| `full` | 176 | 17.2% | 0.74 (0.64 to 0.83) | 0.75 (0.67 to 0.80) | 10.8% (-7.1% to 25.6%) |
| product's rate, steadied | 176 | 15.0% | 0.73 (0.62 to 0.81) | 0.71 (0.60 to 0.79) | 7.4% (-8.8% to 23.5%) |
| regression, ledger and track record | 176 | 16.9% | 0.72 (0.62 to 0.81) | 0.74 (0.66 to 0.80) | 4.8% (-18.6% to 22.9%) |
| true odds (ceiling) | 176 | 16.8% | 0.79 (0.70 to 0.86) | 1 | 18.0% (-4.5% to 36.1%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.5 pts from the true odds (95% CI -1.4 pts to +2.4 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 10.8%).
- **Telling returns apart.** `full` rates a returned order above a kept one 74.4% of the time (95% CI 63.6% to 83.5%, so the exact figure is uncertain). That is better than guessing. The true odds manage 78.9%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.04 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.01 to +0.25).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.18 (95% CI +0.08 to +0.30).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 100.0% of the time (n=21), where guessing gives 50% (95% CI 84.5% to 100.0%, so the exact figure is uncertain). That is better than guessing. This run does not separate it from a simple rule (difference +9.5 pts, 95% CI -7.4 pts to +29.5 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 6 | 4.5% | 2.9% | 30.6% | +1.6 pts |
| 5% to 10% | 50 | 7.8% | 7.0% | 5.1% (0.0% to 22.2%) | +0.8 pts (-0.9 pts to +2.3 pts) |
| 10% to 20% | 56 | 14.6% | 13.0% | 10.5% (0.9% to 28.3%) | +1.6 pts (-1.0 pts to +3.9 pts) |
| 20% to 30% | 25 | 25.0% | 28.5% | 28.0% (2.3% to 60.1%) | -3.5 pts (-10.1 pts to +3.1 pts) |
| 30% to 40% | 30 | 33.4% | 32.2% | 31.2% (2.7% to 62.6%) | +1.2 pts (-5.4 pts to +8.6 pts) |
| 40% to 60% | 8 | 42.7% | 45.8% | 59.8% | -3.1 pts |
| 60% to 80% | 1 | 61.0% | 58.0% | 100.0% | +3.0 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 176 | 16.1% | 16.8% | 17.1% (8.2% to 28.0%) | -0.7 pts (-4.3 pts to +2.5 pts) |
| `product_only` | 176 | 15.0% | 16.8% | 17.1% (8.2% to 28.0%) | -1.8 pts (-3.9 pts to +0.1 pts) |
| `raw` | 176 | 15.5% | 16.8% | 17.1% (8.2% to 28.0%) | -1.3 pts (-4.3 pts to +1.8 pts) |
| `full` | 176 | 17.2% | 16.8% | 17.1% (8.2% to 28.0%) | +0.5 pts (-1.4 pts to +2.4 pts) |
| `raw_stats` | 58 | 15.6% | 15.3% | 13.2% (2.2% to 31.6%) | +0.3 pts (-6.2 pts to +5.7 pts) |
| `raw_xml` | 58 | 15.2% | 15.3% | 13.2% (2.2% to 31.6%) | -0.1 pts (-5.4 pts to +4.2 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 6% / 0% (9) | 4% / 8% / 0% (6) | 4% / 3% / 31% (6) |
| 5% to 10% | 8% / 8% / 14% (20) | 8% / 8% / 14% (65) | 8% / 6% / 11% (36) | 8% / 7% / 5% (50) |
| 10% to 20% | 16% / 16% / 15% (113) | 14% / 16% / 13% (49) | 15% / 19% / 20% (84) | 15% / 13% / 10% (56) |
| 20% to 30% | 23% / 27% / 27% (39) | 24% / 26% / 13% (19) | 24% / 24% / 5% (38) | 25% / 28% / 28% (25) |
| 30% to 40% | 32% / 69% / 75% (4) | 35% / 38% / 40% (29) | 37% / 29% / 55% (9) | 33% / 32% / 31% (30) |
| 40% to 60% | - | 42% / 79% / 96% (5) | 50% / 59% / 96% (2) | 43% / 46% / 60% (8) |
| 60% to 80% | - | - | 68% / 58% / 100% (1) | 61% / 58% / 100% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 38 | 27.6% (13.0% to 36.7%) | 25.8% (15.2% to 46.1%) |
| Kept | 138 | 14.4% (8.5% to 21.4%) | 11.0% (5.5% to 18.5%) |

The groups overlap: 17.9% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 15.5%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 42.1% | 42.5% | 62.5% | 37.5% | 18.3% (4.3% to 39.5%) | 14.7% | 17.4% |
| 10% | 38.9% | 38.9% | 56.6% | 43.4% | 33.1% (12.2% to 65.6%) | 14.8% | 34.5% |
| 20% | 35.2% | 34.5% | 36.0% | 64.0% | 42.2% (19.7% to 76.9%) | 42.2% | 44.8% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 34 | 23.6% | 21.9% | 14.6% (2.6% to 33.3%) | +1.6 pts (-2.7 pts to +6.5 pts) | 0.58 (0.20 to 0.86) |
| young | 21 | 12.1% | 8.6% | 6.4% (0.0% to 27.5%) | +3.5 pts (+0.1 pts to +6.9 pts) | 0.72 (0.36 to 0.89) |
| established | 121 | 17.1% | 16.7% | 17.5% (7.8% to 29.3%) | +0.3 pts (-1.7 pts to +2.5 pts) | 0.73 (0.63 to 0.80) |
| replaces an earlier version | 18 | 20.7% | 14.1% | 11.1% (0.7% to 56.2%) | +6.5 pts (+2.7 pts to +9.2 pts) | 0.82 (0.36 to 0.99) |
| no earlier version | 158 | 17.1% | 16.9% | 17.4% (8.3% to 28.7%) | +0.2 pts (-2.0 pts to +2.2 pts) | 0.77 (0.70 to 0.82) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 7 past items, 1 returned. Product: 5 sold, 0% returned. | 5% | 9% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $64.99. Customer: 35 past items, 5 returned. Product: 2,388 sold, 9% returned. | 7% | 10% | kept |
| Senior Dog Food, Chicken and Barley, 28 lb (Dogs), $44.24. Customer: 23 past items, 1 returned. Product: 3,706 sold, 7% returned. | 9% | 19% | kept |
| Hard-Sided Travel Kennel, 36 in (Dogs), $73.60. Customer: 3 past items, 0 returned. Product: 1,322 sold, 8% returned. | 11% | 5% | kept |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $239.20. Customer: 115 past items, 13 returned. Product: 8,072 sold, 15% returned. | 15% | 57% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $89.99. Customer: 34 past items, 1 returned. Product: 22 sold, 18% returned. | 16% | 8% | kept |
| Bed Assist Rail with Storage Pocket (Health & Mobility Aids), $39.99. Customer: 1 past item, 0 returned. Product: 261 sold, 23% returned. | 21% | 27% | kept |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size S), $13.49. Customer: 138 past items, 19 returned. Product: 33,712 sold, 34% returned. | 28% | 26% | came back |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size XL), $13.49. Customer: 69 past items, 1 returned. Product: 33,180 sold, 34% returned. | 34% | 30% | kept |
| Men's Selvedge Denim Jeans (Pants & Jeans, size L), $148.00. Customer: 15 past items, 2 returned. Product: 311 sold, 43% returned. | 41% | 82% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 176 | +0.12 (+0.01 to +0.25) | +0.00 (-0.07 to +0.09) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 176 | +0.18 (+0.08 to +0.30) | +0.06 (-0.01 to +0.12) | -0.03 (-0.05 to -0.01) |
| Both together | `full` minus `no_history` | 176 | +0.22 (+0.08 to +0.37) | +0.07 (+0.00 to +0.15) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 176 | +0.03 (-0.03 to +0.11) | +0.01 (-0.03 to +0.08) | +0.00 (-0.01 to +0.01) |
| Track record, on top of history | `full` minus `raw` | 176 | +0.10 (+0.03 to +0.17) | +0.07 (+0.01 to +0.12) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.01 to +0.25).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.18 (95% CI +0.08 to +0.30).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.08 to +0.37).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.03 (95% CI -0.03 to +0.11).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.03 to +0.17).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 34 | -0.06 (-0.29 to +0.15) | -0.04 (-0.27 to +0.14) | -0.11 (-0.37 to +0.13) |
| young | 21 | +0.00 (-0.32 to +0.28) | +0.04 (-0.12 to +0.24) | -0.02 (-0.26 to +0.19) |
| established | 121 | +0.25 (+0.09 to +0.43) | +0.35 (+0.18 to +0.52) | +0.41 (+0.22 to +0.59) |
| replaces an earlier version | 18 | -0.07 (-0.61 to +0.43) | -0.03 (-0.27 to +0.22) | +0.14 (-0.18 to +0.46) |
| no earlier version | 158 | +0.13 (+0.01 to +0.26) | +0.19 (+0.08 to +0.32) | +0.22 (+0.07 to +0.41) |

It helps more for established products than at launch (difference +0.39, 95% CI +0.13 to +0.67).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 58 | -0.03 (-0.12 to +0.05) | +0.04 (-0.05 to +0.12) | +0.01 (+0.00 to +0.02) |
| XML instead of JSON | `raw_xml` minus `raw` | 58 | +0.01 (-0.05 to +0.06) | +0.04 (-0.01 to +0.09) | +0.00 (-0.02 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 21 | 100.0% (84.5% to 100.0%) | +9.5 pts (-7.4 pts to +29.5 pts) | 45 | 100.0% (92.1% to 100.0%) | +11.1 pts (+0.5 pts to +27.5 pts) |
| `full` | 21 | 100.0% (84.5% to 100.0%) | +9.5 pts (-7.4 pts to +29.5 pts) | 45 | 100.0% (92.1% to 100.0%) | +11.1 pts (+0.5 pts to +27.5 pts) |
| never bought this kind | 21 | 71.4% (50.0% to 86.2%) | -19.0 pts (-36.3 pts to -4.8 pts) | 45 | 83.3% (69.8% to 91.5%) | -5.6 pts (-15.7 pts to +6.8 pts) |
| unusual share | 21 | 90.5% (70.5% to 100.0%) | - | 45 | 88.9% (72.5% to 97.8%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 100.0% (92.0% to 100.0%), n=44 | 100.0%, n=1 | 73.3% (46.8% to 93.3%), n=15 |
| `full` | 100.0% (92.0% to 100.0%), n=44 | 100.0%, n=1 | 66.7% (40.0% to 86.7%), n=15 |
| never bought this kind | 83.0% (69.0% to 91.4%), n=44 | 100.0%, n=1 | 43.3% (22.2% to 67.2%), n=15 |
| unusual share | 88.6% (72.1% to 99.8%), n=44 | 100.0%, n=1 | 56.7% (31.4% to 80.0%), n=15 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (7), `raw_xml` (7).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.56 to 0.74, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 166 | 0.89 (0.83 to 0.93) | +0.14 (+0.06 to +0.21) | +0.24 (+0.14 to +0.34) |
| `full` | 166 | 0.88 (0.83 to 0.93) | +0.14 (+0.06 to +0.22) | +0.24 (+0.13 to +0.35) |
| never bought this kind | 166 | 0.72 (0.65 to 0.80) | -0.02 (-0.08 to +0.03) | +0.08 (-0.04 to +0.21) |
| unusual share | 166 | 0.75 (0.66 to 0.82) | - | +0.10 (-0.03 to +0.23) |
| the order alone | 166 | 0.65 (0.56 to 0.74) | -0.10 (-0.23 to +0.03) | - |

Overall, `full` does better than the rule: AUROC differs by +0.14 (95% CI +0.06 to +0.22). It is clearly better than the order alone (+0.24, 95% CI +0.13 to +0.35).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 55 / 55 | 0.83 (0.74 to 0.91) | +0.25 (+0.13 to +0.35) |
| new to the customer | `full` | 55 / 55 | 0.83 (0.75 to 0.91) | +0.25 (+0.13 to +0.36) |
| new to the customer | never bought this kind | 55 / 55 | 0.55 (0.46 to 0.65) | -0.03 (-0.13 to +0.07) |
| new to the customer | unusual share | 55 / 55 | 0.58 (0.48 to 0.69) | - |
| new to the customer | the order alone | 55 / 55 | 0.69 (0.57 to 0.80) | +0.11 (-0.10 to +0.26) |
| bought before | `raw` | 5 / 51 | 0.89 (0.77 to 0.98) | +0.22 (-0.05 to +0.51) |
| bought before | `full` | 5 / 51 | 0.88 (0.74 to 0.98) | +0.21 (-0.05 to +0.49) |
| bought before | never bought this kind | 5 / 51 | 0.50 | -0.17 (-0.48 to +0.15) |
| bought before | unusual share | 5 / 51 | 0.67 (0.35 to 0.98) | - |
| bought before | the order alone | 5 / 51 | 0.58 (0.40 to 0.77) | -0.09 (-0.44 to +0.31) |

- Subcategory new to the customer: `full` has AUROC 0.83 (95% CI 0.75 to 0.91, so the exact figure is uncertain). It does better than the rule (+0.25, 95% CI +0.13 to +0.36). It is clearly better than the order alone (+0.14, 95% CI +0.02 to +0.28).
- Subcategory bought before: `full` has AUROC 0.88 (95% CI 0.74 to 0.98, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.21, 95% CI -0.05 to +0.49). It is clearly better than the order alone (+0.29, 95% CI +0.03 to +0.52).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 17.5% (13.2% to 22.4%), n=97 | 14.1%, n=9 | 26.4%, n=9 | 15.5%, n=1 | 55.1% (49.5% to 60.5%), n=60 |
| `full` | 16.7% (12.2% to 21.4%), n=97 | 11.1%, n=9 | 24.4%, n=9 | 23.1%, n=1 | 52.3% (47.0% to 58.0%), n=60 |

Compared with typical orders in `full`, rated higher: size_slip (+6.4 pts, 95% CI +1.6 pts to +11.0 pts), atypical (+35.6 pts, 95% CI +28.9 pts to +42.6 pts); not clearly different: progression (-5.5 pts, 95% CI -14.4 pts to +5.8 pts), gift (+7.7 pts, 95% CI -3.8 pts to +20.4 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.90 (0.78 to 0.98) | 0.89 (0.82 to 0.96) | 0.90 (0.82 to 0.97) |
| `full` | 0.89 (0.77 to 0.97) | 0.88 (0.80 to 0.95) | 0.90 (0.82 to 0.97) |
| never bought this kind | 0.83 (0.70 to 0.93) | 0.62 (0.46 to 0.76) | 0.77 (0.64 to 0.87) |
| unusual share | 0.84 (0.71 to 0.94) | 0.60 (0.44 to 0.76) | 0.83 (0.72 to 0.93) |
| the order alone | 0.58 (0.42 to 0.73) | 0.69 (0.52 to 0.83) | 0.68 (0.55 to 0.80) |

`full`, established minus new customers: +0.01 (95% CI -0.11 to +0.13). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 58 | 74.1% (61.6% to 83.7%) | 51.7% (man) | +22.4 pts (+5.2 pts to +41.4 pts) | 74.2% (50.0%) | n/a |
| age_band | 58 | 36.2% (25.1% to 49.1%) | 46.6% (60+) | -10.3 pts (-31.0 pts to +10.3 pts) | 41.5% (25.0%) | n/a |
| affluence | 58 | 24.1% (15.0% to 36.5%) | 37.9% (low) | -13.8 pts (-32.8 pts to +5.2 pts) | 30.4% (33.3%) | n/a |
| bargain_hunter | 58 | 56.9% (44.1% to 68.8%) | 55.2% (no) | +1.7 pts (-10.3 pts to +13.8 pts) | 53.7% (50.0%) | 0.72 (0.58 to 0.85) |
| child_under_5 | 58 | 93.1% (83.6% to 97.3%) | 89.7% (no) | +3.4 pts (-5.2 pts to +12.1 pts) | 88.8% (50.0%) | 0.97 (0.87 to 1.00) |
| child_5_to_12 | 58 | 94.8% (85.9% to 98.2%) | 84.5% (no) | +10.3 pts (+1.7 pts to +20.7 pts) | 87.9% (50.0%) | 0.95 (0.85 to 1.00) |
| teen | 58 | 87.9% (77.1% to 94.0%) | 82.8% (no) | +5.2 pts (+0.0 pts to +12.1 pts) | 65.0% (50.0%) | 0.69 (0.47 to 0.89) |
| has_dog | 58 | 81.0% (69.1% to 89.1%) | 58.6% (no) | +22.4 pts (+12.1 pts to +32.8 pts) | 77.1% (50.0%) | 0.76 (0.61 to 0.88) |
| has_cat | 58 | 84.5% (73.1% to 91.6%) | 75.9% (no) | +8.6 pts (+0.0 pts to +17.2 pts) | 70.3% (50.0%) | 0.76 (0.59 to 0.90) |
| recent_event | 58 | 31.0% (20.6% to 43.8%) | 79.3% (none) | -48.3 pts (-62.1 pts to -32.8 pts) | n/a | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_5_to_12`, `has_dog`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 61.1%, n=18 | 72.7% vs 50.0%, n=22 | 83.3% vs 44.4%, n=18 |
| age_band | 44.4% vs 38.9%, n=18 | 22.7% vs 63.6%, n=22 | 44.4% vs 33.3%, n=18 |
| affluence | 27.8% vs 50.0%, n=18 | 27.3% vs 27.3%, n=22 | 16.7% vs 38.9%, n=18 |
| bargain_hunter | 50.0% vs 77.8%, n=18 | 63.6% vs 50.0%, n=22 | 55.6% vs 38.9%, n=18 |
| child_under_5 | 94.4% vs 88.9%, n=18 | 95.5% vs 95.5%, n=22 | 88.9% vs 83.3%, n=18 |
| child_5_to_12 | 94.4% vs 83.3%, n=18 | 95.5% vs 100.0%, n=22 | 94.4% vs 66.7%, n=18 |
| teen | 88.9% vs 88.9%, n=18 | 86.4% vs 86.4%, n=22 | 88.9% vs 72.2%, n=18 |
| has_dog | 83.3% vs 72.2%, n=18 | 81.8% vs 72.7%, n=22 | 77.8% vs 27.8%, n=18 |
| has_cat | 83.3% vs 83.3%, n=18 | 81.8% vs 77.3%, n=22 | 88.9% vs 66.7%, n=18 |
| recent_event | 27.8% vs 77.8%, n=18 | 31.8% vs 72.7%, n=22 | 33.3% vs 88.9%, n=18 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (81.6% to 100.0%), n=17 | 100.0% (87.9% to 100.0%), n=28 | +0.0 pts (-18.4 pts to +12.1 pts) |
| unusual share | 82.4% (49.3% to 100.0%), n=17 | 92.9% (77.4% to 100.0%), n=28 | -10.5 pts (-44.0 pts to +16.6 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 42.9% (21.4% to 67.4%), n=14 | 84.1% (70.6% to 92.1%), n=44 | too few to tell |
| age_band | 35.7% (16.3% to 61.2%), n=14 | 36.4% (23.8% to 51.1%), n=44 | too few to tell |
| affluence | 7.1% (1.3% to 31.5%), n=14 | 29.5% (18.2% to 44.2%), n=44 | too few to tell |
| bargain_hunter | 57.1% (32.6% to 78.6%), n=14 | 56.8% (42.2% to 70.3%), n=44 | too few to tell |
| child_under_5 | 100.0% (78.5% to 100.0%), n=14 | 90.9% (78.8% to 96.4%), n=44 | too few to tell |
| child_5_to_12 | 100.0% (78.5% to 100.0%), n=14 | 93.2% (81.8% to 97.7%), n=44 | too few to tell |
| teen | 85.7% (60.1% to 96.0%), n=14 | 88.6% (76.0% to 95.0%), n=44 | too few to tell |
| has_dog | 85.7% (60.1% to 96.0%), n=14 | 79.5% (65.5% to 88.8%), n=44 | too few to tell |
| has_cat | 85.7% (60.1% to 96.0%), n=14 | 84.1% (70.6% to 92.1%), n=44 | too few to tell |
| recent_event | 50.0% (26.8% to 73.2%), n=14 | 25.0% (14.6% to 39.4%), n=44 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 45 / 55 | 17.5% / 18.3% | 17.6% / 17.3% | 17.6% / 18.6% | -0.7 pts (-4.0 pts to +3.2 pts) | -1.0 pts (-5.8 pts to +3.4 pts) |
| Bargain hunter / not | 49 / 96 | 15.9% / 17.8% | 17.1% / 16.6% | 16.5% / 17.3% | -1.6 pts (-4.2 pts to +1.3 pts) | -2.4 pts (-6.0 pts to +1.2 pts) |
| Low affluence / high affluence | 66 / 42 | 17.7% / 14.6% | 16.9% / 14.9% | 18.4% / 14.6% | +0.4 pts (-3.0 pts to +3.4 pts) | +1.1 pts (-3.1 pts to +5.5 pts) |
| Middle affluence / high affluence | 37 / 42 | 18.9% / 14.6% | 18.5% / 14.9% | 16.7% / 14.6% | +1.3 pts (-3.0 pts to +5.4 pts) | +0.7 pts (-5.0 pts to +7.3 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 167 | 0.14 (0.01 to 0.28) | 0.59 (0.49 to 0.69) | +4.1 pts (+1.4 pts to +7.1 pts) | +24.3 pts (+18.7 pts to +29.5 pts) |
| `full` | 167 | 0.18 (0.04 to 0.32) | 0.59 (0.49 to 0.69) | +4.0 pts (+0.2 pts to +7.9 pts) | +24.3 pts (+18.7 pts to +29.5 pts) |
| `raw_stats` | 54 | 0.07 (-0.21 to 0.38) | 0.49 (0.25 to 0.67) | +2.9 pts (-2.9 pts to +8.2 pts) | +20.9 pts (+8.6 pts to +32.2 pts) |
| `raw_xml` | 54 | -0.04 (-0.34 to 0.29) | 0.49 (0.25 to 0.67) | +1.9 pts (-2.5 pts to +5.8 pts) | +20.9 pts (+8.6 pts to +32.2 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.18), and for truly atypical orders it changes by +4.0 pts, less than the +24.3 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 176 | 0.67 (0.54 to 0.78) | 0.143 (0.083 to 0.206) | -0.3% (-7.5% to 5.1%) | 0.10 (0.08 to 0.12) | 0.53 (0.35 to 0.67) |
| `product_only` | 176 | 0.73 (0.62 to 0.82) | 0.130 (0.074 to 0.190) | 8.7% (-6.6% to 24.7%) | 0.07 (0.06 to 0.08) | 0.71 (0.61 to 0.79) |
| `raw` | 176 | 0.68 (0.57 to 0.77) | 0.135 (0.077 to 0.198) | 5.4% (-6.9% to 19.3%) | 0.09 (0.07 to 0.11) | 0.65 (0.55 to 0.74) |
| `full` | 176 | 0.74 (0.64 to 0.83) | 0.127 (0.075 to 0.186) | 10.8% (-7.1% to 25.6%) | 0.06 (0.05 to 0.08) | 0.75 (0.67 to 0.80) |
| `raw_stats` | 58 | 0.66 (0.46 to 0.83) | 0.120 (0.045 to 0.226) | -4.4% (-36.2% to 15.7%) | 0.10 (0.06 to 0.14) | 0.65 (0.49 to 0.76) |
| `raw_xml` | 58 | 0.66 (0.46 to 0.84) | 0.116 (0.041 to 0.216) | -1.5% (-24.9% to 18.0%) | 0.09 (0.06 to 0.12) | 0.70 (0.54 to 0.79) |
| store-wide rate | 176 | 0.50 | 0.142 (0.079 to 0.210) | 0 (reference) | 0.11 (0.08 to 0.13) | n/a |
| category rate | 176 | 0.69 (0.58 to 0.78) | 0.133 (0.079 to 0.192) | 6.4% (-15.7% to 22.2%) | 0.09 (0.07 to 0.11) | 0.57 (0.43 to 0.69) |
| product's own rate | 176 | 0.69 (0.59 to 0.79) | 0.132 (0.075 to 0.193) | 7.2% (-8.8% to 23.4%) | 0.07 (0.06 to 0.08) | 0.64 (0.52 to 0.74) |
| product's rate, steadied | 176 | 0.73 (0.62 to 0.81) | 0.132 (0.076 to 0.192) | 7.4% (-8.8% to 23.5%) | 0.07 (0.06 to 0.08) | 0.71 (0.60 to 0.79) |
| customer's own rate | 176 | 0.58 (0.47 to 0.68) | 0.144 (0.083 to 0.210) | -0.9% (-12.8% to 12.4%) | 0.11 (0.08 to 0.13) | 0.27 (0.14 to 0.41) |
| regression, ledger only | 176 | 0.73 (0.63 to 0.81) | 0.139 (0.083 to 0.200) | 2.6% (-21.2% to 18.3%) | 0.08 (0.06 to 0.11) | 0.71 (0.61 to 0.78) |
| regression, ledger and track record | 176 | 0.72 (0.62 to 0.81) | 0.135 (0.081 to 0.196) | 4.8% (-18.6% to 22.9%) | 0.06 (0.05 to 0.08) | 0.74 (0.66 to 0.80) |
| true odds (ceiling) | 176 | 0.79 (0.70 to 0.86) | 0.117 (0.066 to 0.169) | 18.0% (-4.5% to 36.1%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 176 | 0.67 | 0.65 | +0.02 (-0.02 to +0.06) | +0.02 (-0.03 to +0.07) | 0.10 | 0.13 |
| `product_only` | 176 | 0.73 | 0.71 | +0.02 (+0.00 to +0.05) | +0.03 (+0.00 to +0.06) | 0.07 | 0.08 |
| `raw` | 176 | 0.68 | 0.66 | +0.02 (-0.02 to +0.06) | +0.03 (-0.02 to +0.08) | 0.09 | 0.14 |
| `full` | 176 | 0.74 | 0.72 | +0.02 (+0.00 to +0.05) | +0.03 (+0.00 to +0.07) | 0.06 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 179 | 0 | 721 | 167 / 218 ms (n=176) | 423 |
| `product_only` | 900 | 179 | 0 | 721 | 168 / 224 ms (n=176) | 860 |
| `raw` | 900 | 179 | 0 | 721 | 185 / 455 ms (n=179) | 2,768 |
| `full` | 900 | 176 | 0 | 724 | 198 / 427 ms (n=176) | 3,279 |
| `raw_stats` | 300 | 59 | 0 | 241 | 184 / 432 ms (n=59) | 2,920 |
| `raw_xml` | 300 | 59 | 0 | 241 | 195 / 476 ms (n=59) | 3,730 |
| `persona` | 300 | 58 | 0 | 242 | 199 / 433 ms (n=57) | 3,705 |

- Requests sent, retries included: 880. Input tokens in all: 1,890,710.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
