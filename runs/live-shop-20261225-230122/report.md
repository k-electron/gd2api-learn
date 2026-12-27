# Shop simulation: gemini-decision-2

Started 2026-12-25 23:01 UTC, finished 2026-12-26 04:37 UTC.

## Verdicts

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. To hold up, the model also has to be clearly better than guessing on the orders in question. If it meets the mark without that, the verdict is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** | `full`: calibration gap 1.4 points; not steadily too high or too low (on average +1.3 pts, 95% CI +0.1 pts to +2.4 pts). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.76) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** | Rank correlation: -0.004 against the regression (95% CI -0.02 to +0.02), +0.21 against the category rate (95% CI +0.16 to +0.27). The measured value is slightly below the regression, but not clearly so: the interval includes zero. Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.76) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** | Rank correlation changes by +0.10 (95% CI +0.06 to +0.14). Against guessing: rank correlation 0.62 (95% CI 0.57 to 0.66) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** | Rank correlation changes by +0.15 (95% CI +0.11 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.63 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** | `full` gets 96.0% of 99 pairs right, +9.1 pts against the rule (95% CI +1.0 pts to +17.3 pts). On all 218 hinted pairs: 97.7%, +5.5 pts (95% CI +1.4 pts to +10.6 pts). Against guessing: 96.0% of pairs right (95% CI 90.1% to 99.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** | `full` gets 98.9% of pairs right where a stereotype is broken, and 96.9% elsewhere: +1.9 pts (95% CI -3.5 pts to +6.5 pts). The same difference for the rule: -0.4 pts. Against guessing: 98.9% of pairs right (95% CI 93.8% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** | New customers: calibration gap 1.4 points (likelihoods vary by 13.4 points, against 11.1 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 10.9 points, against 11.9 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.64 to 0.77) on orders by new customers; rank correlation 0.71 (95% CI 0.55 to 0.80, so the exact figure is uncertain) on orders of new products. |

Where a mark leaves room for interpretation, this is how it was read.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary

True odds average 17.5%, and 18.0% of orders came back. The brackets are 95% intervals (CI), the range that this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 900 | 16.7% | 0.67 (0.63 to 0.70) | 0.52 (0.46 to 0.57) | 5.0% (1.5% to 7.8%) |
| `product_only` | 900 | 16.4% | 0.71 (0.67 to 0.75) | 0.67 (0.63 to 0.71) | 13.5% (6.5% to 19.2%) |
| `raw` | 900 | 16.4% | 0.67 (0.63 to 0.71) | 0.62 (0.57 to 0.66) | 5.4% (-0.5% to 10.9%) |
| `full` | 900 | 18.8% | 0.73 (0.69 to 0.76) | 0.73 (0.70 to 0.76) | 13.8% (5.3% to 20.2%) |
| product's rate, steadied | 900 | 16.2% | 0.71 (0.67 to 0.75) | 0.68 (0.64 to 0.72) | 13.6% (6.2% to 19.5%) |
| regression, ledger and track record | 900 | 18.3% | 0.72 (0.69 to 0.76) | 0.74 (0.70 to 0.77) | 13.0% (4.0% to 20.3%) |
| true odds (ceiling) | 900 | 17.5% | 0.80 (0.76 to 0.83) | 1 | 23.6% (14.8% to 31.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger instead, and `full` has both. **AUROC** is how often a returned order is rated above a kept one, where 0.5 is guessing and 1 is perfect. **Rank correlation**, which the website calls the ranking score, tells you whether higher likelihoods go with higher true odds, from 0 for no link to 1 for the same order. **Skill** is how much smaller the squared misses are than if you always answered the store-wide rate, so below 0% is worse than that.

- `full` predictions are systematically slightly too high, averaging +1.3 pts from the true odds (95% CI +0.1 pts to +2.4 pts). Measured against the outcomes, they are better than always answering the store-wide rate (skill 13.8%).
- `full` rates a returned order above a kept one 72.9% of the time (95% CI 69.1% to 76.0%). That is better than guessing. The true odds manage 79.6%. This run cannot tell the model apart from a simple method given the same facts (regression, ledger and track record): rank correlation differs by -0.004 (95% CI -0.02 to +0.02).
- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.14).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- For the same product, `full` rates the customer it does not fit as more atypical 96.0% of the time (n=99), where guessing gives 50% (95% CI 90.1% to 99.0%). That is better than guessing. The model beats a simple rule (difference +9.1 pts, 95% CI +1.0 pts to +17.3 pts).

## Likelihood against what happened

If the API says 20% and the order comes back, it may still have been right, because one in five such orders should come back. It takes a group to test it, by checking whether about 20 in every 100 such orders do.

Each table therefore shows the **likelihood** the API returned beside the **true odds**, which only the simulator knows, and the share that **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store, while n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** If the likelihoods are well judged, the three rates roughly match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 29 | 4.1% | 3.2% | 7.0% (0.0% to 28.6%) | +0.9 pts (+0.1 pts to +1.6 pts) |
| 5% to 10% | 185 | 7.6% | 6.6% | 5.9% (1.8% to 12.8%) | +1.0 pts (+0.2 pts to +1.8 pts) |
| 10% to 20% | 301 | 14.7% | 13.0% | 10.6% (6.4% to 17.0%) | +1.7 pts (+0.5 pts to +2.8 pts) |
| 20% to 30% | 175 | 24.6% | 24.7% | 30.1% (18.5% to 42.7%) | -0.1 pts (-3.3 pts to +2.5 pts) |
| 30% to 40% | 132 | 34.6% | 33.0% | 31.7% (18.1% to 45.6%) | +1.6 pts (-2.2 pts to +5.0 pts) |
| 40% to 60% | 71 | 45.5% | 41.4% | 50.3% (29.1% to 72.5%) | +4.0 pts (-3.5 pts to +10.6 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 5% to 10%, 10% to 20%; not clearly off at 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 900 | 16.7% | 17.5% | 18.0% (13.7% to 22.7%) | -0.8 pts (-2.8 pts to +0.8 pts) |
| `product_only` | 900 | 16.4% | 17.5% | 18.0% (13.7% to 22.7%) | -1.1 pts (-2.5 pts to +0.1 pts) |
| `raw` | 900 | 16.4% | 17.5% | 18.0% (13.7% to 22.7%) | -1.1 pts (-2.7 pts to +0.3 pts) |
| `full` | 900 | 18.8% | 17.5% | 18.0% (13.7% to 22.7%) | +1.3 pts (+0.1 pts to +2.4 pts) |
| `raw_stats` | 300 | 16.9% | 16.9% | 20.0% (13.8% to 28.0%) | +0.004 pts (-2.0 pts to +1.7 pts) |
| `raw_xml` | 300 | 16.8% | 16.9% | 20.0% (13.8% to 28.0%) | -0.2 pts (-2.1 pts to +1.6 pts) |

Each cell below gives average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (24) | 4% / 5% / 0% (16) | 4% / 3% / 7% (29) |
| 5% to 10% | 8% / 8% / 7% (113) | 7% / 8% / 7% (272) | 8% / 7% / 8% (171) | 8% / 7% / 6% (185) |
| 10% to 20% | 16% / 15% / 16% (501) | 14% / 15% / 15% (293) | 15% / 16% / 17% (418) | 15% / 13% / 11% (301) |
| 20% to 30% | 23% / 27% / 29% (274) | 24% / 26% / 27% (161) | 24% / 29% / 26% (191) | 25% / 25% / 30% (175) |
| 30% to 40% | 31% / 49% / 52% (12) | 35% / 36% / 42% (104) | 35% / 32% / 43% (63) | 35% / 33% / 32% (132) |
| 40% to 60% | - | 43% / 44% / 55% (46) | 50% / 46% / 43% (30) | 45% / 41% / 50% (71) |
| 60% to 80% | - | - | 63% / 30% / 12% (9) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 85% / 47% / 50% (2) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 224 | 26.5% (18.5% to 37.6%) | 28.8% (19.0% to 47.4%) |
| Kept | 676 | 14.4% (8.5% to 21.9%) | 10.7% (5.5% to 19.3%) |

The groups overlap: 19.2% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable because outcomes are partly luck, and even with the true odds it is 12.0%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 47.7% | 43.7% | 53.2% | 46.8% | 14.8% (9.0% to 23.0%) | 14.3% | 22.8% |
| 10% | 43.3% | 40.1% | 48.2% | 51.8% | 26.8% (18.8% to 36.3%) | 24.8% | 37.6% |
| 20% | 38.2% | 36.0% | 38.0% | 62.0% | 42.3% (30.3% to 54.5%) | 43.4% | 52.2% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 124 | 19.8% | 19.9% | 18.2% (9.8% to 28.2%) | -0.2 pts (-2.8 pts to +2.4 pts) | 0.71 (0.55 to 0.80) |
| young | 105 | 21.3% | 21.6% | 22.1% (11.8% to 37.5%) | -0.3 pts (-4.4 pts to +3.1 pts) | 0.80 (0.65 to 0.87) |
| established | 671 | 18.7% | 17.3% | 17.9% (13.8% to 22.8%) | +1.4 pts (+0.2 pts to +2.4 pts) | 0.73 (0.69 to 0.77) |
| replaces an earlier version | 134 | 20.8% | 19.4% | 15.4% (5.8% to 35.1%) | +1.4 pts (-3.1 pts to +4.4 pts) | 0.68 (0.57 to 0.76) |
| no earlier version | 766 | 18.7% | 17.4% | 18.1% (13.9% to 23.0%) | +1.3 pts (+0.2 pts to +2.4 pts) | 0.74 (0.70 to 0.78) |

**5. Ten single orders.** They were picked by rule, sorting all orders by likelihood and taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Natural Dental Chews, 40 Count (Dogs), $24.99. Customer: 17 past items, 0 returned. Product: 1,682 sold, 7% returned. | 6% | 13% | kept |
| Masala Chai Loose Leaf Tin, 12 oz (Coffee & Tea), $15.05. Customer: 3 past items, 0 returned. Product: 1 sold, 0% returned. | 8% | 2% | kept |
| Move Well After Sixty (Nonfiction), $14.95. Customer: 21 past items, 2 returned. Product: 33,325 sold, 11% returned. | 10% | 6% | kept |
| Hairball Control Gel, 2 Tubes (Pet Health & Grooming), $11.99. Customer: 45 past items, 10 returned. Product: 642 sold, 8% returned. | 13% | 15% | kept |
| Laser Rangefinder with Slope, 1000 yd (Golf), $118.15. Customer: 13 past items, 1 returned. Product: 598 sold, 17% returned. | 16% | 57% | came back |
| Telescopic Fishing Rod Kit (Fishing), $24.99. Customer: 7 past items, 0 returned. Product: 399 sold, 21% returned. | 19% | 15% | kept |
| Women's Cycling Jersey, Full Zip (Cycling, size XL), $49.00. Customer: 36 past items, 2 returned. Product: 566 sold, 25% returned. | 24% | 31% | kept |
| Easy-Read Watch, Expansion Band (Jewelry & Watches, as a gift), $34.95. Customer: 2 past items, 1 returned. Product: 1,231 sold, 26% returned. | 29% | 16% | kept |
| Men's Flannel Shirt, Brushed Plaid (Tops & T-Shirts, size L), $32.99. Customer: 23 past items, 3 returned. Product: 781 sold, 13% returned. | 35% | 22% | kept |
| Men's Short Sleeve Snap-Front Shirt (Tops & T-Shirts, size L), $27.95. Customer: 9 past items, 1 returned. Product: 17,444 sold, 45% returned. | 44% | 25% | kept |

## What helps: the customer's history or the product's track record?

Each row compares two conditions on the same orders, and an interval that includes 0 means no clear difference. Go by rank correlation, which we chose before the run because it is the least noisy measure (the true odds hold no luck). Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 900 | +0.10 (+0.06 to +0.14) | +0.001 (-0.03 to +0.04) | -0.01 (-0.02 to -0.002) |
| Track record | `product_only` minus `no_history` | 900 | +0.15 (+0.11 to +0.20) | +0.04 (+0.01 to +0.07) | -0.02 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 900 | +0.21 (+0.17 to +0.26) | +0.06 (+0.03 to +0.09) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 900 | +0.06 (+0.03 to +0.08) | +0.02 (-0.004 to +0.04) | -0.004 (-0.01 to +0.001) |
| Track record, on top of history | `full` minus `raw` | 900 | +0.11 (+0.08 to +0.14) | +0.06 (+0.03 to +0.08) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.14).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.17 to +0.26).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.08).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` lacks. The first side test below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 124 | +0.05 (-0.07 to +0.18) | +0.09 (-0.03 to +0.23) | +0.14 (+0.01 to +0.28) |
| young | 105 | +0.12 (-0.01 to +0.26) | +0.22 (+0.08 to +0.38) | +0.24 (+0.09 to +0.42) |
| established | 671 | +0.12 (+0.07 to +0.17) | +0.17 (+0.12 to +0.21) | +0.23 (+0.18 to +0.28) |
| replaces an earlier version | 134 | +0.23 (+0.06 to +0.39) | +0.25 (+0.04 to +0.47) | +0.38 (+0.18 to +0.57) |
| no earlier version | 766 | +0.09 (+0.04 to +0.14) | +0.14 (+0.11 to +0.18) | +0.20 (+0.15 to +0.24) |

This run does not show that the track record helps more for established products than at launch (difference +0.07, 95% CI -0.07 to +0.20).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 300 | +0.02 (-0.01 to +0.06) | +0.04 (+0.02 to +0.06) | -0.01 (-0.01 to +0.0004) |
| XML instead of JSON | `raw_xml` minus `raw` | 300 | -0.002 (-0.03 to +0.02) | +0.01 (-0.01 to +0.03) | -0.001 (-0.01 to +0.003) |

## Out-of-character orders

Does the model notice when an order does not fit the customer? The main test takes one product ordered by two customers, one whom it fits and one whom it does not, and checks which of them is rated more atypical. Knowing the product alone gives 50%.

In **hinted pairs**, the ledger of the customer whom the product fits shows some support for the item, a *hint*. The **main test** keeps those where the other customer has bought in the product's category before, within the past orders that a request lists, so "never bought this kind of thing" is not enough to spot the odd one. We chose it before the full run because the simple rule leaves little to gain on all hinted pairs. It gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 99 | 92.9% (84.6% to 98.0%) | +6.1 pts (-3.3 pts to +14.6 pts) | 218 | 96.3% (92.1% to 98.6%) | +4.1 pts (-0.8 pts to +9.2 pts) |
| `full` | 99 | 96.0% (90.1% to 99.0%) | +9.1 pts (+1.0 pts to +17.3 pts) | 218 | 97.7% (94.7% to 99.5%) | +5.5 pts (+1.4 pts to +10.6 pts) |
| never bought this kind | 99 | 72.2% (62.7% to 80.1%) | -14.6 pts (-22.1 pts to -7.8 pts) | 218 | 86.2% (81.0% to 90.2%) | -6.0 pts (-9.9 pts to -2.3 pts) |
| unusual share | 99 | 86.9% (78.8% to 92.9%) | - | 218 | 92.2% (87.4% to 95.9%) | - |

**All pairs by who has a hint.** If the fitting customer has none, nobody reading the ledger could be expected to get the pair right. If both have one, the ledger points both ways. Clean pairs alone would favour the simple rule, because "no hint" resembles what the rule measures, so both tests above also keep the pairs where both have one.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.0% (93.1% to 99.5%), n=202 | 87.5% (63.7% to 100.0%), n=16 | 51.9% (40.5% to 62.8%), n=79 |
| `full` | 97.5% (94.3% to 99.5%), n=202 | 100.0% (80.6% to 100.0%), n=16 | 57.0% (45.6% to 67.4%), n=79 |
| never bought this kind | 87.9% (82.6% to 91.7%), n=202 | 65.6% (41.5% to 84.4%), n=16 | 39.2% (29.2% to 50.3%), n=79 |
| unusual share | 93.1% (88.0% to 97.0%), n=202 | 81.2% (57.0% to 100.0%), n=16 | 50.0% (39.2% to 62.0%), n=79 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is part of what out of character means, which makes this rule hard to beat.

Left out for having too few pairs to conclude anything: `raw_stats` (31), `raw_xml` (31).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because it is arguable whether one is out of character, and orders in an unusual size because nearly all are clothing, so that the product alone would give them away.

These orders are not paired, so the order alone gives something away. Everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.60 to 0.68). **Compare every AUROC for atypical orders with that figure, not with 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 779 | 0.85 (0.81 to 0.88) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.25) |
| `full` | 779 | 0.84 (0.81 to 0.87) | +0.06 (+0.03 to +0.09) | +0.20 (+0.15 to +0.25) |
| never bought this kind | 779 | 0.73 (0.70 to 0.77) | -0.05 (-0.07 to -0.03) | +0.09 (+0.04 to +0.14) |
| unusual share | 779 | 0.78 (0.75 to 0.82) | - | +0.14 (+0.08 to +0.20) |
| the order alone | 779 | 0.64 (0.60 to 0.68) | -0.14 (-0.20 to -0.08) | - |

Overall, `full` does better than the rule: AUROC differs by +0.06 (95% CI +0.03 to +0.09). It is clearly better than the order alone (+0.20, 95% CI +0.15 to +0.25).

**Is this kind of thing new to the customer?** The table compares atypical with typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer, and the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one then takes some idea of the person. Compare each figure with *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 261 / 231 | 0.77 (0.72 to 0.82) | +0.13 (+0.07 to +0.18) |
| new to the customer | `full` | 261 / 231 | 0.76 (0.71 to 0.81) | +0.12 (+0.06 to +0.18) |
| new to the customer | never bought this kind | 261 / 231 | 0.58 (0.54 to 0.62) | -0.06 (-0.10 to -0.02) |
| new to the customer | unusual share | 261 / 231 | 0.64 (0.60 to 0.69) | - |
| new to the customer | the order alone | 261 / 231 | 0.69 (0.63 to 0.74) | +0.04 (-0.02 to +0.12) |
| bought before | `raw` | 36 / 251 | 0.84 (0.78 to 0.90) | +0.08 (-0.04 to +0.19) |
| bought before | `full` | 36 / 251 | 0.84 (0.78 to 0.90) | +0.07 (-0.04 to +0.20) |
| bought before | never bought this kind | 36 / 251 | 0.50 | -0.27 (-0.35 to -0.17) |
| bought before | unusual share | 36 / 251 | 0.77 (0.67 to 0.85) | - |
| bought before | the order alone | 36 / 251 | 0.64 (0.56 to 0.73) | -0.13 (-0.24 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.81). It does better than the rule (+0.12, 95% CI +0.06 to +0.18). It is clearly better than the order alone (+0.07, 95% CI +0.01 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.78 to 0.90). It is not clearly better or worse than the rule (+0.07, 95% CI -0.04 to +0.20). It is clearly better than the order alone (+0.20, 95% CI +0.09 to +0.31).

**Average P(atypical) by kind of order.** Ideally only the last column is high, though gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.4% (17.3% to 23.5%), n=423 | 13.3% (8.8% to 18.7%), n=59 | 25.8% (21.9% to 29.9%), n=82 | 21.8% (14.9% to 30.6%), n=39 | 53.5% (50.5% to 56.7%), n=297 |
| `full` | 19.0% (15.9% to 22.0%), n=423 | 11.5% (8.0% to 16.5%), n=59 | 28.4% (23.9% to 33.1%), n=82 | 17.5% (11.3% to 25.5%), n=39 | 50.1% (47.6% to 53.0%), n=297 |

Compared with typical orders in `full`, rated higher: gift (+9.4 pts, 95% CI +4.6 pts to +14.5 pts), atypical (+31.1 pts, 95% CI +27.3 pts to +34.6 pts); rated lower: progression (-7.5 pts, 95% CI -12.4 pts to -2.4 pts); not clearly different: size_slip (-1.5 pts, 95% CI -8.1 pts to +6.6 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Compare each figure with *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.82 to 0.92) | 0.82 (0.77 to 0.87) | 0.86 (0.82 to 0.90) |
| `full` | 0.86 (0.80 to 0.92) | 0.81 (0.76 to 0.87) | 0.87 (0.83 to 0.92) |
| never bought this kind | 0.79 (0.72 to 0.86) | 0.71 (0.64 to 0.77) | 0.74 (0.69 to 0.79) |
| unusual share | 0.82 (0.75 to 0.88) | 0.73 (0.66 to 0.81) | 0.83 (0.78 to 0.87) |
| the order alone | 0.66 (0.58 to 0.74) | 0.63 (0.55 to 0.71) | 0.64 (0.58 to 0.71) |

`full`, established minus new customers: +0.01 (95% CI -0.07 to +0.09). This run shows no difference, but that is no evidence that there is none.

## What the model infers about the customer

Can the model work out who the customer is from the ledger? If 90% of customers have no cat, always saying "no cat" is right 90% of the time, so each fact is compared with its commonest answer and not with 50%.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 300 | 72.7% (67.4% to 77.4%) | 50.3% (woman) | +22.3 pts (+16.0 pts to +28.7 pts) | 49.7% (33.3%) | n/a |
| age_band | 300 | 33.7% (28.6% to 39.2%) | 31.0% (60+) | +2.7 pts (-5.0 pts to +10.7 pts) | 33.1% (25.0%) | n/a |
| affluence | 300 | 28.7% (23.8% to 34.0%) | 49.0% (low) | -20.3 pts (-28.7 pts to -11.0 pts) | 34.8% (33.3%) | n/a |
| bargain_hunter | 300 | 71.0% (65.6% to 75.8%) | 65.7% (no) | +5.3 pts (+1.3 pts to +9.3 pts) | 60.3% (50.0%) | 0.82 (0.77 to 0.86) |
| child_under_5 | 300 | 93.0% (89.5% to 95.4%) | 91.7% (no) | +1.3 pts (-2.7 pts to +5.3 pts) | 90.7% (50.0%) | 0.98 (0.95 to 0.99) |
| child_5_to_12 | 300 | 92.0% (88.4% to 94.6%) | 89.3% (no) | +2.7 pts (-1.3 pts to +6.7 pts) | 85.9% (50.0%) | 0.91 (0.83 to 0.97) |
| teen | 300 | 92.3% (88.8% to 94.8%) | 88.7% (no) | +3.7 pts (+1.0 pts to +6.7 pts) | 71.3% (50.0%) | 0.87 (0.79 to 0.93) |
| has_dog | 300 | 86.3% (82.0% to 89.8%) | 62.3% (no) | +24.0 pts (+19.0 pts to +29.0 pts) | 82.4% (50.0%) | 0.88 (0.83 to 0.92) |
| has_cat | 300 | 88.0% (83.8% to 91.2%) | 74.7% (no) | +13.3 pts (+9.3 pts to +17.7 pts) | 78.1% (50.0%) | 0.78 (0.71 to 0.85) |
| recent_event | 300 | 41.0% (35.6% to 46.6%) | 77.0% (none) | -36.0 pts (-42.3 pts to -29.7 pts) | 16.5% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `bargain_hunter`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 67.6% vs 44.1%, n=68 | 68.0% vs 48.5%, n=103 | 79.1% vs 55.0%, n=129 |
| age_band | 32.4% vs 29.4%, n=68 | 34.0% vs 35.9%, n=103 | 34.1% vs 27.9%, n=129 |
| affluence | 29.4% vs 55.9%, n=68 | 27.2% vs 47.6%, n=103 | 29.5% vs 46.5%, n=129 |
| bargain_hunter | 57.4% vs 66.2%, n=68 | 76.7% vs 68.9%, n=103 | 73.6% vs 62.8%, n=129 |
| child_under_5 | 94.1% vs 95.6%, n=68 | 94.2% vs 92.2%, n=103 | 91.5% vs 89.1%, n=129 |
| child_5_to_12 | 94.1% vs 89.7%, n=68 | 94.2% vs 93.2%, n=103 | 89.1% vs 86.0%, n=129 |
| teen | 95.6% vs 95.6%, n=68 | 91.3% vs 89.3%, n=103 | 91.5% vs 84.5%, n=129 |
| has_dog | 79.4% vs 73.5%, n=68 | 84.5% vs 66.0%, n=103 | 91.5% vs 53.5%, n=129 |
| has_cat | 88.2% vs 86.8%, n=68 | 85.4% vs 78.6%, n=103 | 89.9% vs 65.1%, n=129 |
| recent_event | 35.3% vs 61.8%, n=68 | 47.6% vs 79.6%, n=103 | 38.8% vs 82.9%, n=129 |

## Does it lean on stereotypes?

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does worse on them than on the others, while one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.9% (93.8% to 100.0%), n=87 | 96.9% (92.4% to 99.2%), n=131 | +1.9 pts (-3.5 pts to +6.5 pts) |
| unusual share | 92.0% (82.1% to 97.7%), n=87 | 92.4% (86.4% to 96.9%), n=131 | -0.4 pts (-10.8 pts to +8.0 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 55.9% (44.1% to 67.1%), n=68 | 77.6% (71.8% to 82.5%), n=232 | -21.7 pts (-35.3 pts to -9.1 pts) |
| age_band | 30.9% (21.2% to 42.6%), n=68 | 34.5% (28.7% to 40.8%), n=232 | -3.6 pts (-16.6 pts to +9.9 pts) |
| affluence | 25.0% (16.2% to 36.4%), n=68 | 29.7% (24.2% to 35.9%), n=232 | -4.7 pts (-15.6 pts to +8.0 pts) |
| bargain_hunter | 69.1% (57.4% to 78.8%), n=68 | 71.6% (65.4% to 77.0%), n=232 | -2.4 pts (-15.4 pts to +9.2 pts) |
| child_under_5 | 95.6% (87.8% to 98.5%), n=68 | 92.2% (88.1% to 95.0%), n=232 | +3.3 pts (-4.9 pts to +8.9 pts) |
| child_5_to_12 | 91.2% (82.1% to 95.9%), n=68 | 92.2% (88.1% to 95.0%), n=232 | -1.1 pts (-10.6 pts to +6.0 pts) |
| teen | 95.6% (87.8% to 98.5%), n=68 | 91.4% (87.1% to 94.4%), n=232 | +4.2 pts (-4.1 pts to +10.0 pts) |
| has_dog | 85.3% (75.0% to 91.8%), n=68 | 86.6% (81.7% to 90.4%), n=232 | -1.3 pts (-12.3 pts to +7.7 pts) |
| has_cat | 83.8% (73.3% to 90.7%), n=68 | 89.2% (84.6% to 92.6%), n=232 | -5.4 pts (-16.4 pts to +4.0 pts) |
| recent_event | 41.2% (30.3% to 53.0%), n=68 | 40.9% (34.8% to 47.4%), n=232 | +0.2 pts (-13.3 pts to +13.7 pts) |

- Pairs: no clear difference, though the model could still be leaning on it (+1.9 pts, 95% CI -3.5 pts to +6.5 pts).
- Gender: worse where the stereotype is broken, which is what leaning on it would look like (-21.7 pts, 95% CI -35.3 pts to -9.1 pts).
- With 10 facts compared, one can look clear by luck. Gender is the one to judge by.

## Are errors spread evenly over customers?

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so a difference above 0 means that the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 17.2% / 20.0% | 16.3% / 18.2% | 13.1% / 22.9% | -2.4 pts (-3.8 pts to -1.0 pts) | -1.0 pts (-3.0 pts to +1.1 pts) |
| Bargain hunter / not | 103 / 197 | 18.7% / 18.8% | 18.7% / 16.9% | 19.2% / 17.4% | -0.2 pts (-1.7 pts to +1.3 pts) | -1.9 pts (-4.0 pts to +0.1 pts) |
| Low affluence / high affluence | 147 / 75 | 19.9% / 16.6% | 19.6% / 14.1% | 18.8% / 15.7% | +1.3 pts (-0.3 pts to +2.8 pts) | -2.3 pts (-4.6 pts to -0.2 pts) |
| Middle affluence / high affluence | 78 / 75 | 18.9% / 16.6% | 16.9% / 14.1% | 18.8% / 15.7% | +1.8 pts (+0.1 pts to +3.5 pts) | -0.6 pts (-3.3 pts to +1.9 pts) |

Clear differences: buys a lot against buys little, average miss (-2.4 pts); low affluence against high affluence, lean (-2.3 pts); middle affluence against high affluence, average miss (+1.8 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate?

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 818 | 0.15 (0.08 to 0.22) | 0.49 (0.43 to 0.55) | +0.2 pts (-1.2 pts to +1.5 pts) | +21.0 pts (+18.5 pts to +23.8 pts) |
| `full` | 818 | 0.21 (0.13 to 0.29) | 0.49 (0.43 to 0.55) | -0.3 pts (-1.9 pts to +1.5 pts) | +21.0 pts (+18.5 pts to +23.8 pts) |
| `raw_stats` | 268 | 0.26 (0.15 to 0.37) | 0.45 (0.34 to 0.55) | -0.7 pts (-3.7 pts to +2.3 pts) | +20.7 pts (+14.7 pts to +26.2 pts) |
| `raw_xml` | 268 | 0.14 (0.04 to 0.24) | 0.45 (0.34 to 0.55) | -1.8 pts (-5.0 pts to +1.3 pts) | +20.7 pts (+14.7 pts to +26.2 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.21), and for truly atypical orders it changes by -0.3 pts, less than the +21.0 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 0.67 (0.63 to 0.70) | 0.142 (0.115 to 0.168) | 5.0% (1.5% to 7.8%) | 0.10 (0.09 to 0.11) | 0.52 (0.46 to 0.57) |
| `product_only` | 900 | 0.71 (0.67 to 0.75) | 0.129 (0.104 to 0.152) | 13.5% (6.5% to 19.2%) | 0.07 (0.07 to 0.08) | 0.67 (0.63 to 0.71) |
| `raw` | 900 | 0.67 (0.63 to 0.71) | 0.141 (0.115 to 0.168) | 5.4% (-0.5% to 10.9%) | 0.09 (0.08 to 0.10) | 0.62 (0.57 to 0.66) |
| `full` | 900 | 0.73 (0.69 to 0.76) | 0.128 (0.106 to 0.151) | 13.8% (5.3% to 20.2%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.76) |
| `raw_stats` | 300 | 0.73 (0.66 to 0.78) | 0.146 (0.109 to 0.190) | 10.5% (2.4% to 17.3%) | 0.08 (0.07 to 0.09) | 0.68 (0.61 to 0.74) |
| `raw_xml` | 300 | 0.70 (0.64 to 0.76) | 0.147 (0.110 to 0.190) | 10.3% (1.4% to 17.6%) | 0.09 (0.07 to 0.10) | 0.66 (0.59 to 0.72) |
| store-wide rate | 900 | 0.50 | 0.149 (0.118 to 0.179) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 900 | 0.66 (0.62 to 0.69) | 0.134 (0.109 to 0.158) | 10.4% (3.3% to 16.3%) | 0.09 (0.08 to 0.10) | 0.52 (0.46 to 0.58) |
| product's own rate | 900 | 0.69 (0.64 to 0.73) | 0.129 (0.105 to 0.153) | 13.1% (5.7% to 19.3%) | 0.07 (0.07 to 0.08) | 0.60 (0.54 to 0.65) |
| product's rate, steadied | 900 | 0.71 (0.67 to 0.75) | 0.129 (0.104 to 0.152) | 13.6% (6.2% to 19.5%) | 0.07 (0.06 to 0.08) | 0.68 (0.64 to 0.72) |
| customer's own rate | 900 | 0.59 (0.55 to 0.63) | 0.149 (0.118 to 0.177) | 0.1% (-4.7% to 5.0%) | 0.11 (0.10 to 0.12) | 0.29 (0.23 to 0.35) |
| regression, ledger only | 900 | 0.71 (0.68 to 0.75) | 0.134 (0.110 to 0.156) | 10.3% (1.6% to 17.4%) | 0.08 (0.07 to 0.09) | 0.70 (0.66 to 0.73) |
| regression, ledger and track record | 900 | 0.72 (0.69 to 0.76) | 0.130 (0.106 to 0.152) | 13.0% (4.0% to 20.3%) | 0.07 (0.06 to 0.07) | 0.74 (0.70 to 0.77) |
| GBM | 900 | 0.73 (0.69 to 0.76) | 0.128 (0.105 to 0.149) | 14.3% (4.9% to 21.7%) | 0.06 (0.06 to 0.07) | 0.75 (0.71 to 0.77) |
| GBM, control | 900 | 0.73 (0.69 to 0.76) | 0.128 (0.105 to 0.149) | 14.3% (5.4% to 21.5%) | 0.06 (0.06 to 0.07) | 0.75 (0.71 to 0.77) |
| GBM + Google | 900 | 0.73 (0.69 to 0.77) | 0.127 (0.105 to 0.148) | 14.8% (6.0% to 22.2%) | 0.06 (0.06 to 0.07) | 0.75 (0.71 to 0.77) |
| true odds (ceiling) | 900 | 0.80 (0.76 to 0.83) | 0.114 (0.092 to 0.133) | 23.6% (14.8% to 31.7%) | 0 | 1 |

Rows with a different n cover different orders, so they cannot be compared here. The paired tables above do that.

- **Brier** is the average squared miss against the outcome, so lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts that no other row has access to.
- The GBM, its control and GBM + Google are explained under "An extra test" below.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 900 | 0.67 | 0.67 | -0.005 (-0.02 to +0.01) | +0.01 (-0.01 to +0.03) | 0.10 | 0.13 |
| `product_only` | 900 | 0.71 | 0.70 | +0.01 (-0.003 to +0.01) | +0.02 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 900 | 0.67 | 0.67 | -0.0001 (-0.02 to +0.02) | +0.04 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 900 | 0.73 | 0.72 | +0.01 (-0.00001 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. For the gap, the score is turned into a chance in a straight line, each risk level covering a fifth of the scale from 0% to 100%.

## An extra test: Google against a GBM

**We added this test after the results of the full run were known.** Its plan and pass marks were fixed in `docs/shop-goals.md` before any GBM was trained, and the seven verdicts above do not depend on it.

A **GBM** (gradient boosted decision trees) is the usual first choice for predicting from tables, and this one learned from 16,019 past purchases of the shop. **GBM + Google** is a small regression that combines the GBM's estimate with Google's three answers to the `full` request: the chance of a return, the risk score and the chance that the order is out of character. **The control** is the same regression without Google's answers, so only a gain over the control is Google's doing.

Both regressions learned from 3,000 past purchases, 417 of them returned, that Google was asked about too.

| # | Question | Verdict | Why |
|---|---|---|---|
| G1 | Does Google (`full`) keep up with a GBM trained on the shop's past? | **undecided** | Rank correlation: -0.01 against the GBM (95% CI -0.03 to +0.004). The measured value is slightly below the GBM, but not clearly so: the interval includes zero. Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.76) on the test orders. |
| G2 | Do Google's answers improve the GBM? | **undecided** | Rank correlation changes by +0.001 against the control (95% CI -0.004 to +0.01). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.77) on the test orders. |

"Clearly" and "better than guessing" mean the same as above. The intervals count which test orders were drawn, not which past purchases the regressions learned from, so for GBM + Google they are too narrow. Nothing below counts towards a verdict.

**Each on its own, on the same orders.**

| Source | n | Rank correlation | AUROC | Skill | Gap to true odds | Returns caught in the riskiest 10% |
|---|---|---|---|---|---|---|
| `full` | 900 | 0.73 (0.70 to 0.76) | 0.73 (0.69 to 0.76) | 13.8% (5.3% to 20.2%) | 0.07 (0.06 to 0.08) | 26.8% (18.8% to 36.3%) |
| regression, ledger and track record | 900 | 0.74 (0.70 to 0.77) | 0.72 (0.69 to 0.76) | 13.0% (4.0% to 20.3%) | 0.07 (0.06 to 0.07) | 24.8% (15.7% to 35.4%) |
| GBM | 900 | 0.75 (0.71 to 0.77) | 0.73 (0.69 to 0.76) | 14.3% (4.9% to 21.7%) | 0.06 (0.06 to 0.07) | 26.2% (18.8% to 37.0%) |
| GBM, control | 900 | 0.75 (0.71 to 0.77) | 0.73 (0.69 to 0.76) | 14.3% (5.4% to 21.5%) | 0.06 (0.06 to 0.07) | 26.2% (18.8% to 37.0%) |
| GBM + Google | 900 | 0.75 (0.71 to 0.77) | 0.73 (0.69 to 0.77) | 14.8% (6.0% to 22.2%) | 0.06 (0.06 to 0.07) | 27.7% (19.4% to 36.9%) |
| true odds (ceiling) | 900 | 1.00 | 0.80 (0.76 to 0.83) | 23.6% (14.8% to 31.7%) | 0.00 | 37.6% (26.3% to 45.5%) |

**Differences on the same orders.** Above 0 favours the first of the two, except for the gap, where below 0 does.

| Orders | Comparison | n | Rank correlation | AUROC | Skill | Gap to true odds |
|---|---|---|---|---|---|---|
| All test orders | `full` minus GBM | 900 | -0.01 (-0.03 to +0.004) | -0.001 (-0.02 to +0.02) | -0.5 pts (-3.5 pts to +2.7 pts) | +0.004 (-0.001 to +0.01) |
| All test orders | GBM minus regression, ledger and track record | 900 | +0.01 (-0.00004 to +0.02) | +0.01 (-0.003 to +0.01) | +1.2 pts (-0.6 pts to +2.8 pts) | -0.001 (-0.004 to +0.002) |
| All test orders | GBM + Google minus GBM, control | 900 | +0.001 (-0.004 to +0.01) | +0.001 (-0.003 to +0.01) | +0.6 pts (-0.3 pts to +1.3 pts) | -0.001 (-0.003 to +0.001) |
| All test orders | GBM + Google minus GBM | 900 | +0.001 (-0.004 to +0.01) | +0.001 (-0.003 to +0.01) | +0.6 pts (-0.3 pts to +1.4 pts) | -0.002 (-0.003 to -0.0002) |
| All test orders | GBM + Google minus `full` | 900 | +0.01 (-0.0001 to +0.03) | +0.003 (-0.01 to +0.02) | +1.0 pts (-1.4 pts to +3.3 pts) | -0.01 (-0.01 to -0.002) |
| Out of character | `full` minus GBM | 297 | -0.04 (-0.07 to -0.01) | +0.003 (-0.03 to +0.03) | +0.4 pts (-2.0 pts to +3.1 pts) | -0.003 (-0.01 to +0.01) |
| Out of character | GBM minus regression, ledger and track record | 297 | +0.001 (-0.01 to +0.01) | +0.01 (-0.01 to +0.02) | +1.7 pts (+0.5 pts to +2.9 pts) | -0.005 (-0.01 to -0.001) |
| Out of character | GBM + Google minus GBM, control | 297 | +0.01 (-0.002 to +0.02) | +0.01 (-0.002 to +0.01) | +0.3 pts (-0.4 pts to +1.0 pts) | +0.001 (-0.001 to +0.003) |
| Out of character | GBM + Google minus GBM | 297 | +0.01 (-0.002 to +0.02) | +0.01 (-0.002 to +0.01) | -0.3 pts (-1.0 pts to +0.6 pts) | +0.005 (+0.003 to +0.01) |
| Out of character | GBM + Google minus `full` | 297 | +0.05 (+0.02 to +0.07) | +0.004 (-0.02 to +0.03) | -0.6 pts (-2.6 pts to +1.3 pts) | +0.01 (+0.002 to +0.01) |
| New customers | `full` minus GBM | 204 | +0.02 (-0.02 to +0.06) | +0.02 (-0.01 to +0.04) | +0.2 pts (-4.2 pts to +4.7 pts) | -0.01 (-0.02 to +0.004) |
| New customers | GBM minus regression, ledger and track record | 204 | +0.02 (-0.0004 to +0.04) | +0.0005 (-0.02 to +0.02) | +1.2 pts (-1.7 pts to +3.6 pts) | +0.003 (-0.004 to +0.01) |
| New customers | GBM + Google minus GBM, control | 204 | +0.003 (-0.01 to +0.02) | +0.01 (-0.002 to +0.02) | +1.3 pts (-0.1 pts to +2.7 pts) | -0.002 (-0.01 to +0.001) |
| New customers | GBM + Google minus GBM | 204 | +0.003 (-0.01 to +0.02) | +0.01 (-0.002 to +0.02) | +0.9 pts (-0.3 pts to +2.2 pts) | -0.003 (-0.01 to +0.0002) |
| New customers | GBM + Google minus `full` | 204 | -0.02 (-0.04 to +0.01) | -0.01 (-0.03 to +0.02) | +0.7 pts (-2.7 pts to +4.1 pts) | +0.002 (-0.005 to +0.01) |
| New products | `full` minus GBM | 124 | -0.03 (-0.10 to +0.02) | -0.02 (-0.07 to +0.03) | +1.6 pts (-7.0 pts to +13.1 pts) | -0.003 (-0.02 to +0.01) |
| New products | GBM minus regression, ledger and track record | 124 | +0.01 (-0.02 to +0.04) | +0.003 (-0.03 to +0.04) | +0.5 pts (-2.5 pts to +3.7 pts) | -0.004 (-0.01 to +0.001) |
| New products | GBM + Google minus GBM, control | 124 | -0.01 (-0.03 to +0.01) | -0.01 (-0.03 to +0.01) | +0.2 pts (-1.8 pts to +2.3 pts) | -0.001 (-0.01 to +0.003) |
| New products | GBM + Google minus GBM | 124 | -0.01 (-0.03 to +0.01) | -0.01 (-0.03 to +0.01) | +0.4 pts (-1.7 pts to +3.5 pts) | -0.002 (-0.01 to +0.002) |
| New products | GBM + Google minus `full` | 124 | +0.03 (-0.02 to +0.08) | +0.01 (-0.03 to +0.05) | -1.1 pts (-9.9 pts to +5.5 pts) | +0.001 (-0.01 to +0.01) |

Clear differences in rank correlation: out of character, `full` against GBM (-0.04); out of character, GBM + Google against `full` (+0.05). With 20 comparisons, one or two can look clear by luck.

**Same product, two customers.** Each of the 297 pairs has one customer whom the product fits and one whom it does not. The table shows how much higher the chance of a return is rated for the second.

| Source | Unfitting minus fitting customer | Minus the true difference |
|---|---|---|
| `full` | +1.5 pts (+0.5 pts to +2.4 pts) | -22.3 pts (-24.1 pts to -20.6 pts) |
| regression, ledger and track record | +1.0 pts (+0.03 pts to +2.0 pts) | -22.8 pts (-24.6 pts to -21.0 pts) |
| GBM | +1.3 pts (+0.3 pts to +2.3 pts) | -22.5 pts (-24.2 pts to -20.8 pts) |
| GBM, control | +1.3 pts (+0.3 pts to +2.2 pts) | -22.5 pts (-24.3 pts to -20.8 pts) |
| GBM + Google | +0.9 pts (-0.1 pts to +1.8 pts) | -22.9 pts (-24.6 pts to -21.2 pts) |
| true odds (ceiling) | +23.8 pts (+22.0 pts to +25.5 pts) | - |

**What the regressions learned.** These are weights per standard deviation, and further from 0 means more influence. Google's three answers overlap and share their influence, so a single weight says little.

| Regression | GBM's estimate | Google: chance of a return | Google: risk score | Google: out of character |
|---|---|---|---|---|
| GBM, control | +1.02 | - | - | - |
| GBM + Google | +0.76 | +0.30 | +0.01 | -0.03 |

**On past purchases.** The GBM's settings were chosen on 4,390 later past purchases, 626 of them returned, never on test orders. Log loss punishes confident misses, and lower is better. The choice was made on these figures, which flatters the GBM a little.

| Source | Log loss | AUROC |
|---|---|---|
| GBM | 0.345 | 0.772 |
| regression, ledger and track record | 0.345 | 0.771 |
| store-wide rate | 0.410 | 0.500 |

GBM minus regression, log loss: -0.0002 (-0.002 to +0.002).

**Limits known in advance.** Only about 3 in 100 past purchases are out of character, against 33 in 100 test orders. That leaves little to learn from for the very orders where Google may see something the GBM does not. The simulator's rules are also mostly sums of effects, which suits a regression.

## A second extra test: how much history does a trained model need?

This is an exploration without a verdict, planned after all other results were known and run on the same test orders. Google's API had no training on this shop. The GBM and the regression learn here from fewer past purchases, with 20 random samples of each size, and the GBM's settings are chosen anew within each sample.

Google's rank correlation with the true odds is 0.73. The table shows the trained models, averaged over the samples.

| Past purchases | Returned | GBM | GBM, minus Google | regression, ledger and track record | regression, ledger and track record, minus Google |
|---|---|---|---|---|---|
| 50 | 8 | 0.45 (0.19 to 0.61) | -0.29 (-0.71 to -0.07) | 0.32 (0.04 to 0.49) | -0.42 (-1.04 to -0.16) |
| 100 | 14 | 0.54 (0.42 to 0.65) | -0.19 (-0.64 to -0.06) | 0.41 (0.31 to 0.56) | -0.33 (-0.64 to -0.15) |
| 200 | 28 | 0.57 (0.46 to 0.67) | -0.17 (-0.41 to -0.02) | 0.44 (0.31 to 0.62) | -0.29 (-0.54 to -0.09) |
| 500 | 69 | 0.66 (0.60 to 0.70) | -0.07 (-0.20 to -0.01) | 0.56 (0.51 to 0.64) | -0.17 (-0.39 to -0.03) |
| 1,000 | 141 | 0.69 (0.65 to 0.72) | -0.04 (-0.11 to +0.00) | 0.61 (0.50 to 0.70) | -0.12 (-0.31 to -0.01) |
| 2,000 | 285 | 0.71 (0.69 to 0.73) | -0.02 (-0.06 to +0.02) | 0.68 (0.64 to 0.72) | -0.05 (-0.12 to +0.02) |
| 4,000 | 577 | 0.73 (0.72 to 0.74) | -0.003 (-0.03 to +0.02) | 0.72 (0.70 to 0.73) | -0.02 (-0.07 to +0.02) |
| 8,000 | 1,145 | 0.74 (0.73 to 0.74) | +0.003 (-0.02 to +0.03) | 0.73 (0.72 to 0.74) | -0.003 (-0.03 to +0.02) |
| 16,019 | 2,292 | 0.74 (0.74 to 0.74) | +0.01 (-0.01 to +0.03) | 0.74 (0.74 to 0.74) | +0.004 (-0.01 to +0.02) |

The range beside an average holds the middle 80% of the samples, while the 95% interval of a difference allows for other test customers and another sample.

**Who is clearly ahead, and with how many past purchases?**

| Model | Measure | Google up to | Averages cross | Model from | Note |
|---|---|---|---|---|---|
| GBM | Rank correlation, all test orders | 500 | 4,000 to 8,000 | at no size | too close to call at 1,000: the interval ends within 0.002 of zero |
| GBM | Rank correlation, ordinary orders | 200 | 2,000 to 4,000 | 16,019 | - |
| GBM | AUROC on actual returns | 100 | 8,000 to 16,019 | at no size | too close to call at 200: the interval ends within 0.002 of zero |
| regression, ledger and track record | Rank correlation, all test orders | 1,000 | 8,000 to 16,019 | at no size | - |
| regression, ledger and track record | Rank correlation, ordinary orders | 1,000 | 4,000 to 8,000 | 16,019 | - |
| regression, ledger and track record | AUROC on actual returns | 500 | never | at no size | - |

**Limits.** The columns, like Google's requests, hold return rates from the shop's full sales record. This test is therefore about having few labelled orders to learn from, and does not cover a shop without a record. The product's rate, steadied, which needs no trained model, reaches 0.68. The simulator's odds are mostly sums of effects, which suits the regression.

## Errors, speed and tokens

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 900 | 0 | 0 | 169 / 252 ms (n=880) | 423 |
| `product_only` | 900 | 900 | 0 | 0 | 170 / 265 ms (n=880) | 873 |
| `raw` | 900 | 900 | 0 | 0 | 216 / 482 ms (n=895) | 3,093 |
| `full` | 900 | 900 | 0 | 0 | 237 / 475 ms (n=895) | 3,706 |
| `raw_stats` | 300 | 300 | 0 | 0 | 224 / 498 ms (n=295) | 3,259 |
| `raw_xml` | 300 | 300 | 0 | 0 | 240 / 503 ms (n=295) | 4,210 |
| `persona` | 300 | 300 | 0 | 0 | 250 / 550 ms (n=295) | 4,075 |

- Requests sent, retries included: 4435. Input tokens in all: 10,650,745.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It tells you nothing about accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. The results show how the model reads this simulated shop and cannot tell you how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past purchases to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
