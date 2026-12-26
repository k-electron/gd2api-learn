# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,052 of 4,500 requests are answered, the last one at 2026-12-26 01:29 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 400.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.4 points; not steadily too high or too low (on average +0.7 pts, 95% CI -0.8 pts to +2.2 pts). Against guessing: rank correlation 0.74 (95% CI 0.69 to 0.79) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.04), +0.27 against the category rate (95% CI +0.17 to +0.37). Against guessing: rank correlation 0.74 (95% CI 0.69 to 0.79) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.04 to +0.19). Against guessing: rank correlation 0.63 (95% CI 0.56 to 0.70) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.13 (95% CI +0.07 to +0.19). Against guessing: rank correlation 0.66 (95% CI 0.59 to 0.72) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 97.8% of 45 pairs right, +13.3 pts against the rule (95% CI +3.4 pts to +26.3 pts). On all 95 hinted pairs: 98.9%, +9.5 pts (95% CI +3.2 pts to +18.2 pts). Against guessing: 97.8% of pairs right (95% CI 88.4% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.3% elsewhere: +1.7 pts (95% CI -7.8 pts to +9.1 pts). The same difference for the rule: -4.9 pts. Against guessing: 100.0% of pairs right (95% CI 90.6% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 12.4 points, against 10.5 for established ones). New products: calibration gap 1.9 points (likelihoods vary by 12.3 points, against 11.1 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.58 to 0.80, so the exact figure is uncertain) on orders by new customers; rank correlation 0.63 (95% CI 0.34 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.9%, and 17.5% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 400 | 16.4% | 0.66 (0.60 to 0.73) | 0.53 (0.44 to 0.61) | 2.6% (-2.3% to 6.5%) |
| `product_only` | 400 | 16.0% | 0.69 (0.63 to 0.75) | 0.66 (0.59 to 0.72) | 10.3% (-0.4% to 18.7%) |
| `raw` | 400 | 16.0% | 0.67 (0.60 to 0.73) | 0.63 (0.56 to 0.70) | 3.0% (-4.7% to 10.0%) |
| `full` | 400 | 18.6% | 0.72 (0.66 to 0.78) | 0.74 (0.69 to 0.79) | 11.6% (-1.3% to 20.7%) |
| product's rate, steadied | 400 | 16.0% | 0.69 (0.63 to 0.75) | 0.65 (0.59 to 0.71) | 10.2% (-1.3% to 19.5%) |
| regression, ledger and track record | 400 | 17.8% | 0.71 (0.66 to 0.76) | 0.73 (0.67 to 0.77) | 10.0% (-3.8% to 19.5%) |
| true odds (ceiling) | 400 | 17.9% | 0.82 (0.76 to 0.86) | 1 | 24.2% (11.1% to 35.1%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.7 pts from the true odds (95% CI -0.8 pts to +2.2 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 11.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.0% of the time (95% CI 66.2% to 77.7%). That is better than guessing. The true odds manage 81.5%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.04 to +0.19).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.07 to +0.19).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.8% of the time (n=45), where guessing gives 50% (95% CI 88.4% to 100.0%). That is better than guessing. The model beats a simple rule (difference +13.3 pts, 95% CI +3.4 pts to +26.3 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 11 | 4.6% | 3.1% | 22.4% (0.0% to 66.8%) | +1.5 pts (-0.1 pts to +2.0 pts) |
| 5% to 10% | 86 | 7.7% | 6.6% | 2.9% (0.1% to 13.4%) | +1.1 pts (-0.5 pts to +2.4 pts) |
| 10% to 20% | 131 | 14.6% | 12.9% | 10.4% (3.2% to 21.0%) | +1.7 pts (-0.1 pts to +3.3 pts) |
| 20% to 30% | 72 | 24.6% | 26.8% | 35.9% (19.5% to 54.5%) | -2.2 pts (-5.9 pts to +1.0 pts) |
| 30% to 40% | 71 | 34.3% | 33.6% | 28.7% (10.6% to 49.5%) | +0.7 pts (-4.3 pts to +6.1 pts) |
| 40% to 60% | 26 | 43.2% | 41.9% | 46.5% (12.6% to 87.0%) | +1.3 pts (-16.2 pts to +15.9 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 400 | 16.4% | 17.9% | 17.5% (11.7% to 24.6%) | -1.5 pts (-3.8 pts to +0.7 pts) |
| `product_only` | 400 | 16.0% | 17.9% | 17.5% (11.7% to 24.6%) | -2.0 pts (-3.5 pts to -0.5 pts) |
| `raw` | 400 | 16.0% | 17.9% | 17.5% (11.7% to 24.6%) | -1.9 pts (-4.2 pts to +0.4 pts) |
| `full` | 400 | 18.6% | 17.9% | 17.5% (11.7% to 24.6%) | +0.7 pts (-0.8 pts to +2.2 pts) |
| `raw_stats` | 148 | 16.4% | 15.7% | 11.6% (5.3% to 21.8%) | +0.7 pts (-2.5 pts to +3.4 pts) |
| `raw_xml` | 148 | 15.8% | 15.7% | 11.6% (5.3% to 21.8%) | +0.1 pts (-2.7 pts to +2.5 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 7% / 4% (11) | 4% / 7% / 0% (8) | 5% / 3% / 22% (11) |
| 5% to 10% | 8% / 8% / 11% (49) | 8% / 8% / 7% (129) | 8% / 7% / 10% (76) | 8% / 7% / 3% (86) |
| 10% to 20% | 16% / 16% / 16% (239) | 14% / 17% / 16% (123) | 14% / 18% / 17% (188) | 15% / 13% / 10% (131) |
| 20% to 30% | 23% / 30% / 30% (107) | 23% / 27% / 26% (62) | 23% / 27% / 24% (86) | 25% / 27% / 36% (72) |
| 30% to 40% | 31% / 48% / 26% (5) | 34% / 37% / 38% (64) | 35% / 28% / 28% (30) | 34% / 34% / 29% (71) |
| 40% to 60% | - | 42% / 53% / 59% (11) | 50% / 46% / 48% (10) | 43% / 42% / 46% (26) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 96 | 25.9% (16.3% to 36.7%) | 31.8% (22.4% to 41.1%) |
| Kept | 304 | 14.4% (8.6% to 23.5%) | 11.1% (5.8% to 19.7%) |

The groups overlap: 21.7% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 12.3%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.2% | 42.2% | 50.2% | 49.8% | 14.3% (5.3% to 25.7%) | 9.6% | 19.4% |
| 10% | 40.3% | 41.1% | 52.7% | 47.3% | 30.1% (16.2% to 43.6%) | 20.0% | 33.7% |
| 20% | 36.6% | 35.7% | 33.8% | 66.2% | 38.5% (21.6% to 60.4%) | 37.1% | 51.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 70 | 21.9% | 21.9% | 16.6% (6.8% to 31.6%) | +0.0 pts (-2.7 pts to +3.0 pts) | 0.63 (0.34 to 0.82) |
| young | 42 | 15.9% | 13.9% | 14.6% (3.6% to 30.6%) | +2.0 pts (-0.4 pts to +4.2 pts) | 0.80 (0.60 to 0.90) |
| established | 288 | 18.6% | 17.9% | 17.6% (11.3% to 25.2%) | +0.7 pts (-0.9 pts to +2.2 pts) | 0.73 (0.67 to 0.79) |
| replaces an earlier version | 55 | 22.1% | 19.9% | 13.8% (2.7% to 48.0%) | +2.2 pts (-1.0 pts to +5.0 pts) | 0.76 (0.60 to 0.87) |
| no earlier version | 345 | 18.5% | 17.8% | 17.7% (11.3% to 25.0%) | +0.6 pts (-0.9 pts to +2.3 pts) | 0.74 (0.68 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 165 past items, 23 returned. Product: 2,088 sold, 6% returned. | 6% | 6% | kept |
| What the Tide Kept: A Novel (Fiction), $26.00. Customer: 2 past items, 0 returned. Product: 10 sold, 0% returned. | 8% | 4% | kept |
| 1000-Piece Jigsaw, Autumn Market (Games & Puzzles), $18.99. Customer: 4 past items, 1 returned. Product: no sales old enough to count. | 10% | 4% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $46.74. Customer: 169 past items, 20 returned. Product: 5,293 sold, 8% returned. | 13% | 7% | kept |
| Orthopedic Dog Bed, 36 in (Dogs), $64.99. Customer: 13 past items, 1 returned. Product: 5,325 sold, 16% returned. | 16% | 13% | kept |
| Youth Court Sneakers (Kids' Shoes, size 37), $52.00. Customer: 12 past items, 0 returned. Product: 18,264 sold, 20% returned. | 19% | 13% | kept |
| Bed Assist Rail with Storage Pocket (Health & Mobility Aids), $39.99. Customer: 1 past item, 0 returned. Product: 227 sold, 23% returned. | 24% | 47% | came back |
| Wireless Game Controller, PC and Console (Gaming), $39.99. Customer: 17 past items, 1 returned. Product: 1,076 sold, 37% returned. | 30% | 51% | kept |
| Handheld Retro Game Console, 400 Games (Gaming), $44.99. Customer: 1 past item, 0 returned. Product: 4,771 sold, 32% returned. | 35% | 41% | came back |
| Women's Ballet Flats, Cushioned Insole, Square Toe (Shoes, size 39), $34.99. Customer: 3 past items, 1 returned. Product: no sales old enough to count. | 43% | 50% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 400 | +0.11 (+0.04 to +0.19) | +0.00 (-0.05 to +0.06) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 400 | +0.13 (+0.07 to +0.19) | +0.03 (-0.02 to +0.07) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 400 | +0.21 (+0.13 to +0.29) | +0.06 (+0.01 to +0.11) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 400 | +0.08 (+0.03 to +0.13) | +0.03 (+0.00 to +0.07) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 400 | +0.10 (+0.06 to +0.15) | +0.05 (+0.02 to +0.10) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.04 to +0.19).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.07 to +0.19).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.13 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.03 to +0.13).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 70 | +0.05 (-0.12 to +0.25) | -0.02 (-0.16 to +0.14) | +0.06 (-0.12 to +0.25) |
| young | 42 | +0.04 (-0.22 to +0.33) | +0.06 (-0.04 to +0.19) | +0.13 (-0.08 to +0.37) |
| established | 288 | +0.15 (+0.05 to +0.25) | +0.20 (+0.12 to +0.28) | +0.28 (+0.18 to +0.37) |
| replaces an earlier version | 55 | +0.19 (-0.01 to +0.41) | +0.03 (-0.14 to +0.17) | +0.28 (+0.11 to +0.47) |
| no earlier version | 345 | +0.11 (+0.02 to +0.20) | +0.15 (+0.08 to +0.21) | +0.21 (+0.12 to +0.31) |

It helps more for established products than at launch (difference +0.21, 95% CI +0.03 to +0.40).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 148 | +0.03 (-0.02 to +0.07) | +0.03 (+0.00 to +0.07) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 148 | +0.01 (-0.02 to +0.04) | +0.03 (+0.00 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 45 | 93.3% (78.5% to 100.0%) | +8.9 pts (-7.0 pts to +22.6 pts) | 95 | 96.8% (88.7% to 100.0%) | +7.4 pts (-1.6 pts to +16.3 pts) |
| `full` | 45 | 97.8% (88.4% to 100.0%) | +13.3 pts (+3.4 pts to +26.3 pts) | 95 | 98.9% (94.3% to 100.0%) | +9.5 pts (+3.2 pts to +18.2 pts) |
| never bought this kind | 45 | 70.0% (55.5% to 81.4%) | -14.4 pts (-25.0 pts to -4.7 pts) | 95 | 84.2% (75.6% to 90.2%) | -5.3 pts (-11.4 pts to +1.0 pts) |
| unusual share | 45 | 84.4% (71.0% to 93.3%) | - | 95 | 89.5% (80.5% to 95.8%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.9% (93.8% to 100.0%), n=89 | 66.7%, n=6 | 56.4% (41.0% to 71.8%), n=39 |
| `full` | 98.9% (93.8% to 100.0%), n=89 | 100.0%, n=6 | 53.8% (38.3% to 69.2%), n=39 |
| never bought this kind | 86.5% (77.9% to 92.1%), n=89 | 50.0%, n=6 | 39.7% (26.0% to 55.3%), n=39 |
| unusual share | 91.0% (81.6% to 96.6%), n=89 | 66.7%, n=6 | 46.2% (31.6% to 61.4%), n=39 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (19), `raw_xml` (19).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.59 to 0.70). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 360 | 0.86 (0.82 to 0.89) | +0.10 (+0.05 to +0.15) | +0.21 (+0.15 to +0.27) |
| `full` | 360 | 0.85 (0.80 to 0.88) | +0.09 (+0.04 to +0.14) | +0.20 (+0.13 to +0.26) |
| never bought this kind | 360 | 0.71 (0.66 to 0.76) | -0.05 (-0.08 to -0.01) | +0.06 (-0.02 to +0.13) |
| unusual share | 360 | 0.76 (0.70 to 0.81) | - | +0.11 (+0.02 to +0.19) |
| the order alone | 360 | 0.65 (0.59 to 0.70) | -0.11 (-0.19 to -0.02) | - |

Overall, `full` does better than the rule: AUROC differs by +0.09 (95% CI +0.04 to +0.14). It is clearly better than the order alone (+0.20, 95% CI +0.13 to +0.26).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 120 / 120 | 0.79 (0.73 to 0.84) | +0.16 (+0.08 to +0.23) |
| new to the customer | `full` | 120 / 120 | 0.78 (0.71 to 0.84) | +0.14 (+0.06 to +0.22) |
| new to the customer | never bought this kind | 120 / 120 | 0.57 (0.50 to 0.62) | -0.07 (-0.13 to -0.01) |
| new to the customer | unusual share | 120 / 120 | 0.63 (0.57 to 0.70) | - |
| new to the customer | the order alone | 120 / 120 | 0.68 (0.60 to 0.75) | +0.04 (-0.06 to +0.14) |
| bought before | `raw` | 15 / 105 | 0.90 (0.82 to 0.95) | +0.19 (+0.01 to +0.37) |
| bought before | `full` | 15 / 105 | 0.87 (0.79 to 0.93) | +0.17 (-0.02 to +0.34) |
| bought before | never bought this kind | 15 / 105 | 0.50 | -0.20 (-0.35 to -0.04) |
| bought before | unusual share | 15 / 105 | 0.70 (0.54 to 0.85) | - |
| bought before | the order alone | 15 / 105 | 0.68 (0.56 to 0.79) | -0.02 (-0.23 to +0.18) |

- Subcategory new to the customer: `full` has AUROC 0.78 (95% CI 0.71 to 0.84). It does better than the rule (+0.14, 95% CI +0.06 to +0.22). It is clearly better than the order alone (+0.10, 95% CI +0.02 to +0.19).
- Subcategory bought before: `full` has AUROC 0.87 (95% CI 0.79 to 0.93). It is not clearly better or worse than the rule (+0.17, 95% CI -0.02 to +0.34). It is clearly better than the order alone (+0.18, 95% CI +0.06 to +0.33).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.6% (17.8% to 25.4%), n=197 | 10.3% (5.8% to 16.4%), n=28 | 27.3% (20.2% to 34.7%), n=23 | 17.4% (12.3% to 24.9%), n=17 | 56.1% (52.2% to 59.9%), n=135 |
| `full` | 20.8% (17.1% to 24.7%), n=197 | 9.0% (5.5% to 13.4%), n=28 | 27.6% (20.9% to 34.8%), n=23 | 13.4% (9.1% to 18.7%), n=17 | 52.3% (48.7% to 55.8%), n=135 |

Compared with typical orders in `full`, rated higher: atypical (+31.5 pts, 95% CI +26.7 pts to +36.2 pts); rated lower: progression (-11.9 pts, 95% CI -17.3 pts to -6.0 pts), size_slip (-7.5 pts, 95% CI -13.8 pts to -1.0 pts); not clearly different: gift (+6.8 pts, 95% CI -1.6 pts to +15.0 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.84 (0.73 to 0.92) | 0.85 (0.78 to 0.90) | 0.90 (0.83 to 0.95) |
| `full` | 0.82 (0.72 to 0.91) | 0.83 (0.76 to 0.89) | 0.90 (0.84 to 0.95) |
| never bought this kind | 0.75 (0.65 to 0.85) | 0.68 (0.59 to 0.77) | 0.74 (0.66 to 0.82) |
| unusual share | 0.77 (0.67 to 0.87) | 0.70 (0.60 to 0.79) | 0.82 (0.74 to 0.88) |
| the order alone | 0.62 (0.51 to 0.73) | 0.63 (0.52 to 0.73) | 0.67 (0.58 to 0.76) |

`full`, established minus new customers: +0.08 (95% CI -0.03 to +0.20). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 148 | 72.3% (64.6% to 78.9%) | 51.4% (woman) | +20.9 pts (+10.8 pts to +30.4 pts) | 73.5% (50.0%) | n/a |
| age_band | 148 | 37.2% (29.8% to 45.2%) | 34.5% (60+) | +2.7 pts (-9.5 pts to +14.2 pts) | 37.1% (25.0%) | n/a |
| affluence | 148 | 28.4% (21.7% to 36.1%) | 47.3% (low) | -18.9 pts (-32.4 pts to -6.8 pts) | 33.6% (33.3%) | n/a |
| bargain_hunter | 148 | 65.5% (57.6% to 72.7%) | 62.2% (no) | +3.4 pts (-2.7 pts to +9.5 pts) | 57.3% (50.0%) | 0.77 (0.69 to 0.84) |
| child_under_5 | 148 | 96.6% (92.3% to 98.5%) | 89.9% (no) | +6.8 pts (+1.4 pts to +12.2 pts) | 95.2% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 148 | 92.6% (87.2% to 95.8%) | 88.5% (no) | +4.1 pts (-2.0 pts to +10.8 pts) | 88.1% (50.0%) | 0.95 (0.88 to 1.00) |
| teen | 148 | 91.9% (86.4% to 95.3%) | 87.2% (no) | +4.7 pts (+1.3 pts to +8.8 pts) | 70.7% (50.0%) | 0.83 (0.70 to 0.93) |
| has_dog | 148 | 84.5% (77.8% to 89.4%) | 62.2% (no) | +22.3 pts (+14.9 pts to +29.7 pts) | 80.5% (50.0%) | 0.83 (0.76 to 0.90) |
| has_cat | 148 | 88.5% (82.4% to 92.7%) | 76.4% (no) | +12.2 pts (+6.1 pts to +18.3 pts) | 77.7% (50.0%) | 0.78 (0.67 to 0.88) |
| recent_event | 148 | 38.5% (31.1% to 46.5%) | 77.0% (none) | -38.5 pts (-48.0 pts to -29.7 pts) | 24.5% (33.3%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 63.2% vs 42.1%, n=38 | 68.5% vs 51.9%, n=54 | 82.1% vs 57.1%, n=56 |
| age_band | 39.5% vs 31.6%, n=38 | 33.3% vs 42.6%, n=54 | 39.3% vs 28.6%, n=56 |
| affluence | 28.9% vs 57.9%, n=38 | 29.6% vs 40.7%, n=54 | 26.8% vs 46.4%, n=56 |
| bargain_hunter | 42.1% vs 60.5%, n=38 | 77.8% vs 68.5%, n=54 | 69.6% vs 57.1%, n=56 |
| child_under_5 | 97.4% vs 94.7%, n=38 | 98.1% vs 92.6%, n=54 | 94.6% vs 83.9%, n=56 |
| child_5_to_12 | 94.7% vs 89.5%, n=38 | 94.4% vs 96.3%, n=54 | 89.3% vs 80.4%, n=56 |
| teen | 94.7% vs 94.7%, n=38 | 90.7% vs 88.9%, n=54 | 91.1% vs 80.4%, n=56 |
| has_dog | 81.6% vs 76.3%, n=38 | 83.3% vs 70.4%, n=54 | 87.5% vs 44.6%, n=56 |
| has_cat | 81.6% vs 81.6%, n=38 | 88.9% vs 79.6%, n=54 | 92.9% vs 69.6%, n=56 |
| recent_event | 31.6% vs 65.8%, n=38 | 48.1% vs 77.8%, n=54 | 33.9% vs 83.9%, n=56 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (90.6% to 100.0%), n=37 | 98.3% (90.9% to 100.0%), n=58 | +1.7 pts (-7.8 pts to +9.1 pts) |
| unusual share | 86.5% (67.1% to 97.3%), n=37 | 91.4% (81.4% to 98.3%), n=58 | -4.9 pts (-24.8 pts to +10.4 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 48.4% (32.0% to 65.2%), n=31 | 78.6% (70.4% to 85.1%), n=117 | -30.2 pts (-49.7 pts to -9.0 pts) |
| age_band | 35.5% (21.1% to 53.1%), n=31 | 37.6% (29.4% to 46.6%), n=117 | -2.1 pts (-22.5 pts to +18.9 pts) |
| affluence | 12.9% (5.1% to 28.9%), n=31 | 32.5% (24.7% to 41.4%), n=117 | -19.6 pts (-32.8 pts to -1.8 pts) |
| bargain_hunter | 67.7% (50.1% to 81.4%), n=31 | 65.0% (56.0% to 73.0%), n=117 | +2.8 pts (-16.6 pts to +20.7 pts) |
| child_under_5 | 96.8% (83.8% to 99.4%), n=31 | 96.6% (91.5% to 98.7%), n=117 | +0.2 pts (-12.9 pts to +6.0 pts) |
| child_5_to_12 | 90.3% (75.1% to 96.7%), n=31 | 93.2% (87.1% to 96.5%), n=117 | -2.8 pts (-18.4 pts to +7.7 pts) |
| teen | 93.5% (79.3% to 98.2%), n=31 | 91.5% (85.0% to 95.3%), n=117 | +2.1 pts (-12.7 pts to +11.5 pts) |
| has_dog | 87.1% (71.1% to 94.9%), n=31 | 83.8% (76.0% to 89.4%), n=117 | +3.3 pts (-13.6 pts to +16.7 pts) |
| has_cat | 90.3% (75.1% to 96.7%), n=31 | 88.0% (80.9% to 92.7%), n=117 | +2.3 pts (-13.6 pts to +12.8 pts) |
| recent_event | 48.4% (32.0% to 65.2%), n=31 | 35.9% (27.8% to 44.9%), n=117 | +12.5 pts (-7.1 pts to +32.0 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+1.7 pts, 95% CI -7.8 pts to +9.1 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-30.2 pts, 95% CI -49.7 pts to -9.0 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 80 / 98 | 18.4% / 19.7% | 17.7% / 19.8% | 15.6% / 23.3% | -2.3 pts (-4.6 pts to +0.2 pts) | +0.8 pts (-2.8 pts to +4.7 pts) |
| Bargain hunter / not | 86 / 165 | 18.6% / 18.7% | 19.4% / 17.1% | 18.2% / 17.1% | +0.2 pts (-2.0 pts to +2.5 pts) | -2.4 pts (-5.8 pts to +0.6 pts) |
| Low affluence / high affluence | 122 / 65 | 19.4% / 14.4% | 19.6% / 13.7% | 18.8% / 13.5% | +1.8 pts (-0.4 pts to +3.8 pts) | -1.0 pts (-3.9 pts to +2.2 pts) |
| Middle affluence / high affluence | 64 / 65 | 20.7% / 14.4% | 18.1% / 13.7% | 18.3% / 13.5% | +3.1 pts (+0.4 pts to +5.8 pts) | +1.9 pts (-1.8 pts to +5.9 pts) |

Clear differences: middle affluence against high affluence, average miss (+3.1 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 377 | 0.14 (0.04 to 0.24) | 0.53 (0.46 to 0.60) | +2.0 pts (+0.2 pts to +4.2 pts) | +22.3 pts (+18.7 pts to +26.1 pts) |
| `full` | 377 | 0.18 (0.09 to 0.27) | 0.53 (0.46 to 0.60) | +1.2 pts (-1.2 pts to +3.8 pts) | +22.3 pts (+18.7 pts to +26.1 pts) |
| `raw_stats` | 137 | 0.24 (0.08 to 0.40) | 0.44 (0.29 to 0.58) | +1.5 pts (-2.7 pts to +5.8 pts) | +20.6 pts (+12.7 pts to +29.1 pts) |
| `raw_xml` | 137 | 0.12 (-0.03 to 0.28) | 0.44 (0.29 to 0.58) | +1.2 pts (-2.6 pts to +5.4 pts) | +20.6 pts (+12.7 pts to +29.1 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.18), and for truly atypical orders it changes by +1.2 pts, less than the +22.3 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 400 | 0.66 (0.60 to 0.73) | 0.142 (0.103 to 0.184) | 2.6% (-2.3% to 6.5%) | 0.10 (0.09 to 0.11) | 0.53 (0.44 to 0.61) |
| `product_only` | 400 | 0.69 (0.63 to 0.75) | 0.131 (0.093 to 0.170) | 10.3% (-0.4% to 18.7%) | 0.07 (0.06 to 0.08) | 0.66 (0.59 to 0.72) |
| `raw` | 400 | 0.67 (0.60 to 0.73) | 0.141 (0.102 to 0.184) | 3.0% (-4.7% to 10.0%) | 0.09 (0.08 to 0.11) | 0.63 (0.56 to 0.70) |
| `full` | 400 | 0.72 (0.66 to 0.78) | 0.129 (0.096 to 0.163) | 11.6% (-1.3% to 20.7%) | 0.07 (0.06 to 0.08) | 0.74 (0.69 to 0.79) |
| `raw_stats` | 148 | 0.74 (0.64 to 0.84) | 0.106 (0.062 to 0.164) | -3.2% (-21.0% to 11.8%) | 0.08 (0.07 to 0.10) | 0.72 (0.64 to 0.79) |
| `raw_xml` | 148 | 0.74 (0.63 to 0.83) | 0.105 (0.060 to 0.161) | -2.0% (-16.0% to 9.9%) | 0.08 (0.07 to 0.10) | 0.71 (0.61 to 0.78) |
| store-wide rate | 400 | 0.50 | 0.146 (0.104 to 0.193) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 400 | 0.64 (0.58 to 0.70) | 0.133 (0.097 to 0.173) | 8.3% (-2.7% to 17.5%) | 0.09 (0.08 to 0.10) | 0.47 (0.34 to 0.57) |
| product's own rate | 400 | 0.66 (0.60 to 0.72) | 0.132 (0.094 to 0.170) | 9.6% (-1.7% to 18.9%) | 0.07 (0.06 to 0.08) | 0.55 (0.44 to 0.65) |
| product's rate, steadied | 400 | 0.69 (0.63 to 0.75) | 0.131 (0.094 to 0.169) | 10.2% (-1.3% to 19.5%) | 0.07 (0.06 to 0.08) | 0.65 (0.59 to 0.71) |
| customer's own rate | 400 | 0.62 (0.56 to 0.69) | 0.142 (0.102 to 0.184) | 2.6% (-4.0% to 9.4%) | 0.11 (0.09 to 0.13) | 0.33 (0.24 to 0.41) |
| regression, ledger only | 400 | 0.71 (0.66 to 0.77) | 0.134 (0.099 to 0.173) | 8.3% (-4.3% to 17.9%) | 0.08 (0.07 to 0.10) | 0.69 (0.63 to 0.75) |
| regression, ledger and track record | 400 | 0.71 (0.66 to 0.76) | 0.131 (0.097 to 0.168) | 10.0% (-3.8% to 19.5%) | 0.07 (0.06 to 0.08) | 0.73 (0.67 to 0.77) |
| true odds (ceiling) | 400 | 0.82 (0.76 to 0.86) | 0.110 (0.080 to 0.142) | 24.2% (11.1% to 35.1%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 400 | 0.66 | 0.65 | +0.01 (-0.01 to +0.03) | +0.02 (-0.02 to +0.05) | 0.10 | 0.13 |
| `product_only` | 400 | 0.69 | 0.67 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.09 |
| `raw` | 400 | 0.67 | 0.67 | +0.00 (-0.03 to +0.03) | +0.04 (+0.01 to +0.07) | 0.09 | 0.14 |
| `full` | 400 | 0.72 | 0.71 | +0.01 (-0.01 to +0.03) | +0.02 (+0.00 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 403 | 0 | 497 | 172 / 252 ms (n=393) | 421 |
| `product_only` | 900 | 403 | 0 | 497 | 175 / 258 ms (n=393) | 866 |
| `raw` | 900 | 401 | 0 | 499 | 208 / 487 ms (n=399) | 2,951 |
| `full` | 900 | 401 | 0 | 499 | 231 / 495 ms (n=399) | 3,569 |
| `raw_stats` | 300 | 148 | 0 | 152 | 224 / 514 ms (n=146) | 3,156 |
| `raw_xml` | 300 | 148 | 0 | 152 | 231 / 493 ms (n=146) | 4,064 |
| `persona` | 300 | 148 | 0 | 152 | 242 / 565 ms (n=146) | 3,976 |

- Requests sent, retries included: 2022. Input tokens in all: 4,732,879.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
