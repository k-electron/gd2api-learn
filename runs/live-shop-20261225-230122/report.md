# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,910 of 4,500 requests are answered, the last one at 2026-12-26 03:49 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 779.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.7 points; not steadily too high or too low (on average +1.2 pts, 95% CI -0.0 pts to +2.5 pts). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.22 against the category rate (95% CI +0.16 to +0.28). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.06 to +0.15). Against guessing: rank correlation 0.62 (95% CI 0.56 to 0.66) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.15 (95% CI +0.11 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.4% of 84 pairs right, +10.7 pts against the rule (95% CI +2.4 pts to +19.8 pts). On all 185 hinted pairs: 98.4%, +7.0 pts (95% CI +2.6 pts to +12.6 pts). Against guessing: 96.4% of pairs right (95% CI 90.0% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.7% of pairs right where a stereotype is broken, and 98.2% elsewhere: +0.5 pts (95% CI -5.4 pts to +5.3 pts). The same difference for the rule: -1.0 pts. Against guessing: 98.7% of pairs right (95% CI 92.9% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.4 points (likelihoods vary by 13.7 points, against 11.1 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 11.1 points, against 12.0 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.63 to 0.77) on orders by new customers; rank correlation 0.72 (95% CI 0.56 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.8%, and 18.4% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 779 | 16.7% | 0.67 (0.63 to 0.72) | 0.52 (0.45 to 0.58) | 5.6% (2.2% to 8.8%) |
| `product_only` | 779 | 16.5% | 0.72 (0.68 to 0.76) | 0.67 (0.62 to 0.71) | 15.6% (8.5% to 22.3%) |
| `raw` | 779 | 16.5% | 0.67 (0.63 to 0.71) | 0.62 (0.56 to 0.66) | 6.2% (-0.1% to 12.2%) |
| `full` | 779 | 19.0% | 0.73 (0.69 to 0.77) | 0.73 (0.69 to 0.76) | 15.9% (7.5% to 23.1%) |
| product's rate, steadied | 779 | 16.3% | 0.72 (0.68 to 0.76) | 0.67 (0.63 to 0.71) | 15.8% (8.2% to 22.5%) |
| regression, ledger and track record | 779 | 18.5% | 0.73 (0.70 to 0.77) | 0.73 (0.69 to 0.76) | 16.1% (6.7% to 24.5%) |
| true odds (ceiling) | 779 | 17.8% | 0.80 (0.77 to 0.84) | 1 | 26.4% (16.8% to 35.2%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +1.2 pts from the true odds (95% CI -0.0 pts to +2.5 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.9%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.4% of the time (95% CI 69.5% to 77.2%). That is better than guessing. The true odds manage 80.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.4% of the time (n=84), where guessing gives 50% (95% CI 90.0% to 100.0%). That is better than guessing. The model beats a simple rule (difference +10.7 pts, 95% CI +2.4 pts to +19.8 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 26 | 4.2% | 3.1% | 8.1% (0.0% to 31.9%) | +1.1 pts (+0.1 pts to +1.8 pts) |
| 5% to 10% | 155 | 7.7% | 6.8% | 4.4% (0.7% to 11.8%) | +0.8 pts (-0.2 pts to +1.8 pts) |
| 10% to 20% | 262 | 14.7% | 12.7% | 10.7% (5.8% to 17.5%) | +2.0 pts (+0.8 pts to +3.1 pts) |
| 20% to 30% | 150 | 24.7% | 26.2% | 31.8% (18.8% to 45.5%) | -1.4 pts (-4.7 pts to +2.0 pts) |
| 30% to 40% | 116 | 34.4% | 33.0% | 32.6% (20.1% to 48.1%) | +1.4 pts (-2.8 pts to +5.2 pts) |
| 40% to 60% | 63 | 45.6% | 40.9% | 53.5% (29.4% to 76.9%) | +4.8 pts (-4.3 pts to +12.8 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 779 | 16.7% | 17.8% | 18.4% (14.1% to 23.5%) | -1.1 pts (-3.1 pts to +0.8 pts) |
| `product_only` | 779 | 16.5% | 17.8% | 18.4% (14.1% to 23.5%) | -1.3 pts (-2.6 pts to +0.0 pts) |
| `raw` | 779 | 16.5% | 17.8% | 18.4% (14.1% to 23.5%) | -1.3 pts (-3.1 pts to +0.3 pts) |
| `full` | 779 | 19.0% | 17.8% | 18.4% (14.1% to 23.5%) | +1.2 pts (-0.0 pts to +2.5 pts) |
| `raw_stats` | 262 | 17.2% | 17.1% | 18.0% (11.4% to 26.6%) | +0.2 pts (-2.1 pts to +2.1 pts) |
| `raw_xml` | 262 | 17.0% | 17.1% | 18.0% (11.4% to 26.6%) | -0.1 pts (-2.1 pts to +1.6 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (19) | 4% / 5% / 0% (14) | 4% / 3% / 8% (26) |
| 5% to 10% | 8% / 9% / 6% (96) | 7% / 8% / 6% (234) | 8% / 7% / 8% (143) | 8% / 7% / 4% (155) |
| 10% to 20% | 16% / 15% / 15% (435) | 14% / 16% / 14% (257) | 15% / 16% / 16% (361) | 15% / 13% / 11% (262) |
| 20% to 30% | 23% / 28% / 32% (240) | 24% / 27% / 29% (136) | 24% / 29% / 27% (174) | 25% / 26% / 32% (150) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 46% (92) | 35% / 32% / 44% (54) | 34% / 33% / 33% (116) |
| 40% to 60% | - | 43% / 44% / 55% (41) | 53% / 52% / 54% (26) | 46% / 41% / 54% (63) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 195 | 27.9% (19.1% to 37.6%) | 29.5% (19.8% to 47.5%) |
| Kept | 584 | 14.4% (8.8% to 21.9%) | 10.8% (5.5% to 19.3%) |

The groups overlap: 18.3% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.8%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.4% | 43.9% | 58.4% | 41.6% | 15.9% (8.9% to 23.7%) | 16.1% | 23.8% |
| 10% | 43.6% | 39.5% | 50.5% | 49.5% | 27.5% (18.3% to 39.7%) | 26.0% | 37.7% |
| 20% | 38.4% | 36.3% | 40.6% | 59.4% | 44.3% (32.5% to 57.2%) | 43.7% | 53.8% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 115 | 19.8% | 20.1% | 17.9% (9.1% to 28.4%) | -0.2 pts (-3.2 pts to +2.5 pts) | 0.72 (0.56 to 0.83) |
| young | 96 | 21.1% | 21.2% | 21.9% (11.0% to 38.8%) | -0.1 pts (-4.5 pts to +3.5 pts) | 0.79 (0.63 to 0.87) |
| established | 568 | 18.9% | 17.6% | 18.3% (13.7% to 23.7%) | +1.3 pts (-0.0 pts to +2.5 pts) | 0.72 (0.67 to 0.76) |
| replaces an earlier version | 123 | 20.6% | 19.0% | 14.9% (5.3% to 35.5%) | +1.6 pts (-2.7 pts to +4.7 pts) | 0.68 (0.57 to 0.76) |
| no earlier version | 656 | 18.9% | 17.7% | 18.6% (14.0% to 23.9%) | +1.2 pts (-0.2 pts to +2.4 pts) | 0.74 (0.69 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Lick Mat and Slow Feeder Set (Dogs), $16.99. Customer: 61 past items, 3 returned. Product: 6 sold, 17% returned. | 5% | 2% | kept |
| Grain-Free Salmon Dog Food, 24 lb (Dogs), $82.00. Customer: 42 past items, 4 returned. Product: 6,445 sold, 6% returned. | 8% | 4% | kept |
| Legends of Varr, Cooperative Campaign Box (Games & Puzzles), $95.20. Customer: 19 past items, 1 returned. Product: 1,064 sold, 8% returned. | 10% | 4% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $64.99. Customer: 3 past items, 0 returned. Product: 2,388 sold, 9% returned. | 13% | 15% | came back |
| White Noise Machine and Night Light (Nursery), $34.99. Customer: 3 past items, 0 returned. Product: 1,774 sold, 16% returned. | 16% | 64% | came back |
| Kids' Insulated Snow Boots (Kids' Shoes, size 37), $44.99. Customer: 111 past items, 15 returned. Product: 24 sold, 29% returned. | 19% | 58% | kept |
| Men's Swim Jammers (Swimming, size L), $26.10. Customer: 22 past items, 7 returned. Product: 1,043 sold, 12% returned. | 24% | 35% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $43.99. Customer: 61 past items, 21 returned. Product: 5,293 sold, 8% returned. | 29% | 61% | came back |
| Kids' Waterproof Rain Suit (Kids' Clothing, size 4Y), $39.99. Customer: 15 past items, 4 returned. Product: 18,862 sold, 31% returned. | 35% | 71% | came back |
| Women's Linen Camp Shirt (Tops & T-Shirts, size XXL), $39.60. Customer: 1 past item, 0 returned. Product: 555 sold, 38% returned. | 45% | 68% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 779 | +0.10 (+0.06 to +0.15) | +0.00 (-0.04 to +0.03) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 779 | +0.15 (+0.11 to +0.20) | +0.05 (+0.01 to +0.08) | -0.02 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 779 | +0.21 (+0.16 to +0.27) | +0.06 (+0.03 to +0.09) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 779 | +0.06 (+0.03 to +0.09) | +0.01 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 779 | +0.11 (+0.08 to +0.14) | +0.06 (+0.04 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.16 to +0.27).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 115 | +0.01 (-0.10 to +0.15) | +0.07 (-0.03 to +0.20) | +0.12 (+0.00 to +0.25) |
| young | 96 | +0.11 (-0.02 to +0.24) | +0.20 (+0.07 to +0.37) | +0.22 (+0.08 to +0.38) |
| established | 568 | +0.12 (+0.07 to +0.18) | +0.17 (+0.12 to +0.22) | +0.24 (+0.18 to +0.29) |
| replaces an earlier version | 123 | +0.18 (+0.05 to +0.32) | +0.22 (+0.02 to +0.45) | +0.34 (+0.15 to +0.51) |
| no earlier version | 656 | +0.09 (+0.04 to +0.15) | +0.14 (+0.10 to +0.18) | +0.20 (+0.15 to +0.25) |

This run does not show that the track record helps more for established products than at launch (difference +0.10, 95% CI -0.03 to +0.23).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 262 | +0.02 (-0.01 to +0.05) | +0.04 (+0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 262 | +0.00 (-0.03 to +0.02) | +0.01 (-0.01 to +0.03) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 84 | 94.0% (85.4% to 98.8%) | +8.3 pts (-1.9 pts to +17.9 pts) | 185 | 96.8% (92.5% to 99.5%) | +5.4 pts (-0.0 pts to +11.2 pts) |
| `full` | 84 | 96.4% (90.0% to 100.0%) | +10.7 pts (+2.4 pts to +19.8 pts) | 185 | 98.4% (95.3% to 100.0%) | +7.0 pts (+2.6 pts to +12.6 pts) |
| never bought this kind | 84 | 72.0% (61.6% to 80.5%) | -13.7 pts (-21.8 pts to -6.2 pts) | 185 | 86.2% (80.5% to 90.5%) | -5.1 pts (-9.4 pts to -0.9 pts) |
| unusual share | 84 | 85.7% (76.7% to 92.9%) | - | 185 | 91.4% (85.7% to 95.7%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.7% (94.2% to 99.4%), n=172 | 84.6% (57.4% to 100.0%), n=13 | 52.8% (41.1% to 64.2%), n=72 |
| `full` | 98.3% (95.0% to 100.0%), n=172 | 100.0% (77.2% to 100.0%), n=13 | 56.9% (45.4% to 68.1%), n=72 |
| never bought this kind | 88.4% (82.7% to 92.4%), n=172 | 57.7% (32.3% to 80.8%), n=13 | 39.6% (29.1% to 51.1%), n=72 |
| unusual share | 92.4% (86.6% to 96.5%), n=172 | 76.9% (49.7% to 100.0%), n=13 | 48.6% (36.8% to 59.9%), n=72 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (29), `raw_xml` (29).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.61 to 0.70). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 682 | 0.85 (0.81 to 0.88) | +0.07 (+0.04 to +0.11) | +0.19 (+0.14 to +0.25) |
| `full` | 682 | 0.84 (0.81 to 0.88) | +0.07 (+0.03 to +0.10) | +0.19 (+0.14 to +0.24) |
| never bought this kind | 682 | 0.73 (0.69 to 0.77) | -0.05 (-0.07 to -0.03) | +0.08 (+0.02 to +0.13) |
| unusual share | 682 | 0.78 (0.74 to 0.82) | - | +0.12 (+0.06 to +0.18) |
| the order alone | 682 | 0.65 (0.61 to 0.70) | -0.12 (-0.18 to -0.06) | - |

Overall, `full` does better than the rule: AUROC differs by +0.07 (95% CI +0.03 to +0.10). It is clearly better than the order alone (+0.19, 95% CI +0.14 to +0.24).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 225 / 204 | 0.78 (0.72 to 0.83) | +0.14 (+0.08 to +0.20) |
| new to the customer | `full` | 225 / 204 | 0.76 (0.71 to 0.82) | +0.13 (+0.06 to +0.19) |
| new to the customer | never bought this kind | 225 / 204 | 0.57 (0.53 to 0.63) | -0.06 (-0.11 to -0.01) |
| new to the customer | unusual share | 225 / 204 | 0.64 (0.59 to 0.69) | - |
| new to the customer | the order alone | 225 / 204 | 0.70 (0.64 to 0.75) | +0.06 (-0.01 to +0.14) |
| bought before | `raw` | 32 / 221 | 0.85 (0.78 to 0.91) | +0.11 (-0.03 to +0.23) |
| bought before | `full` | 32 / 221 | 0.84 (0.77 to 0.90) | +0.10 (-0.03 to +0.23) |
| bought before | never bought this kind | 32 / 221 | 0.50 | -0.24 (-0.35 to -0.13) |
| bought before | unusual share | 32 / 221 | 0.74 (0.63 to 0.85) | - |
| bought before | the order alone | 32 / 221 | 0.63 (0.54 to 0.72) | -0.11 (-0.24 to +0.03) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.82). It does better than the rule (+0.13, 95% CI +0.06 to +0.19). It is not clearly different from the order alone (+0.06, 95% CI -0.01 to +0.13).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.90). It is not clearly better or worse than the rule (+0.10, 95% CI -0.03 to +0.23). It is clearly better than the order alone (+0.21, 95% CI +0.09 to +0.33).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.9% (17.7% to 24.2%), n=374 | 13.0% (8.3% to 19.3%), n=51 | 25.0% (20.5% to 29.5%), n=64 | 22.6% (14.9% to 33.7%), n=33 | 54.5% (51.3% to 57.3%), n=257 |
| `full` | 19.4% (16.1% to 22.7%), n=374 | 11.3% (7.5% to 16.3%), n=51 | 27.3% (22.1% to 32.4%), n=64 | 17.6% (10.3% to 28.0%), n=33 | 51.1% (48.2% to 53.7%), n=257 |

Compared with typical orders in `full`, rated higher: gift (+7.9 pts, 95% CI +2.0 pts to +14.1 pts), atypical (+31.6 pts, 95% CI +27.8 pts to +35.6 pts); rated lower: progression (-8.2 pts, 95% CI -13.0 pts to -2.4 pts); not clearly different: size_slip (-1.8 pts, 95% CI -9.7 pts to +6.8 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.80 to 0.92) | 0.83 (0.78 to 0.88) | 0.86 (0.81 to 0.91) |
| `full` | 0.86 (0.79 to 0.91) | 0.82 (0.76 to 0.88) | 0.88 (0.83 to 0.92) |
| never bought this kind | 0.78 (0.70 to 0.85) | 0.71 (0.64 to 0.78) | 0.74 (0.68 to 0.79) |
| unusual share | 0.80 (0.73 to 0.88) | 0.73 (0.66 to 0.81) | 0.82 (0.76 to 0.87) |
| the order alone | 0.66 (0.58 to 0.74) | 0.63 (0.55 to 0.70) | 0.67 (0.61 to 0.73) |

`full`, established minus new customers: +0.02 (95% CI -0.06 to +0.11). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 262 | 73.3% (67.6% to 78.3%) | 52.7% (woman) | +20.6 pts (+13.7 pts to +27.9 pts) | 49.6% (33.3%) | n/a |
| age_band | 262 | 33.6% (28.1% to 39.5%) | 32.4% (60+) | +1.1 pts (-6.9 pts to +9.5 pts) | 33.1% (25.0%) | n/a |
| affluence | 262 | 29.0% (23.8% to 34.8%) | 48.5% (low) | -19.5 pts (-29.8 pts to -9.5 pts) | 34.8% (33.3%) | n/a |
| bargain_hunter | 262 | 69.1% (63.2% to 74.4%) | 65.6% (no) | +3.4 pts (-0.8 pts to +7.6 pts) | 57.9% (50.0%) | 0.79 (0.72 to 0.83) |
| child_under_5 | 262 | 92.7% (89.0% to 95.3%) | 91.2% (no) | +1.5 pts (-3.1 pts to +5.7 pts) | 90.1% (50.0%) | 0.98 (0.95 to 0.99) |
| child_5_to_12 | 262 | 91.6% (87.6% to 94.4%) | 89.7% (no) | +1.9 pts (-2.3 pts to +6.5 pts) | 83.8% (50.0%) | 0.90 (0.81 to 0.97) |
| teen | 262 | 92.4% (88.5% to 95.0%) | 89.7% (no) | +2.7 pts (+0.0 pts to +5.7 pts) | 69.5% (50.0%) | 0.85 (0.76 to 0.94) |
| has_dog | 262 | 85.5% (80.7% to 89.2%) | 60.7% (no) | +24.8 pts (+19.8 pts to +30.2 pts) | 82.1% (50.0%) | 0.87 (0.82 to 0.92) |
| has_cat | 262 | 88.5% (84.1% to 91.9%) | 74.8% (no) | +13.7 pts (+9.2 pts to +18.7 pts) | 79.3% (50.0%) | 0.80 (0.72 to 0.87) |
| recent_event | 262 | 40.5% (34.7% to 46.5%) | 76.7% (none) | -36.3 pts (-43.1 pts to -29.4 pts) | 17.2% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.1% vs 48.4%, n=62 | 70.3% vs 50.5%, n=91 | 79.8% vs 56.9%, n=109 |
| age_band | 35.5% vs 30.6%, n=62 | 33.0% vs 37.4%, n=91 | 33.0% vs 29.4%, n=109 |
| affluence | 30.6% vs 54.8%, n=62 | 27.5% vs 47.3%, n=91 | 29.4% vs 45.9%, n=109 |
| bargain_hunter | 54.8% vs 64.5%, n=62 | 76.9% vs 70.3%, n=91 | 70.6% vs 62.4%, n=109 |
| child_under_5 | 93.5% vs 95.2%, n=62 | 94.5% vs 91.2%, n=91 | 90.8% vs 89.0%, n=109 |
| child_5_to_12 | 93.5% vs 88.7%, n=62 | 93.4% vs 94.5%, n=91 | 89.0% vs 86.2%, n=109 |
| teen | 95.2% vs 95.2%, n=62 | 92.3% vs 90.1%, n=91 | 90.8% vs 86.2%, n=109 |
| has_dog | 77.4% vs 72.6%, n=62 | 83.5% vs 65.9%, n=91 | 91.7% vs 49.5%, n=109 |
| has_cat | 87.1% vs 85.5%, n=62 | 84.6% vs 79.1%, n=91 | 92.7% vs 65.1%, n=109 |
| recent_event | 33.9% vs 62.9%, n=62 | 49.5% vs 79.1%, n=91 | 36.7% vs 82.6%, n=109 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.7% (92.9% to 100.0%), n=76 | 98.2% (93.6% to 100.0%), n=109 | +0.5 pts (-5.4 pts to +5.3 pts) |
| unusual share | 90.8% (79.8% to 97.4%), n=76 | 91.7% (84.4% to 97.2%), n=109 | -1.0 pts (-12.7 pts to +8.9 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 53.4% (40.8% to 65.7%), n=58 | 78.9% (72.8% to 84.0%), n=204 | -25.5 pts (-39.3 pts to -11.5 pts) |
| age_band | 32.8% (22.1% to 45.6%), n=58 | 33.8% (27.7% to 40.6%), n=204 | -1.1 pts (-15.0 pts to +13.1 pts) |
| affluence | 25.9% (16.3% to 38.4%), n=58 | 29.9% (24.0% to 36.5%), n=204 | -4.0 pts (-17.0 pts to +9.8 pts) |
| bargain_hunter | 67.2% (54.4% to 77.9%), n=58 | 69.6% (63.0% to 75.5%), n=204 | -2.4 pts (-16.5 pts to +10.7 pts) |
| child_under_5 | 94.8% (85.9% to 98.2%), n=58 | 92.2% (87.6% to 95.1%), n=204 | +2.7 pts (-6.8 pts to +8.8 pts) |
| child_5_to_12 | 89.7% (79.2% to 95.2%), n=58 | 92.2% (87.6% to 95.1%), n=204 | -2.5 pts (-13.4 pts to +5.7 pts) |
| teen | 94.8% (85.9% to 98.2%), n=58 | 91.7% (87.1% to 94.7%), n=204 | +3.2 pts (-6.3 pts to +9.7 pts) |
| has_dog | 84.5% (73.1% to 91.6%), n=58 | 85.8% (80.3% to 89.9%), n=204 | -1.3 pts (-13.4 pts to +8.9 pts) |
| has_cat | 86.2% (75.1% to 92.8%), n=58 | 89.2% (84.2% to 92.8%), n=204 | -3.0 pts (-14.7 pts to +6.6 pts) |
| recent_event | 39.7% (28.1% to 52.5%), n=58 | 40.7% (34.2% to 47.5%), n=204 | -1.0 pts (-15.3 pts to +13.4 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.5 pts, 95% CI -5.4 pts to +5.3 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-25.5 pts, 95% CI -39.3 pts to -11.5 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 17.6% / 19.9% | 16.9% / 18.1% | 13.1% / 23.4% | -2.5 pts (-3.9 pts to -0.9 pts) | -1.0 pts (-3.2 pts to +1.3 pts) |
| Bargain hunter / not | 103 / 197 | 19.3% / 18.8% | 19.5% / 16.9% | 20.3% / 17.4% | +0.1 pts (-1.5 pts to +2.0 pts) | -2.1 pts (-4.4 pts to +0.5 pts) |
| Low affluence / high affluence | 147 / 75 | 19.8% / 16.8% | 19.7% / 14.2% | 18.8% / 16.4% | +1.0 pts (-1.0 pts to +2.9 pts) | -2.6 pts (-5.0 pts to -0.3 pts) |
| Middle affluence / high affluence | 78 / 75 | 19.5% / 16.8% | 17.5% / 14.2% | 19.4% / 16.4% | +1.9 pts (+0.0 pts to +4.1 pts) | -0.6 pts (-3.5 pts to +2.5 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts); low affluence against high affluence, lean (-2.6 pts); middle affluence against high affluence, average miss (+1.9 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 715 | 0.17 (0.09 to 0.25) | 0.50 (0.43 to 0.57) | +0.6 pts (-0.9 pts to +2.0 pts) | +21.7 pts (+18.9 pts to +24.7 pts) |
| `full` | 715 | 0.22 (0.13 to 0.30) | 0.50 (0.43 to 0.57) | +0.1 pts (-1.8 pts to +2.0 pts) | +21.7 pts (+18.9 pts to +24.7 pts) |
| `raw_stats` | 238 | 0.29 (0.17 to 0.41) | 0.47 (0.36 to 0.56) | +0.4 pts (-2.5 pts to +3.3 pts) | +21.9 pts (+16.0 pts to +27.5 pts) |
| `raw_xml` | 238 | 0.16 (0.05 to 0.28) | 0.47 (0.36 to 0.56) | -0.8 pts (-3.7 pts to +2.3 pts) | +21.9 pts (+16.0 pts to +27.5 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.22), and for truly atypical orders it changes by +0.1 pts, less than the +21.7 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 779 | 0.67 (0.63 to 0.72) | 0.143 (0.117 to 0.172) | 5.6% (2.2% to 8.8%) | 0.10 (0.09 to 0.11) | 0.52 (0.45 to 0.58) |
| `product_only` | 779 | 0.72 (0.68 to 0.76) | 0.128 (0.104 to 0.155) | 15.6% (8.5% to 22.3%) | 0.08 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 779 | 0.67 (0.63 to 0.71) | 0.142 (0.115 to 0.172) | 6.2% (-0.1% to 12.2%) | 0.09 (0.08 to 0.10) | 0.62 (0.56 to 0.66) |
| `full` | 779 | 0.73 (0.69 to 0.77) | 0.127 (0.105 to 0.153) | 15.9% (7.5% to 23.1%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.76) |
| `raw_stats` | 262 | 0.75 (0.68 to 0.81) | 0.135 (0.097 to 0.181) | 9.5% (-1.5% to 18.0%) | 0.08 (0.07 to 0.09) | 0.69 (0.62 to 0.75) |
| `raw_xml` | 262 | 0.72 (0.66 to 0.79) | 0.135 (0.097 to 0.183) | 9.3% (-1.4% to 18.8%) | 0.08 (0.07 to 0.10) | 0.67 (0.59 to 0.73) |
| store-wide rate | 779 | 0.50 | 0.152 (0.121 to 0.185) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 779 | 0.67 (0.62 to 0.71) | 0.132 (0.108 to 0.159) | 12.7% (4.6% to 19.1%) | 0.10 (0.08 to 0.11) | 0.51 (0.44 to 0.58) |
| product's own rate | 779 | 0.70 (0.65 to 0.74) | 0.128 (0.105 to 0.155) | 15.3% (7.8% to 21.9%) | 0.08 (0.07 to 0.09) | 0.59 (0.52 to 0.65) |
| product's rate, steadied | 779 | 0.72 (0.68 to 0.76) | 0.128 (0.104 to 0.154) | 15.8% (8.2% to 22.5%) | 0.07 (0.07 to 0.08) | 0.67 (0.63 to 0.71) |
| customer's own rate | 779 | 0.59 (0.55 to 0.64) | 0.150 (0.121 to 0.182) | 0.8% (-4.6% to 5.8%) | 0.11 (0.10 to 0.12) | 0.29 (0.22 to 0.36) |
| regression, ledger only | 779 | 0.72 (0.68 to 0.76) | 0.131 (0.108 to 0.156) | 13.7% (4.6% to 21.4%) | 0.08 (0.07 to 0.09) | 0.69 (0.65 to 0.73) |
| regression, ledger and track record | 779 | 0.73 (0.70 to 0.77) | 0.127 (0.104 to 0.152) | 16.1% (6.7% to 24.5%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.76) |
| true odds (ceiling) | 779 | 0.80 (0.77 to 0.84) | 0.111 (0.091 to 0.134) | 26.4% (16.8% to 35.2%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 779 | 0.67 | 0.68 | +0.00 (-0.02 to +0.01) | +0.01 (-0.01 to +0.03) | 0.10 | 0.13 |
| `product_only` | 779 | 0.72 | 0.71 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.08 | 0.09 |
| `raw` | 779 | 0.67 | 0.68 | +0.00 (-0.02 to +0.02) | +0.04 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 779 | 0.73 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 782 | 0 | 118 | 172 / 255 ms (n=762) | 423 |
| `product_only` | 900 | 782 | 0 | 118 | 173 / 267 ms (n=762) | 873 |
| `raw` | 900 | 781 | 0 | 119 | 225 / 480 ms (n=776) | 3,062 |
| `full` | 900 | 779 | 0 | 121 | 239 / 464 ms (n=774) | 3,663 |
| `raw_stats` | 300 | 262 | 0 | 38 | 226 / 484 ms (n=257) | 3,218 |
| `raw_xml` | 300 | 262 | 0 | 38 | 240 / 503 ms (n=257) | 4,151 |
| `persona` | 300 | 262 | 0 | 38 | 251 / 557 ms (n=259) | 4,035 |

- Requests sent, retries included: 3847. Input tokens in all: 9,157,906.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
