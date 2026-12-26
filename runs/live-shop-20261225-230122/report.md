# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,202 of 4,500 requests are answered, the last one at 2026-12-26 02:59 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 639.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.5 points; not steadily too high or too low (on average +1.1 pts, 95% CI -0.2 pts to +2.4 pts). Against guessing: rank correlation 0.74 (95% CI 0.70 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.23 against the category rate (95% CI +0.17 to +0.31). Against guessing: rank correlation 0.74 (95% CI 0.70 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.05 to +0.17). Against guessing: rank correlation 0.61 (95% CI 0.56 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.10 to +0.22). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | `full` gets 95.8% of 71 pairs right, +9.9 pts against the rule (95% CI +0.0 pts to +19.9 pts). On all 156 hinted pairs: 98.1%, +6.4 pts (95% CI +1.3 pts to +12.4 pts). Against guessing: 95.8% of pairs right (95% CI 88.3% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.5% of pairs right where a stereotype is broken, and 97.7% elsewhere: +0.8 pts (95% CI -5.8 pts to +6.6 pts). The same difference for the rule: -3.5 pts. Against guessing: 98.5% of pairs right (95% CI 92.1% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.2 points (likelihoods vary by 14.2 points, against 11.3 for established ones). New products: calibration gap 1.1 points (likelihoods vary by 11.7 points, against 12.4 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.62 to 0.78, so the exact figure is uncertain) on orders by new customers; rank correlation 0.72 (95% CI 0.54 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.2%, and 18.6% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 639 | 16.8% | 0.66 (0.62 to 0.71) | 0.51 (0.44 to 0.58) | 4.6% (0.4% to 8.0%) |
| `product_only` | 639 | 16.6% | 0.71 (0.67 to 0.75) | 0.67 (0.62 to 0.71) | 15.2% (7.3% to 23.2%) |
| `raw` | 639 | 16.8% | 0.67 (0.62 to 0.72) | 0.61 (0.56 to 0.67) | 4.8% (-2.5% to 12.6%) |
| `full` | 639 | 19.3% | 0.73 (0.68 to 0.77) | 0.74 (0.70 to 0.77) | 15.7% (5.8% to 24.5%) |
| product's rate, steadied | 639 | 16.6% | 0.71 (0.66 to 0.75) | 0.67 (0.62 to 0.71) | 15.4% (7.1% to 23.7%) |
| regression, ledger and track record | 639 | 18.9% | 0.73 (0.69 to 0.77) | 0.73 (0.70 to 0.77) | 16.0% (5.2% to 25.8%) |
| true odds (ceiling) | 639 | 18.2% | 0.81 (0.77 to 0.84) | 1 | 27.7% (16.5% to 38.0%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +1.1 pts from the true odds (95% CI -0.2 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.7%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.8% of the time (95% CI 68.5% to 77.1%). That is better than guessing. The true odds manage 80.7%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.10 to +0.22).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 95.8% of the time (n=71), where guessing gives 50% (95% CI 88.3% to 100.0%). That is better than guessing. This run does not separate it from a simple rule (difference +9.9 pts, 95% CI +0.0 pts to +19.9 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 20 | 4.4% | 3.5% | 13.1% (0.0% to 45.1%) | +1.0 pts (-0.4 pts to +1.9 pts) |
| 5% to 10% | 132 | 7.7% | 7.0% | 5.0% (0.8% to 13.6%) | +0.7 pts (-0.5 pts to +1.8 pts) |
| 10% to 20% | 213 | 14.6% | 12.3% | 9.9% (4.8% to 17.7%) | +2.3 pts (+1.0 pts to +3.5 pts) |
| 20% to 30% | 115 | 24.7% | 26.0% | 33.8% (18.8% to 50.4%) | -1.3 pts (-4.8 pts to +2.2 pts) |
| 30% to 40% | 101 | 34.5% | 34.2% | 29.3% (15.0% to 45.3%) | +0.3 pts (-3.9 pts to +4.6 pts) |
| 40% to 60% | 53 | 45.7% | 41.3% | 56.8% (32.7% to 81.7%) | +4.4 pts (-5.9 pts to +13.0 pts) |
| 60% to 80% | 5 | 64.6% | 67.2% | 94.6% | -2.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 639 | 16.8% | 18.2% | 18.6% (13.6% to 24.6%) | -1.4 pts (-3.7 pts to +0.8 pts) |
| `product_only` | 639 | 16.6% | 18.2% | 18.6% (13.6% to 24.6%) | -1.6 pts (-2.9 pts to -0.2 pts) |
| `raw` | 639 | 16.8% | 18.2% | 18.6% (13.6% to 24.6%) | -1.4 pts (-3.3 pts to +0.6 pts) |
| `full` | 639 | 19.3% | 18.2% | 18.6% (13.6% to 24.6%) | +1.1 pts (-0.2 pts to +2.4 pts) |
| `raw_stats` | 214 | 17.0% | 17.2% | 16.7% (9.3% to 26.4%) | -0.3 pts (-2.7 pts to +2.0 pts) |
| `raw_xml` | 213 | 16.7% | 17.1% | 16.9% (9.9% to 26.7%) | -0.4 pts (-2.6 pts to +1.9 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (13) | 4% / 6% / 0% (12) | 4% / 3% / 13% (20) |
| 5% to 10% | 8% / 8% / 7% (69) | 8% / 8% / 6% (203) | 8% / 8% / 11% (118) | 8% / 7% / 5% (132) |
| 10% to 20% | 16% / 16% / 16% (365) | 14% / 15% / 14% (206) | 15% / 16% / 16% (287) | 15% / 12% / 10% (213) |
| 20% to 30% | 23% / 28% / 30% (197) | 24% / 29% / 30% (100) | 24% / 29% / 27% (148) | 25% / 26% / 34% (115) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 44% (86) | 35% / 29% / 39% (46) | 35% / 34% / 29% (101) |
| 40% to 60% | - | 42% / 46% / 56% (31) | 53% / 51% / 55% (21) | 46% / 41% / 57% (53) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 65% / 67% / 95% (5) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 157 | 27.6% (17.9% to 39.2%) | 31.8% (22.4% to 52.2%) |
| Kept | 482 | 14.5% (8.8% to 22.1%) | 11.0% (5.8% to 19.1%) |

The groups overlap: 20.3% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 10.8%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 49.3% | 46.4% | 69.2% | 30.8% | 18.6% (9.0% to 25.9%) | 16.7% | 24.3% |
| 10% | 44.5% | 40.4% | 53.8% | 46.2% | 28.9% (18.3% to 41.3%) | 28.7% | 36.8% |
| 20% | 39.4% | 38.5% | 43.1% | 56.9% | 46.3% (32.9% to 60.8%) | 42.9% | 52.9% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 105 | 19.9% | 18.9% | 14.2% (7.0% to 24.8%) | +1.0 pts (-1.1 pts to +3.3 pts) | 0.72 (0.54 to 0.82) |
| young | 72 | 19.0% | 16.3% | 20.7% (9.2% to 35.3%) | +2.6 pts (+0.5 pts to +4.7 pts) | 0.78 (0.63 to 0.87) |
| established | 462 | 19.3% | 18.2% | 18.8% (13.5% to 25.1%) | +1.1 pts (-0.3 pts to +2.6 pts) | 0.73 (0.69 to 0.78) |
| replaces an earlier version | 112 | 20.4% | 16.8% | 12.3% (3.2% to 37.3%) | +3.6 pts (+1.6 pts to +5.2 pts) | 0.69 (0.57 to 0.77) |
| no earlier version | 527 | 19.3% | 18.3% | 19.0% (13.5% to 25.2%) | +1.0 pts (-0.4 pts to +2.3 pts) | 0.74 (0.70 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 23 past items, 2 returned. Product: 5 sold, 0% returned. | 5% | 3% | kept |
| Grain-Free Salmon Dog Food, 24 lb (Dogs), $82.00. Customer: 42 past items, 4 returned. Product: 6,445 sold, 6% returned. | 8% | 4% | kept |
| Move Well After Sixty (Nonfiction), $14.95. Customer: 21 past items, 2 returned. Product: 33,325 sold, 11% returned. | 10% | 6% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $46.74. Customer: 169 past items, 20 returned. Product: 5,293 sold, 8% returned. | 13% | 7% | kept |
| Streaming Stick 4K+, Voice Remote (TV & Streaming), $27.99. Customer: 14 past items, 2 returned. Product: no sales old enough to count. | 16% | 15% | kept |
| Telescopic Fishing Rod Kit (Fishing), $24.99. Customer: 7 past items, 0 returned. Product: 399 sold, 21% returned. | 19% | 15% | kept |
| Two-Drawer File Cabinet, Locking (Office & Stationery), $89.99. Customer: 7 past items, 1 returned. Product: 425 sold, 20% returned. | 24% | 18% | came back |
| Bookshelf Speakers, Pair, 2-Way (Audio), $219.00. Customer: 24 past items, 4 returned. Product: 9,298 sold, 29% returned. | 30% | 59% | came back |
| Men's Slim Fit Oxford Shirt, Button-Down Collar (Tops & T-Shirts, size M), $37.90. Customer: 7 past items, 1 returned. Product: 1,224 sold, 30% returned. | 36% | 45% | kept |
| Men's Short Sleeve Snap-Front Shirt (Tops & T-Shirts, size L), $27.95. Customer: 9 past items, 1 returned. Product: 17,444 sold, 45% returned. | 44% | 25% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 639 | +0.10 (+0.05 to +0.17) | +0.00 (-0.04 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 639 | +0.16 (+0.10 to +0.22) | +0.05 (+0.01 to +0.08) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 639 | +0.23 (+0.17 to +0.29) | +0.06 (+0.03 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 639 | +0.07 (+0.04 to +0.11) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 639 | +0.12 (+0.08 to +0.16) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.10 to +0.22).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.23 (95% CI +0.17 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI +0.04 to +0.11).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.08 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 105 | +0.03 (-0.10 to +0.16) | +0.04 (-0.08 to +0.16) | +0.11 (-0.01 to +0.23) |
| young | 72 | +0.05 (-0.12 to +0.22) | +0.15 (+0.02 to +0.34) | +0.18 (+0.00 to +0.39) |
| established | 462 | +0.13 (+0.06 to +0.20) | +0.18 (+0.12 to +0.24) | +0.26 (+0.19 to +0.33) |
| replaces an earlier version | 112 | +0.18 (+0.03 to +0.32) | +0.19 (-0.02 to +0.42) | +0.32 (+0.15 to +0.51) |
| no earlier version | 527 | +0.10 (+0.03 to +0.15) | +0.15 (+0.10 to +0.20) | +0.21 (+0.15 to +0.27) |

This run does not show that the track record helps more for established products than at launch (difference +0.14, 95% CI +0.00 to +0.26).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 214 | +0.03 (-0.01 to +0.06) | +0.03 (+0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 213 | +0.00 (-0.03 to +0.03) | +0.01 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 71 | 93.0% (83.1% to 98.6%) | +7.0 pts (-4.3 pts to +17.7 pts) | 156 | 96.2% (91.2% to 99.4%) | +4.5 pts (-1.5 pts to +10.8 pts) |
| `full` | 71 | 95.8% (88.3% to 100.0%) | +9.9 pts (+0.0 pts to +19.9 pts) | 156 | 98.1% (94.5% to 100.0%) | +6.4 pts (+1.3 pts to +12.4 pts) |
| never bought this kind | 71 | 70.4% (59.0% to 79.8%) | -15.5 pts (-24.5 pts to -7.0 pts) | 156 | 85.6% (79.1% to 90.3%) | -6.1 pts (-11.1 pts to -1.5 pts) |
| unusual share | 71 | 85.9% (76.0% to 94.4%) | - | 156 | 91.7% (85.7% to 96.2%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.2% (93.1% to 99.3%), n=144 | 83.3% (54.7% to 100.0%), n=12 | 50.8% (38.1% to 63.5%), n=63 |
| `full` | 97.9% (94.1% to 100.0%), n=144 | 100.0% (75.8% to 100.0%), n=12 | 55.6% (42.9% to 67.3%), n=63 |
| never bought this kind | 88.2% (81.5% to 92.7%), n=144 | 54.2% (28.6% to 77.7%), n=12 | 36.5% (25.7% to 48.9%), n=63 |
| unusual share | 93.1% (86.8% to 97.2%), n=144 | 75.0% (46.8% to 100.0%), n=12 | 43.7% (31.7% to 55.9%), n=63 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (24), `raw_xml` (24).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.60 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 572 | 0.85 (0.82 to 0.88) | +0.08 (+0.04 to +0.13) | +0.20 (+0.15 to +0.26) |
| `full` | 572 | 0.84 (0.80 to 0.87) | +0.07 (+0.03 to +0.12) | +0.19 (+0.14 to +0.25) |
| never bought this kind | 572 | 0.71 (0.67 to 0.75) | -0.05 (-0.08 to -0.03) | +0.06 (+0.00 to +0.13) |
| unusual share | 572 | 0.77 (0.72 to 0.81) | - | +0.12 (+0.05 to +0.18) |
| the order alone | 572 | 0.65 (0.60 to 0.69) | -0.12 (-0.18 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.07 (95% CI +0.03 to +0.12). It is clearly better than the order alone (+0.19, 95% CI +0.14 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 189 / 180 | 0.79 (0.73 to 0.84) | +0.14 (+0.08 to +0.21) |
| new to the customer | `full` | 189 / 180 | 0.77 (0.71 to 0.82) | +0.12 (+0.05 to +0.20) |
| new to the customer | never bought this kind | 189 / 180 | 0.58 (0.53 to 0.64) | -0.07 (-0.11 to -0.02) |
| new to the customer | unusual share | 189 / 180 | 0.64 (0.59 to 0.70) | - |
| new to the customer | the order alone | 189 / 180 | 0.70 (0.64 to 0.75) | +0.06 (-0.02 to +0.14) |
| bought before | `raw` | 30 / 173 | 0.86 (0.79 to 0.92) | +0.11 (-0.02 to +0.25) |
| bought before | `full` | 30 / 173 | 0.85 (0.78 to 0.92) | +0.10 (-0.03 to +0.24) |
| bought before | never bought this kind | 30 / 173 | 0.50 | -0.25 (-0.35 to -0.14) |
| bought before | unusual share | 30 / 173 | 0.75 (0.64 to 0.85) | - |
| bought before | the order alone | 30 / 173 | 0.60 (0.50 to 0.69) | -0.15 (-0.28 to +0.00) |

- Subcategory new to the customer: `full` has AUROC 0.77 (95% CI 0.71 to 0.82). It does better than the rule (+0.12, 95% CI +0.05 to +0.20). It is clearly better than the order alone (+0.07, 95% CI +0.00 to +0.13).
- Subcategory bought before: `full` has AUROC 0.85 (95% CI 0.78 to 0.92). It is not clearly better or worse than the rule (+0.10, 95% CI -0.03 to +0.24). It is clearly better than the order alone (+0.25, 95% CI +0.13 to +0.37).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.0% (17.4% to 24.3%), n=306 | 12.8% (7.6% to 18.9%), n=47 | 22.7% (17.6% to 28.2%), n=40 | 18.3% (14.0% to 23.5%), n=27 | 54.9% (51.6% to 58.6%), n=219 |
| `full` | 20.0% (16.7% to 23.4%), n=306 | 11.2% (6.9% to 16.2%), n=47 | 24.0% (18.5% to 29.6%), n=40 | 13.6% (10.3% to 17.4%), n=27 | 51.3% (48.2% to 54.5%), n=219 |

Compared with typical orders in `full`, rated higher: atypical (+31.2 pts, 95% CI +26.8 pts to +35.4 pts); rated lower: progression (-8.8 pts, 95% CI -14.2 pts to -3.2 pts), size_slip (-6.4 pts, 95% CI -10.8 pts to -1.2 pts); not clearly different: gift (+3.9 pts, 95% CI -2.1 pts to +10.0 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.79 to 0.92) | 0.82 (0.77 to 0.88) | 0.88 (0.83 to 0.93) |
| `full` | 0.85 (0.77 to 0.91) | 0.80 (0.74 to 0.87) | 0.89 (0.83 to 0.93) |
| never bought this kind | 0.78 (0.69 to 0.85) | 0.67 (0.59 to 0.75) | 0.73 (0.67 to 0.80) |
| unusual share | 0.81 (0.72 to 0.89) | 0.70 (0.61 to 0.79) | 0.82 (0.75 to 0.88) |
| the order alone | 0.66 (0.57 to 0.74) | 0.62 (0.54 to 0.71) | 0.66 (0.59 to 0.72) |

`full`, established minus new customers: +0.04 (95% CI -0.04 to +0.12). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 213 | 73.2% (66.9% to 78.7%) | 52.6% (woman) | +20.7 pts (+13.1 pts to +29.1 pts) | 49.6% (33.3%) | n/a |
| age_band | 213 | 35.2% (29.1% to 41.8%) | 33.8% (60+) | +1.4 pts (-8.9 pts to +11.3 pts) | 34.7% (25.0%) | n/a |
| affluence | 213 | 27.7% (22.1% to 34.1%) | 50.7% (low) | -23.0 pts (-33.3 pts to -11.3 pts) | 34.3% (33.3%) | n/a |
| bargain_hunter | 213 | 66.7% (60.1% to 72.7%) | 62.4% (no) | +4.2 pts (-0.5 pts to +8.9 pts) | 57.9% (50.0%) | 0.77 (0.71 to 0.83) |
| child_under_5 | 213 | 94.4% (90.4% to 96.7%) | 90.6% (no) | +3.8 pts (-1.4 pts to +8.5 pts) | 94.7% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 213 | 91.5% (87.0% to 94.6%) | 89.7% (no) | +1.9 pts (-2.8 pts to +7.0 pts) | 85.2% (50.0%) | 0.92 (0.83 to 0.98) |
| teen | 213 | 93.9% (89.8% to 96.4%) | 89.2% (no) | +4.7 pts (+1.9 pts to +7.5 pts) | 73.6% (50.0%) | 0.86 (0.75 to 0.94) |
| has_dog | 213 | 85.0% (79.6% to 89.2%) | 61.0% (no) | +23.9 pts (+18.3 pts to +30.5 pts) | 81.4% (50.0%) | 0.87 (0.81 to 0.92) |
| has_cat | 213 | 88.3% (83.2% to 91.9%) | 73.7% (no) | +14.6 pts (+9.4 pts to +20.2 pts) | 78.8% (50.0%) | 0.79 (0.71 to 0.87) |
| recent_event | 213 | 39.0% (32.7% to 45.7%) | 77.0% (none) | -38.0 pts (-45.1 pts to -30.5 pts) | 16.4% (20.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 63.3% vs 42.9%, n=49 | 70.7% vs 50.7%, n=75 | 80.9% vs 59.6%, n=89 |
| age_band | 36.7% vs 30.6%, n=49 | 34.7% vs 40.0%, n=75 | 34.8% vs 30.3%, n=89 |
| affluence | 30.6% vs 55.1%, n=49 | 26.7% vs 50.7%, n=75 | 27.0% vs 48.3%, n=89 |
| bargain_hunter | 49.0% vs 59.2%, n=49 | 74.7% vs 68.0%, n=75 | 69.7% vs 59.6%, n=89 |
| child_under_5 | 93.9% vs 93.9%, n=49 | 97.3% vs 92.0%, n=75 | 92.1% vs 87.6%, n=89 |
| child_5_to_12 | 93.9% vs 87.8%, n=49 | 94.7% vs 96.0%, n=75 | 87.6% vs 85.4%, n=89 |
| teen | 95.9% vs 95.9%, n=49 | 92.0% vs 89.3%, n=75 | 94.4% vs 85.4%, n=89 |
| has_dog | 73.5% vs 69.4%, n=49 | 84.0% vs 69.3%, n=75 | 92.1% vs 49.4%, n=89 |
| has_cat | 85.7% vs 83.7%, n=49 | 86.7% vs 78.7%, n=75 | 91.0% vs 64.0%, n=89 |
| recent_event | 30.6% vs 63.3%, n=49 | 50.7% vs 80.0%, n=75 | 33.7% vs 82.0%, n=89 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.5% (92.1% to 100.0%), n=68 | 97.7% (92.1% to 100.0%), n=88 | +0.8 pts (-5.8 pts to +6.6 pts) |
| unusual share | 89.7% (77.6% to 97.1%), n=68 | 93.2% (85.9% to 97.7%), n=88 | -3.5 pts (-16.2 pts to +7.3 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 53.2% (39.2% to 66.7%), n=47 | 78.9% (72.1% to 84.4%), n=166 | -25.7 pts (-41.6 pts to -10.6 pts) |
| age_band | 34.0% (22.2% to 48.3%), n=47 | 35.5% (28.7% to 43.1%), n=166 | -1.5 pts (-16.2 pts to +15.6 pts) |
| affluence | 17.0% (8.9% to 30.1%), n=47 | 30.7% (24.2% to 38.1%), n=166 | -13.7 pts (-26.0 pts to +0.9 pts) |
| bargain_hunter | 68.1% (53.8% to 79.6%), n=47 | 66.3% (58.8% to 73.0%), n=166 | +1.8 pts (-14.0 pts to +17.0 pts) |
| child_under_5 | 93.6% (82.8% to 97.8%), n=47 | 94.6% (90.0% to 97.1%), n=166 | -1.0 pts (-12.0 pts to +6.3 pts) |
| child_5_to_12 | 87.2% (74.8% to 94.0%), n=47 | 92.8% (87.8% to 95.8%), n=166 | -5.5 pts (-18.3 pts to +4.0 pts) |
| teen | 95.7% (85.8% to 98.8%), n=47 | 93.4% (88.5% to 96.3%), n=166 | +2.4 pts (-8.0 pts to +9.1 pts) |
| has_dog | 85.1% (72.3% to 92.6%), n=47 | 84.9% (78.7% to 89.6%), n=166 | +0.2 pts (-13.4 pts to +11.5 pts) |
| has_cat | 89.4% (77.4% to 95.4%), n=47 | 88.0% (82.1% to 92.1%), n=166 | +1.4 pts (-11.2 pts to +11.1 pts) |
| recent_event | 42.6% (29.5% to 56.7%), n=47 | 38.0% (30.9% to 45.5%), n=166 | +4.6 pts (-10.8 pts to +21.2 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.8 pts, 95% CI -5.8 pts to +6.6 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-25.7 pts, 95% CI -41.6 pts to -10.6 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 94 / 115 | 18.0% / 20.5% | 17.0% / 19.6% | 14.4% / 24.6% | -2.6 pts (-4.4 pts to -0.7 pts) | +0.1 pts (-2.5 pts to +2.5 pts) |
| Bargain hunter / not | 103 / 193 | 19.8% / 19.1% | 19.7% / 17.4% | 19.6% / 18.1% | -0.3 pts (-1.8 pts to +1.5 pts) | -1.5 pts (-4.2 pts to +1.4 pts) |
| Low affluence / high affluence | 146 / 75 | 19.9% / 17.2% | 19.9% / 14.9% | 19.0% / 16.6% | +0.6 pts (-1.4 pts to +2.6 pts) | -2.4 pts (-5.2 pts to +0.6 pts) |
| Middle affluence / high affluence | 75 / 75 | 20.2% / 17.2% | 17.8% / 14.9% | 19.8% / 16.6% | +1.6 pts (-0.7 pts to +3.7 pts) | +0.1 pts (-3.2 pts to +3.3 pts) |

Clear differences: buys a lot against buys little, average miss (-2.6 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 599 | 0.13 (0.06 to 0.20) | 0.51 (0.45 to 0.57) | +1.0 pts (-0.7 pts to +2.6 pts) | +22.1 pts (+19.0 pts to +25.2 pts) |
| `full` | 599 | 0.18 (0.10 to 0.25) | 0.51 (0.45 to 0.57) | +0.6 pts (-1.6 pts to +2.7 pts) | +22.1 pts (+19.0 pts to +25.2 pts) |
| `raw_stats` | 197 | 0.27 (0.15 to 0.40) | 0.48 (0.35 to 0.59) | +0.9 pts (-2.4 pts to +4.4 pts) | +22.9 pts (+16.1 pts to +29.6 pts) |
| `raw_xml` | 196 | 0.15 (0.03 to 0.28) | 0.48 (0.34 to 0.59) | +0.2 pts (-3.4 pts to +3.5 pts) | +23.0 pts (+15.5 pts to +29.9 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.18), and for truly atypical orders it changes by +0.6 pts, less than the +22.1 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 639 | 0.66 (0.62 to 0.71) | 0.146 (0.114 to 0.178) | 4.6% (0.4% to 8.0%) | 0.10 (0.09 to 0.12) | 0.51 (0.44 to 0.58) |
| `product_only` | 639 | 0.71 (0.67 to 0.75) | 0.130 (0.101 to 0.158) | 15.2% (7.3% to 23.2%) | 0.07 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 639 | 0.67 (0.62 to 0.72) | 0.146 (0.115 to 0.177) | 4.8% (-2.5% to 12.6%) | 0.09 (0.08 to 0.11) | 0.61 (0.56 to 0.67) |
| `full` | 639 | 0.73 (0.68 to 0.77) | 0.129 (0.103 to 0.156) | 15.7% (5.8% to 24.5%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.77) |
| `raw_stats` | 214 | 0.74 (0.66 to 0.82) | 0.128 (0.086 to 0.178) | 8.3% (-4.8% to 19.9%) | 0.09 (0.07 to 0.10) | 0.70 (0.63 to 0.76) |
| `raw_xml` | 213 | 0.72 (0.64 to 0.79) | 0.130 (0.088 to 0.176) | 8.2% (-5.6% to 19.4%) | 0.09 (0.07 to 0.11) | 0.68 (0.59 to 0.74) |
| store-wide rate | 639 | 0.50 | 0.153 (0.118 to 0.189) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 639 | 0.66 (0.62 to 0.70) | 0.134 (0.105 to 0.163) | 12.8% (4.6% to 19.9%) | 0.09 (0.08 to 0.10) | 0.50 (0.42 to 0.57) |
| product's own rate | 639 | 0.68 (0.63 to 0.73) | 0.130 (0.102 to 0.158) | 15.0% (6.8% to 23.2%) | 0.08 (0.07 to 0.08) | 0.57 (0.49 to 0.64) |
| product's rate, steadied | 639 | 0.71 (0.66 to 0.75) | 0.130 (0.101 to 0.158) | 15.4% (7.1% to 23.7%) | 0.07 (0.06 to 0.08) | 0.67 (0.62 to 0.71) |
| customer's own rate | 639 | 0.61 (0.56 to 0.66) | 0.151 (0.118 to 0.185) | 1.4% (-5.5% to 7.2%) | 0.11 (0.09 to 0.13) | 0.32 (0.25 to 0.38) |
| regression, ledger only | 639 | 0.72 (0.68 to 0.75) | 0.133 (0.105 to 0.161) | 13.5% (3.5% to 22.2%) | 0.08 (0.07 to 0.09) | 0.70 (0.66 to 0.74) |
| regression, ledger and track record | 639 | 0.73 (0.69 to 0.77) | 0.129 (0.102 to 0.156) | 16.0% (5.2% to 25.8%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.77) |
| true odds (ceiling) | 639 | 0.81 (0.77 to 0.84) | 0.111 (0.087 to 0.136) | 27.7% (16.5% to 38.0%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 639 | 0.66 | 0.66 | +0.00 (-0.01 to +0.02) | +0.02 (+0.00 to +0.04) | 0.10 | 0.13 |
| `product_only` | 639 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.05) | 0.07 | 0.09 |
| `raw` | 639 | 0.67 | 0.67 | -0.01 (-0.03 to +0.02) | +0.02 (+0.00 to +0.05) | 0.09 | 0.14 |
| `full` | 639 | 0.73 | 0.71 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 641 | 0 | 259 | 174 / 256 ms (n=625) | 423 |
| `product_only` | 900 | 641 | 0 | 259 | 174 / 265 ms (n=625) | 874 |
| `raw` | 900 | 640 | 0 | 260 | 227 / 488 ms (n=637) | 3,081 |
| `full` | 900 | 640 | 0 | 260 | 239 / 475 ms (n=637) | 3,698 |
| `raw_stats` | 300 | 214 | 0 | 86 | 226 / 485 ms (n=211) | 3,255 |
| `raw_xml` | 300 | 213 | 0 | 87 | 240 / 516 ms (n=210) | 4,176 |
| `persona` | 300 | 213 | 0 | 87 | 250 / 569 ms (n=211) | 4,052 |

- Requests sent, retries included: 3156. Input tokens in all: 7,549,053.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
