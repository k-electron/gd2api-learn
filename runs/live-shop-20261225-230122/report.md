# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,597 of 4,500 requests are answered, the last one at 2026-12-26 00:59 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 315.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.5 points; not steadily too high or too low (on average +0.4 pts, 95% CI -1.3 pts to +2.2 pts). Against guessing: rank correlation 0.75 (95% CI 0.69 to 0.80) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.03), +0.24 against the category rate (95% CI +0.14 to +0.37). Against guessing: rank correlation 0.75 (95% CI 0.69 to 0.80) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.09 (95% CI +0.01 to +0.16). Against guessing: rank correlation 0.65 (95% CI 0.57 to 0.71) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.13 (95% CI +0.07 to +0.20). Against guessing: rank correlation 0.69 (95% CI 0.62 to 0.75) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | `full` gets 97.1% of 35 pairs right, +8.6 pts against the rule (95% CI -1.8 pts to +22.5 pts). On all 77 hinted pairs: 98.7%, +7.8 pts (95% CI +1.3 pts to +18.0 pts). Against guessing: 97.1% of pairs right (95% CI 85.5% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 28 pairs in which a stereotype is broken and 49 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 2.4 points (likelihoods vary by 12.9 points, against 11.0 for established ones). New products: calibration gap 1.9 points (likelihoods vary by 12.3 points, against 11.6 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.55 to 0.82, so the exact figure is uncertain) on orders by new customers; rank correlation 0.63 (95% CI 0.36 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.1%, and 19.7% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 315 | 16.3% | 0.67 (0.59 to 0.74) | 0.56 (0.46 to 0.65) | 3.7% (-1.5% to 8.6%) |
| `product_only` | 315 | 15.9% | 0.71 (0.64 to 0.77) | 0.69 (0.62 to 0.75) | 13.1% (2.0% to 24.1%) |
| `raw` | 315 | 16.0% | 0.66 (0.59 to 0.73) | 0.65 (0.57 to 0.71) | 4.6% (-3.9% to 12.7%) |
| `full` | 315 | 18.5% | 0.73 (0.66 to 0.79) | 0.75 (0.69 to 0.80) | 15.6% (4.2% to 25.6%) |
| product's rate, steadied | 315 | 15.9% | 0.71 (0.64 to 0.77) | 0.68 (0.60 to 0.75) | 13.6% (1.9% to 24.8%) |
| regression, ledger and track record | 315 | 17.7% | 0.72 (0.64 to 0.78) | 0.75 (0.69 to 0.79) | 13.2% (-0.1% to 24.5%) |
| true odds (ceiling) | 315 | 18.1% | 0.81 (0.76 to 0.87) | 1 | 25.4% (11.0% to 38.2%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.4 pts from the true odds (95% CI -1.3 pts to +2.2 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.9% of the time (95% CI 65.8% to 79.2%). That is better than guessing. The true odds manage 81.4%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.03).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.01 to +0.16).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.07 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.1% of the time (n=35), where guessing gives 50% (95% CI 85.5% to 100.0%). That is better than guessing. This run does not separate it from a simple rule (difference +8.6 pts, 95% CI -1.8 pts to +22.5 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 11 | 4.6% | 3.1% | 22.4% (0.0% to 66.8%) | +1.5 pts (-0.1 pts to +2.0 pts) |
| 5% to 10% | 71 | 7.5% | 6.3% | 3.6% (0.1% to 16.3%) | +1.2 pts (-0.1 pts to +2.2 pts) |
| 10% to 20% | 95 | 14.2% | 12.4% | 10.8% (2.3% to 24.0%) | +1.9 pts (-0.1 pts to +3.7 pts) |
| 20% to 30% | 52 | 25.0% | 28.1% | 39.7% (17.8% to 62.3%) | -3.0 pts (-7.8 pts to +1.3 pts) |
| 30% to 40% | 60 | 34.5% | 35.0% | 34.8% (12.6% to 57.9%) | -0.4 pts (-6.2 pts to +5.7 pts) |
| 40% to 60% | 23 | 43.1% | 44.9% | 55.5% (16.3% to 94.0%) | -1.8 pts (-19.9 pts to +15.9 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 315 | 16.3% | 18.1% | 19.7% (12.7% to 28.3%) | -1.8 pts (-4.8 pts to +1.1 pts) |
| `product_only` | 315 | 15.9% | 18.1% | 19.7% (12.7% to 28.3%) | -2.2 pts (-3.9 pts to -0.5 pts) |
| `raw` | 315 | 16.0% | 18.1% | 19.7% (12.7% to 28.3%) | -2.1 pts (-5.0 pts to +0.5 pts) |
| `full` | 315 | 18.5% | 18.1% | 19.7% (12.7% to 28.3%) | +0.4 pts (-1.3 pts to +2.2 pts) |
| `raw_stats` | 111 | 16.8% | 16.5% | 13.5% (5.2% to 26.7%) | +0.3 pts (-3.7 pts to +3.8 pts) |
| `raw_xml` | 111 | 16.3% | 16.5% | 13.5% (5.2% to 26.7%) | -0.2 pts (-3.6 pts to +2.9 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 7% / 4% (11) | 4% / 8% / 0% (7) | 5% / 3% / 22% (11) |
| 5% to 10% | 8% / 7% / 6% (43) | 8% / 7% / 9% (107) | 8% / 6% / 8% (62) | 8% / 6% / 4% (71) |
| 10% to 20% | 16% / 17% / 20% (178) | 14% / 16% / 19% (80) | 15% / 18% / 22% (144) | 14% / 12% / 11% (95) |
| 20% to 30% | 23% / 31% / 31% (89) | 24% / 29% / 24% (48) | 23% / 29% / 26% (70) | 25% / 28% / 40% (52) |
| 30% to 40% | 31% / 48% / 26% (5) | 34% / 38% / 43% (61) | 35% / 28% / 31% (21) | 35% / 35% / 35% (60) |
| 40% to 60% | - | 43% / 71% / 99% (8) | 50% / 46% / 49% (9) | 43% / 45% / 56% (23) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 77 | 27.6% (16.3% to 38.1%) | 28.0% (22.4% to 46.3%) |
| Kept | 238 | 12.6% (8.1% to 22.9%) | 10.0% (5.3% to 17.5%) |

The groups overlap: 20.8% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 16.1%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.5% | 44.8% | 54.6% | 45.4% | 13.9% (6.6% to 28.1%) | 10.9% | 21.3% |
| 10% | 40.8% | 40.3% | 56.2% | 43.8% | 28.6% (15.2% to 45.8%) | 20.4% | 29.3% |
| 20% | 37.2% | 39.0% | 43.9% | 56.1% | 44.6% (25.7% to 65.2%) | 40.4% | 47.1% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 69 | 21.9% | 21.8% | 16.4% (6.6% to 31.5%) | +0.1 pts (-2.6 pts to +3.0 pts) | 0.63 (0.36 to 0.83) |
| young | 32 | 16.0% | 13.3% | 12.1% (0.5% to 30.0%) | +2.7 pts (+0.1 pts to +5.4 pts) | 0.85 (0.67 to 0.93) |
| established | 214 | 18.4% | 18.0% | 20.1% (11.8% to 29.5%) | +0.4 pts (-1.5 pts to +2.1 pts) | 0.75 (0.69 to 0.80) |
| replaces an earlier version | 51 | 22.5% | 20.2% | 14.2% (2.7% to 49.9%) | +2.3 pts (-1.3 pts to +5.2 pts) | 0.75 (0.56 to 0.87) |
| no earlier version | 264 | 18.3% | 18.0% | 20.0% (11.9% to 29.1%) | +0.3 pts (-1.5 pts to +2.1 pts) | 0.75 (0.69 to 0.80) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Laundry Detergent Sheets, 120 Loads (Household Supplies), $19.99. Customer: 340 past items, 35 returned. Product: 35 sold, 6% returned. | 5% | 5% | kept |
| Tough Rubber Chew Toy (Dogs), $9.79. Customer: 24 past items, 1 returned. Product: 4,450 sold, 6% returned. | 8% | 4% | kept |
| Radiance Cushion Compact (Makeup), $68.00. Customer: 1 past item, 0 returned. Product: 49,916 sold, 6% returned. | 10% | 10% | kept |
| Tough Rubber Chew Toy (Dogs), $13.99. Customer: 7 past items, 2 returned. Product: 4,450 sold, 6% returned. | 12% | 33% | came back |
| Quiet Pet Nail Grinder (Pet Health & Grooming), $27.99. Customer: 4 past items, 1 returned. Product: 1,053 sold, 13% returned. | 15% | 22% | kept |
| Steel Toe Work Boots, Slip Resistant (Work & Safety Clothing, size 42), $99.95. Customer: 67 past items, 2 returned. Product: 802 sold, 25% returned. | 20% | 10% | kept |
| True Wireless Earbuds, 3rd Gen, Charging Case, 40 h (Audio), $44.99. Customer: 46 past items, 5 returned. Product: no sales old enough to count. | 25% | 10% | kept |
| Double Electric Breast Pump, Rechargeable, 2nd Gen (Feeding), $119.00. Customer: 11 past items, 2 returned. Product: 16 sold, 12% returned. | 31% | 19% | kept |
| Women's Half-Zip Fleece Pullover (Knitwear & Sweatshirts, size M), $38.99. Customer: 1 past item, 0 returned. Product: no sales old enough to count. | 37% | 43% | kept |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size XS), $13.49. Customer: 6 past items, 3 returned. Product: 32,177 sold, 34% returned. | 44% | 60% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 315 | +0.09 (+0.01 to +0.16) | -0.01 (-0.07 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 315 | +0.13 (+0.07 to +0.20) | +0.04 (+0.00 to +0.09) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 315 | +0.19 (+0.11 to +0.27) | +0.06 (+0.00 to +0.11) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 315 | +0.06 (+0.01 to +0.11) | +0.02 (-0.02 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 315 | +0.10 (+0.05 to +0.16) | +0.07 (+0.03 to +0.11) | -0.03 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.01 to +0.16).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.07 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.11 to +0.27).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.01 to +0.11).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 69 | +0.03 (-0.13 to +0.23) | -0.01 (-0.16 to +0.15) | +0.05 (-0.13 to +0.25) |
| young | 32 | +0.05 (-0.21 to +0.36) | +0.06 (-0.08 to +0.25) | +0.14 (-0.08 to +0.44) |
| established | 214 | +0.13 (+0.04 to +0.23) | +0.19 (+0.11 to +0.29) | +0.25 (+0.16 to +0.36) |
| replaces an earlier version | 51 | +0.19 (-0.04 to +0.43) | +0.04 (-0.14 to +0.23) | +0.31 (+0.11 to +0.53) |
| no earlier version | 264 | +0.09 (+0.00 to +0.18) | +0.15 (+0.07 to +0.23) | +0.19 (+0.10 to +0.28) |

It helps more for established products than at launch (difference +0.20, 95% CI +0.03 to +0.37).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 111 | +0.01 (-0.04 to +0.06) | +0.02 (-0.02 to +0.07) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 111 | +0.00 (-0.03 to +0.04) | +0.02 (-0.02 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 35 | 91.4% (73.6% to 100.0%) | +2.9 pts (-14.9 pts to +17.8 pts) | 77 | 96.1% (86.4% to 100.0%) | +5.2 pts (-5.0 pts to +15.6 pts) |
| `full` | 35 | 97.1% (85.5% to 100.0%) | +8.6 pts (-1.8 pts to +22.5 pts) | 77 | 98.7% (93.0% to 100.0%) | +7.8 pts (+1.3 pts to +18.0 pts) |
| never bought this kind | 35 | 71.4% (54.9% to 83.7%) | -17.1 pts (-30.2 pts to -5.6 pts) | 77 | 85.1% (75.1% to 91.5%) | -5.8 pts (-13.4 pts to +2.0 pts) |
| unusual share | 35 | 88.6% (73.6% to 97.1%) | - | 77 | 90.9% (80.4% to 97.4%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.6% (92.6% to 100.0%), n=73 | 50.0%, n=4 | 63.0% (44.2% to 81.5%), n=27 |
| `full` | 98.6% (92.6% to 100.0%), n=73 | 100.0%, n=4 | 59.3% (40.7% to 77.8%), n=27 |
| never bought this kind | 85.6% (75.8% to 91.9%), n=73 | 75.0%, n=4 | 37.0% (21.5% to 55.8%), n=27 |
| unusual share | 90.4% (79.4% to 97.3%), n=73 | 100.0%, n=4 | 50.0% (32.4% to 67.6%), n=27 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (15), `raw_xml` (15).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.57 to 0.71). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 283 | 0.88 (0.84 to 0.92) | +0.11 (+0.06 to +0.16) | +0.24 (+0.16 to +0.31) |
| `full` | 283 | 0.87 (0.82 to 0.92) | +0.10 (+0.05 to +0.16) | +0.23 (+0.15 to +0.31) |
| never bought this kind | 283 | 0.72 (0.66 to 0.78) | -0.05 (-0.09 to +0.00) | +0.08 (-0.01 to +0.17) |
| unusual share | 283 | 0.77 (0.71 to 0.83) | - | +0.13 (+0.03 to +0.23) |
| the order alone | 283 | 0.64 (0.57 to 0.71) | -0.13 (-0.23 to -0.03) | - |

Overall, `full` does better than the rule: AUROC differs by +0.10 (95% CI +0.05 to +0.16). It is clearly better than the order alone (+0.23, 95% CI +0.15 to +0.31).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 93 / 94 | 0.83 (0.76 to 0.88) | +0.19 (+0.10 to +0.27) |
| new to the customer | `full` | 93 / 94 | 0.82 (0.75 to 0.88) | +0.18 (+0.09 to +0.27) |
| new to the customer | never bought this kind | 93 / 94 | 0.58 (0.51 to 0.65) | -0.06 (-0.14 to +0.02) |
| new to the customer | unusual share | 93 / 94 | 0.64 (0.56 to 0.72) | - |
| new to the customer | the order alone | 93 / 94 | 0.68 (0.58 to 0.77) | +0.04 (-0.09 to +0.17) |
| bought before | `raw` | 11 / 85 | 0.90 (0.81 to 0.97) | +0.11 (-0.06 to +0.29) |
| bought before | `full` | 11 / 85 | 0.87 (0.77 to 0.95) | +0.08 (-0.08 to +0.26) |
| bought before | never bought this kind | 11 / 85 | 0.50 | -0.29 (-0.44 to -0.12) |
| bought before | unusual share | 11 / 85 | 0.79 (0.62 to 0.94) | - |
| bought before | the order alone | 11 / 85 | 0.63 (0.50 to 0.75) | -0.16 (-0.35 to +0.04) |

- Subcategory new to the customer: `full` has AUROC 0.82 (95% CI 0.75 to 0.88). It does better than the rule (+0.18, 95% CI +0.09 to +0.27). It is clearly better than the order alone (+0.14, 95% CI +0.04 to +0.26).
- Subcategory bought before: `full` has AUROC 0.87 (95% CI 0.77 to 0.95, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.08, 95% CI -0.08 to +0.26). It is clearly better than the order alone (+0.24, 95% CI +0.07 to +0.40).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.1% (14.9% to 23.6%), n=158 | 11.3% (5.8% to 19.4%), n=21 | 26.9% (18.5% to 35.6%), n=17 | 17.5% (12.0% to 25.4%), n=15 | 56.2% (51.9% to 60.4%), n=104 |
| `full` | 18.5% (14.3% to 22.9%), n=158 | 9.5% (5.5% to 15.4%), n=21 | 26.5% (19.3% to 34.5%), n=17 | 13.6% (8.7% to 19.4%), n=15 | 52.6% (48.3% to 56.8%), n=104 |

Compared with typical orders in `full`, rated higher: atypical (+34.1 pts, 95% CI +28.6 pts to +39.9 pts); rated lower: progression (-8.9 pts, 95% CI -14.8 pts to -2.1 pts); not clearly different: gift (+8.0 pts, 95% CI -0.6 pts to +17.1 pts), size_slip (-4.8 pts, 95% CI -11.6 pts to +2.6 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.75 to 0.96) | 0.90 (0.83 to 0.96) | 0.89 (0.82 to 0.95) |
| `full` | 0.86 (0.74 to 0.95) | 0.88 (0.81 to 0.95) | 0.90 (0.83 to 0.96) |
| never bought this kind | 0.79 (0.68 to 0.89) | 0.71 (0.58 to 0.82) | 0.73 (0.63 to 0.82) |
| unusual share | 0.82 (0.72 to 0.91) | 0.71 (0.57 to 0.82) | 0.81 (0.70 to 0.89) |
| the order alone | 0.60 (0.47 to 0.72) | 0.66 (0.54 to 0.78) | 0.66 (0.56 to 0.76) |

`full`, established minus new customers: +0.04 (95% CI -0.07 to +0.16). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 112 | 75.0% (66.2% to 82.1%) | 54.5% (woman) | +20.5 pts (+10.7 pts to +32.1 pts) | 75.7% (50.0%) | n/a |
| age_band | 112 | 39.3% (30.7% to 48.5%) | 37.5% (60+) | +1.8 pts (-12.5 pts to +16.1 pts) | 40.2% (25.0%) | n/a |
| affluence | 112 | 28.6% (21.0% to 37.5%) | 42.9% (low) | -14.3 pts (-28.6 pts to +0.9 pts) | 33.2% (33.3%) | n/a |
| bargain_hunter | 112 | 61.6% (52.4% to 70.1%) | 56.2% (no) | +5.4 pts (-2.7 pts to +13.4 pts) | 57.7% (50.0%) | 0.76 (0.67 to 0.84) |
| child_under_5 | 112 | 96.4% (91.2% to 98.6%) | 88.4% (no) | +8.0 pts (+1.8 pts to +15.2 pts) | 94.6% (50.0%) | 0.99 (0.95 to 1.00) |
| child_5_to_12 | 112 | 92.9% (86.5% to 96.3%) | 87.5% (no) | +5.4 pts (-0.9 pts to +11.6 pts) | 86.7% (50.0%) | 0.94 (0.86 to 1.00) |
| teen | 112 | 92.0% (85.4% to 95.7%) | 86.6% (no) | +5.4 pts (+0.9 pts to +9.8 pts) | 72.8% (50.0%) | 0.80 (0.65 to 0.94) |
| has_dog | 112 | 84.8% (77.0% to 90.3%) | 65.2% (no) | +19.6 pts (+11.6 pts to +27.7 pts) | 80.0% (50.0%) | 0.83 (0.74 to 0.91) |
| has_cat | 112 | 86.6% (79.1% to 91.7%) | 76.8% (no) | +9.8 pts (+3.6 pts to +17.0 pts) | 73.8% (50.0%) | 0.77 (0.65 to 0.88) |
| recent_event | 112 | 33.9% (25.8% to 43.1%) | 75.9% (none) | -42.0 pts (-51.8 pts to -31.2 pts) | 19.3% (33.3%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `teen`, `has_dog`, `has_cat`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 67.7% vs 41.9%, n=31 | 70.3% vs 51.4%, n=37 | 84.1% vs 65.9%, n=44 |
| age_band | 41.9% vs 29.0%, n=31 | 37.8% vs 51.4%, n=37 | 38.6% vs 31.8%, n=44 |
| affluence | 35.5% vs 48.4%, n=31 | 27.0% vs 35.1%, n=37 | 25.0% vs 45.5%, n=44 |
| bargain_hunter | 41.9% vs 61.3%, n=31 | 73.0% vs 59.5%, n=37 | 65.9% vs 50.0%, n=44 |
| child_under_5 | 96.8% vs 93.5%, n=31 | 97.3% vs 94.6%, n=37 | 95.5% vs 79.5%, n=44 |
| child_5_to_12 | 93.5% vs 87.1%, n=31 | 94.6% vs 97.3%, n=37 | 90.9% vs 79.5%, n=44 |
| teen | 93.5% vs 93.5%, n=31 | 91.9% vs 89.2%, n=37 | 90.9% vs 79.5%, n=44 |
| has_dog | 80.6% vs 77.4%, n=31 | 89.2% vs 75.7%, n=37 | 84.1% vs 47.7%, n=44 |
| has_cat | 80.6% vs 80.6%, n=31 | 86.5% vs 81.1%, n=37 | 90.9% vs 70.5%, n=44 |
| recent_event | 25.8% vs 64.5%, n=31 | 40.5% vs 73.0%, n=37 | 34.1% vs 86.4%, n=44 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (87.9% to 100.0%), n=28 | 98.0% (89.3% to 100.0%), n=49 | +2.0 pts (-10.1 pts to +10.7 pts) |
| unusual share | 89.3% (63.5% to 100.0%), n=28 | 91.8% (80.8% to 98.0%), n=49 | -2.6 pts (-28.8 pts to +14.4 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 52.2% (33.0% to 70.8%), n=23 | 80.9% (71.5% to 87.7%), n=89 | -28.7 pts (-51.5 pts to -5.7 pts) |
| age_band | 39.1% (22.2% to 59.2%), n=23 | 39.3% (29.8% to 49.7%), n=89 | -0.2 pts (-22.5 pts to +24.0 pts) |
| affluence | 13.0% (4.5% to 32.1%), n=23 | 32.6% (23.7% to 42.9%), n=89 | -19.5 pts (-34.5 pts to +1.5 pts) |
| bargain_hunter | 65.2% (44.9% to 81.2%), n=23 | 60.7% (50.3% to 70.2%), n=89 | +4.5 pts (-18.1 pts to +26.0 pts) |
| child_under_5 | 100.0% (85.7% to 100.0%), n=23 | 95.5% (89.0% to 98.2%), n=89 | +4.5 pts (-10.1 pts to +11.0 pts) |
| child_5_to_12 | 91.3% (73.2% to 97.6%), n=23 | 93.3% (86.1% to 96.9%), n=89 | -2.0 pts (-20.4 pts to +9.5 pts) |
| teen | 91.3% (73.2% to 97.6%), n=23 | 92.1% (84.6% to 96.1%), n=89 | -0.8 pts (-19.4 pts to +11.3 pts) |
| has_dog | 87.0% (67.9% to 95.5%), n=23 | 84.3% (75.3% to 90.4%), n=89 | +2.7 pts (-17.4 pts to +18.9 pts) |
| has_cat | 87.0% (67.9% to 95.5%), n=23 | 86.5% (77.9% to 92.1%), n=89 | +0.4 pts (-19.4 pts to +15.4 pts) |
| recent_event | 47.8% (29.2% to 67.0%), n=23 | 30.3% (21.8% to 40.5%), n=89 | +17.5 pts (-6.5 pts to +39.8 pts) |

- Pairs: too few to tell.
- Gender: worse where the stereotype is broken, as leaning on it would look (-28.7 pts, 95% CI -51.5 pts to -5.7 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 74 / 88 | 19.5% / 20.1% | 18.4% / 20.5% | 16.5% / 27.0% | -1.5 pts (-4.1 pts to +1.1 pts) | +1.5 pts (-2.7 pts to +5.2 pts) |
| Bargain hunter / not | 76 / 145 | 18.6% / 18.4% | 19.3% / 17.5% | 17.8% / 20.7% | -0.5 pts (-2.8 pts to +2.2 pts) | -1.6 pts (-4.7 pts to +1.7 pts) |
| Low affluence / high affluence | 105 / 56 | 19.9% / 13.5% | 20.5% / 13.1% | 23.0% / 15.2% | +1.7 pts (-0.7 pts to +3.9 pts) | -1.0 pts (-4.4 pts to +2.6 pts) |
| Middle affluence / high affluence | 60 / 56 | 20.7% / 13.5% | 18.4% / 13.1% | 17.7% / 15.2% | +3.2 pts (-0.0 pts to +6.4 pts) | +1.9 pts (-2.7 pts to +6.2 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 298 | 0.11 (0.02 to 0.22) | 0.52 (0.43 to 0.60) | +1.7 pts (-0.7 pts to +3.8 pts) | +22.5 pts (+17.9 pts to +26.9 pts) |
| `full` | 298 | 0.16 (0.05 to 0.27) | 0.52 (0.43 to 0.60) | +1.2 pts (-1.9 pts to +4.5 pts) | +22.5 pts (+17.9 pts to +26.9 pts) |
| `raw_stats` | 104 | 0.20 (0.00 to 0.40) | 0.43 (0.24 to 0.58) | +0.5 pts (-4.6 pts to +5.5 pts) | +19.9 pts (+10.7 pts to +29.1 pts) |
| `raw_xml` | 104 | 0.07 (-0.12 to 0.26) | 0.43 (0.24 to 0.58) | -0.7 pts (-5.0 pts to +3.5 pts) | +19.9 pts (+10.7 pts to +29.1 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.16), and for truly atypical orders it changes by +1.2 pts, less than the +22.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 315 | 0.67 (0.59 to 0.74) | 0.155 (0.108 to 0.207) | 3.7% (-1.5% to 8.6%) | 0.10 (0.09 to 0.12) | 0.56 (0.46 to 0.65) |
| `product_only` | 315 | 0.71 (0.64 to 0.77) | 0.140 (0.096 to 0.188) | 13.1% (2.0% to 24.1%) | 0.07 (0.06 to 0.08) | 0.69 (0.62 to 0.75) |
| `raw` | 315 | 0.66 (0.59 to 0.73) | 0.154 (0.107 to 0.205) | 4.6% (-3.9% to 12.7%) | 0.10 (0.08 to 0.11) | 0.65 (0.57 to 0.71) |
| `full` | 315 | 0.73 (0.66 to 0.79) | 0.136 (0.096 to 0.180) | 15.6% (4.2% to 25.6%) | 0.07 (0.06 to 0.08) | 0.75 (0.69 to 0.80) |
| `raw_stats` | 111 | 0.71 (0.59 to 0.82) | 0.117 (0.062 to 0.188) | 0.3% (-24.9% to 16.1%) | 0.09 (0.06 to 0.12) | 0.72 (0.62 to 0.79) |
| `raw_xml` | 111 | 0.71 (0.58 to 0.82) | 0.117 (0.061 to 0.189) | -0.3% (-21.6% to 13.5%) | 0.09 (0.07 to 0.12) | 0.72 (0.62 to 0.79) |
| store-wide rate | 315 | 0.50 | 0.161 (0.111 to 0.217) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 315 | 0.66 (0.58 to 0.72) | 0.142 (0.098 to 0.187) | 11.9% (-0.2% to 22.2%) | 0.09 (0.08 to 0.11) | 0.51 (0.39 to 0.62) |
| product's own rate | 315 | 0.68 (0.60 to 0.74) | 0.140 (0.097 to 0.188) | 12.9% (1.1% to 24.3%) | 0.07 (0.06 to 0.09) | 0.57 (0.43 to 0.67) |
| product's rate, steadied | 315 | 0.71 (0.64 to 0.77) | 0.139 (0.095 to 0.187) | 13.6% (1.9% to 24.8%) | 0.07 (0.06 to 0.08) | 0.68 (0.60 to 0.75) |
| customer's own rate | 315 | 0.60 (0.53 to 0.67) | 0.159 (0.108 to 0.214) | 1.0% (-6.6% to 9.8%) | 0.12 (0.10 to 0.14) | 0.31 (0.20 to 0.41) |
| regression, ledger only | 315 | 0.71 (0.64 to 0.77) | 0.144 (0.100 to 0.189) | 10.8% (-1.0% to 21.5%) | 0.09 (0.07 to 0.11) | 0.70 (0.63 to 0.76) |
| regression, ledger and track record | 315 | 0.72 (0.64 to 0.78) | 0.140 (0.097 to 0.186) | 13.2% (-0.1% to 24.5%) | 0.07 (0.05 to 0.08) | 0.75 (0.69 to 0.79) |
| true odds (ceiling) | 315 | 0.81 (0.76 to 0.87) | 0.120 (0.084 to 0.162) | 25.4% (11.0% to 38.2%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 315 | 0.67 | 0.66 | +0.01 (-0.01 to +0.04) | +0.03 (-0.01 to +0.07) | 0.10 | 0.13 |
| `product_only` | 315 | 0.71 | 0.70 | +0.01 (+0.00 to +0.03) | +0.02 (+0.00 to +0.04) | 0.07 | 0.09 |
| `raw` | 315 | 0.66 | 0.66 | +0.00 (-0.03 to +0.03) | +0.04 (+0.00 to +0.07) | 0.10 | 0.14 |
| `full` | 315 | 0.73 | 0.71 | +0.02 (+0.00 to +0.04) | +0.02 (+0.00 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 316 | 0 | 584 | 169 / 246 ms (n=311) | 423 |
| `product_only` | 900 | 316 | 0 | 584 | 171 / 260 ms (n=311) | 866 |
| `raw` | 900 | 315 | 0 | 585 | 196 / 482 ms (n=314) | 3,021 |
| `full` | 900 | 316 | 0 | 584 | 215 / 497 ms (n=315) | 3,644 |
| `raw_stats` | 300 | 111 | 0 | 189 | 195 / 529 ms (n=110) | 3,196 |
| `raw_xml` | 300 | 111 | 0 | 189 | 211 / 496 ms (n=110) | 4,119 |
| `persona` | 300 | 112 | 0 | 188 | 217 / 545 ms (n=111) | 4,061 |

- Requests sent, retries included: 1582. Input tokens in all: 3,761,773.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
