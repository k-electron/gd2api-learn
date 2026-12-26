# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 4,142 of 4,500 requests are answered, the last one at 2026-12-26 04:09 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 827.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +1.2 pts, 95% CI +0.1 pts to +2.5 pts). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.22 against the category rate (95% CI +0.16 to +0.28). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.06 to +0.16). Against guessing: rank correlation 0.62 (95% CI 0.57 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.15 (95% CI +0.11 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 95.6% of 90 pairs right, +8.9 pts against the rule (95% CI +0.7 pts to +17.8 pts). On all 199 hinted pairs: 97.5%, +5.5 pts (95% CI +1.1 pts to +10.9 pts). Against guessing: 95.6% of pairs right (95% CI 89.1% to 98.9%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.8% of pairs right where a stereotype is broken, and 96.6% elsewhere: +2.2 pts (95% CI -3.7 pts to +7.3 pts). The same difference for the rule: -1.0 pts. Against guessing: 98.8% of pairs right (95% CI 93.3% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.3 points (likelihoods vary by 13.6 points, against 10.9 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 11.0 points, against 12.0 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.63 to 0.77) on orders by new customers; rank correlation 0.71 (95% CI 0.54 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.5%, and 18.3% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 827 | 16.7% | 0.67 (0.62 to 0.71) | 0.51 (0.45 to 0.57) | 5.2% (1.5% to 8.1%) |
| `product_only` | 827 | 16.3% | 0.71 (0.66 to 0.75) | 0.67 (0.62 to 0.71) | 14.0% (6.1% to 20.4%) |
| `raw` | 827 | 16.4% | 0.67 (0.63 to 0.71) | 0.62 (0.57 to 0.67) | 6.5% (0.0% to 12.6%) |
| `full` | 827 | 18.7% | 0.73 (0.69 to 0.76) | 0.73 (0.70 to 0.77) | 14.6% (5.0% to 21.3%) |
| product's rate, steadied | 827 | 16.1% | 0.71 (0.66 to 0.75) | 0.67 (0.63 to 0.71) | 14.0% (5.9% to 20.4%) |
| regression, ledger and track record | 827 | 18.2% | 0.72 (0.69 to 0.76) | 0.73 (0.70 to 0.77) | 14.1% (3.6% to 22.0%) |
| true odds (ceiling) | 827 | 17.5% | 0.79 (0.76 to 0.82) | 1 | 24.2% (14.1% to 32.4%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.2 pts from the true odds (95% CI +0.1 pts to +2.5 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 14.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.9% of the time (95% CI 69.0% to 76.4%). That is better than guessing. The true odds manage 79.4%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.06 to +0.16).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 95.6% of the time (n=90), where guessing gives 50% (95% CI 89.1% to 98.9%). That is better than guessing. The model beats a simple rule (difference +8.9 pts, 95% CI +0.7 pts to +17.8 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 28 | 4.1% | 3.2% | 7.1% (0.0% to 28.8%) | +0.9 pts (+0.1 pts to +1.6 pts) |
| 5% to 10% | 168 | 7.7% | 6.7% | 6.6% (1.9% to 14.1%) | +1.0 pts (+0.1 pts to +2.0 pts) |
| 10% to 20% | 279 | 14.7% | 12.7% | 10.4% (6.2% to 17.0%) | +1.9 pts (+0.8 pts to +3.0 pts) |
| 20% to 30% | 159 | 24.7% | 25.6% | 31.6% (18.6% to 44.9%) | -0.9 pts (-4.2 pts to +2.1 pts) |
| 30% to 40% | 120 | 34.4% | 33.1% | 32.4% (19.8% to 47.1%) | +1.3 pts (-2.5 pts to +4.9 pts) |
| 40% to 60% | 66 | 45.4% | 41.2% | 50.4% (29.9% to 72.0%) | +4.1 pts (-4.0 pts to +11.2 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 5% to 10%, 10% to 20%; not clearly off at 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 827 | 16.7% | 17.5% | 18.3% (13.7% to 23.2%) | -0.8 pts (-2.8 pts to +1.0 pts) |
| `product_only` | 827 | 16.3% | 17.5% | 18.3% (13.7% to 23.2%) | -1.2 pts (-2.5 pts to +0.0 pts) |
| `raw` | 827 | 16.4% | 17.5% | 18.3% (13.7% to 23.2%) | -1.1 pts (-2.7 pts to +0.4 pts) |
| `full` | 827 | 18.7% | 17.5% | 18.3% (13.7% to 23.2%) | +1.2 pts (+0.1 pts to +2.5 pts) |
| `raw_stats` | 278 | 17.0% | 16.8% | 19.3% (12.6% to 27.4%) | +0.2 pts (-2.1 pts to +2.1 pts) |
| `raw_xml` | 276 | 17.0% | 16.9% | 19.4% (12.6% to 27.7%) | +0.1 pts (-1.9 pts to +2.0 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (21) | 4% / 5% / 0% (15) | 4% / 3% / 7% (28) |
| 5% to 10% | 8% / 9% / 7% (105) | 7% / 8% / 7% (251) | 8% / 7% / 9% (154) | 8% / 7% / 7% (168) |
| 10% to 20% | 16% / 15% / 15% (457) | 14% / 15% / 14% (276) | 15% / 16% / 16% (383) | 15% / 13% / 10% (279) |
| 20% to 30% | 23% / 27% / 31% (255) | 24% / 26% / 28% (140) | 24% / 29% / 27% (184) | 25% / 26% / 32% (159) |
| 30% to 40% | 31% / 49% / 52% (10) | 35% / 37% / 45% (95) | 35% / 32% / 46% (58) | 34% / 33% / 32% (120) |
| 40% to 60% | - | 43% / 44% / 55% (44) | 53% / 52% / 54% (26) | 45% / 41% / 50% (66) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 208 | 27.5% (17.9% to 37.6%) | 28.9% (19.0% to 47.5%) |
| Kept | 619 | 14.1% (8.6% to 21.5%) | 10.6% (5.5% to 19.1%) |

The groups overlap: 18.3% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.8%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.0% | 44.5% | 56.9% | 43.1% | 15.5% (8.1% to 23.5%) | 15.0% | 23.0% |
| 10% | 43.5% | 39.8% | 49.3% | 50.7% | 26.9% (18.4% to 38.4%) | 25.6% | 36.4% |
| 20% | 38.3% | 36.2% | 38.9% | 61.1% | 42.4% (31.7% to 54.9%) | 42.4% | 51.9% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 119 | 19.7% | 20.0% | 18.6% (9.6% to 28.9%) | -0.2 pts (-3.0 pts to +2.6 pts) | 0.71 (0.54 to 0.82) |
| young | 96 | 21.1% | 21.2% | 21.9% (11.0% to 38.8%) | -0.1 pts (-4.5 pts to +3.5 pts) | 0.79 (0.63 to 0.87) |
| established | 612 | 18.6% | 17.3% | 18.2% (13.7% to 23.4%) | +1.3 pts (+0.1 pts to +2.5 pts) | 0.73 (0.68 to 0.76) |
| replaces an earlier version | 123 | 20.6% | 19.0% | 14.9% (5.3% to 35.5%) | +1.6 pts (-2.7 pts to +4.7 pts) | 0.68 (0.57 to 0.76) |
| no earlier version | 704 | 18.6% | 17.4% | 18.5% (14.3% to 23.6%) | +1.2 pts (-0.1 pts to +2.4 pts) | 0.74 (0.70 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Lick Mat and Slow Feeder Set (Dogs), $16.99. Customer: 61 past items, 3 returned. Product: 6 sold, 17% returned. | 5% | 2% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $13.99. Customer: 10 past items, 1 returned. Product: 59 sold, 10% returned. | 8% | 11% | kept |
| Heirloom Vegetable Seeds, 30 Varieties (Gardening), $19.99. Customer: 1 past item, 0 returned. Product: 1,809 sold, 12% returned. | 10% | 40% | kept |
| Crystal Growing Science Kit (Games & Building Toys), $22.39. Customer: 45 past items, 5 returned. Product: 2,429 sold, 16% returned. | 13% | 13% | came back |
| Orthopedic Dog Bed, 36 in (Dogs), $64.99. Customer: 13 past items, 1 returned. Product: 5,325 sold, 16% returned. | 16% | 13% | kept |
| Building Bricks Bucket, 600 Pieces (Games & Building Toys), $22.99. Customer: 9 past items, 1 returned. Product: 8,511 sold, 18% returned. | 19% | 11% | kept |
| Kids' Slip-On Play Shoes (Kids' Shoes, size 32), $10.79. Customer: 4 past items, 1 returned. Product: 13,375 sold, 23% returned. | 24% | 34% | kept |
| Easy-Read Watch, Expansion Band (Jewelry & Watches, as a gift), $34.95. Customer: 2 past items, 1 returned. Product: 1,231 sold, 26% returned. | 29% | 16% | kept |
| Women's Ballet Flats, Cushioned Insole, Square Toe (Shoes, size 40), $27.99. Customer: 19 past items, 1 returned. Product: no sales old enough to count. | 35% | 30% | kept |
| Women's Ballet Flats, Cushioned Insole (Shoes, size 40), $25.59. Customer: 127 past items, 9 returned. Product: 2,505 sold, 35% returned. | 44% | 30% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 827 | +0.11 (+0.06 to +0.16) | +0.00 (-0.03 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 827 | +0.15 (+0.11 to +0.20) | +0.04 (+0.00 to +0.07) | -0.03 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 827 | +0.22 (+0.17 to +0.27) | +0.06 (+0.02 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 827 | +0.06 (+0.03 to +0.09) | +0.02 (+0.00 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 827 | +0.11 (+0.08 to +0.14) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.06 to +0.16).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.17 to +0.27).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 119 | +0.02 (-0.10 to +0.14) | +0.08 (-0.05 to +0.20) | +0.12 (+0.00 to +0.26) |
| young | 96 | +0.11 (-0.02 to +0.24) | +0.20 (+0.07 to +0.37) | +0.22 (+0.08 to +0.38) |
| established | 612 | +0.13 (+0.08 to +0.19) | +0.17 (+0.12 to +0.22) | +0.24 (+0.19 to +0.30) |
| replaces an earlier version | 123 | +0.18 (+0.05 to +0.32) | +0.22 (+0.02 to +0.45) | +0.34 (+0.15 to +0.51) |
| no earlier version | 704 | +0.10 (+0.05 to +0.15) | +0.14 (+0.10 to +0.18) | +0.21 (+0.15 to +0.26) |

This run does not show that the track record helps more for established products than at launch (difference +0.09, 95% CI -0.04 to +0.22).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 278 | +0.02 (-0.01 to +0.06) | +0.04 (+0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 276 | +0.00 (-0.03 to +0.03) | +0.01 (-0.01 to +0.03) | +0.00 (+0.00 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 90 | 93.3% (83.9% to 98.9%) | +6.7 pts (-4.2 pts to +16.7 pts) | 199 | 96.5% (91.8% to 99.0%) | +4.5 pts (-1.1 pts to +10.1 pts) |
| `full` | 90 | 95.6% (89.1% to 98.9%) | +8.9 pts (+0.7 pts to +17.8 pts) | 199 | 97.5% (94.3% to 99.5%) | +5.5 pts (+1.1 pts to +10.9 pts) |
| never bought this kind | 90 | 72.2% (62.2% to 80.4%) | -14.4 pts (-22.3 pts to -7.1 pts) | 199 | 86.2% (80.7% to 90.3%) | -5.8 pts (-10.0 pts to -1.7 pts) |
| unusual share | 90 | 86.7% (78.1% to 93.3%) | - | 199 | 92.0% (86.7% to 95.8%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.3% (93.0% to 99.5%), n=184 | 86.7% (61.8% to 100.0%), n=15 | 51.9% (40.3% to 63.6%), n=77 |
| `full` | 97.3% (93.8% to 99.5%), n=184 | 100.0% (79.6% to 100.0%), n=15 | 55.8% (44.7% to 66.4%), n=77 |
| never bought this kind | 88.0% (82.6% to 92.0%), n=184 | 63.3% (38.7% to 83.3%), n=15 | 39.0% (28.8% to 50.1%), n=77 |
| unusual share | 92.9% (87.4% to 96.9%), n=184 | 80.0% (54.8% to 100.0%), n=15 | 49.4% (38.3% to 60.4%), n=77 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (30), `raw_xml` (30).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.60 to 0.68). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 722 | 0.84 (0.81 to 0.87) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.26) |
| `full` | 722 | 0.84 (0.81 to 0.87) | +0.06 (+0.02 to +0.09) | +0.20 (+0.15 to +0.25) |
| never bought this kind | 722 | 0.73 (0.69 to 0.76) | -0.05 (-0.07 to -0.03) | +0.09 (+0.03 to +0.14) |
| unusual share | 722 | 0.78 (0.74 to 0.82) | - | +0.14 (+0.08 to +0.20) |
| the order alone | 722 | 0.64 (0.60 to 0.68) | -0.14 (-0.20 to -0.08) | - |

Overall, `full` does better than the rule: AUROC differs by +0.06 (95% CI +0.02 to +0.09). It is clearly better than the order alone (+0.20, 95% CI +0.15 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 241 / 215 | 0.77 (0.72 to 0.82) | +0.13 (+0.07 to +0.19) |
| new to the customer | `full` | 241 / 215 | 0.76 (0.70 to 0.81) | +0.12 (+0.05 to +0.18) |
| new to the customer | never bought this kind | 241 / 215 | 0.58 (0.53 to 0.62) | -0.06 (-0.10 to -0.02) |
| new to the customer | unusual share | 241 / 215 | 0.64 (0.59 to 0.69) | - |
| new to the customer | the order alone | 241 / 215 | 0.68 (0.63 to 0.74) | +0.04 (-0.03 to +0.12) |
| bought before | `raw` | 35 / 231 | 0.85 (0.78 to 0.91) | +0.09 (-0.04 to +0.21) |
| bought before | `full` | 35 / 231 | 0.84 (0.78 to 0.90) | +0.08 (-0.04 to +0.21) |
| bought before | never bought this kind | 35 / 231 | 0.50 | -0.26 (-0.36 to -0.17) |
| bought before | unusual share | 35 / 231 | 0.76 (0.67 to 0.86) | - |
| bought before | the order alone | 35 / 231 | 0.63 (0.55 to 0.72) | -0.13 (-0.25 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.70 to 0.81). It does better than the rule (+0.12, 95% CI +0.05 to +0.18). It is not clearly different from the order alone (+0.07, 95% CI +0.00 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.78 to 0.90). It is not clearly better or worse than the rule (+0.08, 95% CI -0.04 to +0.21). It is clearly better than the order alone (+0.21, 95% CI +0.09 to +0.32).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.6% (17.6% to 23.8%), n=393 | 13.5% (8.2% to 19.4%), n=53 | 24.8% (20.6% to 29.2%), n=72 | 22.6% (14.9% to 33.7%), n=33 | 53.5% (50.5% to 56.5%), n=276 |
| `full` | 19.3% (16.3% to 22.5%), n=393 | 11.9% (7.6% to 17.0%), n=53 | 26.9% (22.0% to 32.2%), n=72 | 17.6% (10.3% to 28.0%), n=33 | 50.1% (47.2% to 53.0%), n=276 |

Compared with typical orders in `full`, rated higher: gift (+7.6 pts, 95% CI +2.3 pts to +13.2 pts), atypical (+30.9 pts, 95% CI +27.4 pts to +34.7 pts); rated lower: progression (-7.4 pts, 95% CI -12.5 pts to -1.7 pts); not clearly different: size_slip (-1.6 pts, 95% CI -9.2 pts to +7.5 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.81 to 0.92) | 0.83 (0.78 to 0.88) | 0.86 (0.81 to 0.90) |
| `full` | 0.85 (0.79 to 0.91) | 0.82 (0.76 to 0.88) | 0.87 (0.82 to 0.91) |
| never bought this kind | 0.78 (0.71 to 0.85) | 0.71 (0.64 to 0.77) | 0.74 (0.68 to 0.79) |
| unusual share | 0.80 (0.73 to 0.88) | 0.73 (0.66 to 0.80) | 0.82 (0.77 to 0.87) |
| the order alone | 0.66 (0.58 to 0.73) | 0.62 (0.55 to 0.70) | 0.64 (0.59 to 0.71) |

`full`, established minus new customers: +0.01 (95% CI -0.06 to +0.09). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 277 | 73.6% (68.2% to 78.5%) | 53.1% (woman) | +20.6 pts (+14.1 pts to +27.8 pts) | 49.8% (33.3%) | n/a |
| age_band | 277 | 32.9% (27.6% to 38.6%) | 31.4% (60+) | +1.4 pts (-7.2 pts to +9.4 pts) | 32.3% (25.0%) | n/a |
| affluence | 277 | 28.5% (23.5% to 34.1%) | 49.5% (low) | -20.9 pts (-30.0 pts to -11.2 pts) | 35.1% (33.3%) | n/a |
| bargain_hunter | 277 | 69.3% (63.6% to 74.5%) | 64.3% (no) | +5.1 pts (+0.4 pts to +9.0 pts) | 59.5% (50.0%) | 0.80 (0.75 to 0.85) |
| child_under_5 | 277 | 92.8% (89.1% to 95.3%) | 91.7% (no) | +1.1 pts (-3.2 pts to +5.4 pts) | 90.1% (50.0%) | 0.98 (0.95 to 1.00) |
| child_5_to_12 | 277 | 91.7% (87.8% to 94.4%) | 89.5% (no) | +2.2 pts (-2.2 pts to +6.9 pts) | 84.7% (50.0%) | 0.91 (0.82 to 0.98) |
| teen | 277 | 92.4% (88.7% to 95.0%) | 89.2% (no) | +3.2 pts (+0.4 pts to +6.1 pts) | 70.9% (50.0%) | 0.86 (0.77 to 0.93) |
| has_dog | 277 | 86.3% (81.7% to 89.8%) | 61.4% (no) | +24.9 pts (+19.5 pts to +30.0 pts) | 82.8% (50.0%) | 0.88 (0.83 to 0.92) |
| has_cat | 277 | 88.1% (83.7% to 91.4%) | 74.4% (no) | +13.7 pts (+9.0 pts to +18.4 pts) | 78.6% (50.0%) | 0.79 (0.71 to 0.86) |
| recent_event | 277 | 40.8% (35.2% to 46.7%) | 77.3% (none) | -36.5 pts (-43.7 pts to -30.0 pts) | 16.8% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `bargain_hunter`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 47.6%, n=63 | 69.8% vs 50.0%, n=96 | 80.5% vs 58.5%, n=118 |
| age_band | 34.9% vs 30.2%, n=63 | 32.3% vs 36.5%, n=96 | 32.2% vs 28.0%, n=118 |
| affluence | 31.7% vs 54.0%, n=63 | 27.1% vs 49.0%, n=96 | 28.0% vs 47.5%, n=118 |
| bargain_hunter | 55.6% vs 65.1%, n=63 | 76.0% vs 67.7%, n=96 | 71.2% vs 61.0%, n=118 |
| child_under_5 | 93.7% vs 95.2%, n=63 | 93.8% vs 91.7%, n=96 | 91.5% vs 89.8%, n=118 |
| child_5_to_12 | 93.7% vs 88.9%, n=63 | 93.8% vs 93.8%, n=96 | 89.0% vs 86.4%, n=118 |
| teen | 95.2% vs 95.2%, n=63 | 91.7% vs 89.6%, n=96 | 91.5% vs 85.6%, n=118 |
| has_dog | 77.8% vs 73.0%, n=63 | 84.4% vs 66.7%, n=96 | 92.4% vs 50.8%, n=118 |
| has_cat | 87.3% vs 85.7%, n=63 | 85.4% vs 79.2%, n=96 | 90.7% vs 64.4%, n=118 |
| recent_event | 33.3% vs 63.5%, n=63 | 47.9% vs 79.2%, n=96 | 39.0% vs 83.1%, n=118 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.8% (93.3% to 100.0%), n=81 | 96.6% (91.6% to 99.2%), n=118 | +2.2 pts (-3.7 pts to +7.3 pts) |
| unusual share | 91.4% (81.0% to 97.8%), n=81 | 92.4% (85.5% to 97.5%), n=118 | -1.0 pts (-12.0 pts to +8.2 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 55.6% (43.3% to 67.2%), n=63 | 79.0% (73.0% to 83.9%), n=214 | -23.4 pts (-37.5 pts to -10.4 pts) |
| age_band | 31.7% (21.6% to 44.0%), n=63 | 33.2% (27.2% to 39.7%), n=214 | -1.4 pts (-15.5 pts to +12.2 pts) |
| affluence | 25.4% (16.3% to 37.3%), n=63 | 29.4% (23.7% to 35.9%), n=214 | -4.0 pts (-15.9 pts to +9.2 pts) |
| bargain_hunter | 68.3% (56.0% to 78.4%), n=63 | 69.6% (63.2% to 75.4%), n=214 | -1.4 pts (-14.9 pts to +10.9 pts) |
| child_under_5 | 95.2% (86.9% to 98.4%), n=63 | 92.1% (87.6% to 95.0%), n=214 | +3.2 pts (-5.6 pts to +9.2 pts) |
| child_5_to_12 | 90.5% (80.7% to 95.6%), n=63 | 92.1% (87.6% to 95.0%), n=214 | -1.6 pts (-11.7 pts to +5.8 pts) |
| teen | 95.2% (86.9% to 98.4%), n=63 | 91.6% (87.1% to 94.6%), n=214 | +3.6 pts (-5.2 pts to +9.9 pts) |
| has_dog | 85.7% (75.0% to 92.3%), n=63 | 86.4% (81.2% to 90.4%), n=214 | -0.7 pts (-12.1 pts to +9.5 pts) |
| has_cat | 84.1% (73.2% to 91.1%), n=63 | 89.3% (84.4% to 92.7%), n=214 | -5.1 pts (-16.6 pts to +4.2 pts) |
| recent_event | 41.3% (30.0% to 53.6%), n=63 | 40.7% (34.3% to 47.3%), n=214 | +0.6 pts (-13.1 pts to +14.8 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+2.2 pts, 95% CI -3.7 pts to +7.3 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-23.4 pts, 95% CI -37.5 pts to -10.4 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 17.0% / 20.1% | 16.0% / 18.3% | 13.8% / 22.8% | -2.6 pts (-4.0 pts to -1.1 pts) | -0.8 pts (-2.9 pts to +1.1 pts) |
| Bargain hunter / not | 103 / 197 | 18.6% / 18.8% | 18.7% / 16.9% | 19.3% / 17.8% | -0.1 pts (-1.6 pts to +1.5 pts) | -2.0 pts (-4.3 pts to +0.4 pts) |
| Low affluence / high affluence | 147 / 75 | 19.8% / 16.1% | 19.7% / 13.4% | 18.9% / 16.2% | +1.2 pts (-0.5 pts to +2.9 pts) | -2.5 pts (-5.0 pts to -0.2 pts) |
| Middle affluence / high affluence | 78 / 75 | 19.4% / 16.1% | 17.4% / 13.4% | 19.5% / 16.2% | +2.0 pts (+0.0 pts to +3.7 pts) | -0.6 pts (-3.3 pts to +2.0 pts) |

Clear differences: buys a lot against buys little, average miss (-2.6 pts); low affluence against high affluence, lean (-2.5 pts); middle affluence against high affluence, average miss (+2.0 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 755 | 0.17 (0.10 to 0.24) | 0.50 (0.44 to 0.57) | +0.6 pts (-1.0 pts to +2.0 pts) | +21.6 pts (+18.8 pts to +24.3 pts) |
| `full` | 755 | 0.23 (0.14 to 0.31) | 0.50 (0.44 to 0.57) | +0.1 pts (-2.0 pts to +2.0 pts) | +21.6 pts (+18.8 pts to +24.3 pts) |
| `raw_stats` | 251 | 0.30 (0.18 to 0.41) | 0.47 (0.36 to 0.57) | +0.1 pts (-3.0 pts to +3.0 pts) | +21.4 pts (+15.7 pts to +27.0 pts) |
| `raw_xml` | 249 | 0.16 (0.05 to 0.27) | 0.47 (0.36 to 0.56) | -0.9 pts (-3.7 pts to +2.0 pts) | +21.3 pts (+15.6 pts to +26.9 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.23), and for truly atypical orders it changes by +0.1 pts, less than the +21.6 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 827 | 0.67 (0.62 to 0.71) | 0.143 (0.116 to 0.171) | 5.2% (1.5% to 8.1%) | 0.10 (0.09 to 0.11) | 0.51 (0.45 to 0.57) |
| `product_only` | 827 | 0.71 (0.66 to 0.75) | 0.130 (0.105 to 0.154) | 14.0% (6.1% to 20.4%) | 0.07 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 827 | 0.67 (0.63 to 0.71) | 0.142 (0.114 to 0.169) | 6.5% (0.0% to 12.6%) | 0.09 (0.08 to 0.10) | 0.62 (0.57 to 0.67) |
| `full` | 827 | 0.73 (0.69 to 0.76) | 0.129 (0.106 to 0.153) | 14.6% (5.0% to 21.3%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.77) |
| `raw_stats` | 278 | 0.75 (0.69 to 0.80) | 0.141 (0.102 to 0.182) | 10.7% (1.3% to 18.6%) | 0.08 (0.07 to 0.10) | 0.69 (0.62 to 0.74) |
| `raw_xml` | 276 | 0.72 (0.65 to 0.78) | 0.141 (0.098 to 0.183) | 11.4% (2.2% to 19.6%) | 0.09 (0.07 to 0.10) | 0.66 (0.59 to 0.72) |
| store-wide rate | 827 | 0.50 | 0.151 (0.118 to 0.185) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 827 | 0.65 (0.61 to 0.69) | 0.134 (0.109 to 0.159) | 11.3% (3.2% to 17.4%) | 0.09 (0.08 to 0.10) | 0.51 (0.44 to 0.58) |
| product's own rate | 827 | 0.68 (0.64 to 0.73) | 0.131 (0.106 to 0.155) | 13.6% (5.2% to 19.8%) | 0.07 (0.07 to 0.08) | 0.59 (0.52 to 0.65) |
| product's rate, steadied | 827 | 0.71 (0.66 to 0.75) | 0.130 (0.105 to 0.154) | 14.0% (5.9% to 20.4%) | 0.07 (0.06 to 0.08) | 0.67 (0.63 to 0.71) |
| customer's own rate | 827 | 0.60 (0.55 to 0.64) | 0.150 (0.120 to 0.181) | 0.8% (-4.6% to 5.8%) | 0.11 (0.09 to 0.12) | 0.30 (0.24 to 0.36) |
| regression, ledger only | 827 | 0.72 (0.68 to 0.75) | 0.133 (0.110 to 0.157) | 11.8% (2.2% to 19.1%) | 0.08 (0.07 to 0.09) | 0.70 (0.65 to 0.74) |
| regression, ledger and track record | 827 | 0.72 (0.69 to 0.76) | 0.130 (0.106 to 0.153) | 14.1% (3.6% to 22.0%) | 0.07 (0.06 to 0.07) | 0.73 (0.70 to 0.77) |
| true odds (ceiling) | 827 | 0.79 (0.76 to 0.82) | 0.115 (0.092 to 0.136) | 24.2% (14.1% to 32.4%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 827 | 0.67 | 0.67 | +0.00 (-0.02 to +0.01) | +0.01 (-0.01 to +0.03) | 0.10 | 0.13 |
| `product_only` | 827 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 827 | 0.67 | 0.67 | +0.00 (-0.02 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 827 | 0.73 | 0.72 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 828 | 0 | 72 | 171 / 254 ms (n=808) | 423 |
| `product_only` | 900 | 828 | 0 | 72 | 171 / 266 ms (n=808) | 872 |
| `raw` | 900 | 828 | 0 | 72 | 225 / 486 ms (n=823) | 3,107 |
| `full` | 900 | 827 | 0 | 73 | 240 / 470 ms (n=822) | 3,721 |
| `raw_stats` | 300 | 278 | 0 | 22 | 228 / 501 ms (n=273) | 3,257 |
| `raw_xml` | 300 | 276 | 0 | 24 | 240 / 501 ms (n=271) | 4,161 |
| `persona` | 300 | 277 | 0 | 23 | 250 / 551 ms (n=273) | 4,058 |

- Requests sent, retries included: 4078. Input tokens in all: 9,810,352.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
