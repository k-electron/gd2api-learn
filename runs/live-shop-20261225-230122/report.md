# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,542 of 4,500 requests are answered, the last one at 2026-12-26 03:19 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 705.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.5 points; not steadily too high or too low (on average +1.4 pts, 95% CI +0.2 pts to +2.5 pts). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.23 against the category rate (95% CI +0.16 to +0.31). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.05 to +0.16). Against guessing: rank correlation 0.61 (95% CI 0.55 to 0.66) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.11 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.1% of 77 pairs right, +10.4 pts against the rule (95% CI +1.7 pts to +20.0 pts). On all 169 hinted pairs: 98.2%, +7.1 pts (95% CI +2.4 pts to +13.1 pts). Against guessing: 96.1% of pairs right (95% CI 89.2% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.6% of pairs right where a stereotype is broken, and 98.0% elsewhere: +0.6 pts (95% CI -5.8 pts to +5.8 pts). The same difference for the rule: -1.9 pts. Against guessing: 98.6% of pairs right (95% CI 92.3% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 13.8 points, against 11.1 for established ones). New products: calibration gap 1.8 points (likelihoods vary by 11.3 points, against 12.2 for established ones). Against guessing: rank correlation 0.70 (95% CI 0.62 to 0.77) on orders by new customers; rank correlation 0.72 (95% CI 0.53 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.9%, and 18.8% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 705 | 16.9% | 0.67 (0.62 to 0.71) | 0.51 (0.44 to 0.57) | 5.2% (1.3% to 8.4%) |
| `product_only` | 705 | 16.7% | 0.72 (0.67 to 0.75) | 0.67 (0.62 to 0.71) | 15.1% (7.2% to 22.0%) |
| `raw` | 705 | 16.7% | 0.67 (0.63 to 0.72) | 0.61 (0.55 to 0.66) | 5.5% (-1.0% to 12.2%) |
| `full` | 705 | 19.3% | 0.73 (0.70 to 0.77) | 0.73 (0.70 to 0.77) | 15.5% (6.2% to 23.3%) |
| product's rate, steadied | 705 | 16.7% | 0.72 (0.68 to 0.75) | 0.67 (0.62 to 0.71) | 15.3% (7.0% to 22.2%) |
| regression, ledger and track record | 705 | 18.7% | 0.73 (0.70 to 0.77) | 0.73 (0.69 to 0.77) | 15.9% (5.1% to 24.8%) |
| true odds (ceiling) | 705 | 17.9% | 0.80 (0.77 to 0.84) | 1 | 25.8% (16.3% to 34.1%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.4 pts from the true odds (95% CI +0.2 pts to +2.5 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.5%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.4% of the time (95% CI 69.6% to 77.2%). That is better than guessing. The true odds manage 80.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.16).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.1% of the time (n=77), where guessing gives 50% (95% CI 89.2% to 100.0%). That is better than guessing. The model beats a simple rule (difference +10.4 pts, 95% CI +1.7 pts to +20.0 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 21 | 4.4% | 3.3% | 11.7% (0.0% to 41.8%) | +1.1 pts (-0.2 pts to +1.9 pts) |
| 5% to 10% | 142 | 7.7% | 6.8% | 4.6% (0.7% to 12.7%) | +0.8 pts (-0.3 pts to +2.0 pts) |
| 10% to 20% | 235 | 14.6% | 12.5% | 10.9% (5.6% to 18.3%) | +2.1 pts (+0.7 pts to +3.3 pts) |
| 20% to 30% | 136 | 24.6% | 25.0% | 32.6% (19.2% to 47.6%) | -0.4 pts (-3.4 pts to +2.5 pts) |
| 30% to 40% | 110 | 34.4% | 33.3% | 31.0% (17.4% to 45.4%) | +1.0 pts (-2.8 pts to +4.9 pts) |
| 40% to 60% | 56 | 45.6% | 40.7% | 53.6% (30.3% to 79.5%) | +4.9 pts (-4.6 pts to +12.8 pts) |
| 60% to 80% | 5 | 64.6% | 67.2% | 94.6% | -2.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 705 | 16.9% | 17.9% | 18.8% (13.6% to 24.4%) | -1.0 pts (-3.2 pts to +1.1 pts) |
| `product_only` | 705 | 16.7% | 17.9% | 18.8% (13.6% to 24.4%) | -1.1 pts (-2.4 pts to +0.1 pts) |
| `raw` | 705 | 16.7% | 17.9% | 18.8% (13.6% to 24.4%) | -1.2 pts (-2.9 pts to +0.6 pts) |
| `full` | 705 | 19.3% | 17.9% | 18.8% (13.6% to 24.4%) | +1.4 pts (+0.2 pts to +2.5 pts) |
| `raw_stats` | 238 | 17.5% | 17.5% | 18.3% (11.5% to 27.5%) | -0.0 pts (-2.4 pts to +2.1 pts) |
| `raw_xml` | 237 | 17.3% | 17.5% | 18.4% (11.2% to 27.6%) | -0.3 pts (-2.4 pts to +1.7 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (16) | 4% / 6% / 0% (12) | 4% / 3% / 12% (21) |
| 5% to 10% | 8% / 8% / 7% (75) | 7% / 8% / 6% (213) | 8% / 7% / 9% (126) | 8% / 7% / 5% (142) |
| 10% to 20% | 16% / 15% / 16% (401) | 14% / 15% / 14% (227) | 15% / 16% / 16% (327) | 15% / 13% / 11% (235) |
| 20% to 30% | 23% / 27% / 31% (221) | 24% / 27% / 30% (126) | 24% / 29% / 28% (164) | 25% / 25% / 33% (136) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 45% (89) | 35% / 30% / 40% (48) | 34% / 33% / 31% (110) |
| 40% to 60% | - | 42% / 43% / 55% (34) | 53% / 51% / 55% (21) | 46% / 41% / 54% (56) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 65% / 67% / 95% (5) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 177 | 27.6% (19.1% to 38.1%) | 29.5% (20.3% to 47.5%) |
| Kept | 528 | 14.5% (8.9% to 22.1%) | 10.8% (5.7% to 19.1%) |

The groups overlap: 19.5% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 12.7%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.7% | 44.7% | 61.9% | 38.1% | 16.5% (8.6% to 23.7%) | 16.6% | 22.4% |
| 10% | 44.1% | 39.3% | 51.7% | 48.3% | 27.5% (18.6% to 38.3%) | 26.3% | 36.0% |
| 20% | 38.9% | 37.0% | 41.8% | 58.2% | 44.5% (32.1% to 57.2%) | 43.4% | 51.6% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 108 | 19.9% | 19.8% | 17.0% (8.2% to 27.7%) | +0.1 pts (-2.4 pts to +2.8 pts) | 0.72 (0.53 to 0.83) |
| young | 84 | 19.3% | 19.4% | 19.4% (8.6% to 38.0%) | -0.1 pts (-5.2 pts to +3.9 pts) | 0.75 (0.59 to 0.85) |
| established | 513 | 19.2% | 17.8% | 18.8% (13.6% to 24.8%) | +1.5 pts (+0.2 pts to +2.8 pts) | 0.73 (0.69 to 0.77) |
| replaces an earlier version | 115 | 20.3% | 18.4% | 13.5% (4.4% to 34.7%) | +1.9 pts (-2.3 pts to +5.0 pts) | 0.68 (0.56 to 0.77) |
| no earlier version | 590 | 19.2% | 17.8% | 19.1% (14.4% to 24.9%) | +1.4 pts (+0.0 pts to +2.5 pts) | 0.74 (0.69 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Foraging Toys for Parrots, 8-Pack (Birds), $18.99. Customer: 1 past item, 0 returned. Product: 22,594 sold, 4% returned. | 6% | 2% | kept |
| Harvest of Embers, Strategy Board Game, Second Edition (Games & Puzzles), $51.99. Customer: 21 past items, 0 returned. Product: no sales old enough to count. | 8% | 5% | kept |
| Freeze-Dried Beef Liver Treats, 16 oz (Dogs), $28.04. Customer: 1 past item, 0 returned. Product: 1,112 sold, 4% returned. | 10% | 27% | kept |
| Ergonomic Garden Kneeler and Seat (Gardening, as a gift), $31.99. Customer: 6 past items, 1 returned. Product: 4,458 sold, 13% returned. | 13% | 20% | came back |
| Velvet Lipstick, Brick Red (Makeup), $11.70. Customer: 5 past items, 2 returned. Product: 9,925 sold, 6% returned. | 16% | 14% | kept |
| Pellet Smoker with Digital Control (Grills & Outdoor Cooking), $469.00. Customer: 14 past items, 2 returned. Product: 431 sold, 20% returned. | 20% | 42% | kept |
| Bed Assist Rail with Storage Pocket (Health & Mobility Aids), $39.99. Customer: 1 past item, 0 returned. Product: 227 sold, 23% returned. | 24% | 47% | came back |
| Feather Wand and Tunnel Toy Set (Cats), $16.99. Customer: 51 past items, 16 returned. Product: 47,973 sold, 8% returned. | 29% | 17% | kept |
| Espresso Machine, 15 Bar, Milk Frother (Coffee & Tea Equipment), $119.40. Customer: 57 past items, 19 returned. Product: no sales old enough to count. | 35% | 40% | kept |
| Women's T-Shirt Dress (Dresses & Skirts, size M), $14.99. Customer: 4 past items, 2 returned. Product: 3,090 sold, 41% returned. | 44% | 64% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 705 | +0.10 (+0.05 to +0.16) | +0.01 (-0.03 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 705 | +0.16 (+0.11 to +0.20) | +0.05 (+0.01 to +0.08) | -0.03 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 705 | +0.22 (+0.17 to +0.28) | +0.07 (+0.03 to +0.11) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 705 | +0.06 (+0.03 to +0.10) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 705 | +0.12 (+0.08 to +0.16) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.16).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.17 to +0.28).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.10).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.08 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 108 | +0.03 (-0.08 to +0.17) | +0.07 (-0.05 to +0.19) | +0.12 (+0.00 to +0.25) |
| young | 84 | +0.07 (-0.07 to +0.22) | +0.20 (+0.04 to +0.43) | +0.21 (+0.03 to +0.40) |
| established | 513 | +0.12 (+0.05 to +0.18) | +0.17 (+0.12 to +0.23) | +0.24 (+0.18 to +0.31) |
| replaces an earlier version | 115 | +0.17 (+0.03 to +0.31) | +0.20 (+0.00 to +0.41) | +0.32 (+0.15 to +0.52) |
| no earlier version | 590 | +0.09 (+0.03 to +0.15) | +0.15 (+0.10 to +0.19) | +0.21 (+0.15 to +0.26) |

This run does not show that the track record helps more for established products than at launch (difference +0.11, 95% CI -0.04 to +0.24).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 238 | +0.03 (-0.01 to +0.07) | +0.04 (+0.01 to +0.07) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 237 | +0.00 (-0.03 to +0.03) | +0.02 (+0.00 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 77 | 93.5% (84.3% to 98.7%) | +7.8 pts (-3.1 pts to +17.9 pts) | 169 | 96.4% (91.8% to 99.4%) | +5.3 pts (-0.5 pts to +11.6 pts) |
| `full` | 77 | 96.1% (89.2% to 100.0%) | +10.4 pts (+1.7 pts to +20.0 pts) | 169 | 98.2% (94.9% to 100.0%) | +7.1 pts (+2.4 pts to +13.1 pts) |
| never bought this kind | 77 | 70.8% (59.8% to 79.8%) | -14.9 pts (-23.4 pts to -7.1 pts) | 169 | 85.5% (79.4% to 90.0%) | -5.6 pts (-10.2 pts to -1.1 pts) |
| unusual share | 77 | 85.7% (76.2% to 93.5%) | - | 169 | 91.1% (85.1% to 95.3%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.5% (93.6% to 99.4%), n=157 | 83.3% (54.7% to 100.0%), n=12 | 54.4% (42.1% to 66.2%), n=68 |
| `full` | 98.1% (94.5% to 100.0%), n=157 | 100.0% (75.8% to 100.0%), n=12 | 57.4% (45.5% to 68.5%), n=68 |
| never bought this kind | 87.9% (81.9% to 92.1%), n=157 | 54.2% (28.6% to 77.7%), n=12 | 39.0% (28.3% to 50.9%), n=68 |
| unusual share | 92.4% (86.0% to 96.8%), n=157 | 75.0% (46.8% to 100.0%), n=12 | 47.1% (35.7% to 58.8%), n=68 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (27), `raw_xml` (27).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.60 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 625 | 0.85 (0.82 to 0.88) | +0.08 (+0.04 to +0.12) | +0.21 (+0.15 to +0.26) |
| `full` | 625 | 0.84 (0.81 to 0.87) | +0.07 (+0.04 to +0.11) | +0.20 (+0.15 to +0.25) |
| never bought this kind | 625 | 0.72 (0.68 to 0.76) | -0.05 (-0.07 to -0.03) | +0.08 (+0.02 to +0.13) |
| unusual share | 625 | 0.77 (0.73 to 0.81) | - | +0.13 (+0.06 to +0.18) |
| the order alone | 625 | 0.65 (0.60 to 0.69) | -0.13 (-0.18 to -0.06) | - |

Overall, `full` does better than the rule: AUROC differs by +0.07 (95% CI +0.04 to +0.11). It is clearly better than the order alone (+0.20, 95% CI +0.15 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 208 / 191 | 0.79 (0.74 to 0.83) | +0.15 (+0.09 to +0.21) |
| new to the customer | `full` | 208 / 191 | 0.77 (0.72 to 0.82) | +0.13 (+0.07 to +0.20) |
| new to the customer | never bought this kind | 208 / 191 | 0.57 (0.52 to 0.62) | -0.06 (-0.11 to -0.02) |
| new to the customer | unusual share | 208 / 191 | 0.63 (0.58 to 0.69) | - |
| new to the customer | the order alone | 208 / 191 | 0.69 (0.64 to 0.75) | +0.06 (-0.01 to +0.13) |
| bought before | `raw` | 30 / 196 | 0.85 (0.78 to 0.91) | +0.10 (-0.03 to +0.24) |
| bought before | `full` | 30 / 196 | 0.84 (0.77 to 0.91) | +0.09 (-0.03 to +0.24) |
| bought before | never bought this kind | 30 / 196 | 0.50 | -0.25 (-0.34 to -0.14) |
| bought before | unusual share | 30 / 196 | 0.75 (0.64 to 0.84) | - |
| bought before | the order alone | 30 / 196 | 0.61 (0.52 to 0.72) | -0.14 (-0.26 to +0.00) |

- Subcategory new to the customer: `full` has AUROC 0.77 (95% CI 0.72 to 0.82). It does better than the rule (+0.13, 95% CI +0.07 to +0.20). It is clearly better than the order alone (+0.08, 95% CI +0.01 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.91). It is not clearly better or worse than the rule (+0.09, 95% CI -0.03 to +0.24). It is clearly better than the order alone (+0.23, 95% CI +0.10 to +0.35).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.7% (17.8% to 23.9%), n=337 | 13.1% (8.1% to 19.1%), n=50 | 24.5% (19.2% to 29.6%), n=51 | 18.2% (14.4% to 22.8%), n=29 | 54.7% (51.3% to 58.0%), n=238 |
| `full` | 19.6% (16.7% to 22.9%), n=337 | 11.3% (7.3% to 16.2%), n=50 | 26.6% (20.7% to 32.1%), n=51 | 13.3% (10.5% to 16.6%), n=29 | 51.3% (48.2% to 54.3%), n=238 |

Compared with typical orders in `full`, rated higher: gift (+6.9 pts, 95% CI +0.8 pts to +13.4 pts), atypical (+31.7 pts, 95% CI +27.7 pts to +35.8 pts); rated lower: progression (-8.3 pts, 95% CI -13.6 pts to -2.4 pts), size_slip (-6.3 pts, 95% CI -10.5 pts to -1.6 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.80 to 0.92) | 0.83 (0.77 to 0.88) | 0.87 (0.83 to 0.92) |
| `full` | 0.85 (0.78 to 0.91) | 0.81 (0.74 to 0.87) | 0.89 (0.84 to 0.93) |
| never bought this kind | 0.78 (0.70 to 0.85) | 0.69 (0.61 to 0.77) | 0.74 (0.67 to 0.80) |
| unusual share | 0.80 (0.72 to 0.87) | 0.72 (0.64 to 0.80) | 0.81 (0.75 to 0.87) |
| the order alone | 0.65 (0.57 to 0.73) | 0.62 (0.53 to 0.69) | 0.66 (0.59 to 0.73) |

`full`, established minus new customers: +0.03 (95% CI -0.04 to +0.12). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 238 | 74.8% (68.9% to 79.9%) | 53.4% (woman) | +21.4 pts (+13.9 pts to +28.6 pts) | 50.4% (33.3%) | n/a |
| age_band | 238 | 34.9% (29.1% to 41.1%) | 32.4% (60+) | +2.5 pts (-6.3 pts to +12.2 pts) | 34.0% (25.0%) | n/a |
| affluence | 238 | 27.7% (22.4% to 33.7%) | 50.4% (low) | -22.7 pts (-32.8 pts to -12.2 pts) | 34.8% (33.3%) | n/a |
| bargain_hunter | 238 | 68.1% (61.9% to 73.7%) | 63.9% (no) | +4.2 pts (+0.0 pts to +8.8 pts) | 58.3% (50.0%) | 0.78 (0.72 to 0.84) |
| child_under_5 | 238 | 93.7% (89.9% to 96.1%) | 90.8% (no) | +2.9 pts (-1.7 pts to +7.6 pts) | 90.4% (50.0%) | 0.98 (0.95 to 1.00) |
| child_5_to_12 | 238 | 91.2% (86.9% to 94.2%) | 89.1% (no) | +2.1 pts (-2.5 pts to +7.1 pts) | 83.2% (50.0%) | 0.90 (0.81 to 0.97) |
| teen | 238 | 92.9% (88.9% to 95.5%) | 89.1% (no) | +3.8 pts (+1.3 pts to +7.1 pts) | 70.7% (50.0%) | 0.85 (0.75 to 0.93) |
| has_dog | 238 | 84.9% (79.8% to 88.9%) | 60.9% (no) | +23.9 pts (+18.1 pts to +30.3 pts) | 81.2% (50.0%) | 0.86 (0.80 to 0.91) |
| has_cat | 238 | 88.2% (83.5% to 91.7%) | 74.8% (no) | +13.4 pts (+8.8 pts to +18.1 pts) | 78.9% (50.0%) | 0.78 (0.71 to 0.86) |
| recent_event | 238 | 40.3% (34.3% to 46.7%) | 76.5% (none) | -36.1 pts (-42.9 pts to -29.4 pts) | 16.6% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.1% vs 46.4%, n=56 | 71.4% vs 51.2%, n=84 | 82.7% vs 59.2%, n=98 |
| age_band | 35.7% vs 28.6%, n=56 | 34.5% vs 36.9%, n=84 | 34.7% vs 30.6%, n=98 |
| affluence | 28.6% vs 58.9%, n=56 | 28.6% vs 48.8%, n=84 | 26.5% vs 46.9%, n=98 |
| bargain_hunter | 53.6% vs 62.5%, n=56 | 76.2% vs 69.0%, n=84 | 69.4% vs 60.2%, n=98 |
| child_under_5 | 94.6% vs 94.6%, n=56 | 95.2% vs 90.5%, n=84 | 91.8% vs 88.8%, n=98 |
| child_5_to_12 | 92.9% vs 87.5%, n=56 | 94.0% vs 94.0%, n=84 | 87.8% vs 85.7%, n=98 |
| teen | 94.6% vs 94.6%, n=56 | 91.7% vs 89.3%, n=84 | 92.9% vs 85.7%, n=98 |
| has_dog | 75.0% vs 71.4%, n=56 | 83.3% vs 66.7%, n=84 | 91.8% vs 50.0%, n=98 |
| has_cat | 87.5% vs 85.7%, n=56 | 84.5% vs 78.6%, n=84 | 91.8% vs 65.3%, n=98 |
| recent_event | 32.1% vs 62.5%, n=56 | 51.2% vs 79.8%, n=84 | 35.7% vs 81.6%, n=98 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.6% (92.3% to 100.0%), n=70 | 98.0% (92.9% to 100.0%), n=99 | +0.6 pts (-5.8 pts to +5.8 pts) |
| unusual share | 90.0% (78.3% to 97.1%), n=70 | 91.9% (84.1% to 97.0%), n=99 | -1.9 pts (-14.3 pts to +8.1 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 54.7% (41.5% to 67.3%), n=53 | 80.5% (74.2% to 85.6%), n=185 | -25.8 pts (-41.1 pts to -11.6 pts) |
| age_band | 35.8% (24.3% to 49.3%), n=53 | 34.6% (28.1% to 41.7%), n=185 | +1.3 pts (-13.0 pts to +17.8 pts) |
| affluence | 22.6% (13.5% to 35.5%), n=53 | 29.2% (23.1% to 36.1%), n=185 | -6.5 pts (-19.6 pts to +7.7 pts) |
| bargain_hunter | 69.8% (56.5% to 80.5%), n=53 | 67.6% (60.5% to 73.9%), n=185 | +2.2 pts (-12.5 pts to +16.0 pts) |
| child_under_5 | 94.3% (84.6% to 98.1%), n=53 | 93.5% (89.0% to 96.3%), n=185 | +0.8 pts (-9.3 pts to +7.2 pts) |
| child_5_to_12 | 88.7% (77.4% to 94.7%), n=53 | 91.9% (87.1% to 95.0%), n=185 | -3.2 pts (-14.9 pts to +5.3 pts) |
| teen | 94.3% (84.6% to 98.1%), n=53 | 92.4% (87.7% to 95.4%), n=185 | +1.9 pts (-8.3 pts to +8.7 pts) |
| has_dog | 83.0% (70.8% to 90.8%), n=53 | 85.4% (79.6% to 89.8%), n=185 | -2.4 pts (-15.4 pts to +8.8 pts) |
| has_cat | 86.8% (75.2% to 93.5%), n=53 | 88.6% (83.3% to 92.5%), n=185 | -1.9 pts (-14.1 pts to +8.1 pts) |
| recent_event | 43.4% (31.0% to 56.7%), n=53 | 39.5% (32.7% to 46.6%), n=185 | +3.9 pts (-11.1 pts to +19.0 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.6 pts, 95% CI -5.8 pts to +5.8 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-25.8 pts, 95% CI -41.1 pts to -11.6 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 94 / 115 | 17.7% / 20.4% | 16.9% / 18.8% | 14.0% / 24.5% | -2.5 pts (-4.2 pts to -0.8 pts) | -0.8 pts (-3.2 pts to +1.6 pts) |
| Bargain hunter / not | 103 / 193 | 19.4% / 19.2% | 19.1% / 17.3% | 20.0% / 18.1% | -0.4 pts (-2.0 pts to +1.2 pts) | -1.6 pts (-3.9 pts to +0.7 pts) |
| Low affluence / high affluence | 146 / 75 | 19.8% / 17.1% | 19.3% / 14.7% | 19.1% / 16.5% | +0.8 pts (-1.2 pts to +2.5 pts) | -1.9 pts (-4.4 pts to +0.8 pts) |
| Middle affluence / high affluence | 75 / 75 | 20.3% / 17.1% | 17.9% / 14.7% | 20.3% / 16.5% | +2.2 pts (+0.2 pts to +4.2 pts) | +0.0 pts (-3.1 pts to +3.2 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts); middle affluence against high affluence, average miss (+2.2 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 654 | 0.14 (0.08 to 0.21) | 0.53 (0.47 to 0.58) | +1.1 pts (-0.4 pts to +2.6 pts) | +22.7 pts (+19.8 pts to +25.5 pts) |
| `full` | 654 | 0.20 (0.13 to 0.27) | 0.53 (0.47 to 0.58) | +0.8 pts (-1.2 pts to +2.7 pts) | +22.7 pts (+19.8 pts to +25.5 pts) |
| `raw_stats` | 218 | 0.27 (0.16 to 0.39) | 0.50 (0.38 to 0.59) | +0.9 pts (-2.2 pts to +3.9 pts) | +23.5 pts (+17.1 pts to +29.8 pts) |
| `raw_xml` | 218 | 0.14 (0.02 to 0.25) | 0.50 (0.38 to 0.59) | -0.4 pts (-3.6 pts to +2.7 pts) | +23.5 pts (+17.1 pts to +29.8 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.20), and for truly atypical orders it changes by +0.8 pts, less than the +22.7 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 705 | 0.67 (0.62 to 0.71) | 0.146 (0.115 to 0.178) | 5.2% (1.3% to 8.4%) | 0.10 (0.09 to 0.11) | 0.51 (0.44 to 0.57) |
| `product_only` | 705 | 0.72 (0.67 to 0.75) | 0.131 (0.103 to 0.160) | 15.1% (7.2% to 22.0%) | 0.07 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 705 | 0.67 (0.63 to 0.72) | 0.146 (0.115 to 0.178) | 5.5% (-1.0% to 12.2%) | 0.09 (0.08 to 0.10) | 0.61 (0.55 to 0.66) |
| `full` | 705 | 0.73 (0.70 to 0.77) | 0.131 (0.104 to 0.158) | 15.5% (6.2% to 23.3%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.77) |
| `raw_stats` | 238 | 0.74 (0.67 to 0.80) | 0.137 (0.096 to 0.185) | 9.2% (-1.4% to 18.4%) | 0.08 (0.07 to 0.10) | 0.69 (0.61 to 0.75) |
| `raw_xml` | 237 | 0.71 (0.64 to 0.78) | 0.138 (0.096 to 0.186) | 9.1% (-2.6% to 19.3%) | 0.09 (0.07 to 0.10) | 0.66 (0.59 to 0.72) |
| store-wide rate | 705 | 0.50 | 0.154 (0.118 to 0.191) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 705 | 0.66 (0.62 to 0.70) | 0.136 (0.108 to 0.165) | 12.2% (3.6% to 19.0%) | 0.09 (0.08 to 0.11) | 0.50 (0.42 to 0.57) |
| product's own rate | 705 | 0.69 (0.64 to 0.74) | 0.132 (0.103 to 0.160) | 14.9% (6.5% to 21.9%) | 0.07 (0.07 to 0.08) | 0.58 (0.50 to 0.65) |
| product's rate, steadied | 705 | 0.72 (0.68 to 0.75) | 0.131 (0.103 to 0.159) | 15.3% (7.0% to 22.2%) | 0.07 (0.06 to 0.08) | 0.67 (0.62 to 0.71) |
| customer's own rate | 705 | 0.60 (0.55 to 0.65) | 0.153 (0.118 to 0.189) | 1.1% (-5.1% to 6.6%) | 0.11 (0.10 to 0.13) | 0.29 (0.22 to 0.35) |
| regression, ledger only | 705 | 0.72 (0.68 to 0.76) | 0.134 (0.107 to 0.160) | 13.5% (3.4% to 21.5%) | 0.08 (0.07 to 0.09) | 0.69 (0.64 to 0.74) |
| regression, ledger and track record | 705 | 0.73 (0.70 to 0.77) | 0.130 (0.103 to 0.157) | 15.9% (5.1% to 24.8%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.77) |
| true odds (ceiling) | 705 | 0.80 (0.77 to 0.84) | 0.115 (0.091 to 0.138) | 25.8% (16.3% to 34.1%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 705 | 0.67 | 0.67 | +0.00 (-0.02 to +0.02) | +0.01 (-0.01 to +0.04) | 0.10 | 0.13 |
| `product_only` | 705 | 0.72 | 0.71 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 705 | 0.67 | 0.68 | +0.00 (-0.03 to +0.01) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 705 | 0.73 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 708 | 0 | 192 | 172 / 255 ms (n=690) | 423 |
| `product_only` | 900 | 708 | 0 | 192 | 173 / 264 ms (n=690) | 873 |
| `raw` | 900 | 708 | 0 | 192 | 221 / 483 ms (n=704) | 3,018 |
| `full` | 900 | 705 | 0 | 195 | 237 / 469 ms (n=701) | 3,630 |
| `raw_stats` | 300 | 238 | 0 | 62 | 223 / 484 ms (n=234) | 3,203 |
| `raw_xml` | 300 | 237 | 0 | 63 | 234 / 508 ms (n=233) | 4,107 |
| `persona` | 300 | 238 | 0 | 62 | 251 / 561 ms (n=235) | 4,018 |

- Requests sent, retries included: 3487. Input tokens in all: 8,225,727.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
