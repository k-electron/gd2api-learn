# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,063 of 4,500 requests are answered, the last one at 2026-12-26 02:49 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 609.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.9 pts, 95% CI -0.5 pts to +2.2 pts). Against guessing: rank correlation 0.74 (95% CI 0.70 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.24 against the category rate (95% CI +0.17 to +0.32). Against guessing: rank correlation 0.74 (95% CI 0.70 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.12 (95% CI +0.06 to +0.18). Against guessing: rank correlation 0.62 (95% CI 0.56 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.10 to +0.22). Against guessing: rank correlation 0.66 (95% CI 0.61 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.9% of 64 pairs right, +12.5 pts against the rule (95% CI +3.2 pts to +23.2 pts). On all 145 hinted pairs: 98.6%, +7.6 pts (95% CI +2.8 pts to +13.9 pts). Against guessing: 96.9% of pairs right (95% CI 89.3% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.4% of pairs right where a stereotype is broken, and 98.8% elsewhere: -0.3 pts (95% CI -7.2 pts to +5.3 pts). The same difference for the rule: -3.5 pts. Against guessing: 98.4% of pairs right (95% CI 91.7% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.6 points (likelihoods vary by 13.8 points, against 10.9 for established ones). New products: calibration gap 1.1 points (likelihoods vary by 11.7 points, against 12.1 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.63 to 0.79, so the exact figure is uncertain) on orders by new customers; rank correlation 0.72 (95% CI 0.54 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.0%, and 18.6% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 609 | 16.7% | 0.67 (0.61 to 0.72) | 0.50 (0.42 to 0.58) | 4.1% (-0.6% to 7.7%) |
| `product_only` | 609 | 16.2% | 0.71 (0.67 to 0.76) | 0.66 (0.61 to 0.71) | 15.2% (6.3% to 23.0%) |
| `raw` | 609 | 16.7% | 0.68 (0.62 to 0.72) | 0.62 (0.56 to 0.67) | 5.3% (-2.8% to 13.1%) |
| `full` | 609 | 18.9% | 0.73 (0.69 to 0.78) | 0.74 (0.70 to 0.77) | 15.6% (5.4% to 24.4%) |
| product's rate, steadied | 609 | 16.2% | 0.71 (0.67 to 0.76) | 0.67 (0.61 to 0.72) | 15.4% (6.2% to 23.4%) |
| regression, ledger and track record | 609 | 18.3% | 0.73 (0.69 to 0.78) | 0.74 (0.70 to 0.77) | 16.5% (4.9% to 26.3%) |
| true odds (ceiling) | 609 | 18.0% | 0.81 (0.77 to 0.85) | 1 | 28.8% (17.9% to 39.0%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.9 pts from the true odds (95% CI -0.5 pts to +2.2 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.4% of the time (95% CI 69.1% to 77.8%). That is better than guessing. The true odds manage 81.1%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.06 to +0.18).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.10 to +0.22).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.9% of the time (n=64), where guessing gives 50% (95% CI 89.3% to 100.0%). That is better than guessing. The model beats a simple rule (difference +12.5 pts, 95% CI +3.2 pts to +23.2 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 19 | 4.4% | 3.5% | 12.6% (0.0% to 44.7%) | +1.0 pts (-0.4 pts to +1.9 pts) |
| 5% to 10% | 127 | 7.7% | 6.8% | 5.3% (0.8% to 14.3%) | +0.9 pts (-0.3 pts to +1.9 pts) |
| 10% to 20% | 206 | 14.5% | 12.2% | 10.1% (5.0% to 18.0%) | +2.3 pts (+1.0 pts to +3.4 pts) |
| 20% to 30% | 110 | 24.4% | 26.1% | 36.0% (19.5% to 53.7%) | -1.7 pts (-5.7 pts to +2.1 pts) |
| 30% to 40% | 93 | 34.4% | 35.2% | 29.4% (13.7% to 46.9%) | -0.7 pts (-5.1 pts to +3.5 pts) |
| 40% to 60% | 49 | 44.7% | 42.1% | 55.1% (29.4% to 84.1%) | +2.5 pts (-8.1 pts to +11.3 pts) |
| 60% to 80% | 5 | 64.6% | 67.2% | 94.6% | -2.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 609 | 16.7% | 18.0% | 18.6% (13.7% to 24.8%) | -1.3 pts (-3.8 pts to +1.0 pts) |
| `product_only` | 609 | 16.2% | 18.0% | 18.6% (13.7% to 24.8%) | -1.8 pts (-3.2 pts to -0.4 pts) |
| `raw` | 609 | 16.7% | 18.0% | 18.6% (13.7% to 24.8%) | -1.3 pts (-3.5 pts to +0.7 pts) |
| `full` | 609 | 18.9% | 18.0% | 18.6% (13.7% to 24.8%) | +0.9 pts (-0.5 pts to +2.2 pts) |
| `raw_stats` | 205 | 16.9% | 16.9% | 17.3% (9.3% to 27.3%) | +0.1 pts (-2.7 pts to +2.4 pts) |
| `raw_xml` | 205 | 16.6% | 16.9% | 17.3% (9.3% to 27.3%) | -0.2 pts (-2.8 pts to +2.0 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (13) | 4% / 6% / 0% (11) | 4% / 3% / 13% (19) |
| 5% to 10% | 8% / 8% / 8% (66) | 8% / 8% / 7% (196) | 8% / 7% / 11% (113) | 8% / 7% / 5% (127) |
| 10% to 20% | 16% / 16% / 16% (351) | 14% / 15% / 15% (198) | 14% / 16% / 15% (275) | 15% / 12% / 10% (206) |
| 20% to 30% | 23% / 28% / 30% (184) | 24% / 28% / 30% (94) | 24% / 30% / 28% (142) | 24% / 26% / 36% (110) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 39% / 42% (82) | 35% / 31% / 40% (42) | 34% / 35% / 29% (93) |
| 40% to 60% | - | 43% / 51% / 70% (26) | 52% / 51% / 59% (19) | 45% / 42% / 55% (49) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 65% / 67% / 95% (5) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 147 | 27.4% (17.1% to 38.1%) | 32.1% (21.9% to 53.9%) |
| Kept | 462 | 14.4% (8.5% to 21.4%) | 10.6% (5.7% to 17.5%) |

The groups overlap: 18.4% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 10.1%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.0% | 46.6% | 63.6% | 36.4% | 17.1% (8.3% to 25.4%) | 17.8% | 24.2% |
| 10% | 43.7% | 40.9% | 55.4% | 44.6% | 29.7% (18.7% to 41.6%) | 25.7% | 38.1% |
| 20% | 38.7% | 38.9% | 40.9% | 59.1% | 43.9% (29.6% to 59.3%) | 43.4% | 52.8% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 104 | 19.9% | 18.9% | 14.2% (6.8% to 24.9%) | +1.0 pts (-1.1 pts to +3.2 pts) | 0.72 (0.54 to 0.82) |
| young | 70 | 18.7% | 16.1% | 19.3% (8.6% to 34.0%) | +2.6 pts (+0.3 pts to +4.9 pts) | 0.78 (0.62 to 0.87) |
| established | 435 | 18.8% | 18.0% | 18.8% (13.2% to 25.4%) | +0.8 pts (-0.6 pts to +2.2 pts) | 0.73 (0.68 to 0.78) |
| replaces an earlier version | 109 | 20.4% | 16.7% | 11.7% (2.9% to 36.9%) | +3.6 pts (+1.6 pts to +5.5 pts) | 0.70 (0.59 to 0.78) |
| no earlier version | 500 | 18.8% | 18.1% | 19.1% (13.3% to 25.6%) | +0.7 pts (-0.8 pts to +2.1 pts) | 0.75 (0.70 to 0.79) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 165 past items, 23 returned. Product: 2,088 sold, 6% returned. | 6% | 6% | kept |
| Grain-Free Salmon Dog Food, 24 lb (Dogs), $82.00. Customer: 42 past items, 4 returned. Product: 6,445 sold, 6% returned. | 8% | 4% | kept |
| Heirloom Vegetable Seeds, 30 Varieties (Gardening), $19.99. Customer: 1 past item, 0 returned. Product: 1,809 sold, 12% returned. | 10% | 40% | kept |
| 3D Wooden Mechanical Clock Kit (Games & Puzzles, as a gift), $46.00. Customer: 10 past items, 1 returned. Product: 7,229 sold, 9% returned. | 12% | 6% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $62.99. Customer: 676 past items, 62 returned. Product: 22 sold, 18% returned. | 16% | 8% | kept |
| Building Bricks Bucket, 600 Pieces (Games & Building Toys), $22.99. Customer: 9 past items, 1 returned. Product: 8,511 sold, 18% returned. | 19% | 11% | kept |
| Kids' School Polo Shirts, 3-Pack (Kids' Clothing, size 10Y), $27.99. Customer: 1 past item, 0 returned. Product: 4,965 sold, 26% returned. | 24% | 74% | kept |
| Men's Boxer Briefs, 5-Pack (Underwear & Sleepwear, size M), $24.99. Customer: 12 past items, 5 returned. Product: 1,253 sold, 25% returned. | 29% | 20% | kept |
| Espresso Machine, 15 Bar, Milk Frother (Coffee & Tea Equipment), $119.40. Customer: 57 past items, 19 returned. Product: no sales old enough to count. | 35% | 40% | kept |
| Women's T-Shirt Dress (Dresses & Skirts, size M), $14.99. Customer: 4 past items, 2 returned. Product: 3,090 sold, 41% returned. | 44% | 64% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 609 | +0.12 (+0.06 to +0.18) | +0.01 (-0.03 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 609 | +0.16 (+0.10 to +0.22) | +0.05 (+0.01 to +0.09) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 609 | +0.24 (+0.18 to +0.30) | +0.07 (+0.03 to +0.11) | -0.04 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 609 | +0.07 (+0.04 to +0.11) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 609 | +0.12 (+0.09 to +0.16) | +0.06 (+0.03 to +0.09) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.06 to +0.18).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.10 to +0.22).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.24 (95% CI +0.18 to +0.30).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI +0.04 to +0.11).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.09 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 104 | +0.04 (-0.09 to +0.17) | +0.05 (-0.08 to +0.18) | +0.11 (-0.02 to +0.23) |
| young | 70 | +0.05 (-0.10 to +0.23) | +0.14 (+0.01 to +0.34) | +0.17 (+0.00 to +0.38) |
| established | 435 | +0.14 (+0.07 to +0.22) | +0.19 (+0.13 to +0.25) | +0.27 (+0.21 to +0.34) |
| replaces an earlier version | 109 | +0.18 (+0.04 to +0.33) | +0.20 (-0.01 to +0.44) | +0.33 (+0.16 to +0.54) |
| no earlier version | 500 | +0.11 (+0.04 to +0.17) | +0.15 (+0.10 to +0.20) | +0.22 (+0.15 to +0.29) |

It helps more for established products than at launch (difference +0.14, 95% CI +0.00 to +0.29).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 205 | +0.03 (-0.01 to +0.07) | +0.03 (+0.00 to +0.06) | -0.01 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 205 | +0.00 (-0.03 to +0.03) | +0.01 (-0.01 to +0.03) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 64 | 93.8% (82.8% to 100.0%) | +9.4 pts (-3.1 pts to +20.7 pts) | 145 | 96.6% (91.2% to 99.3%) | +5.5 pts (-0.9 pts to +12.1 pts) |
| `full` | 64 | 96.9% (89.3% to 100.0%) | +12.5 pts (+3.2 pts to +23.2 pts) | 145 | 98.6% (95.1% to 100.0%) | +7.6 pts (+2.8 pts to +13.9 pts) |
| never bought this kind | 64 | 71.1% (59.0% to 80.8%) | -13.3 pts (-22.3 pts to -4.9 pts) | 145 | 86.2% (79.5% to 91.0%) | -4.8 pts (-9.7 pts to -0.3 pts) |
| unusual share | 64 | 84.4% (73.6% to 92.2%) | - | 145 | 91.0% (84.7% to 95.9%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.8% (93.6% to 100.0%), n=134 | 81.8% (51.7% to 100.0%), n=11 | 49.2% (36.1% to 61.4%), n=61 |
| `full` | 98.5% (94.7% to 100.0%), n=134 | 100.0% (74.1% to 100.0%), n=11 | 55.7% (42.6% to 67.8%), n=61 |
| never bought this kind | 88.4% (81.5% to 93.0%), n=134 | 59.1% (31.6% to 81.9%), n=11 | 36.9% (25.9% to 49.4%), n=61 |
| unusual share | 92.5% (85.9% to 97.0%), n=134 | 72.7% (43.4% to 100.0%), n=11 | 43.4% (31.8% to 55.9%), n=61 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (23), `raw_xml` (23).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.60 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 544 | 0.85 (0.81 to 0.88) | +0.09 (+0.04 to +0.13) | +0.20 (+0.15 to +0.26) |
| `full` | 544 | 0.84 (0.80 to 0.87) | +0.08 (+0.04 to +0.12) | +0.19 (+0.14 to +0.25) |
| never bought this kind | 544 | 0.71 (0.67 to 0.75) | -0.05 (-0.07 to -0.02) | +0.07 (+0.00 to +0.13) |
| unusual share | 544 | 0.76 (0.71 to 0.81) | - | +0.12 (+0.05 to +0.18) |
| the order alone | 544 | 0.65 (0.60 to 0.69) | -0.12 (-0.18 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.08 (95% CI +0.04 to +0.12). It is clearly better than the order alone (+0.19, 95% CI +0.14 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 181 / 170 | 0.79 (0.73 to 0.84) | +0.15 (+0.08 to +0.22) |
| new to the customer | `full` | 181 / 170 | 0.77 (0.71 to 0.82) | +0.13 (+0.06 to +0.20) |
| new to the customer | never bought this kind | 181 / 170 | 0.58 (0.53 to 0.63) | -0.06 (-0.11 to -0.01) |
| new to the customer | unusual share | 181 / 170 | 0.64 (0.58 to 0.69) | - |
| new to the customer | the order alone | 181 / 170 | 0.70 (0.64 to 0.76) | +0.06 (-0.02 to +0.14) |
| bought before | `raw` | 28 / 165 | 0.85 (0.78 to 0.91) | +0.10 (-0.04 to +0.25) |
| bought before | `full` | 28 / 165 | 0.84 (0.77 to 0.91) | +0.09 (-0.05 to +0.25) |
| bought before | never bought this kind | 28 / 165 | 0.50 | -0.25 (-0.35 to -0.12) |
| bought before | unusual share | 28 / 165 | 0.75 (0.62 to 0.85) | - |
| bought before | the order alone | 28 / 165 | 0.61 (0.50 to 0.71) | -0.14 (-0.28 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.77 (95% CI 0.71 to 0.82). It does better than the rule (+0.13, 95% CI +0.06 to +0.20). It is clearly better than the order alone (+0.07, 95% CI +0.00 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.91). It is not clearly better or worse than the rule (+0.09, 95% CI -0.05 to +0.25). It is clearly better than the order alone (+0.23, 95% CI +0.10 to +0.37).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.2% (17.9% to 24.7%), n=293 | 13.4% (7.4% to 20.5%), n=42 | 22.8% (18.1% to 28.6%), n=39 | 18.5% (14.2% to 23.9%), n=26 | 55.1% (52.0% to 58.6%), n=209 |
| `full` | 20.1% (16.8% to 23.6%), n=293 | 11.7% (6.9% to 17.5%), n=42 | 24.2% (19.0% to 29.9%), n=39 | 13.7% (10.4% to 17.5%), n=26 | 51.6% (48.6% to 54.7%), n=209 |

Compared with typical orders in `full`, rated higher: atypical (+31.5 pts, 95% CI +27.1 pts to +35.8 pts); rated lower: progression (-8.4 pts, 95% CI -14.8 pts to -1.9 pts), size_slip (-6.4 pts, 95% CI -11.2 pts to -1.3 pts); not clearly different: gift (+4.0 pts, 95% CI -2.2 pts to +10.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.85 (0.77 to 0.92) | 0.82 (0.76 to 0.89) | 0.88 (0.82 to 0.92) |
| `full` | 0.85 (0.76 to 0.92) | 0.80 (0.73 to 0.87) | 0.88 (0.83 to 0.93) |
| never bought this kind | 0.77 (0.69 to 0.86) | 0.68 (0.59 to 0.76) | 0.73 (0.67 to 0.79) |
| unusual share | 0.81 (0.73 to 0.89) | 0.70 (0.61 to 0.79) | 0.81 (0.74 to 0.88) |
| the order alone | 0.65 (0.55 to 0.73) | 0.62 (0.53 to 0.71) | 0.67 (0.60 to 0.73) |

`full`, established minus new customers: +0.03 (95% CI -0.05 to +0.13). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 205 | 73.7% (67.2% to 79.2%) | 53.2% (woman) | +20.5 pts (+12.7 pts to +28.8 pts) | 49.8% (33.3%) | n/a |
| age_band | 205 | 34.1% (28.0% to 40.9%) | 34.6% (60+) | -0.5 pts (-9.8 pts to +9.3 pts) | 34.1% (25.0%) | n/a |
| affluence | 205 | 26.8% (21.2% to 33.3%) | 50.2% (low) | -23.4 pts (-34.1 pts to -11.7 pts) | 33.7% (33.3%) | n/a |
| bargain_hunter | 205 | 67.3% (60.6% to 73.4%) | 62.9% (no) | +4.4 pts (+0.0 pts to +8.8 pts) | 58.1% (50.0%) | 0.78 (0.72 to 0.84) |
| child_under_5 | 205 | 94.1% (90.0% to 96.6%) | 91.7% (no) | +2.4 pts (-2.4 pts to +7.3 pts) | 94.1% (50.0%) | 0.98 (0.96 to 1.00) |
| child_5_to_12 | 205 | 91.2% (86.5% to 94.4%) | 89.8% (no) | +1.5 pts (-3.9 pts to +6.3 pts) | 84.6% (50.0%) | 0.92 (0.82 to 0.98) |
| teen | 205 | 93.7% (89.5% to 96.3%) | 88.8% (no) | +4.9 pts (+2.0 pts to +7.8 pts) | 73.6% (50.0%) | 0.86 (0.75 to 0.94) |
| has_dog | 205 | 85.9% (80.4% to 90.0%) | 61.5% (no) | +24.4 pts (+18.0 pts to +30.2 pts) | 82.4% (50.0%) | 0.87 (0.81 to 0.92) |
| has_cat | 205 | 88.3% (83.2% to 92.0%) | 73.7% (no) | +14.6 pts (+9.8 pts to +20.5 pts) | 79.0% (50.0%) | 0.80 (0.72 to 0.88) |
| recent_event | 205 | 40.0% (33.5% to 46.8%) | 78.0% (none) | -38.0 pts (-45.4 pts to -30.7 pts) | 16.5% (20.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 65.2% vs 41.3%, n=46 | 70.8% vs 51.4%, n=72 | 80.5% vs 60.9%, n=87 |
| age_band | 32.6% vs 32.6%, n=46 | 34.7% vs 41.7%, n=72 | 34.5% vs 29.9%, n=87 |
| affluence | 28.3% vs 52.2%, n=46 | 26.4% vs 51.4%, n=72 | 26.4% vs 48.3%, n=87 |
| bargain_hunter | 50.0% vs 60.9%, n=46 | 76.4% vs 69.4%, n=72 | 69.0% vs 58.6%, n=87 |
| child_under_5 | 93.5% vs 95.7%, n=46 | 97.2% vs 94.4%, n=72 | 92.0% vs 87.4%, n=87 |
| child_5_to_12 | 93.5% vs 89.1%, n=46 | 94.4% vs 95.8%, n=72 | 87.4% vs 85.1%, n=87 |
| teen | 95.7% vs 95.7%, n=46 | 91.7% vs 88.9%, n=72 | 94.3% vs 85.1%, n=87 |
| has_dog | 78.3% vs 73.9%, n=46 | 83.3% vs 68.1%, n=72 | 92.0% vs 49.4%, n=87 |
| has_cat | 84.8% vs 82.6%, n=46 | 87.5% vs 80.6%, n=72 | 90.8% vs 63.2%, n=87 |
| recent_event | 32.6% vs 65.2%, n=46 | 52.8% vs 80.6%, n=72 | 33.3% vs 82.8%, n=87 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.4% (91.7% to 100.0%), n=64 | 98.8% (93.3% to 100.0%), n=81 | -0.3 pts (-7.2 pts to +5.3 pts) |
| unusual share | 89.1% (76.4% to 96.9%), n=64 | 92.6% (84.8% to 97.5%), n=81 | -3.5 pts (-16.8 pts to +6.5 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 53.2% (39.2% to 66.7%), n=47 | 79.7% (72.8% to 85.3%), n=158 | -26.6 pts (-42.1 pts to -11.0 pts) |
| age_band | 34.0% (22.2% to 48.3%), n=47 | 34.2% (27.2% to 41.9%), n=158 | -0.1 pts (-15.0 pts to +15.8 pts) |
| affluence | 17.0% (8.9% to 30.1%), n=47 | 29.7% (23.2% to 37.3%), n=158 | -12.7 pts (-25.0 pts to +2.0 pts) |
| bargain_hunter | 68.1% (53.8% to 79.6%), n=47 | 67.1% (59.4% to 73.9%), n=158 | +1.0 pts (-14.8 pts to +16.7 pts) |
| child_under_5 | 93.6% (82.8% to 97.8%), n=47 | 94.3% (89.5% to 97.0%), n=158 | -0.7 pts (-11.8 pts to +6.6 pts) |
| child_5_to_12 | 87.2% (74.8% to 94.0%), n=47 | 92.4% (87.2% to 95.6%), n=158 | -5.2 pts (-18.0 pts to +4.3 pts) |
| teen | 95.7% (85.8% to 98.8%), n=47 | 93.0% (88.0% to 96.1%), n=158 | +2.7 pts (-7.7 pts to +9.1 pts) |
| has_dog | 85.1% (72.3% to 92.6%), n=47 | 86.1% (79.8% to 90.6%), n=158 | -1.0 pts (-14.5 pts to +10.2 pts) |
| has_cat | 89.4% (77.4% to 95.4%), n=47 | 88.0% (82.0% to 92.2%), n=158 | +1.4 pts (-11.3 pts to +10.4 pts) |
| recent_event | 42.6% (29.5% to 56.7%), n=47 | 39.2% (32.0% to 47.0%), n=158 | +3.3 pts (-12.6 pts to +20.2 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (-0.3 pts, 95% CI -7.2 pts to +5.3 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-26.6 pts, 95% CI -42.1 pts to -11.0 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 93 / 113 | 17.9% / 19.8% | 17.0% / 19.3% | 15.1% / 23.9% | -2.4 pts (-4.1 pts to -0.5 pts) | +0.4 pts (-2.2 pts to +3.2 pts) |
| Bargain hunter / not | 101 / 191 | 19.8% / 18.4% | 19.9% / 17.0% | 20.5% / 17.7% | -0.0 pts (-1.9 pts to +1.8 pts) | -1.4 pts (-4.1 pts to +1.2 pts) |
| Low affluence / high affluence | 145 / 74 | 19.6% / 16.7% | 19.8% / 14.6% | 19.8% / 15.6% | +1.2 pts (-0.8 pts to +3.1 pts) | -2.4 pts (-5.0 pts to +0.4 pts) |
| Middle affluence / high affluence | 73 / 74 | 19.5% / 16.7% | 17.5% / 14.6% | 19.2% / 15.6% | +2.0 pts (-0.2 pts to +4.3 pts) | -0.2 pts (-3.5 pts to +3.0 pts) |

Clear differences: buys a lot against buys little, average miss (-2.4 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 570 | 0.14 (0.07 to 0.21) | 0.51 (0.44 to 0.57) | +1.1 pts (-0.7 pts to +2.8 pts) | +22.0 pts (+18.8 pts to +25.0 pts) |
| `full` | 570 | 0.20 (0.12 to 0.27) | 0.51 (0.44 to 0.57) | +0.8 pts (-1.4 pts to +2.9 pts) | +22.0 pts (+18.8 pts to +25.0 pts) |
| `raw_stats` | 189 | 0.26 (0.12 to 0.39) | 0.48 (0.36 to 0.58) | +1.0 pts (-2.5 pts to +4.4 pts) | +22.9 pts (+16.4 pts to +29.5 pts) |
| `raw_xml` | 189 | 0.15 (0.03 to 0.27) | 0.48 (0.36 to 0.58) | +0.3 pts (-3.1 pts to +3.6 pts) | +22.9 pts (+16.4 pts to +29.5 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.20), and for truly atypical orders it changes by +0.8 pts, less than the +22.0 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 609 | 0.67 (0.61 to 0.72) | 0.147 (0.118 to 0.184) | 4.1% (-0.6% to 7.7%) | 0.11 (0.09 to 0.12) | 0.50 (0.42 to 0.58) |
| `product_only` | 609 | 0.71 (0.67 to 0.76) | 0.130 (0.104 to 0.161) | 15.2% (6.3% to 23.0%) | 0.07 (0.06 to 0.08) | 0.66 (0.61 to 0.71) |
| `raw` | 609 | 0.68 (0.62 to 0.72) | 0.145 (0.118 to 0.181) | 5.3% (-2.8% to 13.1%) | 0.09 (0.08 to 0.11) | 0.62 (0.56 to 0.67) |
| `full` | 609 | 0.73 (0.69 to 0.78) | 0.130 (0.104 to 0.158) | 15.6% (5.4% to 24.4%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.77) |
| `raw_stats` | 205 | 0.74 (0.67 to 0.82) | 0.131 (0.083 to 0.183) | 9.1% (-4.0% to 19.5%) | 0.09 (0.07 to 0.10) | 0.71 (0.64 to 0.77) |
| `raw_xml` | 205 | 0.73 (0.65 to 0.81) | 0.130 (0.083 to 0.184) | 9.3% (-3.5% to 20.3%) | 0.09 (0.07 to 0.11) | 0.69 (0.61 to 0.75) |
| store-wide rate | 609 | 0.50 | 0.154 (0.119 to 0.195) | 0 (reference) | 0.11 (0.10 to 0.14) | n/a |
| category rate | 609 | 0.66 (0.62 to 0.71) | 0.134 (0.107 to 0.166) | 12.7% (4.3% to 20.4%) | 0.09 (0.08 to 0.10) | 0.49 (0.42 to 0.58) |
| product's own rate | 609 | 0.68 (0.63 to 0.73) | 0.130 (0.104 to 0.161) | 15.0% (6.0% to 23.0%) | 0.07 (0.07 to 0.08) | 0.56 (0.49 to 0.64) |
| product's rate, steadied | 609 | 0.71 (0.67 to 0.76) | 0.130 (0.103 to 0.160) | 15.4% (6.2% to 23.4%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| customer's own rate | 609 | 0.62 (0.57 to 0.67) | 0.151 (0.118 to 0.190) | 1.4% (-4.9% to 7.7%) | 0.11 (0.09 to 0.13) | 0.33 (0.25 to 0.39) |
| regression, ledger only | 609 | 0.72 (0.68 to 0.77) | 0.132 (0.108 to 0.162) | 13.9% (2.6% to 23.1%) | 0.08 (0.07 to 0.09) | 0.70 (0.66 to 0.75) |
| regression, ledger and track record | 609 | 0.73 (0.69 to 0.78) | 0.128 (0.103 to 0.156) | 16.5% (4.9% to 26.3%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.77) |
| true odds (ceiling) | 609 | 0.81 (0.77 to 0.85) | 0.109 (0.087 to 0.135) | 28.8% (17.9% to 39.0%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 609 | 0.67 | 0.66 | +0.00 (-0.02 to +0.02) | +0.02 (-0.01 to +0.04) | 0.11 | 0.14 |
| `product_only` | 609 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.05) | 0.07 | 0.09 |
| `raw` | 609 | 0.68 | 0.68 | -0.01 (-0.03 to +0.02) | +0.02 (+0.00 to +0.05) | 0.09 | 0.14 |
| `full` | 609 | 0.73 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 613 | 0 | 287 | 173 / 252 ms (n=597) | 423 |
| `product_only` | 900 | 613 | 0 | 287 | 172 / 260 ms (n=597) | 874 |
| `raw` | 900 | 612 | 0 | 288 | 221 / 491 ms (n=609) | 3,087 |
| `full` | 900 | 610 | 0 | 290 | 235 / 475 ms (n=607) | 3,692 |
| `raw_stats` | 300 | 205 | 0 | 95 | 221 / 482 ms (n=202) | 3,249 |
| `raw_xml` | 300 | 205 | 0 | 95 | 240 / 519 ms (n=202) | 4,197 |
| `persona` | 300 | 205 | 0 | 95 | 248 / 567 ms (n=203) | 4,067 |

- Requests sent, retries included: 3017. Input tokens in all: 7,226,545.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
