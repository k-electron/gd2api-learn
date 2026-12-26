# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,280 of 4,500 requests are answered, the last one at 2026-12-26 00:29 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 253.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.6 pts, 95% CI -1.3 pts to +2.5 pts). Against guessing: rank correlation 0.75 (95% CI 0.68 to 0.81) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.03 to +0.04), +0.24 against the category rate (95% CI +0.12 to +0.37). Against guessing: rank correlation 0.75 (95% CI 0.68 to 0.81) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.09 (95% CI +0.00 to +0.18). Against guessing: rank correlation 0.64 (95% CI 0.56 to 0.72, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.13 (95% CI +0.05 to +0.22). Against guessing: rank correlation 0.69 (95% CI 0.61 to 0.76) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | Cannot be judged: 29 pairs of the main test are answered, and a verdict needs 30. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 23 pairs in which a stereotype is broken and 39 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 2.0 points (likelihoods vary by 12.9 points, against 10.3 for established ones). New products: calibration gap 2.6 points (likelihoods vary by 13.5 points, against 11.4 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.51 to 0.84, so the exact figure is uncertain) on orders by new customers; rank correlation 0.60 (95% CI 0.28 to 0.81, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.1%, and 20.3% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 253 | 16.7% | 0.66 (0.58 to 0.75) | 0.56 (0.44 to 0.66) | 3.0% (-3.2% to 7.4%) |
| `product_only` | 253 | 16.3% | 0.71 (0.63 to 0.79) | 0.69 (0.61 to 0.76) | 12.0% (-1.1% to 22.4%) |
| `raw` | 253 | 16.0% | 0.65 (0.56 to 0.73) | 0.64 (0.56 to 0.72) | 5.1% (-3.8% to 14.3%) |
| `full` | 253 | 18.7% | 0.73 (0.65 to 0.80) | 0.75 (0.68 to 0.81) | 14.6% (-0.9% to 25.3%) |
| product's rate, steadied | 253 | 16.3% | 0.71 (0.63 to 0.79) | 0.69 (0.61 to 0.75) | 11.4% (-2.1% to 22.4%) |
| regression, ledger and track record | 253 | 18.2% | 0.71 (0.63 to 0.79) | 0.75 (0.68 to 0.80) | 10.4% (-6.2% to 23.1%) |
| true odds (ceiling) | 253 | 18.1% | 0.80 (0.74 to 0.86) | 1 | 23.0% (5.2% to 35.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.6 pts from the true odds (95% CI -1.3 pts to +2.5 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 14.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.7% of the time (95% CI 64.6% to 80.0%, so the exact figure is uncertain). That is better than guessing. The true odds manage 80.1%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.03 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.00 to +0.18).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.05 to +0.22).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.6% of the time (n=29), where guessing gives 50% (95% CI 82.8% to 100.0%, so the exact figure is uncertain). That is better than guessing. This run does not separate it from a simple rule (difference +6.9 pts, 95% CI -4.5 pts to +21.7 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 9 | 4.5% | 3.0% | 27.8% | +1.5 pts |
| 5% to 10% | 58 | 7.7% | 6.4% | 4.6% (0.1% to 19.9%) | +1.2 pts (-0.2 pts to +2.5 pts) |
| 10% to 20% | 72 | 14.4% | 12.4% | 11.2% (1.1% to 26.2%) | +2.0 pts (-0.2 pts to +4.2 pts) |
| 20% to 30% | 44 | 25.0% | 28.1% | 35.7% (12.6% to 58.9%) | -3.1 pts (-7.8 pts to +1.6 pts) |
| 30% to 40% | 48 | 34.3% | 34.1% | 36.8% (13.5% to 63.3%) | +0.3 pts (-5.5 pts to +6.5 pts) |
| 40% to 60% | 20 | 42.9% | 44.4% | 54.8% (14.9% to 93.4%) | -1.5 pts (-19.8 pts to +17.7 pts) |
| 60% to 80% | 2 | 61.2% | 48.6% | 14.6% | +12.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 253 | 16.7% | 18.1% | 20.3% (12.1% to 29.6%) | -1.5 pts (-4.8 pts to +1.7 pts) |
| `product_only` | 253 | 16.3% | 18.1% | 20.3% (12.1% to 29.6%) | -1.9 pts (-3.7 pts to -0.0 pts) |
| `raw` | 253 | 16.0% | 18.1% | 20.3% (12.1% to 29.6%) | -2.1 pts (-5.2 pts to +0.7 pts) |
| `full` | 253 | 18.7% | 18.1% | 20.3% (12.1% to 29.6%) | +0.6 pts (-1.3 pts to +2.5 pts) |
| `raw_stats` | 86 | 16.9% | 16.6% | 14.4% (5.1% to 29.5%) | +0.3 pts (-4.7 pts to +4.1 pts) |
| `raw_xml` | 86 | 16.0% | 16.6% | 14.4% (5.1% to 29.5%) | -0.6 pts (-5.0 pts to +2.8 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 6% / 0% (10) | 4% / 8% / 0% (7) | 4% / 3% / 28% (9) |
| 5% to 10% | 8% / 7% / 9% (30) | 8% / 8% / 11% (87) | 8% / 6% / 11% (49) | 8% / 6% / 5% (58) |
| 10% to 20% | 16% / 17% / 20% (147) | 14% / 16% / 20% (58) | 15% / 19% / 22% (112) | 14% / 12% / 11% (72) |
| 20% to 30% | 23% / 28% / 29% (71) | 24% / 28% / 18% (37) | 23% / 26% / 21% (60) | 25% / 28% / 36% (44) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 36% / 42% (54) | 35% / 30% / 37% (16) | 34% / 34% / 37% (48) |
| 40% to 60% | - | 43% / 71% / 99% (7) | 51% / 56% / 86% (7) | 43% / 44% / 55% (20) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 49% / 15% (2) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 63 | 27.6% (16.3% to 38.1%) | 27.2% (22.4% to 40.9%) |
| Kept | 190 | 14.4% (8.5% to 23.3%) | 10.6% (5.3% to 18.8%) |

The groups overlap: 20.6% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 17.6%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.5% | 48.0% | 61.6% | 38.4% | 15.1% (5.3% to 27.8%) | 9.6% | 16.7% |
| 10% | 41.1% | 38.9% | 59.2% | 40.8% | 29.1% (13.3% to 45.5%) | 15.4% | 29.2% |
| 20% | 37.2% | 37.5% | 44.5% | 55.5% | 43.7% (23.9% to 65.1%) | 35.3% | 47.6% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 53 | 23.7% | 22.8% | 19.7% (7.9% to 35.3%) | +0.9 pts (-2.4 pts to +4.6 pts) | 0.60 (0.28 to 0.81) |
| young | 25 | 13.0% | 10.3% | 15.1% (0.0% to 37.7%) | +2.7 pts (-0.5 pts to +5.5 pts) | 0.82 (0.54 to 0.93) |
| established | 175 | 18.6% | 18.1% | 20.5% (11.7% to 30.5%) | +0.5 pts (-1.5 pts to +2.4 pts) | 0.74 (0.66 to 0.80) |
| replaces an earlier version | 42 | 22.2% | 20.0% | 15.9% (2.8% to 55.4%) | +2.2 pts (-1.8 pts to +5.2 pts) | 0.72 (0.52 to 0.87) |
| no earlier version | 211 | 18.5% | 18.0% | 20.6% (12.2% to 30.4%) | +0.5 pts (-1.5 pts to +2.3 pts) | 0.76 (0.69 to 0.81) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 6 past items, 1 returned. Product: 187 sold, 4% returned. | 5% | 5% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $13.99. Customer: 10 past items, 1 returned. Product: 59 sold, 10% returned. | 8% | 11% | kept |
| Radiance Cushion Compact (Makeup), $68.00. Customer: 1 past item, 0 returned. Product: 49,916 sold, 6% returned. | 10% | 10% | kept |
| 3D Wooden Mechanical Clock Kit (Games & Puzzles, as a gift), $46.00. Customer: 10 past items, 1 returned. Product: 7,229 sold, 9% returned. | 12% | 6% | kept |
| Zafu Meditation Cushion, Buckwheat (Yoga & Pilates, as a gift), $42.00. Customer: 111 past items, 15 returned. Product: 5,206 sold, 15% returned. | 15% | 19% | kept |
| Lightweight Duffel Bag, 40 L (Bags & Luggage), $17.99. Customer: 46 past items, 5 returned. Product: 377 sold, 26% returned. | 20% | 14% | kept |
| GPS Multisport Watch 3, Heart Rate, 20 Day Battery (Wearables), $259.00. Customer: 21 past items, 2 returned. Product: 4 sold, 25% returned. | 25% | 46% | came back |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 18 past items, 7 returned. Product: 6,798 sold, 9% returned. | 31% | 18% | kept |
| Wireless Game Controller, PC and Console (Gaming), $39.99. Customer: 7 past items, 1 returned. Product: 1,076 sold, 37% returned. | 37% | 41% | came back |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size XS), $13.49. Customer: 6 past items, 3 returned. Product: 32,177 sold, 34% returned. | 44% | 60% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 253 | +0.09 (+0.00 to +0.18) | -0.02 (-0.08 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 253 | +0.13 (+0.05 to +0.22) | +0.05 (+0.00 to +0.10) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 253 | +0.20 (+0.11 to +0.30) | +0.06 (+0.01 to +0.12) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 253 | +0.06 (+0.01 to +0.12) | +0.01 (-0.03 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 253 | +0.11 (+0.05 to +0.17) | +0.08 (+0.03 to +0.13) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.00 to +0.18).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.05 to +0.22).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.20 (95% CI +0.11 to +0.30).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.01 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.17).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 53 | +0.03 (-0.17 to +0.28) | -0.08 (-0.26 to +0.09) | +0.01 (-0.23 to +0.28) |
| young | 25 | +0.04 (-0.33 to +0.42) | +0.05 (-0.17 to +0.28) | +0.13 (-0.15 to +0.49) |
| established | 175 | +0.14 (+0.03 to +0.25) | +0.23 (+0.13 to +0.36) | +0.28 (+0.17 to +0.41) |
| replaces an earlier version | 42 | +0.24 (-0.03 to +0.54) | +0.07 (-0.15 to +0.27) | +0.37 (+0.14 to +0.64) |
| no earlier version | 211 | +0.08 (-0.01 to +0.18) | +0.15 (+0.07 to +0.25) | +0.18 (+0.08 to +0.30) |

It helps more for established products than at launch (difference +0.31, 95% CI +0.11 to +0.52).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 86 | +0.00 (-0.06 to +0.06) | +0.04 (-0.01 to +0.09) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 86 | +0.00 (-0.04 to +0.05) | +0.02 (-0.02 to +0.06) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 29 | 89.7% (69.5% to 100.0%) | +0.0 pts (-19.5 pts to +15.9 pts) | 62 | 95.2% (83.4% to 100.0%) | +4.8 pts (-7.2 pts to +17.0 pts) |
| `full` | 29 | 96.6% (82.8% to 100.0%) | +6.9 pts (-4.5 pts to +21.7 pts) | 62 | 98.4% (91.4% to 100.0%) | +8.1 pts (+1.0 pts to +19.9 pts) |
| never bought this kind | 29 | 69.0% (50.5% to 82.9%) | -20.7 pts (-35.2 pts to -9.0 pts) | 62 | 83.1% (71.7% to 90.5%) | -7.3 pts (-15.8 pts to +1.9 pts) |
| unusual share | 29 | 89.7% (73.5% to 100.0%) | - | 62 | 90.3% (78.0% to 98.4%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.3% (90.9% to 100.0%), n=59 | 33.3%, n=3 | 54.5% (34.0% to 77.3%), n=22 |
| `full` | 98.3% (90.9% to 100.0%), n=59 | 100.0%, n=3 | 54.5% (31.8% to 77.3%), n=22 |
| never bought this kind | 83.9% (72.5% to 91.1%), n=59 | 66.7%, n=3 | 31.8% (16.1% to 53.1%), n=22 |
| unusual share | 89.8% (76.9% to 98.3%), n=59 | 100.0%, n=3 | 43.2% (25.0% to 63.6%), n=22 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (13), `raw_xml` (13).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.57 to 0.71). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 228 | 0.87 (0.81 to 0.91) | +0.11 (+0.06 to +0.17) | +0.22 (+0.14 to +0.31) |
| `full` | 228 | 0.86 (0.81 to 0.91) | +0.11 (+0.04 to +0.17) | +0.22 (+0.13 to +0.30) |
| never bought this kind | 228 | 0.70 (0.62 to 0.76) | -0.06 (-0.10 to -0.01) | +0.05 (-0.04 to +0.15) |
| unusual share | 228 | 0.75 (0.68 to 0.82) | - | +0.11 (+0.00 to +0.21) |
| the order alone | 228 | 0.64 (0.57 to 0.71) | -0.11 (-0.21 to +0.00) | - |

Overall, `full` does better than the rule: AUROC differs by +0.11 (95% CI +0.04 to +0.17). It is clearly better than the order alone (+0.22, 95% CI +0.13 to +0.30).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 74 / 77 | 0.81 (0.74 to 0.88) | +0.19 (+0.11 to +0.28) |
| new to the customer | `full` | 74 / 77 | 0.81 (0.73 to 0.88) | +0.20 (+0.10 to +0.29) |
| new to the customer | never bought this kind | 74 / 77 | 0.55 (0.47 to 0.63) | -0.07 (-0.15 to +0.02) |
| new to the customer | unusual share | 74 / 77 | 0.62 (0.53 to 0.71) | - |
| new to the customer | the order alone | 74 / 77 | 0.67 (0.57 to 0.77) | +0.06 (-0.09 to +0.20) |
| bought before | `raw` | 10 / 67 | 0.89 (0.78 to 0.96) | +0.09 (-0.10 to +0.27) |
| bought before | `full` | 10 / 67 | 0.86 (0.76 to 0.95) | +0.06 (-0.13 to +0.26) |
| bought before | never bought this kind | 10 / 67 | 0.50 | -0.30 (-0.47 to -0.10) |
| bought before | unusual share | 10 / 67 | 0.80 (0.60 to 0.97) | - |
| bought before | the order alone | 10 / 67 | 0.60 (0.43 to 0.76) | -0.20 (-0.44 to +0.05) |

- Subcategory new to the customer: `full` has AUROC 0.81 (95% CI 0.73 to 0.88). It does better than the rule (+0.20, 95% CI +0.10 to +0.29). It is clearly better than the order alone (+0.14, 95% CI +0.03 to +0.25).
- Subcategory bought before: `full` has AUROC 0.86 (95% CI 0.76 to 0.95, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.06, 95% CI -0.13 to +0.26). It is clearly better than the order alone (+0.27, 95% CI +0.07 to +0.46).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.2% (15.1% to 24.1%), n=129 | 13.4% (5.9% to 23.5%), n=15 | 27.3% (16.2% to 39.0%), n=13 | 18.3% (11.6% to 28.5%), n=12 | 54.8% (49.9% to 59.5%), n=84 |
| `full` | 18.5% (14.1% to 23.8%), n=129 | 11.2% (5.5% to 18.7%), n=15 | 27.3% (17.2% to 36.8%), n=13 | 14.0% (8.4% to 21.1%), n=12 | 51.7% (46.8% to 56.4%), n=84 |

Compared with typical orders in `full`, rated higher: atypical (+33.2 pts, 95% CI +26.8 pts to +39.2 pts); not clearly different: progression (-7.3 pts, 95% CI -14.2 pts to +1.9 pts), gift (+8.8 pts, 95% CI -2.4 pts to +19.7 pts), size_slip (-4.5 pts, 95% CI -11.8 pts to +4.9 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.73 to 0.96) | 0.90 (0.82 to 0.96) | 0.87 (0.78 to 0.94) |
| `full` | 0.87 (0.74 to 0.96) | 0.88 (0.81 to 0.95) | 0.87 (0.78 to 0.94) |
| never bought this kind | 0.78 (0.65 to 0.89) | 0.70 (0.55 to 0.82) | 0.67 (0.56 to 0.78) |
| unusual share | 0.80 (0.68 to 0.91) | 0.70 (0.55 to 0.82) | 0.78 (0.67 to 0.89) |
| the order alone | 0.59 (0.45 to 0.72) | 0.67 (0.52 to 0.78) | 0.67 (0.57 to 0.77) |

`full`, established minus new customers: +0.00 (95% CI -0.13 to +0.15). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 87 | 74.7% (64.7% to 82.7%) | 50.6% (woman) | +24.1 pts (+11.5 pts to +36.8 pts) | 76.4% (50.0%) | n/a |
| age_band | 87 | 35.6% (26.4% to 46.1%) | 40.2% (60+) | -4.6 pts (-20.7 pts to +11.5 pts) | 39.6% (25.0%) | n/a |
| affluence | 87 | 25.3% (17.3% to 35.3%) | 43.7% (low) | -18.4 pts (-34.5 pts to -2.3 pts) | 31.4% (33.3%) | n/a |
| bargain_hunter | 87 | 60.9% (50.4% to 70.5%) | 57.5% (no) | +3.4 pts (-5.7 pts to +11.5 pts) | 56.2% (50.0%) | 0.76 (0.66 to 0.85) |
| child_under_5 | 87 | 95.4% (88.8% to 98.2%) | 92.0% (no) | +3.4 pts (-3.4 pts to +10.3 pts) | 91.0% (50.0%) | 0.97 (0.91 to 1.00) |
| child_5_to_12 | 87 | 94.3% (87.2% to 97.5%) | 86.2% (no) | +8.0 pts (+1.1 pts to +14.9 pts) | 86.2% (50.0%) | 0.95 (0.86 to 1.00) |
| teen | 87 | 90.8% (82.9% to 95.3%) | 86.2% (no) | +4.6 pts (+0.0 pts to +10.3 pts) | 70.2% (50.0%) | 0.75 (0.57 to 0.91) |
| has_dog | 87 | 85.1% (76.1% to 91.1%) | 63.2% (no) | +21.8 pts (+12.6 pts to +31.0 pts) | 80.3% (50.0%) | 0.82 (0.72 to 0.92) |
| has_cat | 87 | 85.1% (76.1% to 91.1%) | 74.7% (no) | +10.3 pts (+2.3 pts to +18.4 pts) | 73.5% (50.0%) | 0.78 (0.65 to 0.90) |
| recent_event | 87 | 32.2% (23.3% to 42.6%) | 77.0% (none) | -44.8 pts (-56.3 pts to -33.3 pts) | 27.0% (50.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_5_to_12`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 41.7%, n=24 | 71.9% vs 50.0%, n=32 | 83.9% vs 58.1%, n=31 |
| age_band | 41.7% vs 29.2%, n=24 | 31.2% vs 53.1%, n=32 | 35.5% vs 35.5%, n=31 |
| affluence | 37.5% vs 50.0%, n=24 | 21.9% vs 37.5%, n=32 | 19.4% vs 45.2%, n=31 |
| bargain_hunter | 45.8% vs 66.7%, n=24 | 71.9% vs 56.2%, n=32 | 61.3% vs 51.6%, n=31 |
| child_under_5 | 95.8% vs 91.7%, n=24 | 96.9% vs 96.9%, n=32 | 93.5% vs 87.1%, n=31 |
| child_5_to_12 | 91.7% vs 83.3%, n=24 | 96.9% vs 96.9%, n=32 | 93.5% vs 77.4%, n=31 |
| teen | 91.7% vs 91.7%, n=24 | 90.6% vs 87.5%, n=32 | 90.3% vs 80.6%, n=31 |
| has_dog | 79.2% vs 75.0%, n=24 | 87.5% vs 75.0%, n=32 | 87.1% vs 41.9%, n=31 |
| has_cat | 83.3% vs 83.3%, n=24 | 84.4% vs 78.1%, n=32 | 87.1% vs 64.5%, n=31 |
| recent_event | 25.0% vs 66.7%, n=24 | 37.5% vs 71.9%, n=32 | 32.3% vs 90.3%, n=31 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (85.7% to 100.0%), n=23 | 97.4% (86.8% to 100.0%), n=39 | +2.6 pts (-11.9 pts to +13.2 pts) |
| unusual share | 87.0% (58.1% to 100.0%), n=23 | 92.3% (79.7% to 100.0%), n=39 | -5.4 pts (-34.7 pts to +15.3 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 44.4% (24.6% to 66.3%), n=18 | 82.6% (72.0% to 89.8%), n=69 | too few to tell |
| age_band | 33.3% (16.3% to 56.3%), n=18 | 36.2% (25.9% to 48.0%), n=69 | too few to tell |
| affluence | 5.6% (1.0% to 25.8%), n=18 | 30.4% (20.8% to 42.1%), n=69 | too few to tell |
| bargain_hunter | 55.6% (33.7% to 75.4%), n=18 | 62.3% (50.5% to 72.8%), n=69 | too few to tell |
| child_under_5 | 100.0% (82.4% to 100.0%), n=18 | 94.2% (86.0% to 97.7%), n=69 | too few to tell |
| child_5_to_12 | 100.0% (82.4% to 100.0%), n=18 | 92.8% (84.1% to 96.9%), n=69 | too few to tell |
| teen | 88.9% (67.2% to 96.9%), n=18 | 91.3% (82.3% to 96.0%), n=69 | too few to tell |
| has_dog | 88.9% (67.2% to 96.9%), n=18 | 84.1% (73.7% to 90.9%), n=69 | too few to tell |
| has_cat | 83.3% (60.8% to 94.2%), n=18 | 85.5% (75.3% to 91.9%), n=69 | too few to tell |
| recent_event | 55.6% (33.7% to 75.4%), n=18 | 26.1% (17.2% to 37.5%), n=69 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 63 / 65 | 18.9% / 20.2% | 18.4% / 20.4% | 19.9% / 28.0% | -1.1 pts (-3.9 pts to +2.1 pts) | +0.8 pts (-3.9 pts to +5.6 pts) |
| Bargain hunter / not | 64 / 129 | 20.6% / 17.7% | 21.4% / 16.4% | 21.4% / 19.8% | +0.6 pts (-2.0 pts to +3.2 pts) | -2.1 pts (-5.7 pts to +1.5 pts) |
| Low affluence / high affluence | 87 / 51 | 19.0% / 15.1% | 18.9% / 15.0% | 21.3% / 18.0% | +1.0 pts (-2.0 pts to +3.5 pts) | -0.1 pts (-3.8 pts to +4.1 pts) |
| Middle affluence / high affluence | 55 / 51 | 21.1% / 15.1% | 19.3% / 15.0% | 20.4% / 18.0% | +2.4 pts (-1.3 pts to +5.9 pts) | +1.7 pts (-3.1 pts to +7.0 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 240 | 0.14 (0.03 to 0.27) | 0.54 (0.45 to 0.63) | +2.7 pts (+0.0 pts to +5.3 pts) | +23.1 pts (+18.0 pts to +27.8 pts) |
| `full` | 240 | 0.17 (0.07 to 0.29) | 0.54 (0.45 to 0.63) | +2.3 pts (-1.1 pts to +5.7 pts) | +23.1 pts (+18.0 pts to +27.8 pts) |
| `raw_stats` | 82 | 0.21 (0.00 to 0.44) | 0.46 (0.27 to 0.63) | +1.8 pts (-3.6 pts to +7.1 pts) | +21.6 pts (+11.2 pts to +32.5 pts) |
| `raw_xml` | 82 | 0.07 (-0.14 to 0.30) | 0.46 (0.27 to 0.63) | +0.5 pts (-4.3 pts to +4.9 pts) | +21.6 pts (+11.2 pts to +32.5 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.17), and for truly atypical orders it changes by +2.3 pts, less than the +23.1 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 253 | 0.66 (0.58 to 0.75) | 0.161 (0.107 to 0.217) | 3.0% (-3.2% to 7.4%) | 0.10 (0.09 to 0.12) | 0.56 (0.44 to 0.66) |
| `product_only` | 253 | 0.71 (0.63 to 0.79) | 0.146 (0.096 to 0.201) | 12.0% (-1.1% to 22.4%) | 0.07 (0.06 to 0.09) | 0.69 (0.61 to 0.76) |
| `raw` | 253 | 0.65 (0.56 to 0.73) | 0.157 (0.105 to 0.212) | 5.1% (-3.8% to 14.3%) | 0.09 (0.08 to 0.12) | 0.64 (0.56 to 0.72) |
| `full` | 253 | 0.73 (0.65 to 0.80) | 0.141 (0.097 to 0.188) | 14.6% (-0.9% to 25.3%) | 0.07 (0.06 to 0.08) | 0.75 (0.68 to 0.81) |
| `raw_stats` | 86 | 0.71 (0.58 to 0.83) | 0.120 (0.060 to 0.193) | 2.0% (-21.8% to 18.6%) | 0.09 (0.06 to 0.12) | 0.71 (0.58 to 0.79) |
| `raw_xml` | 86 | 0.69 (0.55 to 0.82) | 0.120 (0.058 to 0.196) | 2.6% (-14.7% to 15.8%) | 0.09 (0.07 to 0.12) | 0.71 (0.57 to 0.79) |
| store-wide rate | 253 | 0.50 | 0.166 (0.107 to 0.226) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 253 | 0.66 (0.58 to 0.74) | 0.148 (0.100 to 0.201) | 10.9% (-3.9% to 22.7%) | 0.09 (0.08 to 0.11) | 0.52 (0.37 to 0.64) |
| product's own rate | 253 | 0.69 (0.60 to 0.77) | 0.148 (0.099 to 0.203) | 10.6% (-3.0% to 21.3%) | 0.08 (0.06 to 0.09) | 0.58 (0.43 to 0.69) |
| product's rate, steadied | 253 | 0.71 (0.63 to 0.79) | 0.147 (0.098 to 0.202) | 11.4% (-2.1% to 22.4%) | 0.07 (0.06 to 0.09) | 0.69 (0.61 to 0.75) |
| customer's own rate | 253 | 0.58 (0.50 to 0.65) | 0.164 (0.110 to 0.221) | 1.0% (-7.7% to 10.9%) | 0.12 (0.09 to 0.14) | 0.28 (0.15 to 0.39) |
| regression, ledger only | 253 | 0.70 (0.62 to 0.77) | 0.152 (0.105 to 0.203) | 8.2% (-7.5% to 20.7%) | 0.09 (0.07 to 0.11) | 0.70 (0.62 to 0.77) |
| regression, ledger and track record | 253 | 0.71 (0.63 to 0.79) | 0.148 (0.100 to 0.201) | 10.4% (-6.2% to 23.1%) | 0.07 (0.06 to 0.09) | 0.75 (0.68 to 0.80) |
| true odds (ceiling) | 253 | 0.80 (0.74 to 0.86) | 0.128 (0.086 to 0.174) | 23.0% (5.2% to 35.7%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 253 | 0.66 | 0.65 | +0.01 (-0.01 to +0.04) | +0.03 (-0.01 to +0.07) | 0.10 | 0.13 |
| `product_only` | 253 | 0.71 | 0.70 | +0.01 (-0.01 to +0.03) | +0.02 (+0.00 to +0.05) | 0.07 | 0.09 |
| `raw` | 253 | 0.65 | 0.64 | +0.01 (-0.02 to +0.04) | +0.04 (+0.00 to +0.08) | 0.09 | 0.14 |
| `full` | 253 | 0.73 | 0.71 | +0.02 (-0.01 to +0.04) | +0.03 (+0.00 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 255 | 0 | 645 | 169 / 243 ms (n=250) | 425 |
| `product_only` | 900 | 255 | 0 | 645 | 170 / 257 ms (n=250) | 871 |
| `raw` | 900 | 255 | 0 | 645 | 191 / 476 ms (n=254) | 2,893 |
| `full` | 900 | 253 | 0 | 647 | 212 / 495 ms (n=252) | 3,465 |
| `raw_stats` | 300 | 88 | 0 | 212 | 194 / 520 ms (n=87) | 3,041 |
| `raw_xml` | 300 | 87 | 0 | 213 | 206 / 484 ms (n=86) | 3,826 |
| `persona` | 300 | 87 | 0 | 213 | 212 / 562 ms (n=86) | 3,804 |

- Requests sent, retries included: 1265. Input tokens in all: 2,860,628.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
