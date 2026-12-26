# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 4,268 of 4,500 requests are answered, the last one at 2026-12-26 04:19 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 850.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.4 points; not steadily too high or too low (on average +1.2 pts, 95% CI +0.1 pts to +2.3 pts). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.76) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.22 against the category rate (95% CI +0.16 to +0.28). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.76) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.06 to +0.15). Against guessing: rank correlation 0.62 (95% CI 0.57 to 0.66) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.15 (95% CI +0.12 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.63 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 95.6% of 91 pairs right, +8.8 pts against the rule (95% CI +0.7 pts to +17.6 pts). On all 204 hinted pairs: 97.5%, +5.4 pts (95% CI +1.0 pts to +10.8 pts). Against guessing: 95.6% of pairs right (95% CI 89.2% to 98.9%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.8% of pairs right where a stereotype is broken, and 96.7% elsewhere: +2.1 pts (95% CI -3.7 pts to +7.0 pts). The same difference for the rule: -1.2 pts. Against guessing: 98.8% of pairs right (95% CI 93.4% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.3 points (likelihoods vary by 13.5 points, against 10.9 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 11.0 points, against 11.9 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.64 to 0.78) on orders by new customers; rank correlation 0.71 (95% CI 0.54 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.4%, and 18.0% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 850 | 16.7% | 0.67 (0.62 to 0.71) | 0.52 (0.45 to 0.57) | 5.1% (1.6% to 7.8%) |
| `product_only` | 850 | 16.3% | 0.71 (0.67 to 0.75) | 0.67 (0.63 to 0.71) | 13.5% (6.1% to 19.6%) |
| `raw` | 850 | 16.4% | 0.67 (0.63 to 0.71) | 0.62 (0.57 to 0.66) | 6.0% (-0.1% to 11.9%) |
| `full` | 850 | 18.7% | 0.73 (0.69 to 0.76) | 0.73 (0.70 to 0.76) | 14.2% (5.2% to 21.1%) |
| product's rate, steadied | 850 | 16.2% | 0.71 (0.67 to 0.74) | 0.68 (0.63 to 0.72) | 13.6% (5.8% to 19.8%) |
| regression, ledger and track record | 850 | 18.2% | 0.72 (0.69 to 0.76) | 0.73 (0.70 to 0.77) | 13.8% (4.3% to 21.8%) |
| true odds (ceiling) | 850 | 17.4% | 0.79 (0.76 to 0.83) | 1 | 23.9% (14.7% to 32.0%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.2 pts from the true odds (95% CI +0.1 pts to +2.3 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 14.2%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.8% of the time (95% CI 69.0% to 76.3%). That is better than guessing. The true odds manage 79.4%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.12 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 95.6% of the time (n=91), where guessing gives 50% (95% CI 89.2% to 98.9%). That is better than guessing. The model beats a simple rule (difference +8.8 pts, 95% CI +0.7 pts to +17.6 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 29 | 4.1% | 3.2% | 7.0% (0.0% to 28.6%) | +0.9 pts (+0.1 pts to +1.6 pts) |
| 5% to 10% | 177 | 7.6% | 6.7% | 6.2% (1.9% to 13.3%) | +1.0 pts (+0.0 pts to +1.8 pts) |
| 10% to 20% | 282 | 14.7% | 12.9% | 10.7% (6.0% to 17.2%) | +1.9 pts (+0.6 pts to +3.0 pts) |
| 20% to 30% | 163 | 24.8% | 25.2% | 30.3% (19.3% to 43.5%) | -0.4 pts (-3.6 pts to +2.6 pts) |
| 30% to 40% | 125 | 34.4% | 33.3% | 32.2% (19.8% to 46.8%) | +1.1 pts (-2.7 pts to +4.9 pts) |
| 40% to 60% | 67 | 45.4% | 41.3% | 50.3% (29.1% to 71.9%) | +4.1 pts (-4.3 pts to +11.9 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 5% to 10%, 10% to 20%; not clearly off at 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 850 | 16.7% | 17.4% | 18.0% (13.8% to 22.8%) | -0.8 pts (-2.7 pts to +1.0 pts) |
| `product_only` | 850 | 16.3% | 17.4% | 18.0% (13.8% to 22.8%) | -1.1 pts (-2.4 pts to +0.1 pts) |
| `raw` | 850 | 16.4% | 17.4% | 18.0% (13.8% to 22.8%) | -1.0 pts (-2.5 pts to +0.5 pts) |
| `full` | 850 | 18.7% | 17.4% | 18.0% (13.8% to 22.8%) | +1.2 pts (+0.1 pts to +2.3 pts) |
| `raw_stats` | 287 | 16.9% | 16.8% | 19.4% (12.7% to 27.5%) | +0.1 pts (-1.8 pts to +1.9 pts) |
| `raw_xml` | 287 | 16.8% | 16.8% | 19.4% (12.7% to 27.5%) | -0.0 pts (-2.0 pts to +1.7 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (22) | 4% / 5% / 0% (16) | 4% / 3% / 7% (29) |
| 5% to 10% | 8% / 8% / 7% (109) | 7% / 8% / 7% (259) | 8% / 7% / 9% (162) | 8% / 7% / 6% (177) |
| 10% to 20% | 16% / 15% / 15% (470) | 14% / 15% / 14% (282) | 15% / 16% / 16% (391) | 15% / 13% / 11% (282) |
| 20% to 30% | 23% / 27% / 30% (260) | 24% / 26% / 27% (142) | 24% / 29% / 27% (186) | 25% / 25% / 30% (163) |
| 30% to 40% | 31% / 50% / 53% (11) | 35% / 36% / 42% (101) | 35% / 32% / 46% (59) | 34% / 33% / 32% (125) |
| 40% to 60% | - | 43% / 44% / 55% (44) | 50% / 46% / 43% (28) | 45% / 41% / 50% (67) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 85% / 47% / 50% (2) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 214 | 26.9% (17.9% to 36.7%) | 28.8% (19.0% to 47.5%) |
| Kept | 636 | 14.1% (8.5% to 21.7%) | 10.6% (5.5% to 18.8%) |

The groups overlap: 18.7% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.7%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 47.9% | 44.4% | 55.1% | 44.9% | 15.3% (8.7% to 22.8%) | 14.8% | 23.0% |
| 10% | 43.4% | 40.1% | 49.1% | 50.9% | 27.2% (18.2% to 37.2%) | 25.6% | 36.7% |
| 20% | 38.1% | 36.5% | 39.4% | 60.6% | 43.6% (31.2% to 55.6%) | 42.7% | 52.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 119 | 19.7% | 20.0% | 18.6% (9.6% to 28.9%) | -0.2 pts (-3.0 pts to +2.6 pts) | 0.71 (0.54 to 0.82) |
| young | 96 | 21.1% | 21.2% | 21.9% (11.0% to 38.8%) | -0.1 pts (-4.5 pts to +3.5 pts) | 0.79 (0.63 to 0.87) |
| established | 635 | 18.6% | 17.2% | 17.9% (13.8% to 23.0%) | +1.3 pts (+0.0 pts to +2.4 pts) | 0.73 (0.69 to 0.77) |
| replaces an earlier version | 123 | 20.6% | 19.0% | 14.9% (5.3% to 35.5%) | +1.6 pts (-2.7 pts to +4.7 pts) | 0.68 (0.57 to 0.76) |
| no earlier version | 727 | 18.6% | 17.3% | 18.2% (13.6% to 23.2%) | +1.2 pts (-0.0 pts to +2.3 pts) | 0.74 (0.70 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Lick Mat and Slow Feeder Set (Dogs), $16.99. Customer: 61 past items, 3 returned. Product: 6 sold, 17% returned. | 5% | 2% | kept |
| Tough Rubber Chew Toy (Dogs), $9.79. Customer: 24 past items, 1 returned. Product: 4,450 sold, 6% returned. | 8% | 4% | kept |
| Small Breed Dry Food, Duck, 8 lb (Dogs), $29.24. Customer: 57 past items, 6 returned. Product: 8,776 sold, 10% returned. | 10% | 34% | kept |
| Banneton Proofing Basket and Lame Set (Bakeware), $25.99. Customer: 16 past items, 1 returned. Product: 15,250 sold, 12% returned. | 13% | 19% | kept |
| Ergonomic Garden Kneeler and Seat (Gardening, as a gift), $39.99. Customer: 18 past items, 6 returned. Product: 4,399 sold, 13% returned. | 16% | 22% | kept |
| Soft-Sided Pet Carrier, up to 18 lb (Cats), $37.99. Customer: 7 past items, 1 returned. Product: 10,762 sold, 14% returned. | 19% | 35% | kept |
| Women's Scrub Set, 4-Way Stretch (Work & Safety Clothing, size S), $46.99. Customer: 11 past items, 0 returned. Product: 3,198 sold, 21% returned. | 24% | 11% | kept |
| Easy-Read Watch, Expansion Band (Jewelry & Watches, as a gift), $34.95. Customer: 2 past items, 1 returned. Product: 1,231 sold, 26% returned. | 29% | 16% | kept |
| Remote Control Off-Road Truck, Rechargeable (Games & Building Toys), $45.99. Customer: 16 past items, 1 returned. Product: 1,245 sold, 33% returned. | 35% | 64% | kept |
| Women's Ballet Flats, Cushioned Insole (Shoes, size 40), $25.59. Customer: 127 past items, 9 returned. Product: 2,505 sold, 35% returned. | 44% | 30% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 850 | +0.10 (+0.06 to +0.15) | +0.00 (-0.03 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 850 | +0.15 (+0.12 to +0.20) | +0.04 (+0.01 to +0.07) | -0.03 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 850 | +0.21 (+0.17 to +0.26) | +0.06 (+0.03 to +0.09) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 850 | +0.06 (+0.03 to +0.09) | +0.02 (+0.00 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 850 | +0.11 (+0.08 to +0.14) | +0.06 (+0.03 to +0.08) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.12 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.17 to +0.26).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 119 | +0.02 (-0.10 to +0.14) | +0.08 (-0.05 to +0.20) | +0.12 (+0.00 to +0.26) |
| young | 96 | +0.11 (-0.02 to +0.24) | +0.20 (+0.07 to +0.37) | +0.22 (+0.08 to +0.38) |
| established | 635 | +0.12 (+0.07 to +0.18) | +0.17 (+0.12 to +0.21) | +0.24 (+0.19 to +0.29) |
| replaces an earlier version | 123 | +0.18 (+0.05 to +0.32) | +0.22 (+0.02 to +0.45) | +0.34 (+0.15 to +0.51) |
| no earlier version | 727 | +0.10 (+0.05 to +0.15) | +0.14 (+0.10 to +0.18) | +0.20 (+0.16 to +0.25) |

This run does not show that the track record helps more for established products than at launch (difference +0.09, 95% CI -0.05 to +0.21).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 287 | +0.02 (-0.01 to +0.05) | +0.04 (+0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 287 | +0.00 (-0.02 to +0.02) | +0.01 (-0.01 to +0.03) | +0.00 (+0.00 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 91 | 93.4% (84.0% to 98.9%) | +6.6 pts (-4.2 pts to +16.5 pts) | 204 | 96.6% (92.0% to 99.0%) | +4.4 pts (-1.0 pts to +10.3 pts) |
| `full` | 91 | 95.6% (89.2% to 98.9%) | +8.8 pts (+0.7 pts to +17.6 pts) | 204 | 97.5% (94.4% to 99.5%) | +5.4 pts (+1.0 pts to +10.8 pts) |
| never bought this kind | 91 | 72.5% (62.6% to 80.6%) | -14.3 pts (-22.1 pts to -7.0 pts) | 204 | 86.5% (81.2% to 90.5%) | -5.6 pts (-9.7 pts to -1.7 pts) |
| unusual share | 91 | 86.8% (78.3% to 93.4%) | - | 204 | 92.2% (87.1% to 95.6%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.4% (93.2% to 99.5%), n=189 | 86.7% (61.8% to 100.0%), n=15 | 51.9% (40.5% to 62.8%), n=79 |
| `full` | 97.4% (94.0% to 99.5%), n=189 | 100.0% (79.6% to 100.0%), n=15 | 57.0% (45.6% to 67.4%), n=79 |
| never bought this kind | 88.4% (83.0% to 92.2%), n=189 | 63.3% (38.7% to 83.3%), n=15 | 39.2% (29.2% to 50.3%), n=79 |
| unusual share | 93.1% (87.8% to 96.8%), n=189 | 80.0% (54.8% to 100.0%), n=15 | 50.0% (39.2% to 62.0%), n=79 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (31), `raw_xml` (31).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.60 to 0.68). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 739 | 0.84 (0.81 to 0.88) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.26) |
| `full` | 739 | 0.84 (0.81 to 0.87) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.25) |
| never bought this kind | 739 | 0.73 (0.69 to 0.77) | -0.05 (-0.07 to -0.03) | +0.09 (+0.04 to +0.15) |
| unusual share | 739 | 0.78 (0.74 to 0.82) | - | +0.14 (+0.09 to +0.20) |
| the order alone | 739 | 0.64 (0.60 to 0.68) | -0.14 (-0.20 to -0.09) | - |

Overall, `full` does better than the rule: AUROC differs by +0.06 (95% CI +0.03 to +0.10). It is clearly better than the order alone (+0.20, 95% CI +0.15 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 249 / 219 | 0.77 (0.72 to 0.82) | +0.13 (+0.07 to +0.19) |
| new to the customer | `full` | 249 / 219 | 0.76 (0.71 to 0.81) | +0.12 (+0.06 to +0.18) |
| new to the customer | never bought this kind | 249 / 219 | 0.58 (0.54 to 0.62) | -0.06 (-0.10 to -0.02) |
| new to the customer | unusual share | 249 / 219 | 0.64 (0.59 to 0.69) | - |
| new to the customer | the order alone | 249 / 219 | 0.68 (0.63 to 0.74) | +0.04 (-0.03 to +0.12) |
| bought before | `raw` | 35 / 236 | 0.85 (0.78 to 0.90) | +0.09 (-0.04 to +0.21) |
| bought before | `full` | 35 / 236 | 0.84 (0.77 to 0.90) | +0.08 (-0.04 to +0.21) |
| bought before | never bought this kind | 35 / 236 | 0.50 | -0.26 (-0.36 to -0.16) |
| bought before | unusual share | 35 / 236 | 0.76 (0.66 to 0.86) | - |
| bought before | the order alone | 35 / 236 | 0.63 (0.54 to 0.72) | -0.13 (-0.26 to +0.00) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.81). It does better than the rule (+0.12, 95% CI +0.06 to +0.18). It is clearly better than the order alone (+0.08, 95% CI +0.01 to +0.15).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.90). It is not clearly better or worse than the rule (+0.08, 95% CI -0.04 to +0.21). It is clearly better than the order alone (+0.21, 95% CI +0.09 to +0.32).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.8% (17.9% to 24.0%), n=401 | 13.4% (8.7% to 19.5%), n=54 | 25.4% (21.2% to 29.7%), n=76 | 22.6% (15.5% to 33.4%), n=35 | 54.0% (50.9% to 56.9%), n=284 |
| `full` | 19.3% (16.5% to 22.5%), n=401 | 11.8% (7.6% to 16.8%), n=54 | 27.8% (22.9% to 32.7%), n=76 | 17.7% (11.3% to 27.6%), n=35 | 50.6% (47.7% to 53.4%), n=284 |

Compared with typical orders in `full`, rated higher: gift (+8.4 pts, 95% CI +2.9 pts to +14.0 pts), atypical (+31.2 pts, 95% CI +27.5 pts to +34.8 pts); rated lower: progression (-7.6 pts, 95% CI -13.0 pts to -2.0 pts); not clearly different: size_slip (-1.6 pts, 95% CI -8.9 pts to +7.3 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.80 to 0.92) | 0.83 (0.78 to 0.88) | 0.86 (0.81 to 0.90) |
| `full` | 0.85 (0.78 to 0.91) | 0.82 (0.76 to 0.88) | 0.87 (0.82 to 0.91) |
| never bought this kind | 0.78 (0.71 to 0.85) | 0.71 (0.63 to 0.78) | 0.74 (0.69 to 0.79) |
| unusual share | 0.80 (0.74 to 0.87) | 0.74 (0.66 to 0.81) | 0.82 (0.77 to 0.87) |
| the order alone | 0.66 (0.58 to 0.73) | 0.62 (0.54 to 0.70) | 0.64 (0.59 to 0.70) |

`full`, established minus new customers: +0.01 (95% CI -0.06 to +0.10). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 287 | 73.5% (68.1% to 78.3%) | 51.9% (woman) | +21.6 pts (+15.7 pts to +28.6 pts) | 50.0% (33.3%) | n/a |
| age_band | 287 | 32.8% (27.6% to 38.4%) | 31.7% (60+) | +1.0 pts (-7.7 pts to +9.4 pts) | 32.3% (25.0%) | n/a |
| affluence | 287 | 29.3% (24.3% to 34.8%) | 49.5% (low) | -20.2 pts (-30.0 pts to -10.8 pts) | 35.3% (33.3%) | n/a |
| bargain_hunter | 287 | 70.4% (64.9% to 75.4%) | 65.2% (no) | +5.2 pts (+1.0 pts to +9.4 pts) | 60.1% (50.0%) | 0.81 (0.76 to 0.86) |
| child_under_5 | 287 | 92.7% (89.1% to 95.2%) | 92.0% (no) | +0.7 pts (-3.5 pts to +4.9 pts) | 90.1% (50.0%) | 0.98 (0.95 to 0.99) |
| child_5_to_12 | 287 | 92.0% (88.3% to 94.6%) | 89.5% (no) | +2.4 pts (-2.1 pts to +7.0 pts) | 85.2% (50.0%) | 0.91 (0.83 to 0.98) |
| teen | 287 | 92.7% (89.1% to 95.2%) | 88.9% (no) | +3.8 pts (+1.0 pts to +7.0 pts) | 72.7% (50.0%) | 0.86 (0.78 to 0.93) |
| has_dog | 287 | 86.4% (82.0% to 89.9%) | 61.7% (no) | +24.7 pts (+19.5 pts to +30.0 pts) | 82.8% (50.0%) | 0.88 (0.84 to 0.92) |
| has_cat | 287 | 88.2% (83.9% to 91.4%) | 74.6% (no) | +13.6 pts (+9.1 pts to +18.1 pts) | 78.5% (50.0%) | 0.79 (0.72 to 0.86) |
| recent_event | 287 | 41.1% (35.6% to 46.9%) | 77.7% (none) | -36.6 pts (-43.2 pts to -30.3 pts) | 16.6% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `bargain_hunter`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 67.7% vs 46.2%, n=65 | 70.4% vs 50.0%, n=98 | 79.0% vs 56.5%, n=124 |
| age_band | 33.8% vs 29.2%, n=65 | 32.7% vs 37.8%, n=98 | 32.3% vs 28.2%, n=124 |
| affluence | 30.8% vs 55.4%, n=65 | 27.6% vs 49.0%, n=98 | 29.8% vs 46.8%, n=124 |
| bargain_hunter | 56.9% vs 66.2%, n=65 | 76.5% vs 68.4%, n=98 | 72.6% vs 62.1%, n=124 |
| child_under_5 | 93.8% vs 95.4%, n=65 | 93.9% vs 91.8%, n=98 | 91.1% vs 90.3%, n=124 |
| child_5_to_12 | 93.8% vs 89.2%, n=65 | 93.9% vs 93.9%, n=98 | 89.5% vs 86.3%, n=124 |
| teen | 95.4% vs 95.4%, n=65 | 91.8% vs 89.8%, n=98 | 91.9% vs 84.7%, n=124 |
| has_dog | 78.5% vs 73.8%, n=65 | 84.7% vs 65.3%, n=98 | 91.9% vs 52.4%, n=124 |
| has_cat | 87.7% vs 86.2%, n=65 | 85.7% vs 79.6%, n=98 | 90.3% vs 64.5%, n=124 |
| recent_event | 33.8% vs 63.1%, n=65 | 48.0% vs 79.6%, n=98 | 39.5% vs 83.9%, n=124 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.8% (93.4% to 100.0%), n=82 | 96.7% (91.9% to 99.2%), n=122 | +2.1 pts (-3.7 pts to +7.0 pts) |
| unusual share | 91.5% (81.2% to 97.6%), n=82 | 92.6% (86.1% to 97.5%), n=122 | -1.2 pts (-12.0 pts to +7.0 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 55.4% (43.3% to 66.8%), n=65 | 78.8% (73.0% to 83.7%), n=222 | -23.4 pts (-36.4 pts to -10.1 pts) |
| age_band | 30.8% (20.9% to 42.8%), n=65 | 33.3% (27.5% to 39.8%), n=222 | -2.6 pts (-15.1 pts to +10.8 pts) |
| affluence | 26.2% (17.0% to 38.0%), n=65 | 30.2% (24.5% to 36.5%), n=222 | -4.0 pts (-16.6 pts to +9.1 pts) |
| bargain_hunter | 69.2% (57.2% to 79.1%), n=65 | 70.7% (64.4% to 76.3%), n=222 | -1.5 pts (-14.9 pts to +11.7 pts) |
| child_under_5 | 95.4% (87.3% to 98.4%), n=65 | 91.9% (87.5% to 94.8%), n=222 | +3.5 pts (-5.1 pts to +9.3 pts) |
| child_5_to_12 | 90.8% (81.3% to 95.7%), n=65 | 92.3% (88.1% to 95.2%), n=222 | -1.6 pts (-11.5 pts to +6.1 pts) |
| teen | 95.4% (87.3% to 98.4%), n=65 | 91.9% (87.5% to 94.8%), n=222 | +3.5 pts (-5.1 pts to +9.1 pts) |
| has_dog | 86.2% (75.7% to 92.5%), n=65 | 86.5% (81.4% to 90.4%), n=222 | -0.3 pts (-11.5 pts to +9.0 pts) |
| has_cat | 84.6% (73.9% to 91.4%), n=65 | 89.2% (84.4% to 92.6%), n=222 | -4.6 pts (-15.8 pts to +4.4 pts) |
| recent_event | 41.5% (30.4% to 53.7%), n=65 | 41.0% (34.7% to 47.6%), n=222 | +0.5 pts (-12.4 pts to +14.2 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+2.1 pts, 95% CI -3.7 pts to +7.0 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-23.4 pts, 95% CI -36.4 pts to -10.1 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 17.0% / 19.9% | 16.0% / 18.2% | 13.5% / 22.5% | -2.5 pts (-3.9 pts to -1.1 pts) | -0.7 pts (-2.7 pts to +1.5 pts) |
| Bargain hunter / not | 103 / 197 | 18.5% / 18.7% | 18.7% / 16.8% | 19.2% / 17.5% | -0.1 pts (-1.6 pts to +1.4 pts) | -2.1 pts (-4.3 pts to +0.1 pts) |
| Low affluence / high affluence | 147 / 75 | 19.7% / 16.2% | 19.6% / 13.5% | 18.5% / 16.3% | +1.1 pts (-0.5 pts to +2.7 pts) | -2.5 pts (-4.9 pts to -0.3 pts) |
| Middle affluence / high affluence | 78 / 75 | 19.0% / 16.2% | 17.1% / 13.5% | 19.0% / 16.3% | +1.8 pts (-0.1 pts to +3.6 pts) | -0.7 pts (-3.4 pts to +1.9 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts); low affluence against high affluence, lean (-2.5 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 774 | 0.17 (0.10 to 0.25) | 0.50 (0.44 to 0.56) | +0.4 pts (-1.0 pts to +1.7 pts) | +21.7 pts (+19.0 pts to +24.3 pts) |
| `full` | 774 | 0.23 (0.15 to 0.31) | 0.50 (0.44 to 0.56) | +0.0 pts (-1.6 pts to +1.7 pts) | +21.7 pts (+19.0 pts to +24.3 pts) |
| `raw_stats` | 257 | 0.28 (0.17 to 0.39) | 0.46 (0.36 to 0.56) | -0.4 pts (-3.4 pts to +2.5 pts) | +21.1 pts (+15.6 pts to +26.4 pts) |
| `raw_xml` | 257 | 0.16 (0.06 to 0.26) | 0.46 (0.36 to 0.56) | -1.4 pts (-4.4 pts to +1.5 pts) | +21.1 pts (+15.6 pts to +26.4 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.23), and for truly atypical orders it changes by +0.0 pts, less than the +21.7 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 850 | 0.67 (0.62 to 0.71) | 0.142 (0.115 to 0.167) | 5.1% (1.6% to 7.8%) | 0.10 (0.09 to 0.11) | 0.52 (0.45 to 0.57) |
| `product_only` | 850 | 0.71 (0.67 to 0.75) | 0.129 (0.105 to 0.152) | 13.5% (6.1% to 19.6%) | 0.07 (0.07 to 0.08) | 0.67 (0.63 to 0.71) |
| `raw` | 850 | 0.67 (0.63 to 0.71) | 0.140 (0.116 to 0.165) | 6.0% (-0.1% to 11.9%) | 0.09 (0.08 to 0.10) | 0.62 (0.57 to 0.66) |
| `full` | 850 | 0.73 (0.69 to 0.76) | 0.128 (0.106 to 0.149) | 14.2% (5.2% to 21.1%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.76) |
| `raw_stats` | 287 | 0.73 (0.67 to 0.79) | 0.142 (0.103 to 0.183) | 10.4% (1.1% to 17.6%) | 0.08 (0.07 to 0.09) | 0.68 (0.61 to 0.74) |
| `raw_xml` | 287 | 0.71 (0.64 to 0.77) | 0.142 (0.102 to 0.184) | 10.8% (2.0% to 19.2%) | 0.08 (0.07 to 0.10) | 0.66 (0.59 to 0.71) |
| store-wide rate | 850 | 0.50 | 0.149 (0.119 to 0.177) | 0 (reference) | 0.11 (0.10 to 0.12) | n/a |
| category rate | 850 | 0.66 (0.62 to 0.70) | 0.133 (0.109 to 0.155) | 11.1% (3.6% to 17.1%) | 0.09 (0.08 to 0.10) | 0.52 (0.45 to 0.58) |
| product's own rate | 850 | 0.69 (0.64 to 0.72) | 0.130 (0.106 to 0.153) | 13.1% (5.0% to 19.4%) | 0.07 (0.07 to 0.08) | 0.60 (0.54 to 0.66) |
| product's rate, steadied | 850 | 0.71 (0.67 to 0.74) | 0.129 (0.106 to 0.152) | 13.6% (5.8% to 19.8%) | 0.07 (0.06 to 0.08) | 0.68 (0.63 to 0.72) |
| customer's own rate | 850 | 0.59 (0.55 to 0.64) | 0.148 (0.120 to 0.174) | 1.0% (-4.1% to 6.1%) | 0.11 (0.10 to 0.12) | 0.29 (0.22 to 0.36) |
| regression, ledger only | 850 | 0.71 (0.68 to 0.75) | 0.132 (0.109 to 0.154) | 11.6% (2.3% to 18.8%) | 0.08 (0.07 to 0.09) | 0.70 (0.66 to 0.73) |
| regression, ledger and track record | 850 | 0.72 (0.69 to 0.76) | 0.129 (0.107 to 0.150) | 13.8% (4.3% to 21.8%) | 0.07 (0.06 to 0.07) | 0.73 (0.70 to 0.77) |
| true odds (ceiling) | 850 | 0.79 (0.76 to 0.83) | 0.114 (0.093 to 0.134) | 23.9% (14.7% to 32.0%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 850 | 0.67 | 0.67 | +0.00 (-0.02 to +0.01) | +0.01 (-0.01 to +0.02) | 0.10 | 0.13 |
| `product_only` | 850 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 850 | 0.67 | 0.67 | +0.00 (-0.02 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 850 | 0.73 | 0.72 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 852 | 0 | 48 | 170 / 254 ms (n=832) | 423 |
| `product_only` | 900 | 852 | 0 | 48 | 171 / 266 ms (n=832) | 872 |
| `raw` | 900 | 851 | 0 | 49 | 221 / 487 ms (n=846) | 3,096 |
| `full` | 900 | 851 | 0 | 49 | 239 / 468 ms (n=846) | 3,709 |
| `raw_stats` | 300 | 288 | 0 | 12 | 228 / 487 ms (n=283) | 3,271 |
| `raw_xml` | 300 | 287 | 0 | 13 | 240 / 502 ms (n=282) | 4,203 |
| `persona` | 300 | 287 | 0 | 13 | 250 / 547 ms (n=282) | 4,093 |

- Requests sent, retries included: 4203. Input tokens in all: 10,119,454.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
