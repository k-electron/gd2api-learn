# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,317 of 4,500 requests are answered, the last one at 2026-12-26 01:49 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 453.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.7 points; not steadily too high or too low (on average +0.9 pts, 95% CI -0.5 pts to +2.3 pts). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.04), +0.28 against the category rate (95% CI +0.19 to +0.38). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.12 (95% CI +0.05 to +0.19). Against guessing: rank correlation 0.63 (95% CI 0.57 to 0.69) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.09 to +0.20). Against guessing: rank correlation 0.65 (95% CI 0.58 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 98.1% of 53 pairs right, +17.0 pts against the rule (95% CI +7.2 pts to +29.1 pts). On all 113 hinted pairs: 99.1%, +10.6 pts (95% CI +4.4 pts to +18.2 pts). Against guessing: 98.1% of pairs right (95% CI 90.1% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.5% elsewhere: +1.5 pts (95% CI -6.1 pts to +8.1 pts). The same difference for the rule: -5.8 pts. Against guessing: 100.0% of pairs right (95% CI 92.4% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 12.5 points, against 11.2 for established ones). New products: calibration gap 1.6 points (likelihoods vary by 12.2 points, against 11.4 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.59 to 0.80, so the exact figure is uncertain) on orders by new customers; rank correlation 0.67 (95% CI 0.41 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.8%, and 17.9% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 453 | 16.6% | 0.67 (0.60 to 0.72) | 0.51 (0.42 to 0.59) | 2.9% (-1.7% to 6.6%) |
| `product_only` | 453 | 16.0% | 0.69 (0.63 to 0.75) | 0.65 (0.58 to 0.71) | 11.8% (2.5% to 19.8%) |
| `raw` | 453 | 16.4% | 0.67 (0.60 to 0.73) | 0.63 (0.57 to 0.69) | 2.3% (-6.4% to 9.6%) |
| `full` | 453 | 18.8% | 0.72 (0.67 to 0.78) | 0.73 (0.69 to 0.77) | 12.3% (1.1% to 21.0%) |
| product's rate, steadied | 453 | 16.1% | 0.69 (0.63 to 0.75) | 0.64 (0.58 to 0.70) | 12.0% (2.5% to 20.8%) |
| regression, ledger and track record | 453 | 18.0% | 0.72 (0.67 to 0.78) | 0.72 (0.67 to 0.76) | 12.6% (0.1% to 21.7%) |
| true odds (ceiling) | 453 | 17.8% | 0.81 (0.76 to 0.85) | 1 | 25.7% (13.9% to 35.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.9 pts from the true odds (95% CI -0.5 pts to +2.3 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 12.3%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.4% of the time (95% CI 66.7% to 77.6%). That is better than guessing. The true odds manage 81.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.05 to +0.19).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 98.1% of the time (n=53), where guessing gives 50% (95% CI 90.1% to 100.0%). That is better than guessing. The model beats a simple rule (difference +17.0 pts, 95% CI +7.2 pts to +29.1 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 13 | 4.5% | 3.3% | 15.6% (0.0% to 53.0%) | +1.1 pts (-0.5 pts to +2.1 pts) |
| 5% to 10% | 95 | 7.7% | 6.5% | 2.8% (0.1% to 12.6%) | +1.2 pts (-0.1 pts to +2.3 pts) |
| 10% to 20% | 153 | 14.8% | 12.8% | 11.4% (4.4% to 21.2%) | +2.1 pts (+0.5 pts to +3.4 pts) |
| 20% to 30% | 84 | 24.6% | 27.0% | 36.3% (18.9% to 54.8%) | -2.4 pts (-6.3 pts to +1.1 pts) |
| 30% to 40% | 74 | 34.5% | 34.7% | 30.5% (13.0% to 49.1%) | -0.2 pts (-5.4 pts to +4.5 pts) |
| 40% to 60% | 31 | 44.6% | 40.0% | 46.8% (17.0% to 80.6%) | +4.6 pts (-10.0 pts to +16.6 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 453 | 16.6% | 17.8% | 17.9% (12.4% to 24.6%) | -1.2 pts (-3.7 pts to +1.1 pts) |
| `product_only` | 453 | 16.0% | 17.8% | 17.9% (12.4% to 24.6%) | -1.8 pts (-3.2 pts to -0.4 pts) |
| `raw` | 453 | 16.4% | 17.8% | 17.9% (12.4% to 24.6%) | -1.5 pts (-3.7 pts to +0.7 pts) |
| `full` | 453 | 18.8% | 17.8% | 17.9% (12.4% to 24.6%) | +0.9 pts (-0.5 pts to +2.3 pts) |
| `raw_stats` | 167 | 16.6% | 15.9% | 14.8% (7.5% to 25.0%) | +0.7 pts (-2.1 pts to +3.2 pts) |
| `raw_xml` | 167 | 16.2% | 15.9% | 14.8% (7.5% to 25.0%) | +0.3 pts (-2.1 pts to +2.7 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (12) | 4% / 7% / 0% (9) | 4% / 3% / 16% (13) |
| 5% to 10% | 8% / 8% / 10% (51) | 8% / 8% / 7% (141) | 8% / 7% / 10% (83) | 8% / 6% / 3% (95) |
| 10% to 20% | 16% / 16% / 16% (273) | 14% / 16% / 16% (151) | 14% / 17% / 17% (218) | 15% / 13% / 11% (153) |
| 20% to 30% | 23% / 27% / 29% (124) | 23% / 27% / 26% (69) | 23% / 28% / 26% (94) | 25% / 27% / 36% (84) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 39% / 42% (69) | 35% / 31% / 33% (33) | 34% / 35% / 31% (74) |
| 40% to 60% | - | 42% / 53% / 59% (11) | 50% / 47% / 47% (12) | 45% / 40% / 47% (31) |
| 60% to 80% | - | - | 62% / 22% / 1% (4) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 112 | 26.1% (17.1% to 36.7%) | 31.8% (21.9% to 45.7%) |
| Kept | 341 | 14.5% (8.5% to 22.5%) | 11.1% (5.8% to 18.8%) |

The groups overlap: 20.1% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.8%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 45.1% | 41.4% | 49.3% | 50.7% | 13.8% (5.7% to 24.0%) | 15.1% | 20.8% |
| 10% | 41.6% | 39.1% | 50.4% | 49.6% | 28.1% (14.7% to 40.2%) | 23.6% | 36.2% |
| 20% | 37.4% | 36.6% | 36.0% | 64.0% | 40.3% (24.4% to 57.6%) | 39.3% | 52.3% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 77 | 21.0% | 20.9% | 17.1% (8.2% to 30.7%) | +0.2 pts (-2.4 pts to +2.7 pts) | 0.67 (0.41 to 0.82) |
| young | 49 | 16.3% | 14.3% | 19.0% (5.7% to 37.5%) | +2.0 pts (-0.4 pts to +4.2 pts) | 0.81 (0.68 to 0.89) |
| established | 327 | 18.7% | 17.8% | 17.9% (11.7% to 25.1%) | +0.9 pts (-0.5 pts to +2.4 pts) | 0.73 (0.68 to 0.77) |
| replaces an earlier version | 67 | 21.6% | 19.5% | 17.2% (4.4% to 48.5%) | +2.1 pts (-1.1 pts to +4.7 pts) | 0.72 (0.55 to 0.82) |
| no earlier version | 386 | 18.6% | 17.8% | 17.9% (12.1% to 24.9%) | +0.9 pts (-0.6 pts to +2.3 pts) | 0.73 (0.69 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 165 past items, 23 returned. Product: 2,088 sold, 6% returned. | 6% | 6% | kept |
| What the Tide Kept: A Novel (Fiction), $26.00. Customer: 2 past items, 0 returned. Product: 10 sold, 0% returned. | 8% | 4% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $64.99. Customer: 12 past items, 2 returned. Product: 2,356 sold, 9% returned. | 10% | 12% | came back |
| Complete Dry Dog Food, Beef Flavor, 40 lb (Dogs), $26.99. Customer: 24 past items, 4 returned. Product: 3,553 sold, 12% returned. | 13% | 48% | kept |
| Recycled Golf Balls, 48 Pack (Golf), $22.99. Customer: 60 past items, 11 returned. Product: 837 sold, 12% returned. | 16% | 24% | kept |
| Soft-Sided Pet Carrier, up to 18 lb (Cats), $37.99. Customer: 7 past items, 1 returned. Product: 10,762 sold, 14% returned. | 19% | 35% | kept |
| Kids' Slip-On Play Shoes (Kids' Shoes, size 32), $10.79. Customer: 3 past items, 0 returned. Product: 13,375 sold, 23% returned. | 24% | 32% | came back |
| Self-Cleaning Litter Box with App, V2 (Cats), $426.55. Customer: 4 past items, 0 returned. Product: 2 sold, 0% returned. | 28% | 30% | kept |
| Carbon Fiber Pickleball Paddle (Team Sports), $149.00. Customer: 10 past items, 4 returned. Product: 376 sold, 18% returned. | 35% | 24% | kept |
| Women's Wireless T-Shirt Bra (Underwear & Sleepwear, size S), $28.00. Customer: 47 past items, 6 returned. Product: no sales old enough to count. | 43% | 47% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 453 | +0.12 (+0.05 to +0.19) | +0.00 (-0.05 to +0.06) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 453 | +0.14 (+0.09 to +0.20) | +0.03 (-0.01 to +0.06) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 453 | +0.22 (+0.16 to +0.30) | +0.06 (+0.02 to +0.11) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 453 | +0.08 (+0.04 to +0.13) | +0.03 (+0.00 to +0.07) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 453 | +0.10 (+0.06 to +0.15) | +0.06 (+0.02 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.05 to +0.19).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.16 to +0.30).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.04 to +0.13).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 77 | +0.03 (-0.12 to +0.21) | -0.01 (-0.13 to +0.11) | +0.06 (-0.10 to +0.21) |
| young | 49 | -0.02 (-0.27 to +0.23) | +0.11 (-0.03 to +0.32) | +0.13 (-0.06 to +0.37) |
| established | 327 | +0.17 (+0.10 to +0.26) | +0.20 (+0.13 to +0.27) | +0.29 (+0.21 to +0.38) |
| replaces an earlier version | 67 | +0.14 (-0.02 to +0.33) | +0.05 (-0.11 to +0.24) | +0.27 (+0.11 to +0.44) |
| no earlier version | 386 | +0.13 (+0.05 to +0.21) | +0.16 (+0.10 to +0.22) | +0.22 (+0.14 to +0.31) |

It helps more for established products than at launch (difference +0.21, 95% CI +0.07 to +0.36).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 167 | +0.03 (-0.01 to +0.07) | +0.03 (+0.00 to +0.07) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 167 | +0.00 (-0.03 to +0.03) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 53 | 94.3% (81.4% to 100.0%) | +13.2 pts (-1.5 pts to +26.0 pts) | 113 | 97.3% (90.4% to 100.0%) | +8.8 pts (+0.9 pts to +16.6 pts) |
| `full` | 53 | 98.1% (90.1% to 100.0%) | +17.0 pts (+7.2 pts to +29.1 pts) | 113 | 99.1% (95.2% to 100.0%) | +10.6 pts (+4.4 pts to +18.2 pts) |
| never bought this kind | 53 | 67.9% (54.5% to 78.9%) | -13.2 pts (-23.0 pts to -3.8 pts) | 113 | 83.6% (75.6% to 89.4%) | -4.9 pts (-10.6 pts to +0.6 pts) |
| unusual share | 53 | 81.1% (68.6% to 90.6%) | - | 113 | 88.5% (80.7% to 93.8%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 99.0% (94.8% to 100.0%), n=104 | 77.8%, n=9 | 56.1% (41.0% to 70.7%), n=41 |
| `full` | 99.0% (94.8% to 100.0%), n=104 | 100.0%, n=9 | 53.7% (37.7% to 70.7%), n=41 |
| never bought this kind | 86.5% (78.1% to 92.0%), n=104 | 50.0%, n=9 | 39.0% (25.3% to 54.7%), n=41 |
| unusual share | 90.4% (82.2% to 96.2%), n=104 | 66.7%, n=9 | 46.3% (32.1% to 61.3%), n=41 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (19), `raw_xml` (19).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.59 to 0.70). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 409 | 0.86 (0.82 to 0.89) | +0.10 (+0.05 to +0.15) | +0.21 (+0.15 to +0.27) |
| `full` | 409 | 0.85 (0.81 to 0.89) | +0.09 (+0.04 to +0.14) | +0.20 (+0.14 to +0.26) |
| never bought this kind | 409 | 0.72 (0.66 to 0.76) | -0.04 (-0.08 to -0.02) | +0.07 (-0.01 to +0.14) |
| unusual share | 409 | 0.76 (0.70 to 0.81) | - | +0.11 (+0.03 to +0.19) |
| the order alone | 409 | 0.65 (0.59 to 0.70) | -0.11 (-0.19 to -0.03) | - |

Overall, `full` does better than the rule: AUROC differs by +0.09 (95% CI +0.04 to +0.14). It is clearly better than the order alone (+0.20, 95% CI +0.14 to +0.26).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 134 / 131 | 0.80 (0.74 to 0.86) | +0.16 (+0.09 to +0.23) |
| new to the customer | `full` | 134 / 131 | 0.79 (0.72 to 0.85) | +0.15 (+0.07 to +0.22) |
| new to the customer | never bought this kind | 134 / 131 | 0.58 (0.53 to 0.64) | -0.06 (-0.12 to +0.00) |
| new to the customer | unusual share | 134 / 131 | 0.64 (0.58 to 0.70) | - |
| new to the customer | the order alone | 134 / 131 | 0.68 (0.61 to 0.75) | +0.04 (-0.05 to +0.13) |
| bought before | `raw` | 20 / 124 | 0.87 (0.81 to 0.93) | +0.16 (+0.00 to +0.34) |
| bought before | `full` | 20 / 124 | 0.86 (0.79 to 0.92) | +0.14 (-0.01 to +0.32) |
| bought before | never bought this kind | 20 / 124 | 0.50 | -0.22 (-0.35 to -0.05) |
| bought before | unusual share | 20 / 124 | 0.72 (0.55 to 0.85) | - |
| bought before | the order alone | 20 / 124 | 0.65 (0.54 to 0.76) | -0.06 (-0.23 to +0.12) |

- Subcategory new to the customer: `full` has AUROC 0.79 (95% CI 0.72 to 0.85). It does better than the rule (+0.15, 95% CI +0.07 to +0.22). It is clearly better than the order alone (+0.10, 95% CI +0.03 to +0.19).
- Subcategory bought before: `full` has AUROC 0.86 (95% CI 0.79 to 0.92). It is not clearly better or worse than the rule (+0.14, 95% CI -0.01 to +0.32). It is clearly better than the order alone (+0.20, 95% CI +0.08 to +0.34).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.2% (17.6% to 24.7%), n=221 | 10.8% (7.1% to 16.2%), n=34 | 26.4% (20.0% to 34.0%), n=24 | 18.0% (13.2% to 24.5%), n=20 | 55.8% (51.9% to 59.5%), n=154 |
| `full` | 20.1% (16.4% to 23.7%), n=221 | 9.7% (6.5% to 14.2%), n=34 | 26.6% (20.2% to 33.3%), n=24 | 13.6% (9.7% to 17.8%), n=20 | 51.8% (48.2% to 55.7%), n=154 |

Compared with typical orders in `full`, rated higher: atypical (+31.8 pts, 95% CI +27.3 pts to +36.1 pts); rated lower: progression (-10.4 pts, 95% CI -15.7 pts to -4.5 pts), size_slip (-6.5 pts, 95% CI -12.2 pts to -1.3 pts); not clearly different: gift (+6.5 pts, 95% CI -1.5 pts to +15.5 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.84 (0.73 to 0.92) | 0.86 (0.80 to 0.91) | 0.88 (0.83 to 0.93) |
| `full` | 0.83 (0.72 to 0.91) | 0.85 (0.78 to 0.90) | 0.89 (0.83 to 0.94) |
| never bought this kind | 0.75 (0.66 to 0.84) | 0.71 (0.62 to 0.80) | 0.72 (0.65 to 0.79) |
| unusual share | 0.78 (0.68 to 0.86) | 0.73 (0.64 to 0.82) | 0.80 (0.72 to 0.87) |
| the order alone | 0.63 (0.53 to 0.74) | 0.62 (0.53 to 0.72) | 0.69 (0.61 to 0.76) |

`full`, established minus new customers: +0.06 (95% CI -0.04 to +0.17). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 166 | 72.3% (65.0% to 78.5%) | 50.6% (woman) | +21.7 pts (+12.7 pts to +30.1 pts) | 73.9% (50.0%) | n/a |
| age_band | 166 | 34.9% (28.1% to 42.5%) | 35.5% (60+) | -0.6 pts (-12.7 pts to +10.8 pts) | 35.2% (25.0%) | n/a |
| affluence | 166 | 26.5% (20.4% to 33.7%) | 47.6% (low) | -21.1 pts (-34.3 pts to -9.0 pts) | 33.4% (33.3%) | n/a |
| bargain_hunter | 166 | 66.3% (58.8% to 73.0%) | 63.3% (no) | +3.0 pts (-2.4 pts to +8.4 pts) | 56.8% (50.0%) | 0.76 (0.69 to 0.83) |
| child_under_5 | 166 | 96.4% (92.3% to 98.3%) | 91.0% (no) | +5.4 pts (+0.6 pts to +10.2 pts) | 95.0% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 166 | 92.2% (87.1% to 95.4%) | 89.8% (no) | +2.4 pts (-3.6 pts to +7.8 pts) | 87.8% (50.0%) | 0.94 (0.87 to 0.99) |
| teen | 166 | 92.8% (87.8% to 95.8%) | 87.3% (no) | +5.4 pts (+1.2 pts to +9.6 pts) | 73.5% (50.0%) | 0.83 (0.71 to 0.93) |
| has_dog | 166 | 84.9% (78.7% to 89.6%) | 62.7% (no) | +22.3 pts (+15.1 pts to +28.9 pts) | 80.8% (50.0%) | 0.84 (0.77 to 0.91) |
| has_cat | 166 | 89.8% (84.2% to 93.5%) | 77.1% (no) | +12.7 pts (+7.2 pts to +18.7 pts) | 79.5% (50.0%) | 0.80 (0.71 to 0.89) |
| recent_event | 166 | 39.8% (32.6% to 47.4%) | 77.7% (none) | -38.0 pts (-46.4 pts to -29.5 pts) | 18.8% (25.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 63.4% vs 41.5%, n=41 | 69.5% vs 49.2%, n=59 | 80.3% vs 57.6%, n=66 |
| age_band | 36.6% vs 34.1%, n=41 | 32.2% vs 45.8%, n=59 | 36.4% vs 27.3%, n=66 |
| affluence | 29.3% vs 53.7%, n=41 | 28.8% vs 42.4%, n=59 | 22.7% vs 48.5%, n=66 |
| bargain_hunter | 43.9% vs 61.0%, n=41 | 78.0% vs 69.5%, n=59 | 69.7% vs 59.1%, n=66 |
| child_under_5 | 95.1% vs 95.1%, n=41 | 98.3% vs 93.2%, n=59 | 95.5% vs 86.4%, n=66 |
| child_5_to_12 | 95.1% vs 90.2%, n=41 | 94.9% vs 96.6%, n=59 | 87.9% vs 83.3%, n=66 |
| teen | 95.1% vs 95.1%, n=41 | 91.5% vs 89.8%, n=59 | 92.4% vs 80.3%, n=66 |
| has_dog | 78.0% vs 73.2%, n=41 | 84.7% vs 71.2%, n=59 | 89.4% vs 48.5%, n=66 |
| has_cat | 82.9% vs 82.9%, n=41 | 89.8% vs 81.4%, n=59 | 93.9% vs 69.7%, n=66 |
| recent_event | 34.1% vs 68.3%, n=41 | 50.8% vs 79.7%, n=59 | 33.3% vs 81.8%, n=66 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (92.4% to 100.0%), n=47 | 98.5% (91.9% to 100.0%), n=66 | +1.5 pts (-6.1 pts to +8.1 pts) |
| unusual share | 85.1% (69.3% to 95.7%), n=47 | 90.9% (81.6% to 97.0%), n=66 | -5.8 pts (-22.4 pts to +8.3 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 51.4% (35.9% to 66.6%), n=37 | 78.3% (70.4% to 84.5%), n=129 | -26.9 pts (-43.6 pts to -9.8 pts) |
| age_band | 32.4% (19.6% to 48.5%), n=37 | 35.7% (27.9% to 44.2%), n=129 | -3.2 pts (-19.9 pts to +14.6 pts) |
| affluence | 10.8% (4.3% to 24.7%), n=37 | 31.0% (23.7% to 39.4%), n=129 | -20.2 pts (-32.3 pts to -4.5 pts) |
| bargain_hunter | 67.6% (51.5% to 80.4%), n=37 | 65.9% (57.4% to 73.5%), n=129 | +1.7 pts (-16.9 pts to +18.1 pts) |
| child_under_5 | 97.3% (86.2% to 99.5%), n=37 | 96.1% (91.2% to 98.3%), n=129 | +1.2 pts (-10.2 pts to +6.6 pts) |
| child_5_to_12 | 91.9% (78.7% to 97.2%), n=37 | 92.2% (86.3% to 95.7%), n=129 | -0.4 pts (-14.0 pts to +8.7 pts) |
| teen | 94.6% (82.3% to 98.5%), n=37 | 92.2% (86.3% to 95.7%), n=129 | +2.3 pts (-10.4 pts to +10.1 pts) |
| has_dog | 89.2% (75.3% to 95.7%), n=37 | 83.7% (76.4% to 89.1%), n=129 | +5.5 pts (-9.4 pts to +16.6 pts) |
| has_cat | 91.9% (78.7% to 97.2%), n=37 | 89.1% (82.6% to 93.4%), n=129 | +2.7 pts (-11.1 pts to +12.6 pts) |
| recent_event | 45.9% (31.0% to 61.6%), n=37 | 38.0% (30.1% to 46.6%), n=129 | +8.0 pts (-10.4 pts to +25.5 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+1.5 pts, 95% CI -6.1 pts to +8.1 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-26.9 pts, 95% CI -43.6 pts to -9.8 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 84 / 102 | 19.4% / 19.8% | 18.4% / 19.3% | 16.2% / 22.3% | -2.6 pts (-4.8 pts to -0.4 pts) | +0.5 pts (-2.8 pts to +3.8 pts) |
| Bargain hunter / not | 90 / 175 | 18.5% / 18.9% | 19.1% / 17.3% | 19.3% / 17.3% | +0.0 pts (-2.2 pts to +2.2 pts) | -2.2 pts (-5.1 pts to +0.7 pts) |
| Low affluence / high affluence | 130 / 67 | 20.1% / 15.2% | 20.4% / 13.6% | 20.4% / 14.1% | +1.5 pts (-0.8 pts to +3.6 pts) | -2.0 pts (-5.0 pts to +1.0 pts) |
| Middle affluence / high affluence | 68 / 67 | 19.5% / 15.2% | 16.8% / 13.6% | 16.5% / 14.1% | +2.2 pts (-0.4 pts to +4.9 pts) | +1.0 pts (-2.5 pts to +4.8 pts) |

Clear differences: buys a lot against buys little, average miss (-2.6 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 429 | 0.14 (0.06 to 0.23) | 0.54 (0.47 to 0.60) | +1.7 pts (-0.1 pts to +3.6 pts) | +22.6 pts (+19.1 pts to +26.0 pts) |
| `full` | 429 | 0.19 (0.11 to 0.27) | 0.54 (0.47 to 0.60) | +1.1 pts (-1.2 pts to +3.5 pts) | +22.6 pts (+19.1 pts to +26.0 pts) |
| `raw_stats` | 155 | 0.23 (0.09 to 0.37) | 0.46 (0.32 to 0.59) | +1.1 pts (-3.1 pts to +4.9 pts) | +21.6 pts (+14.1 pts to +28.9 pts) |
| `raw_xml` | 155 | 0.10 (-0.02 to 0.23) | 0.46 (0.32 to 0.59) | +0.3 pts (-3.7 pts to +4.2 pts) | +21.6 pts (+14.1 pts to +28.9 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.19), and for truly atypical orders it changes by +1.1 pts, less than the +22.6 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 453 | 0.67 (0.60 to 0.72) | 0.144 (0.108 to 0.184) | 2.9% (-1.7% to 6.6%) | 0.10 (0.09 to 0.12) | 0.51 (0.42 to 0.59) |
| `product_only` | 453 | 0.69 (0.63 to 0.75) | 0.131 (0.099 to 0.168) | 11.8% (2.5% to 19.8%) | 0.07 (0.06 to 0.08) | 0.65 (0.58 to 0.71) |
| `raw` | 453 | 0.67 (0.60 to 0.73) | 0.145 (0.109 to 0.183) | 2.3% (-6.4% to 9.6%) | 0.09 (0.08 to 0.11) | 0.63 (0.57 to 0.69) |
| `full` | 453 | 0.72 (0.67 to 0.78) | 0.130 (0.102 to 0.165) | 12.3% (1.1% to 21.0%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.77) |
| `raw_stats` | 167 | 0.73 (0.63 to 0.82) | 0.124 (0.077 to 0.184) | 1.2% (-13.9% to 14.9%) | 0.08 (0.07 to 0.10) | 0.71 (0.63 to 0.78) |
| `raw_xml` | 167 | 0.72 (0.62 to 0.80) | 0.124 (0.075 to 0.183) | 1.6% (-12.5% to 14.5%) | 0.08 (0.07 to 0.10) | 0.68 (0.60 to 0.75) |
| store-wide rate | 453 | 0.50 | 0.148 (0.109 to 0.191) | 0 (reference) | 0.11 (0.09 to 0.13) | n/a |
| category rate | 453 | 0.64 (0.58 to 0.69) | 0.135 (0.101 to 0.173) | 8.8% (-0.4% to 17.1%) | 0.09 (0.08 to 0.11) | 0.45 (0.35 to 0.54) |
| product's own rate | 453 | 0.66 (0.60 to 0.72) | 0.131 (0.098 to 0.168) | 11.7% (1.7% to 20.7%) | 0.07 (0.06 to 0.08) | 0.55 (0.45 to 0.63) |
| product's rate, steadied | 453 | 0.69 (0.63 to 0.75) | 0.130 (0.099 to 0.167) | 12.0% (2.5% to 20.8%) | 0.07 (0.06 to 0.08) | 0.64 (0.58 to 0.70) |
| customer's own rate | 453 | 0.65 (0.58 to 0.70) | 0.145 (0.110 to 0.187) | 2.0% (-5.1% to 8.9%) | 0.11 (0.09 to 0.13) | 0.33 (0.25 to 0.41) |
| regression, ledger only | 453 | 0.72 (0.67 to 0.77) | 0.133 (0.102 to 0.169) | 10.6% (-1.8% to 19.9%) | 0.08 (0.07 to 0.10) | 0.68 (0.62 to 0.73) |
| regression, ledger and track record | 453 | 0.72 (0.67 to 0.78) | 0.130 (0.100 to 0.167) | 12.6% (0.1% to 21.7%) | 0.07 (0.06 to 0.08) | 0.72 (0.67 to 0.76) |
| true odds (ceiling) | 453 | 0.81 (0.76 to 0.85) | 0.110 (0.083 to 0.142) | 25.7% (13.9% to 35.7%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 453 | 0.67 | 0.66 | +0.01 (-0.01 to +0.03) | +0.01 (-0.02 to +0.05) | 0.10 | 0.13 |
| `product_only` | 453 | 0.69 | 0.68 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 453 | 0.67 | 0.68 | -0.01 (-0.03 to +0.02) | +0.04 (+0.00 to +0.07) | 0.09 | 0.14 |
| `full` | 453 | 0.72 | 0.72 | +0.01 (-0.01 to +0.03) | +0.02 (+0.00 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 455 | 0 | 445 | 171 / 250 ms (n=443) | 422 |
| `product_only` | 900 | 455 | 0 | 445 | 173 / 256 ms (n=443) | 868 |
| `raw` | 900 | 454 | 0 | 446 | 206 / 492 ms (n=451) | 2,986 |
| `full` | 900 | 453 | 0 | 447 | 224 / 494 ms (n=450) | 3,584 |
| `raw_stats` | 300 | 167 | 0 | 133 | 218 / 487 ms (n=164) | 3,154 |
| `raw_xml` | 300 | 167 | 0 | 133 | 232 / 498 ms (n=164) | 4,062 |
| `persona` | 300 | 166 | 0 | 134 | 242 / 571 ms (n=164) | 3,941 |

- Requests sent, retries included: 2279. Input tokens in all: 5,360,305.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
