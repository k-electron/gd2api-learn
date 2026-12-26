# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,406 of 4,500 requests are answered, the last one at 2026-12-26 01:59 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 469.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.8 points; not steadily too high or too low (on average +1.0 pts, 95% CI -0.4 pts to +2.4 pts). Against guessing: rank correlation 0.74 (95% CI 0.69 to 0.78) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.04), +0.28 against the category rate (95% CI +0.19 to +0.36). Against guessing: rank correlation 0.74 (95% CI 0.69 to 0.78) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.05 to +0.19). Against guessing: rank correlation 0.63 (95% CI 0.57 to 0.69) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.09 to +0.20). Against guessing: rank correlation 0.66 (95% CI 0.60 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 98.1% of 54 pairs right, +16.7 pts against the rule (95% CI +7.1 pts to +28.6 pts). On all 118 hinted pairs: 99.2%, +10.2 pts (95% CI +4.2 pts to +17.5 pts). Against guessing: 98.1% of pairs right (95% CI 90.2% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.6% elsewhere: +1.4 pts (95% CI -5.9 pts to +7.8 pts). The same difference for the rule: -5.6 pts. Against guessing: 100.0% of pairs right (95% CI 92.7% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 12.5 points, against 11.2 for established ones). New products: calibration gap 1.5 points (likelihoods vary by 12.2 points, against 11.6 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.59 to 0.80, so the exact figure is uncertain) on orders by new customers; rank correlation 0.71 (95% CI 0.47 to 0.84, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.8%, and 18.0% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 469 | 16.6% | 0.67 (0.60 to 0.72) | 0.52 (0.43 to 0.61) | 2.8% (-2.2% to 6.8%) |
| `product_only` | 469 | 16.1% | 0.69 (0.63 to 0.74) | 0.66 (0.60 to 0.71) | 11.7% (2.4% to 20.3%) |
| `raw` | 469 | 16.5% | 0.67 (0.61 to 0.73) | 0.63 (0.57 to 0.69) | 3.5% (-5.2% to 11.2%) |
| `full` | 469 | 18.8% | 0.72 (0.67 to 0.78) | 0.74 (0.69 to 0.78) | 12.0% (0.4% to 21.1%) |
| product's rate, steadied | 469 | 16.2% | 0.69 (0.63 to 0.74) | 0.65 (0.59 to 0.71) | 11.9% (1.5% to 21.2%) |
| regression, ledger and track record | 469 | 18.1% | 0.72 (0.67 to 0.77) | 0.73 (0.68 to 0.77) | 12.3% (-0.4% to 22.7%) |
| true odds (ceiling) | 469 | 17.8% | 0.81 (0.76 to 0.85) | 1 | 25.8% (13.5% to 35.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +1.0 pts from the true odds (95% CI -0.4 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 12.0%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.4% of the time (95% CI 66.8% to 77.5%). That is better than guessing. The true odds manage 81.0%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.19).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 98.1% of the time (n=54), where guessing gives 50% (95% CI 90.2% to 100.0%). That is better than guessing. The model beats a simple rule (difference +16.7 pts, 95% CI +7.1 pts to +28.6 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 15 | 4.4% | 3.2% | 13.5% (0.0% to 48.2%) | +1.2 pts (-0.3 pts to +2.1 pts) |
| 5% to 10% | 101 | 7.6% | 6.4% | 2.7% (0.1% to 12.2%) | +1.3 pts (-0.1 pts to +2.4 pts) |
| 10% to 20% | 155 | 14.8% | 12.8% | 11.4% (4.4% to 21.2%) | +2.1 pts (+0.5 pts to +3.5 pts) |
| 20% to 30% | 86 | 24.6% | 27.2% | 38.9% (20.6% to 57.7%) | -2.5 pts (-5.9 pts to +0.6 pts) |
| 30% to 40% | 75 | 34.4% | 34.7% | 30.5% (15.1% to 49.1%) | -0.2 pts (-5.5 pts to +4.9 pts) |
| 40% to 60% | 34 | 44.6% | 38.6% | 41.5% (14.2% to 77.0%) | +6.0 pts (-7.3 pts to +16.9 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 469 | 16.6% | 17.8% | 18.0% (12.7% to 24.6%) | -1.2 pts (-3.4 pts to +1.0 pts) |
| `product_only` | 469 | 16.1% | 17.8% | 18.0% (12.7% to 24.6%) | -1.6 pts (-3.1 pts to -0.3 pts) |
| `raw` | 469 | 16.5% | 17.8% | 18.0% (12.7% to 24.6%) | -1.3 pts (-3.6 pts to +0.6 pts) |
| `full` | 469 | 18.8% | 17.8% | 18.0% (12.7% to 24.6%) | +1.0 pts (-0.4 pts to +2.4 pts) |
| `raw_stats` | 174 | 16.9% | 16.1% | 15.6% (8.2% to 25.7%) | +0.9 pts (-1.8 pts to +3.5 pts) |
| `raw_xml` | 174 | 16.6% | 16.1% | 15.6% (8.2% to 25.7%) | +0.6 pts (-1.7 pts to +2.9 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 2% (12) | 4% / 6% / 0% (10) | 4% / 3% / 14% (15) |
| 5% to 10% | 8% / 8% / 10% (51) | 8% / 8% / 7% (151) | 8% / 7% / 10% (88) | 8% / 6% / 3% (101) |
| 10% to 20% | 16% / 16% / 16% (285) | 14% / 16% / 16% (151) | 15% / 17% / 17% (224) | 15% / 13% / 11% (155) |
| 20% to 30% | 23% / 27% / 28% (128) | 24% / 27% / 29% (71) | 23% / 28% / 25% (96) | 25% / 27% / 39% (86) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 39% / 42% (70) | 35% / 31% / 39% (35) | 34% / 35% / 30% (75) |
| 40% to 60% | - | 43% / 46% / 42% (14) | 50% / 47% / 47% (12) | 45% / 39% / 41% (34) |
| 60% to 80% | - | - | 62% / 22% / 1% (4) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 113 | 26.1% (17.8% to 36.7%) | 31.8% (21.9% to 45.7%) |
| Kept | 356 | 14.4% (8.5% to 22.9%) | 11.0% (5.7% to 19.1%) |

The groups overlap: 20.4% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.6%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 45.5% | 39.7% | 44.3% | 55.7% | 12.3% (4.7% to 23.6%) | 14.6% | 20.1% |
| 10% | 42.0% | 37.6% | 45.5% | 54.5% | 25.3% (13.1% to 40.1%) | 21.7% | 35.0% |
| 20% | 37.7% | 36.4% | 35.0% | 65.0% | 38.9% (22.6% to 56.6%) | 37.3% | 50.5% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 84 | 20.3% | 20.0% | 16.1% (7.5% to 29.1%) | +0.2 pts (-2.3 pts to +2.8 pts) | 0.71 (0.47 to 0.84) |
| young | 49 | 16.3% | 14.3% | 19.0% (5.7% to 37.5%) | +2.0 pts (-0.4 pts to +4.2 pts) | 0.81 (0.68 to 0.89) |
| established | 336 | 18.8% | 17.7% | 18.1% (11.9% to 25.1%) | +1.0 pts (-0.5 pts to +2.5 pts) | 0.74 (0.68 to 0.78) |
| replaces an earlier version | 67 | 21.6% | 19.5% | 17.2% (4.4% to 48.5%) | +2.1 pts (-1.1 pts to +4.7 pts) | 0.72 (0.55 to 0.82) |
| no earlier version | 402 | 18.7% | 17.7% | 18.0% (12.0% to 24.9%) | +1.0 pts (-0.6 pts to +2.4 pts) | 0.74 (0.70 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Lick Mat and Slow Feeder Set (Dogs), $16.99. Customer: 61 past items, 3 returned. Product: 6 sold, 17% returned. | 5% | 2% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $13.99. Customer: 10 past items, 1 returned. Product: 59 sold, 10% returned. | 8% | 11% | kept |
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $24.99. Customer: 7 past items, 1 returned. Product: 7,447 sold, 9% returned. | 10% | 46% | kept |
| 3D Wooden Mechanical Clock Kit (Games & Puzzles, as a gift), $46.00. Customer: 10 past items, 1 returned. Product: 7,229 sold, 9% returned. | 12% | 6% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $62.99. Customer: 676 past items, 62 returned. Product: 22 sold, 18% returned. | 16% | 8% | kept |
| Folding High Chair, 5 Recline Positions (Feeding), $112.00. Customer: 9 past items, 3 returned. Product: 188 sold, 9% returned. | 19% | 9% | kept |
| Kids' School Polo Shirts, 3-Pack (Kids' Clothing, size 10Y), $27.99. Customer: 1 past item, 0 returned. Product: 4,965 sold, 26% returned. | 24% | 74% | kept |
| Self-Cleaning Litter Box with App, V2 (Cats), $426.55. Customer: 4 past items, 0 returned. Product: 2 sold, 0% returned. | 28% | 30% | kept |
| Carbon Fiber Pickleball Paddle (Team Sports), $149.00. Customer: 10 past items, 4 returned. Product: 376 sold, 18% returned. | 35% | 24% | kept |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size XS), $13.49. Customer: 6 past items, 3 returned. Product: 32,177 sold, 34% returned. | 44% | 60% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 469 | +0.11 (+0.05 to +0.19) | +0.01 (-0.04 to +0.06) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 469 | +0.14 (+0.09 to +0.20) | +0.03 (-0.01 to +0.07) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 469 | +0.22 (+0.15 to +0.29) | +0.06 (+0.01 to +0.11) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 469 | +0.08 (+0.03 to +0.13) | +0.03 (+0.00 to +0.07) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 469 | +0.11 (+0.06 to +0.15) | +0.05 (+0.01 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.19).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.09 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.15 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.03 to +0.13).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.06 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 84 | +0.05 (-0.09 to +0.20) | +0.00 (-0.14 to +0.11) | +0.07 (-0.08 to +0.23) |
| young | 49 | -0.02 (-0.27 to +0.23) | +0.11 (-0.03 to +0.32) | +0.13 (-0.06 to +0.37) |
| established | 336 | +0.16 (+0.08 to +0.25) | +0.20 (+0.13 to +0.27) | +0.28 (+0.20 to +0.37) |
| replaces an earlier version | 67 | +0.14 (-0.02 to +0.33) | +0.05 (-0.11 to +0.24) | +0.27 (+0.11 to +0.44) |
| no earlier version | 402 | +0.12 (+0.04 to +0.21) | +0.16 (+0.10 to +0.21) | +0.22 (+0.15 to +0.30) |

It helps more for established products than at launch (difference +0.20, 95% CI +0.06 to +0.33).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 174 | +0.03 (+0.00 to +0.07) | +0.03 (+0.00 to +0.07) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 174 | +0.01 (-0.03 to +0.04) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 54 | 94.4% (81.7% to 100.0%) | +13.0 pts (-1.5 pts to +25.6 pts) | 118 | 97.5% (90.8% to 100.0%) | +8.5 pts (+0.8 pts to +16.0 pts) |
| `full` | 54 | 98.1% (90.2% to 100.0%) | +16.7 pts (+7.1 pts to +28.6 pts) | 118 | 99.2% (95.4% to 100.0%) | +10.2 pts (+4.2 pts to +17.5 pts) |
| never bought this kind | 54 | 68.5% (55.3% to 79.3%) | -13.0 pts (-22.7 pts to -3.7 pts) | 118 | 84.3% (76.4% to 89.9%) | -4.7 pts (-10.3 pts to +0.6 pts) |
| unusual share | 54 | 81.5% (69.2% to 90.7%) | - | 118 | 89.0% (81.5% to 94.9%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 99.1% (95.0% to 100.0%), n=109 | 77.8%, n=9 | 54.8% (39.9% to 71.4%), n=42 |
| `full` | 99.1% (95.0% to 100.0%), n=109 | 100.0%, n=9 | 52.4% (35.7% to 71.4%), n=42 |
| never bought this kind | 87.2% (78.9% to 92.5%), n=109 | 50.0%, n=9 | 38.1% (25.0% to 53.2%), n=42 |
| unusual share | 90.8% (82.9% to 96.3%), n=109 | 66.7%, n=9 | 45.2% (31.2% to 60.1%), n=42 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (20), `raw_xml` (20).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.59 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 424 | 0.86 (0.83 to 0.90) | +0.10 (+0.05 to +0.15) | +0.22 (+0.16 to +0.28) |
| `full` | 424 | 0.85 (0.82 to 0.89) | +0.09 (+0.04 to +0.14) | +0.21 (+0.15 to +0.27) |
| never bought this kind | 424 | 0.72 (0.67 to 0.77) | -0.05 (-0.08 to -0.02) | +0.08 (+0.00 to +0.15) |
| unusual share | 424 | 0.77 (0.71 to 0.82) | - | +0.12 (+0.04 to +0.20) |
| the order alone | 424 | 0.64 (0.59 to 0.69) | -0.12 (-0.20 to -0.04) | - |

Overall, `full` does better than the rule: AUROC differs by +0.09 (95% CI +0.04 to +0.14). It is clearly better than the order alone (+0.21, 95% CI +0.15 to +0.27).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 140 / 133 | 0.80 (0.74 to 0.85) | +0.15 (+0.08 to +0.22) |
| new to the customer | `full` | 140 / 133 | 0.79 (0.72 to 0.84) | +0.13 (+0.06 to +0.20) |
| new to the customer | never bought this kind | 140 / 133 | 0.59 (0.53 to 0.64) | -0.07 (-0.13 to +0.00) |
| new to the customer | unusual share | 140 / 133 | 0.65 (0.59 to 0.71) | - |
| new to the customer | the order alone | 140 / 133 | 0.68 (0.60 to 0.75) | +0.03 (-0.08 to +0.12) |
| bought before | `raw` | 21 / 130 | 0.88 (0.81 to 0.94) | +0.18 (+0.00 to +0.35) |
| bought before | `full` | 21 / 130 | 0.87 (0.80 to 0.93) | +0.17 (+0.00 to +0.35) |
| bought before | never bought this kind | 21 / 130 | 0.50 | -0.20 (-0.35 to -0.04) |
| bought before | unusual share | 21 / 130 | 0.70 (0.54 to 0.85) | - |
| bought before | the order alone | 21 / 130 | 0.64 (0.53 to 0.75) | -0.05 (-0.22 to +0.12) |

- Subcategory new to the customer: `full` has AUROC 0.79 (95% CI 0.72 to 0.84). It does better than the rule (+0.13, 95% CI +0.06 to +0.20). It is clearly better than the order alone (+0.11, 95% CI +0.03 to +0.19).
- Subcategory bought before: `full` has AUROC 0.87 (95% CI 0.80 to 0.93). It is not clearly better or worse than the rule (+0.17, 95% CI +0.00 to +0.35). It is clearly better than the order alone (+0.22, 95% CI +0.10 to +0.36).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.1% (17.2% to 25.1%), n=228 | 11.1% (7.4% to 16.4%), n=35 | 26.4% (20.0% to 34.0%), n=24 | 17.7% (13.0% to 23.4%), n=21 | 56.3% (52.7% to 60.3%), n=161 |
| `full` | 19.9% (16.3% to 24.0%), n=228 | 9.8% (6.5% to 14.2%), n=35 | 26.6% (20.2% to 33.3%), n=24 | 13.5% (9.9% to 17.6%), n=21 | 52.4% (49.2% to 56.0%), n=161 |

Compared with typical orders in `full`, rated higher: atypical (+32.5 pts, 95% CI +28.1 pts to +36.8 pts); rated lower: progression (-10.1 pts, 95% CI -15.4 pts to -3.6 pts), size_slip (-6.4 pts, 95% CI -11.8 pts to -1.0 pts); not clearly different: gift (+6.6 pts, 95% CI -1.0 pts to +14.4 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.84 (0.73 to 0.92) | 0.86 (0.80 to 0.91) | 0.89 (0.83 to 0.94) |
| `full` | 0.83 (0.72 to 0.91) | 0.84 (0.77 to 0.90) | 0.89 (0.84 to 0.94) |
| never bought this kind | 0.75 (0.66 to 0.84) | 0.71 (0.61 to 0.80) | 0.74 (0.66 to 0.81) |
| unusual share | 0.78 (0.68 to 0.86) | 0.72 (0.63 to 0.81) | 0.82 (0.75 to 0.89) |
| the order alone | 0.63 (0.53 to 0.74) | 0.62 (0.52 to 0.72) | 0.67 (0.60 to 0.75) |

`full`, established minus new customers: +0.07 (95% CI -0.03 to +0.18). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 173 | 71.7% (64.5% to 77.9%) | 50.9% (woman) | +20.8 pts (+12.1 pts to +30.1 pts) | 49.0% (33.3%) | n/a |
| age_band | 173 | 35.3% (28.5% to 42.6%) | 35.8% (60+) | -0.6 pts (-12.1 pts to +10.4 pts) | 35.8% (25.0%) | n/a |
| affluence | 173 | 26.0% (20.0% to 33.0%) | 49.1% (low) | -23.1 pts (-34.7 pts to -11.5 pts) | 33.3% (33.3%) | n/a |
| bargain_hunter | 173 | 66.5% (59.1% to 73.1%) | 63.6% (no) | +2.9 pts (-1.7 pts to +8.1 pts) | 56.7% (50.0%) | 0.75 (0.68 to 0.82) |
| child_under_5 | 173 | 95.4% (91.1% to 97.6%) | 91.3% (no) | +4.0 pts (-1.2 pts to +9.2 pts) | 94.5% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 173 | 91.9% (86.9% to 95.1%) | 89.6% (no) | +2.3 pts (-3.5 pts to +8.1 pts) | 88.1% (50.0%) | 0.94 (0.88 to 0.99) |
| teen | 173 | 93.1% (88.3% to 96.0%) | 87.9% (no) | +5.2 pts (+1.7 pts to +9.2 pts) | 73.5% (50.0%) | 0.83 (0.71 to 0.93) |
| has_dog | 173 | 85.0% (78.9% to 89.5%) | 63.0% (no) | +22.0 pts (+15.0 pts to +28.3 pts) | 80.7% (50.0%) | 0.84 (0.77 to 0.90) |
| has_cat | 173 | 90.2% (84.8% to 93.8%) | 76.3% (no) | +13.9 pts (+8.7 pts to +19.1 pts) | 80.9% (50.0%) | 0.82 (0.73 to 0.90) |
| recent_event | 173 | 40.5% (33.4% to 47.9%) | 78.6% (none) | -38.2 pts (-45.7 pts to -30.1 pts) | 18.9% (25.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 63.4% vs 41.5%, n=41 | 67.7% vs 48.4%, n=62 | 80.0% vs 58.6%, n=70 |
| age_band | 36.6% vs 34.1%, n=41 | 33.9% vs 43.5%, n=62 | 35.7% vs 30.0%, n=70 |
| affluence | 29.3% vs 53.7%, n=41 | 27.4% vs 45.2%, n=62 | 22.9% vs 50.0%, n=70 |
| bargain_hunter | 43.9% vs 61.0%, n=41 | 79.0% vs 71.0%, n=62 | 68.6% vs 58.6%, n=70 |
| child_under_5 | 95.1% vs 95.1%, n=41 | 96.8% vs 93.5%, n=62 | 94.3% vs 87.1%, n=70 |
| child_5_to_12 | 95.1% vs 90.2%, n=41 | 95.2% vs 95.2%, n=62 | 87.1% vs 84.3%, n=70 |
| teen | 95.1% vs 95.1%, n=41 | 91.9% vs 90.3%, n=62 | 92.9% vs 81.4%, n=70 |
| has_dog | 78.0% vs 73.2%, n=41 | 83.9% vs 71.0%, n=62 | 90.0% vs 50.0%, n=70 |
| has_cat | 82.9% vs 82.9%, n=41 | 90.3% vs 82.3%, n=62 | 94.3% vs 67.1%, n=70 |
| recent_event | 34.1% vs 68.3%, n=41 | 51.6% vs 80.6%, n=62 | 34.3% vs 82.9%, n=70 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (92.7% to 100.0%), n=49 | 98.6% (92.2% to 100.0%), n=69 | +1.4 pts (-5.9 pts to +7.8 pts) |
| unusual share | 85.7% (70.3% to 95.9%), n=49 | 91.3% (82.3% to 97.1%), n=69 | -5.6 pts (-21.7 pts to +7.8 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 50.0% (34.8% to 65.2%), n=38 | 77.8% (70.1% to 84.0%), n=135 | -27.8 pts (-45.7 pts to -10.8 pts) |
| age_band | 34.2% (21.2% to 50.1%), n=38 | 35.6% (28.0% to 43.9%), n=135 | -1.3 pts (-18.6 pts to +16.3 pts) |
| affluence | 10.5% (4.2% to 24.1%), n=38 | 30.4% (23.2% to 38.6%), n=135 | -19.8 pts (-32.0 pts to -4.5 pts) |
| bargain_hunter | 68.4% (52.5% to 80.9%), n=38 | 65.9% (57.6% to 73.4%), n=135 | +2.5 pts (-15.0 pts to +18.8 pts) |
| child_under_5 | 97.4% (86.5% to 99.5%), n=38 | 94.8% (89.7% to 97.5%), n=135 | +2.6 pts (-8.6 pts to +8.2 pts) |
| child_5_to_12 | 92.1% (79.2% to 97.3%), n=38 | 91.9% (86.0% to 95.4%), n=135 | +0.3 pts (-13.1 pts to +9.4 pts) |
| teen | 94.7% (82.7% to 98.5%), n=38 | 92.6% (86.9% to 95.9%), n=135 | +2.1 pts (-10.3 pts to +9.7 pts) |
| has_dog | 89.5% (75.9% to 95.8%), n=38 | 83.7% (76.6% to 89.0%), n=135 | +5.8 pts (-8.8 pts to +16.4 pts) |
| has_cat | 92.1% (79.2% to 97.3%), n=38 | 89.6% (83.3% to 93.7%), n=135 | +2.5 pts (-11.1 pts to +11.7 pts) |
| recent_event | 47.4% (32.5% to 62.7%), n=38 | 38.5% (30.7% to 46.9%), n=135 | +8.8 pts (-9.2 pts to +26.5 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+1.4 pts, 95% CI -5.9 pts to +7.8 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-27.8 pts, 95% CI -45.7 pts to -10.8 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 89 / 102 | 18.9% / 19.8% | 18.0% / 19.3% | 17.1% / 22.3% | -2.7 pts (-4.8 pts to -0.5 pts) | +0.5 pts (-2.9 pts to +3.5 pts) |
| Bargain hunter / not | 93 / 177 | 18.2% / 19.1% | 18.7% / 17.3% | 18.8% / 17.6% | -0.1 pts (-2.2 pts to +2.3 pts) | -2.2 pts (-5.2 pts to +0.8 pts) |
| Low affluence / high affluence | 134 / 67 | 20.3% / 14.9% | 20.4% / 13.2% | 20.8% / 13.7% | +1.7 pts (-0.6 pts to +3.8 pts) | -1.8 pts (-4.8 pts to +1.5 pts) |
| Middle affluence / high affluence | 69 / 67 | 19.5% / 14.9% | 16.9% / 13.2% | 16.5% / 13.7% | +2.4 pts (-0.4 pts to +5.1 pts) | +1.0 pts (-2.6 pts to +4.3 pts) |

Clear differences: buys a lot against buys little, average miss (-2.7 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 445 | 0.13 (0.06 to 0.22) | 0.52 (0.45 to 0.59) | +1.4 pts (-0.4 pts to +3.2 pts) | +22.0 pts (+18.4 pts to +25.4 pts) |
| `full` | 445 | 0.19 (0.11 to 0.27) | 0.52 (0.45 to 0.59) | +1.0 pts (-1.5 pts to +3.3 pts) | +22.0 pts (+18.4 pts to +25.4 pts) |
| `raw_stats` | 162 | 0.23 (0.10 to 0.38) | 0.45 (0.32 to 0.58) | +0.9 pts (-2.7 pts to +4.7 pts) | +21.0 pts (+13.9 pts to +28.1 pts) |
| `raw_xml` | 162 | 0.11 (-0.01 to 0.25) | 0.45 (0.32 to 0.58) | +0.0 pts (-3.6 pts to +3.5 pts) | +21.0 pts (+13.9 pts to +28.1 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.19), and for truly atypical orders it changes by +1.0 pts, less than the +22.0 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 469 | 0.67 (0.60 to 0.72) | 0.145 (0.111 to 0.183) | 2.8% (-2.2% to 6.8%) | 0.10 (0.09 to 0.12) | 0.52 (0.43 to 0.61) |
| `product_only` | 469 | 0.69 (0.63 to 0.74) | 0.132 (0.099 to 0.166) | 11.7% (2.4% to 20.3%) | 0.07 (0.06 to 0.08) | 0.66 (0.60 to 0.71) |
| `raw` | 469 | 0.67 (0.61 to 0.73) | 0.144 (0.108 to 0.182) | 3.5% (-5.2% to 11.2%) | 0.09 (0.08 to 0.11) | 0.63 (0.57 to 0.69) |
| `full` | 469 | 0.72 (0.67 to 0.78) | 0.131 (0.101 to 0.164) | 12.0% (0.4% to 21.1%) | 0.07 (0.06 to 0.08) | 0.74 (0.69 to 0.78) |
| `raw_stats` | 174 | 0.74 (0.64 to 0.82) | 0.127 (0.081 to 0.181) | 3.5% (-11.7% to 15.4%) | 0.08 (0.07 to 0.10) | 0.72 (0.64 to 0.77) |
| `raw_xml` | 174 | 0.72 (0.63 to 0.81) | 0.125 (0.080 to 0.178) | 5.1% (-9.3% to 17.8%) | 0.08 (0.07 to 0.10) | 0.69 (0.60 to 0.75) |
| store-wide rate | 469 | 0.50 | 0.149 (0.111 to 0.189) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 469 | 0.64 (0.58 to 0.69) | 0.136 (0.104 to 0.171) | 8.7% (-2.5% to 17.0%) | 0.09 (0.08 to 0.10) | 0.46 (0.37 to 0.56) |
| product's own rate | 469 | 0.66 (0.60 to 0.72) | 0.132 (0.099 to 0.167) | 11.5% (1.1% to 21.0%) | 0.07 (0.06 to 0.08) | 0.55 (0.45 to 0.64) |
| product's rate, steadied | 469 | 0.69 (0.63 to 0.74) | 0.131 (0.099 to 0.166) | 11.9% (1.5% to 21.2%) | 0.07 (0.06 to 0.08) | 0.65 (0.59 to 0.71) |
| customer's own rate | 469 | 0.65 (0.59 to 0.70) | 0.146 (0.108 to 0.188) | 1.7% (-5.4% to 8.6%) | 0.11 (0.09 to 0.13) | 0.33 (0.24 to 0.41) |
| regression, ledger only | 469 | 0.72 (0.67 to 0.77) | 0.133 (0.103 to 0.167) | 10.9% (-1.6% to 20.5%) | 0.08 (0.07 to 0.09) | 0.69 (0.63 to 0.74) |
| regression, ledger and track record | 469 | 0.72 (0.67 to 0.77) | 0.131 (0.100 to 0.165) | 12.3% (-0.4% to 22.7%) | 0.07 (0.06 to 0.08) | 0.73 (0.68 to 0.77) |
| true odds (ceiling) | 469 | 0.81 (0.76 to 0.85) | 0.111 (0.083 to 0.140) | 25.8% (13.5% to 35.7%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 469 | 0.67 | 0.66 | +0.01 (-0.01 to +0.02) | +0.02 (-0.01 to +0.05) | 0.10 | 0.13 |
| `product_only` | 469 | 0.69 | 0.68 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.09 |
| `raw` | 469 | 0.67 | 0.68 | -0.01 (-0.03 to +0.02) | +0.04 (+0.01 to +0.07) | 0.09 | 0.14 |
| `full` | 469 | 0.72 | 0.72 | +0.00 (-0.02 to +0.02) | +0.02 (+0.00 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 472 | 0 | 428 | 172 / 251 ms (n=459) | 421 |
| `product_only` | 900 | 472 | 0 | 428 | 173 / 257 ms (n=459) | 866 |
| `raw` | 900 | 471 | 0 | 429 | 209 / 493 ms (n=468) | 3,051 |
| `full` | 900 | 470 | 0 | 430 | 230 / 494 ms (n=467) | 3,648 |
| `raw_stats` | 300 | 174 | 0 | 126 | 219 / 485 ms (n=171) | 3,184 |
| `raw_xml` | 300 | 174 | 0 | 126 | 233 / 513 ms (n=171) | 4,105 |
| `persona` | 300 | 173 | 0 | 127 | 242 / 569 ms (n=171) | 3,990 |

- Requests sent, retries included: 2366. Input tokens in all: 5,651,867.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
