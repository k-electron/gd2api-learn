# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,681 of 4,500 requests are answered, the last one at 2026-12-26 02:19 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 529.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.8 points; not steadily too high or too low (on average +0.8 pts, 95% CI -0.7 pts to +2.2 pts). Against guessing: rank correlation 0.74 (95% CI 0.71 to 0.78) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.03), +0.26 against the category rate (95% CI +0.19 to +0.35). Against guessing: rank correlation 0.74 (95% CI 0.71 to 0.78) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.05 to +0.18). Against guessing: rank correlation 0.63 (95% CI 0.58 to 0.68) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.09 to +0.19). Against guessing: rank correlation 0.67 (95% CI 0.61 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.5% of 57 pairs right, +14.0 pts against the rule (95% CI +3.5 pts to +25.7 pts). On all 128 hinted pairs: 98.4%, +8.6 pts (95% CI +3.1 pts to +15.5 pts). Against guessing: 96.5% of pairs right (95% CI 88.1% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.2% of pairs right where a stereotype is broken, and 98.6% elsewhere: -0.4 pts (95% CI -8.1 pts to +5.8 pts). The same difference for the rule: -4.2 pts. Against guessing: 98.2% of pairs right (95% CI 90.6% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 2.0 points (likelihoods vary by 12.8 points, against 11.2 for established ones). New products: calibration gap 1.6 points (likelihoods vary by 12.2 points, against 11.6 for established ones). Against guessing: rank correlation 0.74 (95% CI 0.65 to 0.81, so the exact figure is uncertain) on orders by new customers; rank correlation 0.69 (95% CI 0.44 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.9%, and 18.5% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 529 | 16.5% | 0.66 (0.60 to 0.71) | 0.53 (0.44 to 0.60) | 3.4% (-0.8% to 7.2%) |
| `product_only` | 529 | 15.9% | 0.70 (0.64 to 0.75) | 0.67 (0.61 to 0.71) | 13.3% (4.0% to 21.6%) |
| `raw` | 529 | 16.4% | 0.66 (0.61 to 0.72) | 0.63 (0.58 to 0.68) | 3.4% (-3.9% to 10.2%) |
| `full` | 529 | 18.7% | 0.72 (0.67 to 0.77) | 0.74 (0.71 to 0.78) | 12.9% (2.7% to 21.7%) |
| product's rate, steadied | 529 | 16.0% | 0.70 (0.64 to 0.75) | 0.66 (0.61 to 0.71) | 13.6% (3.5% to 22.3%) |
| regression, ledger and track record | 529 | 18.1% | 0.72 (0.67 to 0.77) | 0.74 (0.70 to 0.77) | 13.6% (1.5% to 23.9%) |
| true odds (ceiling) | 529 | 17.9% | 0.80 (0.76 to 0.84) | 1 | 26.9% (15.2% to 37.1%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.8 pts from the true odds (95% CI -0.7 pts to +2.2 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 12.9%).
- **Telling returns apart.** `full` rates a returned order above a kept one 71.7% of the time (95% CI 66.7% to 76.6%). That is better than guessing. The true odds manage 80.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.03).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.18).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.19).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.5% of the time (n=57), where guessing gives 50% (95% CI 88.1% to 100.0%). That is better than guessing. The model beats a simple rule (difference +14.0 pts, 95% CI +3.5 pts to +25.7 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 17 | 4.4% | 3.4% | 12.8% (0.0% to 45.8%) | +1.0 pts (-0.4 pts to +2.0 pts) |
| 5% to 10% | 113 | 7.6% | 6.7% | 5.1% (0.3% to 14.8%) | +0.9 pts (-0.4 pts to +2.0 pts) |
| 10% to 20% | 172 | 14.7% | 12.5% | 10.9% (4.7% to 19.7%) | +2.2 pts (+0.8 pts to +3.6 pts) |
| 20% to 30% | 96 | 24.6% | 27.6% | 39.0% (21.5% to 56.5%) | -3.0 pts (-6.8 pts to +1.0 pts) |
| 30% to 40% | 85 | 34.3% | 35.0% | 28.6% (12.1% to 46.3%) | -0.7 pts (-5.4 pts to +3.7 pts) |
| 40% to 60% | 43 | 44.6% | 41.4% | 50.7% (22.4% to 80.0%) | +3.3 pts (-7.4 pts to +13.4 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 529 | 16.5% | 17.9% | 18.5% (13.5% to 25.0%) | -1.4 pts (-3.9 pts to +0.8 pts) |
| `product_only` | 529 | 15.9% | 17.9% | 18.5% (13.5% to 25.0%) | -2.0 pts (-3.4 pts to -0.7 pts) |
| `raw` | 529 | 16.4% | 17.9% | 18.5% (13.5% to 25.0%) | -1.5 pts (-3.7 pts to +0.5 pts) |
| `full` | 529 | 18.7% | 17.9% | 18.5% (13.5% to 25.0%) | +0.8 pts (-0.7 pts to +2.2 pts) |
| `raw_stats` | 188 | 17.3% | 17.1% | 17.8% (9.8% to 28.7%) | +0.2 pts (-2.6 pts to +2.7 pts) |
| `raw_xml` | 186 | 17.1% | 17.2% | 18.2% (10.1% to 29.2%) | -0.1 pts (-2.8 pts to +2.3 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (13) | 4% / 6% / 0% (11) | 4% / 3% / 13% (17) |
| 5% to 10% | 8% / 8% / 8% (62) | 7% / 8% / 6% (166) | 8% / 7% / 12% (100) | 8% / 7% / 5% (113) |
| 10% to 20% | 16% / 16% / 17% (312) | 14% / 15% / 16% (174) | 15% / 16% / 16% (243) | 15% / 12% / 11% (172) |
| 20% to 30% | 23% / 27% / 28% (147) | 24% / 29% / 31% (80) | 23% / 30% / 28% (114) | 25% / 28% / 39% (96) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 39% / 42% (75) | 35% / 31% / 41% (41) | 34% / 35% / 29% (85) |
| 40% to 60% | - | 42% / 48% / 60% (21) | 50% / 46% / 45% (15) | 45% / 41% / 51% (43) |
| 60% to 80% | - | - | 62% / 24% / 4% (5) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 129 | 26.1% (16.3% to 36.7%) | 31.8% (21.9% to 50.9%) |
| Kept | 400 | 14.4% (8.5% to 21.4%) | 10.6% (5.8% to 18.3%) |

The groups overlap: 19.4% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.6%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 45.8% | 41.0% | 48.5% | 51.5% | 13.1% (6.4% to 23.9%) | 15.5% | 24.7% |
| 10% | 42.3% | 39.6% | 50.7% | 49.3% | 27.4% (15.6% to 41.1%) | 22.1% | 37.8% |
| 20% | 37.8% | 37.2% | 36.4% | 63.6% | 39.3% (25.2% to 56.3%) | 39.1% | 52.0% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 89 | 20.7% | 20.4% | 15.6% (7.4% to 28.2%) | +0.3 pts (-2.2 pts to +2.9 pts) | 0.69 (0.44 to 0.82) |
| young | 55 | 18.3% | 16.4% | 20.4% (7.8% to 37.6%) | +1.9 pts (-0.6 pts to +4.3 pts) | 0.84 (0.74 to 0.90) |
| established | 385 | 18.6% | 17.8% | 18.6% (12.6% to 25.4%) | +0.7 pts (-0.8 pts to +2.3 pts) | 0.74 (0.69 to 0.78) |
| replaces an earlier version | 83 | 20.9% | 17.4% | 12.4% (2.5% to 43.8%) | +3.5 pts (+0.8 pts to +5.5 pts) | 0.69 (0.53 to 0.79) |
| no earlier version | 446 | 18.5% | 17.9% | 18.9% (13.1% to 25.6%) | +0.6 pts (-0.9 pts to +2.0 pts) | 0.75 (0.70 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 23 past items, 2 returned. Product: 5 sold, 0% returned. | 5% | 3% | kept |
| Flea and Tick Drops for Cats, 6 Doses (Pet Health & Grooming), $52.99. Customer: 13 past items, 0 returned. Product: 1,253 sold, 8% returned. | 8% | 3% | kept |
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $24.99. Customer: 7 past items, 1 returned. Product: 7,447 sold, 9% returned. | 10% | 46% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $46.74. Customer: 169 past items, 20 returned. Product: 5,293 sold, 8% returned. | 13% | 7% | kept |
| Recycled Golf Balls, 48 Pack (Golf), $22.99. Customer: 60 past items, 11 returned. Product: 837 sold, 12% returned. | 16% | 24% | kept |
| Telescopic Fishing Rod Kit (Fishing), $24.99. Customer: 7 past items, 0 returned. Product: 399 sold, 21% returned. | 19% | 15% | kept |
| Dash Cam, Front and Rear, 4K (Car Care & Accessories), $129.00. Customer: 5 past items, 1 returned. Product: 23 sold, 22% returned. | 24% | 18% | kept |
| Women's Scrub Set, 4-Way Stretch, 8 Pockets (Work & Safety Clothing, size XXL), $49.99. Customer: 14 past items, 3 returned. Product: no sales old enough to count. | 29% | 55% | kept |
| Men's Straight Leg Jeans (Pants & Jeans, size M), $41.99. Customer: 8 past items, 0 returned. Product: 178 sold, 38% returned. | 35% | 41% | came back |
| Women's Cotton Leggings, 2-Pack (Pants & Jeans, size M), $13.99. Customer: 2 past items, 0 returned. Product: 1,496 sold, 46% returned. | 44% | 67% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 529 | +0.11 (+0.05 to +0.18) | +0.01 (-0.04 to +0.06) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 529 | +0.14 (+0.09 to +0.19) | +0.04 (+0.00 to +0.08) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 529 | +0.22 (+0.15 to +0.29) | +0.06 (+0.01 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 529 | +0.08 (+0.03 to +0.12) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 529 | +0.11 (+0.07 to +0.15) | +0.05 (+0.02 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.18).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.19).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.15 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.03 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.07 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 89 | +0.04 (-0.10 to +0.19) | -0.02 (-0.13 to +0.09) | +0.05 (-0.09 to +0.19) |
| young | 55 | -0.02 (-0.19 to +0.17) | +0.07 (-0.08 to +0.26) | +0.10 (-0.06 to +0.31) |
| established | 385 | +0.16 (+0.08 to +0.24) | +0.20 (+0.14 to +0.27) | +0.29 (+0.21 to +0.37) |
| replaces an earlier version | 83 | +0.15 (-0.02 to +0.31) | +0.07 (-0.11 to +0.22) | +0.23 (+0.06 to +0.39) |
| no earlier version | 446 | +0.11 (+0.04 to +0.19) | +0.15 (+0.10 to +0.21) | +0.22 (+0.16 to +0.30) |

It helps more for established products than at launch (difference +0.22, 95% CI +0.09 to +0.36).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 188 | +0.03 (+0.00 to +0.07) | +0.03 (+0.00 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 186 | +0.00 (-0.03 to +0.03) | +0.01 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 57 | 93.0% (81.0% to 100.0%) | +10.5 pts (-3.4 pts to +23.0 pts) | 128 | 96.1% (90.1% to 100.0%) | +6.2 pts (-0.9 pts to +13.5 pts) |
| `full` | 57 | 96.5% (88.1% to 100.0%) | +14.0 pts (+3.5 pts to +25.7 pts) | 128 | 98.4% (94.5% to 100.0%) | +8.6 pts (+3.1 pts to +15.5 pts) |
| never bought this kind | 57 | 69.3% (56.4% to 79.7%) | -13.2 pts (-22.7 pts to -4.2 pts) | 128 | 85.2% (77.7% to 90.4%) | -4.7 pts (-10.0 pts to +0.3 pts) |
| unusual share | 57 | 82.5% (70.6% to 93.0%) | - | 128 | 89.8% (82.8% to 95.3%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.5% (92.8% to 100.0%), n=119 | 77.8%, n=9 | 47.2% (34.0% to 60.7%), n=53 |
| `full` | 98.3% (94.1% to 100.0%), n=119 | 100.0%, n=9 | 49.1% (35.8% to 62.3%), n=53 |
| never bought this kind | 87.8% (80.2% to 92.8%), n=119 | 50.0%, n=9 | 35.8% (24.3% to 49.3%), n=53 |
| unusual share | 91.6% (84.3% to 96.6%), n=119 | 66.7%, n=9 | 44.3% (31.1% to 57.6%), n=53 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (22), `raw_xml` (22).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.59 to 0.68). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 472 | 0.85 (0.81 to 0.88) | +0.09 (+0.04 to +0.13) | +0.21 (+0.16 to +0.27) |
| `full` | 472 | 0.84 (0.80 to 0.87) | +0.08 (+0.03 to +0.12) | +0.20 (+0.14 to +0.26) |
| never bought this kind | 472 | 0.71 (0.67 to 0.76) | -0.05 (-0.07 to -0.02) | +0.08 (+0.01 to +0.14) |
| unusual share | 472 | 0.76 (0.71 to 0.81) | - | +0.12 (+0.05 to +0.19) |
| the order alone | 472 | 0.64 (0.59 to 0.68) | -0.12 (-0.19 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.08 (95% CI +0.03 to +0.12). It is clearly better than the order alone (+0.20, 95% CI +0.14 to +0.26).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 159 / 146 | 0.78 (0.71 to 0.83) | +0.13 (+0.06 to +0.20) |
| new to the customer | `full` | 159 / 146 | 0.76 (0.69 to 0.82) | +0.12 (+0.04 to +0.19) |
| new to the customer | never bought this kind | 159 / 146 | 0.57 (0.52 to 0.63) | -0.07 (-0.13 to -0.02) |
| new to the customer | unusual share | 159 / 146 | 0.64 (0.59 to 0.70) | - |
| new to the customer | the order alone | 159 / 146 | 0.68 (0.61 to 0.75) | +0.04 (-0.05 to +0.13) |
| bought before | `raw` | 24 / 143 | 0.87 (0.80 to 0.92) | +0.17 (+0.03 to +0.31) |
| bought before | `full` | 24 / 143 | 0.85 (0.78 to 0.91) | +0.15 (+0.00 to +0.30) |
| bought before | never bought this kind | 24 / 143 | 0.50 | -0.20 (-0.32 to -0.07) |
| bought before | unusual share | 24 / 143 | 0.70 (0.57 to 0.82) | - |
| bought before | the order alone | 24 / 143 | 0.60 (0.48 to 0.69) | -0.10 (-0.25 to +0.06) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.69 to 0.82). It does better than the rule (+0.12, 95% CI +0.04 to +0.19). It is clearly better than the order alone (+0.08, 95% CI +0.00 to +0.15).
- Subcategory bought before: `full` has AUROC 0.85 (95% CI 0.78 to 0.91). It is not clearly better or worse than the rule (+0.15, 95% CI +0.00 to +0.30). It is clearly better than the order alone (+0.25, 95% CI +0.14 to +0.38).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.9% (18.0% to 26.1%), n=253 | 11.0% (7.3% to 16.0%), n=36 | 23.6% (17.9% to 29.8%), n=33 | 17.2% (13.1% to 23.2%), n=24 | 55.0% (51.5% to 59.0%), n=183 |
| `full` | 20.9% (17.1% to 25.2%), n=253 | 9.8% (6.5% to 14.1%), n=36 | 25.1% (19.4% to 31.3%), n=33 | 13.4% (10.0% to 17.6%), n=24 | 51.6% (48.4% to 55.1%), n=183 |

Compared with typical orders in `full`, rated higher: atypical (+30.7 pts, 95% CI +26.3 pts to +35.2 pts); rated lower: progression (-11.2 pts, 95% CI -16.0 pts to -5.4 pts), size_slip (-7.6 pts, 95% CI -12.4 pts to -2.2 pts); not clearly different: gift (+4.2 pts, 95% CI -3.1 pts to +10.8 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.84 (0.75 to 0.92) | 0.82 (0.76 to 0.89) | 0.88 (0.82 to 0.93) |
| `full` | 0.84 (0.75 to 0.92) | 0.80 (0.72 to 0.87) | 0.89 (0.83 to 0.94) |
| never bought this kind | 0.76 (0.67 to 0.85) | 0.68 (0.58 to 0.77) | 0.74 (0.67 to 0.81) |
| unusual share | 0.79 (0.70 to 0.88) | 0.71 (0.61 to 0.80) | 0.82 (0.75 to 0.88) |
| the order alone | 0.63 (0.52 to 0.72) | 0.62 (0.53 to 0.71) | 0.66 (0.59 to 0.73) |

`full`, established minus new customers: +0.04 (95% CI -0.05 to +0.14). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 188 | 73.4% (66.7% to 79.2%) | 52.7% (woman) | +20.7 pts (+12.8 pts to +29.3 pts) | 49.8% (33.3%) | n/a |
| age_band | 188 | 35.1% (28.6% to 42.2%) | 36.2% (60+) | -1.1 pts (-12.2 pts to +9.6 pts) | 35.8% (25.0%) | n/a |
| affluence | 188 | 27.1% (21.3% to 33.9%) | 49.5% (low) | -22.3 pts (-34.0 pts to -10.6 pts) | 33.8% (33.3%) | n/a |
| bargain_hunter | 188 | 67.0% (60.0% to 73.3%) | 63.8% (no) | +3.2 pts (-1.6 pts to +8.0 pts) | 57.0% (50.0%) | 0.77 (0.70 to 0.84) |
| child_under_5 | 188 | 95.2% (91.2% to 97.5%) | 91.5% (no) | +3.7 pts (-1.6 pts to +9.0 pts) | 94.5% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 188 | 91.5% (86.6% to 94.7%) | 90.4% (no) | +1.1 pts (-4.8 pts to +6.4 pts) | 87.8% (50.0%) | 0.95 (0.88 to 0.99) |
| teen | 188 | 93.6% (89.2% to 96.3%) | 88.3% (no) | +5.3 pts (+2.1 pts to +9.0 pts) | 74.7% (50.0%) | 0.85 (0.74 to 0.94) |
| has_dog | 188 | 85.6% (79.9% to 89.9%) | 61.7% (no) | +23.9 pts (+17.6 pts to +30.3 pts) | 82.0% (50.0%) | 0.86 (0.79 to 0.91) |
| has_cat | 188 | 88.3% (82.9% to 92.1%) | 74.5% (no) | +13.8 pts (+8.5 pts to +19.7 pts) | 78.5% (50.0%) | 0.80 (0.71 to 0.88) |
| recent_event | 188 | 41.0% (34.2% to 48.1%) | 79.3% (none) | -38.3 pts (-45.2 pts to -30.9 pts) | 19.0% (25.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 65.1% vs 41.9%, n=43 | 68.2% vs 50.0%, n=66 | 82.3% vs 60.8%, n=79 |
| age_band | 34.9% vs 32.6%, n=43 | 34.8% vs 43.9%, n=66 | 35.4% vs 31.6%, n=79 |
| affluence | 30.2% vs 51.2%, n=43 | 27.3% vs 48.5%, n=66 | 25.3% vs 49.4%, n=79 |
| bargain_hunter | 46.5% vs 60.5%, n=43 | 77.3% vs 69.7%, n=66 | 69.6% vs 60.8%, n=79 |
| child_under_5 | 95.3% vs 95.3%, n=43 | 97.0% vs 93.9%, n=66 | 93.7% vs 87.3%, n=79 |
| child_5_to_12 | 95.3% vs 90.7%, n=43 | 93.9% vs 95.5%, n=66 | 87.3% vs 86.1%, n=79 |
| teen | 95.3% vs 95.3%, n=43 | 92.4% vs 89.4%, n=66 | 93.7% vs 83.5%, n=79 |
| has_dog | 76.7% vs 72.1%, n=43 | 84.8% vs 69.7%, n=66 | 91.1% vs 49.4%, n=79 |
| has_cat | 83.7% vs 83.7%, n=43 | 87.9% vs 80.3%, n=66 | 91.1% vs 64.6%, n=79 |
| recent_event | 34.9% vs 67.4%, n=43 | 53.0% vs 80.3%, n=66 | 34.2% vs 84.8%, n=79 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.2% (90.6% to 100.0%), n=56 | 98.6% (92.5% to 100.0%), n=72 | -0.4 pts (-8.1 pts to +5.8 pts) |
| unusual share | 87.5% (73.3% to 96.4%), n=56 | 91.7% (83.0% to 97.2%), n=72 | -4.2 pts (-19.0 pts to +7.1 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 53.7% (38.7% to 67.9%), n=41 | 78.9% (71.6% to 84.7%), n=147 | -25.3 pts (-43.2 pts to -8.2 pts) |
| age_band | 31.7% (19.6% to 47.0%), n=41 | 36.1% (28.7% to 44.1%), n=147 | -4.3 pts (-20.4 pts to +12.6 pts) |
| affluence | 12.2% (5.3% to 25.5%), n=41 | 31.3% (24.4% to 39.2%), n=147 | -19.1 pts (-31.1 pts to -4.1 pts) |
| bargain_hunter | 68.3% (53.0% to 80.4%), n=41 | 66.7% (58.7% to 73.8%), n=147 | +1.6 pts (-15.2 pts to +16.8 pts) |
| child_under_5 | 95.1% (83.9% to 98.7%), n=41 | 95.2% (90.5% to 97.7%), n=147 | -0.1 pts (-11.6 pts to +6.4 pts) |
| child_5_to_12 | 90.2% (77.5% to 96.1%), n=41 | 91.8% (86.3% to 95.3%), n=147 | -1.6 pts (-14.8 pts to +8.1 pts) |
| teen | 95.1% (83.9% to 98.7%), n=41 | 93.2% (87.9% to 96.3%), n=147 | +1.9 pts (-9.7 pts to +9.2 pts) |
| has_dog | 87.8% (74.5% to 94.7%), n=41 | 85.0% (78.4% to 89.9%), n=147 | +2.8 pts (-11.4 pts to +13.7 pts) |
| has_cat | 90.2% (77.5% to 96.1%), n=41 | 87.8% (81.5% to 92.1%), n=147 | +2.5 pts (-11.0 pts to +12.0 pts) |
| recent_event | 46.3% (32.1% to 61.3%), n=41 | 39.5% (31.9% to 47.5%), n=147 | +6.9 pts (-11.0 pts to +25.3 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (-0.4 pts, 95% CI -8.1 pts to +5.8 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-25.3 pts, 95% CI -43.2 pts to -8.2 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 92 / 109 | 18.1% / 19.7% | 17.5% / 19.4% | 16.1% / 23.1% | -2.4 pts (-4.2 pts to -0.6 pts) | +0.3 pts (-2.7 pts to +3.0 pts) |
| Bargain hunter / not | 98 / 186 | 19.1% / 18.5% | 19.3% / 17.2% | 19.9% / 17.8% | +0.2 pts (-1.7 pts to +2.2 pts) | -1.5 pts (-4.4 pts to +1.6 pts) |
| Low affluence / high affluence | 139 / 73 | 19.7% / 15.7% | 20.2% / 13.8% | 20.5% / 15.0% | +1.3 pts (-1.0 pts to +3.1 pts) | -2.5 pts (-5.8 pts to +0.6 pts) |
| Middle affluence / high affluence | 72 / 73 | 19.4% / 15.7% | 17.1% / 13.8% | 17.9% / 15.0% | +1.9 pts (-0.7 pts to +4.4 pts) | +0.3 pts (-2.8 pts to +3.4 pts) |

Clear differences: buys a lot against buys little, average miss (-2.4 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 496 | 0.13 (0.05 to 0.22) | 0.52 (0.46 to 0.58) | +1.6 pts (-0.1 pts to +3.3 pts) | +22.5 pts (+19.0 pts to +25.8 pts) |
| `full` | 496 | 0.19 (0.12 to 0.27) | 0.52 (0.46 to 0.58) | +1.1 pts (-1.2 pts to +3.2 pts) | +22.5 pts (+19.0 pts to +25.8 pts) |
| `raw_stats` | 174 | 0.23 (0.11 to 0.37) | 0.47 (0.33 to 0.58) | +1.0 pts (-2.7 pts to +4.5 pts) | +22.5 pts (+15.3 pts to +29.3 pts) |
| `raw_xml` | 173 | 0.12 (-0.01 to 0.25) | 0.47 (0.33 to 0.58) | -0.1 pts (-3.7 pts to +3.6 pts) | +22.4 pts (+14.8 pts to +29.2 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.19), and for truly atypical orders it changes by +1.1 pts, less than the +22.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 529 | 0.66 (0.60 to 0.71) | 0.147 (0.116 to 0.185) | 3.4% (-0.8% to 7.2%) | 0.10 (0.09 to 0.12) | 0.53 (0.44 to 0.60) |
| `product_only` | 529 | 0.70 (0.64 to 0.75) | 0.132 (0.103 to 0.165) | 13.3% (4.0% to 21.6%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.71) |
| `raw` | 529 | 0.66 (0.61 to 0.72) | 0.148 (0.115 to 0.184) | 3.4% (-3.9% to 10.2%) | 0.09 (0.08 to 0.11) | 0.63 (0.58 to 0.68) |
| `full` | 529 | 0.72 (0.67 to 0.77) | 0.133 (0.107 to 0.163) | 12.9% (2.7% to 21.7%) | 0.07 (0.06 to 0.08) | 0.74 (0.71 to 0.78) |
| `raw_stats` | 188 | 0.73 (0.65 to 0.81) | 0.136 (0.090 to 0.195) | 7.9% (-8.5% to 19.4%) | 0.09 (0.07 to 0.10) | 0.72 (0.65 to 0.78) |
| `raw_xml` | 186 | 0.71 (0.62 to 0.79) | 0.138 (0.090 to 0.197) | 8.5% (-6.5% to 21.1%) | 0.09 (0.07 to 0.11) | 0.69 (0.61 to 0.75) |
| store-wide rate | 529 | 0.50 | 0.153 (0.117 to 0.194) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 529 | 0.65 (0.59 to 0.71) | 0.135 (0.106 to 0.170) | 11.3% (2.5% to 19.2%) | 0.09 (0.08 to 0.10) | 0.48 (0.39 to 0.57) |
| product's own rate | 529 | 0.67 (0.62 to 0.73) | 0.132 (0.103 to 0.166) | 13.3% (3.2% to 22.3%) | 0.07 (0.06 to 0.08) | 0.57 (0.48 to 0.65) |
| product's rate, steadied | 529 | 0.70 (0.64 to 0.75) | 0.132 (0.103 to 0.165) | 13.6% (3.5% to 22.3%) | 0.07 (0.06 to 0.08) | 0.66 (0.61 to 0.71) |
| customer's own rate | 529 | 0.63 (0.57 to 0.68) | 0.153 (0.118 to 0.192) | 0.1% (-6.9% to 6.4%) | 0.11 (0.09 to 0.13) | 0.33 (0.26 to 0.40) |
| regression, ledger only | 529 | 0.72 (0.67 to 0.76) | 0.134 (0.107 to 0.167) | 12.1% (0.8% to 22.9%) | 0.08 (0.07 to 0.09) | 0.71 (0.65 to 0.75) |
| regression, ledger and track record | 529 | 0.72 (0.67 to 0.77) | 0.132 (0.105 to 0.165) | 13.6% (1.5% to 23.9%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.77) |
| true odds (ceiling) | 529 | 0.80 (0.76 to 0.84) | 0.112 (0.088 to 0.140) | 26.9% (15.2% to 37.1%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 529 | 0.66 | 0.65 | +0.00 (-0.01 to +0.02) | +0.01 (-0.02 to +0.04) | 0.10 | 0.13 |
| `product_only` | 529 | 0.70 | 0.69 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 529 | 0.66 | 0.67 | -0.01 (-0.03 to +0.01) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 529 | 0.72 | 0.71 | +0.01 (-0.01 to +0.03) | +0.03 (+0.01 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 530 | 0 | 370 | 172 / 251 ms (n=517) | 422 |
| `product_only` | 900 | 530 | 0 | 370 | 172 / 257 ms (n=517) | 870 |
| `raw` | 900 | 530 | 0 | 370 | 209 / 493 ms (n=527) | 3,030 |
| `full` | 900 | 529 | 0 | 371 | 230 / 485 ms (n=526) | 3,643 |
| `raw_stats` | 300 | 188 | 0 | 112 | 221 / 486 ms (n=185) | 3,252 |
| `raw_xml` | 300 | 186 | 0 | 114 | 234 / 518 ms (n=183) | 4,127 |
| `persona` | 300 | 188 | 0 | 112 | 247 / 570 ms (n=186) | 4,071 |

- Requests sent, retries included: 2641. Input tokens in all: 6,296,037.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
