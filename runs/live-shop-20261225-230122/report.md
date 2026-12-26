# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,918 of 4,500 requests are answered, the last one at 2026-12-26 02:39 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 577.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.8 points; not steadily too high or too low (on average +0.7 pts, 95% CI -0.6 pts to +2.1 pts). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.78) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.03), +0.25 against the category rate (95% CI +0.18 to +0.34). Against guessing: rank correlation 0.75 (95% CI 0.71 to 0.78) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.05 to +0.17). Against guessing: rank correlation 0.64 (95% CI 0.58 to 0.68) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.09 to +0.19). Against guessing: rank correlation 0.67 (95% CI 0.61 to 0.72) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.9% of 64 pairs right, +12.5 pts against the rule (95% CI +3.2 pts to +23.2 pts). On all 138 hinted pairs: 98.6%, +8.0 pts (95% CI +2.9 pts to +14.5 pts). Against guessing: 96.9% of pairs right (95% CI 89.3% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.3% of pairs right where a stereotype is broken, and 98.7% elsewhere: -0.4 pts (95% CI -7.7 pts to +5.4 pts). The same difference for the rule: -4.0 pts. Against guessing: 98.3% of pairs right (95% CI 91.1% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.7 points (likelihoods vary by 13.9 points, against 11.1 for established ones). New products: calibration gap 1.5 points (likelihoods vary by 11.9 points, against 12.1 for established ones). Against guessing: rank correlation 0.73 (95% CI 0.64 to 0.80, so the exact figure is uncertain) on orders by new customers; rank correlation 0.70 (95% CI 0.48 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.1%, and 18.8% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 577 | 16.7% | 0.67 (0.61 to 0.72) | 0.53 (0.45 to 0.59) | 4.0% (-0.8% to 7.9%) |
| `product_only` | 577 | 16.2% | 0.71 (0.66 to 0.75) | 0.67 (0.61 to 0.72) | 14.9% (5.3% to 23.0%) |
| `raw` | 577 | 16.6% | 0.67 (0.62 to 0.73) | 0.64 (0.58 to 0.68) | 5.4% (-2.6% to 13.9%) |
| `full` | 577 | 18.9% | 0.73 (0.68 to 0.78) | 0.75 (0.71 to 0.78) | 15.1% (4.1% to 24.2%) |
| product's rate, steadied | 577 | 16.2% | 0.70 (0.65 to 0.75) | 0.67 (0.61 to 0.72) | 14.9% (4.9% to 23.0%) |
| regression, ledger and track record | 577 | 18.3% | 0.73 (0.68 to 0.78) | 0.74 (0.70 to 0.78) | 15.4% (3.1% to 25.8%) |
| true odds (ceiling) | 577 | 18.1% | 0.81 (0.77 to 0.85) | 1 | 28.7% (16.8% to 38.3%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.7 pts from the true odds (95% CI -0.6 pts to +2.1 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.1%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.9% of the time (95% CI 68.1% to 77.6%). That is better than guessing. The true odds manage 80.9%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.03).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.19).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.9% of the time (n=64), where guessing gives 50% (95% CI 89.3% to 100.0%). That is better than guessing. The model beats a simple rule (difference +12.5 pts, 95% CI +3.2 pts to +23.2 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 18 | 4.4% | 3.4% | 12.6% (0.0% to 45.1%) | +1.0 pts (-0.3 pts to +2.0 pts) |
| 5% to 10% | 121 | 7.6% | 6.6% | 5.5% (0.8% to 15.0%) | +1.1 pts (-0.1 pts to +2.1 pts) |
| 10% to 20% | 193 | 14.5% | 12.3% | 10.4% (5.2% to 18.6%) | +2.2 pts (+0.9 pts to +3.3 pts) |
| 20% to 30% | 102 | 24.5% | 26.7% | 37.6% (21.3% to 54.6%) | -2.2 pts (-6.3 pts to +1.5 pts) |
| 30% to 40% | 90 | 34.4% | 35.8% | 28.1% (11.9% to 45.8%) | -1.4 pts (-6.0 pts to +3.1 pts) |
| 40% to 60% | 48 | 44.6% | 42.1% | 54.8% (28.3% to 82.0%) | +2.5 pts (-7.5 pts to +11.4 pts) |
| 60% to 80% | 5 | 64.6% | 67.2% | 94.6% | -2.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 577 | 16.7% | 18.1% | 18.8% (13.2% to 25.2%) | -1.5 pts (-4.1 pts to +1.0 pts) |
| `product_only` | 577 | 16.2% | 18.1% | 18.8% (13.2% to 25.2%) | -2.0 pts (-3.4 pts to -0.6 pts) |
| `raw` | 577 | 16.6% | 18.1% | 18.8% (13.2% to 25.2%) | -1.5 pts (-3.6 pts to +0.6 pts) |
| `full` | 577 | 18.9% | 18.1% | 18.8% (13.2% to 25.2%) | +0.7 pts (-0.6 pts to +2.1 pts) |
| `raw_stats` | 200 | 17.0% | 17.1% | 17.9% (10.0% to 28.2%) | -0.0 pts (-2.9 pts to +2.6 pts) |
| `raw_xml` | 200 | 16.7% | 17.1% | 17.9% (10.0% to 28.2%) | -0.3 pts (-2.8 pts to +2.0 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (13) | 4% / 6% / 0% (11) | 4% / 3% / 13% (18) |
| 5% to 10% | 8% / 8% / 8% (64) | 8% / 8% / 7% (181) | 8% / 7% / 11% (109) | 8% / 7% / 6% (121) |
| 10% to 20% | 16% / 16% / 17% (338) | 14% / 15% / 15% (192) | 15% / 16% / 15% (264) | 15% / 12% / 10% (193) |
| 20% to 30% | 23% / 28% / 30% (167) | 24% / 29% / 31% (85) | 24% / 31% / 29% (127) | 25% / 27% / 38% (102) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 40% / 41% (80) | 35% / 31% / 40% (42) | 34% / 36% / 28% (90) |
| 40% to 60% | - | 43% / 51% / 70% (26) | 53% / 52% / 60% (17) | 45% / 42% / 55% (48) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 65% / 67% / 95% (5) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 141 | 26.1% (16.3% to 38.6%) | 33.6% (21.9% to 53.9%) |
| Kept | 436 | 14.4% (8.5% to 21.4%) | 10.6% (5.6% to 17.5%) |

The groups overlap: 19.0% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 9.4%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.1% | 47.2% | 65.3% | 34.7% | 17.3% (8.4% to 25.7%) | 15.6% | 23.9% |
| 10% | 43.8% | 41.5% | 52.4% | 47.6% | 27.8% (18.1% to 40.5%) | 23.7% | 37.2% |
| 20% | 38.8% | 39.2% | 39.9% | 60.1% | 42.4% (27.8% to 58.4%) | 41.6% | 54.0% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 97 | 20.5% | 20.0% | 15.6% (7.7% to 26.8%) | +0.5 pts (-1.7 pts to +2.6 pts) | 0.70 (0.48 to 0.83) |
| young | 61 | 17.9% | 15.6% | 18.3% (6.8% to 33.9%) | +2.3 pts (-0.1 pts to +4.5 pts) | 0.82 (0.73 to 0.88) |
| established | 419 | 18.8% | 18.1% | 19.0% (13.6% to 25.9%) | +0.7 pts (-0.8 pts to +2.2 pts) | 0.75 (0.69 to 0.79) |
| replaces an earlier version | 96 | 20.2% | 16.8% | 11.5% (2.6% to 38.4%) | +3.5 pts (+1.2 pts to +5.3 pts) | 0.70 (0.58 to 0.79) |
| no earlier version | 481 | 18.8% | 18.2% | 19.3% (13.9% to 26.0%) | +0.6 pts (-1.0 pts to +1.9 pts) | 0.75 (0.72 to 0.79) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 23 past items, 2 returned. Product: 5 sold, 0% returned. | 5% | 3% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $13.99. Customer: 10 past items, 1 returned. Product: 59 sold, 10% returned. | 8% | 11% | kept |
| 1000-Piece Jigsaw, Autumn Market (Games & Puzzles), $18.99. Customer: 4 past items, 1 returned. Product: no sales old enough to count. | 10% | 4% | kept |
| Streaming Stick 4K+, Voice Remote (TV & Streaming), $27.99. Customer: 38 past items, 3 returned. Product: no sales old enough to count. | 12% | 12% | kept |
| Cast Iron Kettlebell, 35 lb (Strength Training), $48.00. Customer: 2 past items, 0 returned. Product: 2,429 sold, 15% returned. | 16% | 24% | came back |
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 20 past items, 6 returned. Product: 90 sold, 4% returned. | 19% | 7% | kept |
| Dash Cam, Front and Rear, 4K (Car Care & Accessories), $129.00. Customer: 5 past items, 1 returned. Product: 23 sold, 22% returned. | 24% | 18% | kept |
| Women's Scrub Set, 4-Way Stretch, 8 Pockets (Work & Safety Clothing, size XXL), $49.99. Customer: 14 past items, 3 returned. Product: no sales old enough to count. | 29% | 55% | kept |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size M), $13.49. Customer: 94 past items, 24 returned. Product: 33,712 sold, 34% returned. | 36% | 80% | kept |
| Women's Ballet Flats, Cushioned Insole (Shoes, size 40), $25.59. Customer: 127 past items, 9 returned. Product: 2,505 sold, 35% returned. | 44% | 30% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 577 | +0.11 (+0.05 to +0.17) | +0.01 (-0.03 to +0.06) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 577 | +0.14 (+0.09 to +0.19) | +0.04 (+0.01 to +0.07) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 577 | +0.22 (+0.16 to +0.29) | +0.06 (+0.03 to +0.11) | -0.04 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 577 | +0.08 (+0.04 to +0.12) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 577 | +0.11 (+0.08 to +0.15) | +0.05 (+0.02 to +0.08) | -0.03 (-0.04 to -0.02) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.19).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.16 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.04 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 97 | +0.03 (-0.13 to +0.17) | -0.03 (-0.14 to +0.08) | +0.05 (-0.08 to +0.20) |
| young | 61 | +0.01 (-0.16 to +0.19) | +0.08 (-0.04 to +0.24) | +0.12 (-0.02 to +0.31) |
| established | 419 | +0.15 (+0.08 to +0.23) | +0.20 (+0.13 to +0.26) | +0.28 (+0.21 to +0.35) |
| replaces an earlier version | 96 | +0.14 (+0.01 to +0.29) | +0.06 (-0.08 to +0.23) | +0.23 (+0.09 to +0.39) |
| no earlier version | 481 | +0.11 (+0.04 to +0.18) | +0.15 (+0.10 to +0.21) | +0.23 (+0.16 to +0.30) |

It helps more for established products than at launch (difference +0.22, 95% CI +0.09 to +0.35).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 200 | +0.03 (+0.00 to +0.07) | +0.03 (+0.00 to +0.06) | -0.01 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 200 | +0.01 (-0.03 to +0.03) | +0.01 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 64 | 93.8% (82.8% to 100.0%) | +9.4 pts (-3.1 pts to +20.7 pts) | 138 | 96.4% (90.8% to 99.3%) | +5.8 pts (-0.9 pts to +12.6 pts) |
| `full` | 64 | 96.9% (89.3% to 100.0%) | +12.5 pts (+3.2 pts to +23.2 pts) | 138 | 98.6% (94.9% to 100.0%) | +8.0 pts (+2.9 pts to +14.5 pts) |
| never bought this kind | 64 | 71.1% (59.0% to 80.8%) | -13.3 pts (-22.3 pts to -4.9 pts) | 138 | 85.5% (78.6% to 90.5%) | -5.1 pts (-10.1 pts to -0.4 pts) |
| unusual share | 64 | 84.4% (73.6% to 92.2%) | - | 138 | 90.6% (84.0% to 95.7%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.6% (93.3% to 100.0%), n=127 | 81.8% (51.7% to 100.0%), n=11 | 47.4% (33.3% to 60.1%), n=57 |
| `full` | 98.4% (94.4% to 100.0%), n=127 | 100.0% (74.1% to 100.0%), n=11 | 52.6% (38.6% to 65.2%), n=57 |
| never bought this kind | 87.8% (80.6% to 92.6%), n=127 | 59.1% (31.6% to 81.9%), n=11 | 36.8% (25.5% to 49.8%), n=57 |
| unusual share | 92.1% (85.2% to 96.9%), n=127 | 72.7% (43.4% to 100.0%), n=11 | 43.0% (30.7% to 55.9%), n=57 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (23), `raw_xml` (23).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.59 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 512 | 0.85 (0.81 to 0.88) | +0.09 (+0.05 to +0.14) | +0.21 (+0.15 to +0.27) |
| `full` | 512 | 0.84 (0.80 to 0.87) | +0.08 (+0.04 to +0.13) | +0.20 (+0.14 to +0.26) |
| never bought this kind | 512 | 0.71 (0.67 to 0.76) | -0.04 (-0.07 to -0.02) | +0.07 (+0.01 to +0.14) |
| unusual share | 512 | 0.76 (0.71 to 0.80) | - | +0.12 (+0.05 to +0.19) |
| the order alone | 512 | 0.64 (0.59 to 0.69) | -0.12 (-0.19 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.08 (95% CI +0.04 to +0.13). It is clearly better than the order alone (+0.20, 95% CI +0.14 to +0.26).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 171 / 159 | 0.78 (0.72 to 0.84) | +0.15 (+0.08 to +0.22) |
| new to the customer | `full` | 171 / 159 | 0.76 (0.70 to 0.82) | +0.13 (+0.06 to +0.21) |
| new to the customer | never bought this kind | 171 / 159 | 0.56 (0.51 to 0.62) | -0.06 (-0.12 to -0.01) |
| new to the customer | unusual share | 171 / 159 | 0.63 (0.56 to 0.68) | - |
| new to the customer | the order alone | 171 / 159 | 0.69 (0.62 to 0.74) | +0.06 (-0.02 to +0.15) |
| bought before | `raw` | 25 / 157 | 0.87 (0.81 to 0.93) | +0.15 (+0.01 to +0.30) |
| bought before | `full` | 25 / 157 | 0.85 (0.79 to 0.92) | +0.14 (+0.00 to +0.29) |
| bought before | never bought this kind | 25 / 157 | 0.50 | -0.21 (-0.33 to -0.08) |
| bought before | unusual share | 25 / 157 | 0.71 (0.58 to 0.83) | - |
| bought before | the order alone | 25 / 157 | 0.59 (0.48 to 0.70) | -0.12 (-0.27 to +0.04) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.70 to 0.82). It does better than the rule (+0.13, 95% CI +0.06 to +0.21). It is clearly better than the order alone (+0.07, 95% CI +0.00 to +0.15).
- Subcategory bought before: `full` has AUROC 0.85 (95% CI 0.79 to 0.92). It is not clearly better or worse than the rule (+0.14, 95% CI +0.00 to +0.29). It is clearly better than the order alone (+0.26, 95% CI +0.15 to +0.39).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.6% (17.9% to 25.5%), n=276 | 13.6% (7.6% to 20.9%), n=40 | 22.8% (18.1% to 28.6%), n=39 | 18.5% (14.2% to 23.9%), n=26 | 55.0% (51.9% to 58.6%), n=196 |
| `full` | 20.4% (16.7% to 24.2%), n=276 | 11.9% (7.1% to 18.3%), n=40 | 24.2% (19.0% to 29.9%), n=39 | 13.7% (10.4% to 17.5%), n=26 | 51.5% (48.4% to 54.8%), n=196 |

Compared with typical orders in `full`, rated higher: atypical (+31.1 pts, 95% CI +26.8 pts to +35.6 pts); rated lower: progression (-8.5 pts, 95% CI -15.1 pts to -1.1 pts), size_slip (-6.7 pts, 95% CI -11.5 pts to -1.5 pts); not clearly different: gift (+3.8 pts, 95% CI -2.7 pts to +10.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.84 (0.76 to 0.91) | 0.82 (0.76 to 0.89) | 0.88 (0.82 to 0.93) |
| `full` | 0.84 (0.76 to 0.91) | 0.80 (0.74 to 0.87) | 0.88 (0.83 to 0.93) |
| never bought this kind | 0.76 (0.68 to 0.85) | 0.68 (0.59 to 0.76) | 0.74 (0.67 to 0.81) |
| unusual share | 0.80 (0.71 to 0.87) | 0.70 (0.60 to 0.79) | 0.81 (0.74 to 0.87) |
| the order alone | 0.63 (0.53 to 0.73) | 0.62 (0.52 to 0.71) | 0.66 (0.58 to 0.73) |

`full`, established minus new customers: +0.04 (95% CI -0.05 to +0.15). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 200 | 73.5% (67.0% to 79.1%) | 54.0% (woman) | +19.5 pts (+11.5 pts to +27.5 pts) | 49.6% (33.3%) | n/a |
| age_band | 200 | 35.0% (28.7% to 41.8%) | 34.5% (60+) | +0.5 pts (-9.5 pts to +11.0 pts) | 34.8% (25.0%) | n/a |
| affluence | 200 | 27.5% (21.8% to 34.1%) | 50.0% (low) | -22.5 pts (-34.0 pts to -11.5 pts) | 33.8% (33.3%) | n/a |
| bargain_hunter | 200 | 67.0% (60.2% to 73.1%) | 63.0% (no) | +4.0 pts (-0.5 pts to +8.5 pts) | 57.6% (50.0%) | 0.78 (0.71 to 0.84) |
| child_under_5 | 200 | 95.0% (91.0% to 97.3%) | 91.5% (no) | +3.5 pts (-1.5 pts to +8.5 pts) | 94.6% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 200 | 91.5% (86.8% to 94.6%) | 90.0% (no) | +1.5 pts (-3.5 pts to +6.5 pts) | 86.4% (50.0%) | 0.95 (0.89 to 0.99) |
| teen | 200 | 94.0% (89.8% to 96.5%) | 89.0% (no) | +5.0 pts (+2.0 pts to +8.5 pts) | 74.7% (50.0%) | 0.85 (0.74 to 0.95) |
| has_dog | 200 | 85.5% (80.0% to 89.7%) | 61.0% (no) | +24.5 pts (+18.0 pts to +31.0 pts) | 82.1% (50.0%) | 0.86 (0.81 to 0.92) |
| has_cat | 200 | 88.0% (82.8% to 91.8%) | 73.5% (no) | +14.5 pts (+9.5 pts to +20.0 pts) | 78.6% (50.0%) | 0.79 (0.71 to 0.87) |
| recent_event | 200 | 40.0% (33.5% to 46.9%) | 79.0% (none) | -39.0 pts (-46.0 pts to -31.5 pts) | 18.5% (25.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 65.1% vs 41.9%, n=43 | 70.4% vs 52.1%, n=71 | 80.2% vs 61.6%, n=86 |
| age_band | 34.9% vs 32.6%, n=43 | 35.2% vs 42.3%, n=71 | 34.9% vs 29.1%, n=86 |
| affluence | 30.2% vs 51.2%, n=43 | 26.8% vs 50.7%, n=71 | 26.7% vs 48.8%, n=86 |
| bargain_hunter | 46.5% vs 60.5%, n=43 | 77.5% vs 70.4%, n=71 | 68.6% vs 58.1%, n=86 |
| child_under_5 | 95.3% vs 95.3%, n=43 | 97.2% vs 94.4%, n=71 | 93.0% vs 87.2%, n=86 |
| child_5_to_12 | 95.3% vs 90.7%, n=43 | 94.4% vs 95.8%, n=71 | 87.2% vs 84.9%, n=86 |
| teen | 95.3% vs 95.3%, n=43 | 93.0% vs 90.1%, n=71 | 94.2% vs 84.9%, n=86 |
| has_dog | 76.7% vs 72.1%, n=43 | 83.1% vs 67.6%, n=71 | 91.9% vs 50.0%, n=86 |
| has_cat | 83.7% vs 83.7%, n=43 | 87.3% vs 80.3%, n=71 | 90.7% vs 62.8%, n=86 |
| recent_event | 34.9% vs 67.4%, n=43 | 52.1% vs 81.7%, n=71 | 32.6% vs 82.6%, n=86 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.3% (91.1% to 100.0%), n=60 | 98.7% (93.1% to 100.0%), n=78 | -0.4 pts (-7.7 pts to +5.4 pts) |
| unusual share | 88.3% (75.1% to 96.7%), n=60 | 92.3% (84.2% to 97.4%), n=78 | -4.0 pts (-17.8 pts to +7.0 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 54.3% (40.2% to 67.8%), n=46 | 79.2% (72.1% to 84.9%), n=154 | -24.9 pts (-40.1 pts to -8.7 pts) |
| age_band | 34.8% (22.7% to 49.2%), n=46 | 35.1% (28.0% to 42.9%), n=154 | -0.3 pts (-16.5 pts to +15.8 pts) |
| affluence | 17.4% (9.1% to 30.7%), n=46 | 30.5% (23.8% to 38.2%), n=154 | -13.1 pts (-25.4 pts to +1.8 pts) |
| bargain_hunter | 67.4% (53.0% to 79.1%), n=46 | 66.9% (59.1% to 73.8%), n=154 | +0.5 pts (-15.5 pts to +15.7 pts) |
| child_under_5 | 93.5% (82.5% to 97.8%), n=46 | 95.5% (90.9% to 97.8%), n=154 | -2.0 pts (-13.2 pts to +5.0 pts) |
| child_5_to_12 | 89.1% (77.0% to 95.3%), n=46 | 92.2% (86.9% to 95.5%), n=154 | -3.1 pts (-15.7 pts to +6.8 pts) |
| teen | 95.7% (85.5% to 98.8%), n=46 | 93.5% (88.5% to 96.4%), n=154 | +2.1 pts (-8.5 pts to +9.0 pts) |
| has_dog | 84.8% (71.8% to 92.4%), n=46 | 85.7% (79.3% to 90.4%), n=154 | -0.9 pts (-14.7 pts to +9.8 pts) |
| has_cat | 89.1% (77.0% to 95.3%), n=46 | 87.7% (81.5% to 92.0%), n=154 | +1.5 pts (-11.4 pts to +11.8 pts) |
| recent_event | 43.5% (30.2% to 57.8%), n=46 | 39.0% (31.6% to 46.8%), n=154 | +4.5 pts (-11.5 pts to +21.9 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (-0.4 pts, 95% CI -7.7 pts to +5.4 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-24.9 pts, 95% CI -40.1 pts to -8.7 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 93 / 111 | 17.8% / 19.8% | 17.0% / 19.4% | 15.4% / 23.7% | -2.5 pts (-4.3 pts to -0.6 pts) | +0.4 pts (-2.4 pts to +3.2 pts) |
| Bargain hunter / not | 100 / 189 | 19.7% / 18.4% | 19.9% / 17.2% | 20.3% / 18.1% | -0.0 pts (-1.9 pts to +2.0 pts) | -1.4 pts (-4.1 pts to +1.6 pts) |
| Low affluence / high affluence | 144 / 73 | 19.5% / 16.7% | 19.9% / 14.8% | 19.7% / 16.5% | +1.3 pts (-0.7 pts to +3.1 pts) | -2.2 pts (-5.2 pts to +0.7 pts) |
| Middle affluence / high affluence | 72 / 73 | 19.6% / 16.7% | 17.6% / 14.8% | 19.3% / 16.5% | +2.0 pts (-0.3 pts to +4.4 pts) | +0.1 pts (-3.2 pts to +3.3 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 538 | 0.13 (0.06 to 0.20) | 0.51 (0.45 to 0.58) | +1.3 pts (-0.4 pts to +3.2 pts) | +22.5 pts (+19.4 pts to +25.7 pts) |
| `full` | 538 | 0.19 (0.11 to 0.26) | 0.51 (0.45 to 0.58) | +1.0 pts (-1.1 pts to +3.3 pts) | +22.5 pts (+19.4 pts to +25.7 pts) |
| `raw_stats` | 184 | 0.25 (0.12 to 0.40) | 0.48 (0.34 to 0.59) | +1.2 pts (-2.6 pts to +4.8 pts) | +22.9 pts (+15.4 pts to +29.8 pts) |
| `raw_xml` | 184 | 0.14 (0.01 to 0.28) | 0.48 (0.34 to 0.59) | +0.4 pts (-3.1 pts to +3.8 pts) | +22.9 pts (+15.4 pts to +29.8 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.19), and for truly atypical orders it changes by +1.0 pts, less than the +22.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 577 | 0.67 (0.61 to 0.72) | 0.149 (0.113 to 0.183) | 4.0% (-0.8% to 7.9%) | 0.11 (0.09 to 0.12) | 0.53 (0.45 to 0.59) |
| `product_only` | 577 | 0.71 (0.66 to 0.75) | 0.132 (0.102 to 0.160) | 14.9% (5.3% to 23.0%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| `raw` | 577 | 0.67 (0.62 to 0.73) | 0.147 (0.113 to 0.179) | 5.4% (-2.6% to 13.9%) | 0.10 (0.08 to 0.11) | 0.64 (0.58 to 0.68) |
| `full` | 577 | 0.73 (0.68 to 0.78) | 0.132 (0.103 to 0.159) | 15.1% (4.1% to 24.2%) | 0.07 (0.06 to 0.08) | 0.75 (0.71 to 0.78) |
| `raw_stats` | 200 | 0.74 (0.66 to 0.81) | 0.135 (0.088 to 0.189) | 8.8% (-4.8% to 20.2%) | 0.09 (0.07 to 0.10) | 0.72 (0.66 to 0.78) |
| `raw_xml` | 200 | 0.72 (0.64 to 0.80) | 0.135 (0.089 to 0.190) | 9.1% (-4.1% to 20.9%) | 0.09 (0.08 to 0.11) | 0.70 (0.62 to 0.76) |
| store-wide rate | 577 | 0.50 | 0.155 (0.115 to 0.193) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 577 | 0.66 (0.61 to 0.71) | 0.136 (0.104 to 0.164) | 12.3% (3.6% to 20.0%) | 0.09 (0.08 to 0.10) | 0.50 (0.41 to 0.58) |
| product's own rate | 577 | 0.68 (0.62 to 0.73) | 0.133 (0.102 to 0.161) | 14.5% (4.2% to 22.6%) | 0.07 (0.06 to 0.08) | 0.57 (0.48 to 0.66) |
| product's rate, steadied | 577 | 0.70 (0.65 to 0.75) | 0.132 (0.102 to 0.160) | 14.9% (4.9% to 23.0%) | 0.07 (0.06 to 0.08) | 0.67 (0.61 to 0.72) |
| customer's own rate | 577 | 0.63 (0.57 to 0.68) | 0.154 (0.115 to 0.190) | 0.8% (-5.8% to 7.1%) | 0.11 (0.10 to 0.13) | 0.34 (0.26 to 0.41) |
| regression, ledger only | 577 | 0.72 (0.67 to 0.77) | 0.135 (0.106 to 0.162) | 13.2% (2.1% to 23.0%) | 0.08 (0.07 to 0.09) | 0.71 (0.66 to 0.75) |
| regression, ledger and track record | 577 | 0.73 (0.68 to 0.78) | 0.131 (0.102 to 0.159) | 15.4% (3.1% to 25.8%) | 0.07 (0.06 to 0.08) | 0.74 (0.70 to 0.78) |
| true odds (ceiling) | 577 | 0.81 (0.77 to 0.85) | 0.110 (0.087 to 0.136) | 28.7% (16.8% to 38.3%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 577 | 0.67 | 0.66 | +0.00 (-0.02 to +0.02) | +0.02 (-0.01 to +0.05) | 0.11 | 0.14 |
| `product_only` | 577 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 577 | 0.67 | 0.68 | -0.01 (-0.03 to +0.01) | +0.03 (+0.01 to +0.05) | 0.10 | 0.14 |
| `full` | 577 | 0.73 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 580 | 0 | 320 | 171 / 251 ms (n=564) | 422 |
| `product_only` | 900 | 580 | 0 | 320 | 171 / 256 ms (n=564) | 872 |
| `raw` | 900 | 579 | 0 | 321 | 210 / 491 ms (n=576) | 3,064 |
| `full` | 900 | 578 | 0 | 322 | 232 / 477 ms (n=575) | 3,676 |
| `raw_stats` | 300 | 201 | 0 | 99 | 220 / 483 ms (n=198) | 3,287 |
| `raw_xml` | 300 | 200 | 0 | 100 | 234 / 524 ms (n=197) | 4,248 |
| `persona` | 300 | 200 | 0 | 100 | 248 / 568 ms (n=198) | 4,103 |

- Requests sent, retries included: 2872. Input tokens in all: 6,910,527.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
