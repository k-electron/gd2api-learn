# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,754 of 4,500 requests are answered, the last one at 2026-12-26 03:39 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 746.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.5 points; not steadily too high or too low (on average +1.4 pts, 95% CI +0.2 pts to +2.5 pts). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.03 to +0.02), +0.22 against the category rate (95% CI +0.15 to +0.29). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.05 to +0.15). Against guessing: rank correlation 0.61 (95% CI 0.56 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.12 to +0.21). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.2% of 80 pairs right, +10.0 pts against the rule (95% CI +1.6 pts to +19.3 pts). On all 178 hinted pairs: 98.3%, +6.7 pts (95% CI +2.2 pts to +12.4 pts). Against guessing: 96.2% of pairs right (95% CI 89.5% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.7% of pairs right where a stereotype is broken, and 98.1% elsewhere: +0.6 pts (95% CI -5.4 pts to +5.6 pts). The same difference for the rule: -1.6 pts. Against guessing: 98.7% of pairs right (95% CI 92.8% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 13.8 points, against 11.2 for established ones). New products: calibration gap 2.0 points (likelihoods vary by 11.2 points, against 12.0 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.62 to 0.77) on orders by new customers; rank correlation 0.71 (95% CI 0.54 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.7%, and 18.0% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 746 | 16.7% | 0.67 (0.63 to 0.72) | 0.51 (0.44 to 0.57) | 5.3% (1.4% to 8.4%) |
| `product_only` | 746 | 16.5% | 0.72 (0.68 to 0.76) | 0.67 (0.62 to 0.71) | 15.4% (7.9% to 22.1%) |
| `raw` | 746 | 16.5% | 0.68 (0.63 to 0.72) | 0.61 (0.56 to 0.67) | 5.6% (-0.7% to 12.5%) |
| `full` | 746 | 19.0% | 0.74 (0.70 to 0.78) | 0.73 (0.69 to 0.76) | 15.5% (6.5% to 23.0%) |
| product's rate, steadied | 746 | 16.4% | 0.72 (0.68 to 0.76) | 0.67 (0.62 to 0.72) | 15.6% (8.2% to 22.6%) |
| regression, ledger and track record | 746 | 18.6% | 0.74 (0.70 to 0.77) | 0.73 (0.69 to 0.77) | 15.9% (6.0% to 24.8%) |
| true odds (ceiling) | 746 | 17.7% | 0.80 (0.77 to 0.84) | 1 | 25.7% (17.0% to 34.1%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.4 pts from the true odds (95% CI +0.2 pts to +2.5 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.5%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.8% of the time (95% CI 70.0% to 77.6%). That is better than guessing. The true odds manage 80.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.03 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.15).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.12 to +0.21).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.2% of the time (n=80), where guessing gives 50% (95% CI 89.5% to 100.0%). That is better than guessing. The model beats a simple rule (difference +10.0 pts, 95% CI +1.6 pts to +19.3 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 22 | 4.4% | 3.3% | 10.6% (0.0% to 39.0%) | +1.1 pts (-0.1 pts to +1.9 pts) |
| 5% to 10% | 148 | 7.6% | 6.7% | 4.4% (0.8% to 12.1%) | +0.9 pts (-0.2 pts to +1.9 pts) |
| 10% to 20% | 255 | 14.6% | 12.5% | 10.1% (5.3% to 17.0%) | +2.1 pts (+0.8 pts to +3.3 pts) |
| 20% to 30% | 141 | 24.7% | 25.2% | 31.2% (17.3% to 45.7%) | -0.5 pts (-3.4 pts to +2.6 pts) |
| 30% to 40% | 112 | 34.3% | 33.3% | 31.2% (17.8% to 45.5%) | +1.0 pts (-2.8 pts to +4.8 pts) |
| 40% to 60% | 61 | 45.6% | 40.8% | 54.0% (29.4% to 78.9%) | +4.8 pts (-4.2 pts to +12.8 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 746 | 16.7% | 17.7% | 18.0% (13.6% to 23.3%) | -1.0 pts (-3.0 pts to +0.9 pts) |
| `product_only` | 746 | 16.5% | 17.7% | 18.0% (13.6% to 23.3%) | -1.2 pts (-2.5 pts to +0.1 pts) |
| `raw` | 746 | 16.5% | 17.7% | 18.0% (13.6% to 23.3%) | -1.1 pts (-2.8 pts to +0.5 pts) |
| `full` | 746 | 19.0% | 17.7% | 18.0% (13.6% to 23.3%) | +1.4 pts (+0.2 pts to +2.5 pts) |
| `raw_stats` | 253 | 17.4% | 17.4% | 17.9% (10.9% to 26.8%) | +0.0 pts (-2.3 pts to +2.0 pts) |
| `raw_xml` | 253 | 17.2% | 17.4% | 17.9% (10.9% to 26.8%) | -0.2 pts (-2.3 pts to +1.7 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (16) | 4% / 5% / 0% (13) | 4% / 3% / 11% (22) |
| 5% to 10% | 8% / 9% / 6% (90) | 7% / 8% / 6% (225) | 8% / 7% / 9% (135) | 8% / 7% / 4% (148) |
| 10% to 20% | 16% / 15% / 15% (420) | 14% / 15% / 12% (247) | 15% / 16% / 15% (345) | 15% / 13% / 10% (255) |
| 20% to 30% | 23% / 27% / 31% (228) | 24% / 27% / 30% (129) | 24% / 29% / 27% (171) | 25% / 25% / 31% (141) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 45% (89) | 35% / 30% / 41% (51) | 34% / 33% / 31% (112) |
| 40% to 60% | - | 43% / 44% / 55% (40) | 53% / 52% / 55% (24) | 46% / 41% / 54% (61) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 186 | 27.6% (19.1% to 38.1%) | 29.5% (20.3% to 47.5%) |
| Kept | 560 | 14.5% (8.8% to 21.9%) | 10.7% (5.6% to 19.3%) |

The groups overlap: 18.8% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 12.0%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.6% | 44.6% | 61.2% | 38.8% | 17.0% (8.8% to 24.2%) | 17.2% | 22.7% |
| 10% | 43.9% | 39.3% | 50.4% | 49.6% | 28.0% (19.8% to 39.2%) | 26.7% | 36.4% |
| 20% | 38.6% | 36.8% | 40.5% | 59.5% | 44.9% (32.6% to 57.4%) | 43.8% | 53.5% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 111 | 20.2% | 20.7% | 18.8% (9.8% to 29.6%) | -0.6 pts (-3.3 pts to +2.0 pts) | 0.71 (0.54 to 0.82) |
| young | 95 | 21.3% | 21.5% | 22.1% (11.1% to 39.3%) | -0.1 pts (-4.2 pts to +3.6 pts) | 0.78 (0.62 to 0.86) |
| established | 540 | 18.9% | 17.5% | 17.9% (12.9% to 23.5%) | +1.5 pts (+0.1 pts to +2.8 pts) | 0.72 (0.67 to 0.76) |
| replaces an earlier version | 123 | 20.6% | 19.0% | 14.9% (5.3% to 35.5%) | +1.6 pts (-2.7 pts to +4.7 pts) | 0.68 (0.57 to 0.76) |
| no earlier version | 623 | 19.0% | 17.6% | 18.2% (13.4% to 23.8%) | +1.4 pts (+0.1 pts to +2.7 pts) | 0.74 (0.69 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Foraging Toys for Parrots, 8-Pack (Birds), $18.99. Customer: 1 past item, 0 returned. Product: 22,594 sold, 4% returned. | 6% | 2% | kept |
| Piping Bag and Tip Kit, 48 Pieces (Bakeware), $13.87. Customer: 45 past items, 1 returned. Product: 7,147 sold, 16% returned. | 8% | 18% | kept |
| Freeze-Dried Beef Liver Treats, 16 oz (Dogs), $28.04. Customer: 1 past item, 0 returned. Product: 1,112 sold, 4% returned. | 10% | 27% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $64.99. Customer: 3 past items, 0 returned. Product: 2,388 sold, 9% returned. | 13% | 15% | came back |
| Folding Toddler Tower, Adjustable Platform (Nursery), $79.20. Customer: 39 past items, 5 returned. Product: 4 sold, 0% returned. | 16% | 68% | came back |
| Kids' Insulated Snow Boots (Kids' Shoes, size 37), $44.99. Customer: 111 past items, 15 returned. Product: 24 sold, 29% returned. | 19% | 58% | kept |
| Console Charging Dock with Cooling Fan (Gaming), $28.99. Customer: 6 past items, 1 returned. Product: 5,810 sold, 18% returned. | 24% | 19% | kept |
| Walnut Crib with Toddler Rail (Nursery), $640.00. Customer: 25 past items, 1 returned. Product: 197 sold, 30% returned. | 29% | 18% | kept |
| Belt-Drive Turntable with Built-In Preamp (Audio), $149.00. Customer: 24 past items, 4 returned. Product: 257 sold, 41% returned. | 35% | 63% | came back |
| Expedition Down Parka, 800 Fill (Coats & Jackets, size M), $549.00. Customer: 30 past items, 3 returned. Product: 117 sold, 47% returned. | 44% | 38% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 746 | +0.11 (+0.05 to +0.15) | +0.00 (-0.04 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 746 | +0.16 (+0.12 to +0.21) | +0.05 (+0.01 to +0.08) | -0.03 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 746 | +0.22 (+0.17 to +0.27) | +0.06 (+0.03 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 746 | +0.06 (+0.03 to +0.09) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 746 | +0.12 (+0.08 to +0.15) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.15).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.12 to +0.21).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.17 to +0.27).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.08 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 111 | +0.04 (-0.08 to +0.17) | +0.08 (-0.05 to +0.21) | +0.13 (+0.01 to +0.25) |
| young | 95 | +0.11 (-0.02 to +0.25) | +0.21 (+0.07 to +0.38) | +0.23 (+0.07 to +0.40) |
| established | 540 | +0.12 (+0.06 to +0.18) | +0.18 (+0.13 to +0.23) | +0.25 (+0.19 to +0.30) |
| replaces an earlier version | 123 | +0.18 (+0.05 to +0.32) | +0.22 (+0.02 to +0.45) | +0.34 (+0.15 to +0.51) |
| no earlier version | 623 | +0.10 (+0.04 to +0.16) | +0.15 (+0.11 to +0.20) | +0.21 (+0.15 to +0.27) |

This run does not show that the track record helps more for established products than at launch (difference +0.10, 95% CI -0.04 to +0.24).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 253 | +0.02 (-0.01 to +0.06) | +0.04 (+0.01 to +0.07) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 253 | +0.00 (-0.03 to +0.02) | +0.01 (-0.01 to +0.03) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 80 | 93.8% (84.8% to 98.8%) | +7.5 pts (-3.0 pts to +17.5 pts) | 178 | 96.6% (92.2% to 99.4%) | +5.1 pts (-0.5 pts to +11.0 pts) |
| `full` | 80 | 96.2% (89.5% to 100.0%) | +10.0 pts (+1.6 pts to +19.3 pts) | 178 | 98.3% (95.2% to 100.0%) | +6.7 pts (+2.2 pts to +12.4 pts) |
| never bought this kind | 80 | 71.9% (61.2% to 80.5%) | -14.4 pts (-22.6 pts to -6.8 pts) | 178 | 86.2% (80.4% to 90.5%) | -5.3 pts (-9.7 pts to -1.1 pts) |
| unusual share | 80 | 86.2% (77.0% to 93.8%) | - | 178 | 91.6% (85.8% to 95.5%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.6% (93.9% to 99.4%), n=165 | 84.6% (57.4% to 100.0%), n=13 | 54.3% (40.0% to 65.9%), n=70 |
| `full` | 98.2% (94.8% to 100.0%), n=165 | 100.0% (77.2% to 100.0%), n=13 | 58.6% (46.9% to 70.0%), n=70 |
| never bought this kind | 88.5% (82.7% to 92.5%), n=165 | 57.7% (32.3% to 80.8%), n=13 | 40.0% (29.3% to 51.7%), n=70 |
| unusual share | 92.7% (86.7% to 97.0%), n=165 | 76.9% (49.7% to 100.0%), n=13 | 48.6% (37.2% to 60.0%), n=70 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (28), `raw_xml` (28).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.66 (95% CI 0.61 to 0.70). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 661 | 0.85 (0.81 to 0.88) | +0.07 (+0.03 to +0.11) | +0.19 (+0.14 to +0.24) |
| `full` | 661 | 0.84 (0.81 to 0.87) | +0.07 (+0.03 to +0.11) | +0.19 (+0.14 to +0.24) |
| never bought this kind | 661 | 0.73 (0.69 to 0.77) | -0.05 (-0.07 to -0.02) | +0.07 (+0.02 to +0.13) |
| unusual share | 661 | 0.77 (0.73 to 0.81) | - | +0.12 (+0.06 to +0.18) |
| the order alone | 661 | 0.66 (0.61 to 0.70) | -0.12 (-0.18 to -0.06) | - |

Overall, `full` does better than the rule: AUROC differs by +0.07 (95% CI +0.03 to +0.11). It is clearly better than the order alone (+0.19, 95% CI +0.14 to +0.24).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 219 / 202 | 0.78 (0.72 to 0.83) | +0.14 (+0.08 to +0.21) |
| new to the customer | `full` | 219 / 202 | 0.76 (0.71 to 0.82) | +0.13 (+0.06 to +0.20) |
| new to the customer | never bought this kind | 219 / 202 | 0.58 (0.53 to 0.62) | -0.06 (-0.10 to -0.01) |
| new to the customer | unusual share | 219 / 202 | 0.63 (0.58 to 0.68) | - |
| new to the customer | the order alone | 219 / 202 | 0.70 (0.65 to 0.76) | +0.07 (-0.01 to +0.14) |
| bought before | `raw` | 30 / 210 | 0.85 (0.78 to 0.91) | +0.09 (-0.04 to +0.24) |
| bought before | `full` | 30 / 210 | 0.84 (0.77 to 0.90) | +0.09 (-0.04 to +0.24) |
| bought before | never bought this kind | 30 / 210 | 0.50 | -0.25 (-0.35 to -0.13) |
| bought before | unusual share | 30 / 210 | 0.75 (0.63 to 0.85) | - |
| bought before | the order alone | 30 / 210 | 0.63 (0.54 to 0.72) | -0.12 (-0.24 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.82). It does better than the rule (+0.13, 95% CI +0.06 to +0.20). It is not clearly different from the order alone (+0.06, 95% CI -0.01 to +0.13).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.90). It is not clearly better or worse than the rule (+0.09, 95% CI -0.04 to +0.24). It is clearly better than the order alone (+0.21, 95% CI +0.09 to +0.33).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.3% (18.2% to 24.6%), n=361 | 13.0% (8.3% to 19.3%), n=51 | 24.1% (19.2% to 28.7%), n=54 | 23.1% (14.9% to 33.7%), n=31 | 54.7% (51.6% to 57.7%), n=249 |
| `full` | 19.9% (16.7% to 23.2%), n=361 | 11.3% (7.5% to 16.3%), n=51 | 26.3% (20.9% to 31.6%), n=54 | 18.1% (10.6% to 28.8%), n=31 | 51.4% (48.4% to 54.1%), n=249 |

Compared with typical orders in `full`, rated higher: gift (+6.4 pts, 95% CI +0.4 pts to +12.9 pts), atypical (+31.5 pts, 95% CI +27.4 pts to +35.4 pts); rated lower: progression (-8.6 pts, 95% CI -13.9 pts to -2.5 pts); not clearly different: size_slip (-1.8 pts, 95% CI -9.4 pts to +7.7 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.80 to 0.92) | 0.83 (0.77 to 0.88) | 0.86 (0.81 to 0.91) |
| `full` | 0.86 (0.78 to 0.91) | 0.82 (0.76 to 0.87) | 0.87 (0.82 to 0.92) |
| never bought this kind | 0.79 (0.71 to 0.86) | 0.70 (0.62 to 0.77) | 0.74 (0.68 to 0.79) |
| unusual share | 0.81 (0.73 to 0.87) | 0.72 (0.64 to 0.80) | 0.81 (0.76 to 0.87) |
| the order alone | 0.66 (0.57 to 0.73) | 0.63 (0.54 to 0.71) | 0.68 (0.62 to 0.74) |

`full`, established minus new customers: +0.01 (95% CI -0.06 to +0.10). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 253 | 73.5% (67.8% to 78.6%) | 53.0% (woman) | +20.6 pts (+13.8 pts to +27.7 pts) | 49.8% (33.3%) | n/a |
| age_band | 253 | 34.4% (28.8% to 40.4%) | 32.4% (60+) | +2.0 pts (-6.7 pts to +11.1 pts) | 33.7% (25.0%) | n/a |
| affluence | 253 | 28.5% (23.3% to 34.3%) | 49.4% (low) | -20.9 pts (-31.6 pts to -10.7 pts) | 34.8% (33.3%) | n/a |
| bargain_hunter | 253 | 68.8% (62.8% to 74.2%) | 64.8% (no) | +4.0 pts (+0.0 pts to +8.3 pts) | 58.2% (50.0%) | 0.78 (0.73 to 0.84) |
| child_under_5 | 253 | 92.9% (89.0% to 95.5%) | 90.9% (no) | +2.0 pts (-2.4 pts to +6.7 pts) | 90.2% (50.0%) | 0.98 (0.95 to 0.99) |
| child_5_to_12 | 253 | 91.3% (87.2% to 94.2%) | 89.3% (no) | +2.0 pts (-2.4 pts to +6.7 pts) | 83.7% (50.0%) | 0.90 (0.81 to 0.97) |
| teen | 253 | 92.5% (88.6% to 95.1%) | 89.3% (no) | +3.2 pts (+0.4 pts to +6.3 pts) | 69.7% (50.0%) | 0.85 (0.76 to 0.93) |
| has_dog | 253 | 85.8% (80.9% to 89.5%) | 61.3% (no) | +24.5 pts (+19.4 pts to +30.0 pts) | 82.2% (50.0%) | 0.87 (0.82 to 0.91) |
| has_cat | 253 | 88.5% (84.0% to 91.9%) | 74.7% (no) | +13.8 pts (+9.1 pts to +19.0 pts) | 79.4% (50.0%) | 0.79 (0.71 to 0.86) |
| recent_event | 253 | 40.3% (34.5% to 46.5%) | 77.1% (none) | -36.8 pts (-44.3 pts to -30.0 pts) | 16.4% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.1% vs 45.8%, n=59 | 70.5% vs 52.3%, n=88 | 80.2% vs 57.5%, n=106 |
| age_band | 37.3% vs 32.2%, n=59 | 33.0% vs 36.4%, n=88 | 34.0% vs 29.2%, n=106 |
| affluence | 28.8% vs 57.6%, n=59 | 28.4% vs 47.7%, n=88 | 28.3% vs 46.2%, n=106 |
| bargain_hunter | 55.9% vs 64.4%, n=59 | 76.1% vs 69.3%, n=88 | 69.8% vs 61.3%, n=106 |
| child_under_5 | 93.2% vs 94.9%, n=59 | 95.5% vs 90.9%, n=88 | 90.6% vs 88.7%, n=106 |
| child_5_to_12 | 93.2% vs 88.1%, n=59 | 93.2% vs 94.3%, n=88 | 88.7% vs 85.8%, n=106 |
| teen | 94.9% vs 94.9%, n=59 | 92.0% vs 89.8%, n=88 | 91.5% vs 85.8%, n=106 |
| has_dog | 76.3% vs 72.9%, n=59 | 84.1% vs 67.0%, n=88 | 92.5% vs 50.0%, n=106 |
| has_cat | 88.1% vs 86.4%, n=59 | 84.1% vs 78.4%, n=88 | 92.5% vs 65.1%, n=106 |
| recent_event | 33.9% vs 62.7%, n=59 | 50.0% vs 80.7%, n=88 | 35.8% vs 82.1%, n=106 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.7% (92.8% to 100.0%), n=75 | 98.1% (93.2% to 100.0%), n=103 | +0.6 pts (-5.4 pts to +5.6 pts) |
| unusual share | 90.7% (79.5% to 97.3%), n=75 | 92.2% (84.7% to 97.1%), n=103 | -1.6 pts (-13.4 pts to +9.1 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 54.4% (41.6% to 66.6%), n=57 | 79.1% (72.9% to 84.2%), n=196 | -24.7 pts (-38.5 pts to -10.7 pts) |
| age_band | 33.3% (22.5% to 46.3%), n=57 | 34.7% (28.4% to 41.6%), n=196 | -1.4 pts (-15.6 pts to +13.8 pts) |
| affluence | 24.6% (15.2% to 37.1%), n=57 | 29.6% (23.6% to 36.3%), n=196 | -5.0 pts (-17.3 pts to +8.8 pts) |
| bargain_hunter | 68.4% (55.5% to 79.0%), n=57 | 68.9% (62.1% to 74.9%), n=196 | -0.5 pts (-14.7 pts to +12.9 pts) |
| child_under_5 | 94.7% (85.6% to 98.2%), n=57 | 92.3% (87.8% to 95.3%), n=196 | +2.4 pts (-7.2 pts to +8.9 pts) |
| child_5_to_12 | 89.5% (78.9% to 95.1%), n=57 | 91.8% (87.2% to 94.9%), n=196 | -2.4 pts (-13.4 pts to +6.2 pts) |
| teen | 94.7% (85.6% to 98.2%), n=57 | 91.8% (87.2% to 94.9%), n=196 | +2.9 pts (-6.7 pts to +9.6 pts) |
| has_dog | 84.2% (72.6% to 91.5%), n=57 | 86.2% (80.7% to 90.4%), n=196 | -2.0 pts (-14.3 pts to +8.0 pts) |
| has_cat | 86.0% (74.7% to 92.7%), n=57 | 89.3% (84.2% to 92.9%), n=196 | -3.3 pts (-15.2 pts to +6.3 pts) |
| recent_event | 40.4% (28.6% to 53.3%), n=57 | 40.3% (33.7% to 47.3%), n=196 | +0.0 pts (-13.8 pts to +15.1 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.6 pts, 95% CI -5.4 pts to +5.6 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-24.7 pts, 95% CI -38.5 pts to -10.7 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 17.7% / 20.1% | 17.1% / 18.4% | 13.2% / 23.7% | -2.5 pts (-4.0 pts to -0.9 pts) | -1.0 pts (-3.3 pts to +1.1 pts) |
| Bargain hunter / not | 103 / 197 | 19.2% / 19.0% | 18.8% / 17.1% | 19.3% / 17.4% | -0.3 pts (-1.7 pts to +1.1 pts) | -1.4 pts (-3.6 pts to +0.8 pts) |
| Low affluence / high affluence | 147 / 75 | 19.8% / 16.8% | 19.3% / 14.5% | 18.4% / 15.7% | +0.9 pts (-1.0 pts to +2.7 pts) | -1.8 pts (-4.4 pts to +0.7 pts) |
| Middle affluence / high affluence | 78 / 75 | 19.8% / 16.8% | 17.5% / 14.5% | 19.5% / 15.7% | +2.1 pts (+0.3 pts to +4.0 pts) | +0.0 pts (-2.9 pts to +2.9 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts); middle affluence against high affluence, average miss (+2.1 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 692 | 0.17 (0.09 to 0.26) | 0.50 (0.43 to 0.57) | +0.6 pts (-0.9 pts to +2.0 pts) | +21.6 pts (+18.7 pts to +24.4 pts) |
| `full` | 692 | 0.22 (0.13 to 0.31) | 0.50 (0.43 to 0.57) | +0.1 pts (-1.9 pts to +2.1 pts) | +21.6 pts (+18.7 pts to +24.4 pts) |
| `raw_stats` | 232 | 0.28 (0.16 to 0.40) | 0.46 (0.35 to 0.57) | +0.3 pts (-2.7 pts to +3.8 pts) | +21.6 pts (+15.7 pts to +28.0 pts) |
| `raw_xml` | 232 | 0.15 (0.04 to 0.26) | 0.46 (0.35 to 0.57) | -0.9 pts (-3.8 pts to +2.3 pts) | +21.6 pts (+15.7 pts to +28.0 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.22), and for truly atypical orders it changes by +0.1 pts, less than the +21.6 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 746 | 0.67 (0.63 to 0.72) | 0.141 (0.114 to 0.172) | 5.3% (1.4% to 8.4%) | 0.10 (0.09 to 0.11) | 0.51 (0.44 to 0.57) |
| `product_only` | 746 | 0.72 (0.68 to 0.76) | 0.126 (0.102 to 0.152) | 15.4% (7.9% to 22.1%) | 0.07 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 746 | 0.68 (0.63 to 0.72) | 0.141 (0.114 to 0.172) | 5.6% (-0.7% to 12.5%) | 0.09 (0.08 to 0.10) | 0.61 (0.56 to 0.67) |
| `full` | 746 | 0.74 (0.70 to 0.78) | 0.126 (0.104 to 0.150) | 15.5% (6.5% to 23.0%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.76) |
| `raw_stats` | 253 | 0.74 (0.68 to 0.81) | 0.134 (0.095 to 0.180) | 9.2% (-2.0% to 18.6%) | 0.08 (0.07 to 0.10) | 0.69 (0.61 to 0.75) |
| `raw_xml` | 253 | 0.72 (0.65 to 0.79) | 0.134 (0.094 to 0.181) | 9.2% (-2.1% to 19.1%) | 0.08 (0.07 to 0.10) | 0.66 (0.59 to 0.72) |
| store-wide rate | 746 | 0.50 | 0.149 (0.118 to 0.185) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 746 | 0.66 (0.62 to 0.70) | 0.131 (0.106 to 0.159) | 12.4% (4.6% to 19.0%) | 0.09 (0.08 to 0.10) | 0.50 (0.43 to 0.58) |
| product's own rate | 746 | 0.69 (0.65 to 0.74) | 0.127 (0.102 to 0.152) | 15.1% (7.7% to 22.2%) | 0.07 (0.07 to 0.08) | 0.59 (0.51 to 0.65) |
| product's rate, steadied | 746 | 0.72 (0.68 to 0.76) | 0.126 (0.102 to 0.151) | 15.6% (8.2% to 22.6%) | 0.07 (0.06 to 0.08) | 0.67 (0.62 to 0.72) |
| customer's own rate | 746 | 0.60 (0.55 to 0.64) | 0.148 (0.118 to 0.183) | 0.7% (-5.0% to 5.9%) | 0.11 (0.09 to 0.12) | 0.29 (0.22 to 0.35) |
| regression, ledger only | 746 | 0.72 (0.69 to 0.76) | 0.129 (0.106 to 0.154) | 13.3% (4.3% to 21.8%) | 0.08 (0.07 to 0.09) | 0.69 (0.65 to 0.73) |
| regression, ledger and track record | 746 | 0.74 (0.70 to 0.77) | 0.125 (0.103 to 0.149) | 15.9% (6.0% to 24.8%) | 0.07 (0.06 to 0.07) | 0.73 (0.69 to 0.77) |
| true odds (ceiling) | 746 | 0.80 (0.77 to 0.84) | 0.111 (0.089 to 0.133) | 25.7% (17.0% to 34.1%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 746 | 0.67 | 0.68 | +0.00 (-0.02 to +0.01) | +0.01 (-0.01 to +0.03) | 0.10 | 0.13 |
| `product_only` | 746 | 0.72 | 0.71 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 746 | 0.68 | 0.68 | +0.00 (-0.02 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 746 | 0.74 | 0.72 | +0.02 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, the yes/no question ranks returns better. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 749 | 0 | 151 | 171 / 253 ms (n=730) | 423 |
| `product_only` | 900 | 749 | 0 | 151 | 171 / 264 ms (n=730) | 874 |
| `raw` | 900 | 748 | 0 | 152 | 221 / 481 ms (n=744) | 3,065 |
| `full` | 900 | 747 | 0 | 153 | 239 / 469 ms (n=743) | 3,680 |
| `raw_stats` | 300 | 254 | 0 | 46 | 223 / 485 ms (n=250) | 3,241 |
| `raw_xml` | 300 | 254 | 0 | 46 | 237 / 504 ms (n=250) | 4,183 |
| `persona` | 300 | 253 | 0 | 47 | 250 / 558 ms (n=250) | 4,040 |

- Requests sent, retries included: 3697. Input tokens in all: 8,839,593.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
