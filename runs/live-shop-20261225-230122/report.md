# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,647 of 4,500 requests are answered, the last one at 2026-12-26 03:29 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 726.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.5 points; not steadily too high or too low (on average +1.4 pts, 95% CI +0.2 pts to +2.5 pts). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.23 against the category rate (95% CI +0.17 to +0.30). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.06 to +0.15). Against guessing: rank correlation 0.61 (95% CI 0.56 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.11 to +0.21). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.2% of 79 pairs right, +10.1 pts against the rule (95% CI +1.4 pts to +19.5 pts). On all 175 hinted pairs: 98.3%, +6.9 pts (95% CI +2.3 pts to +12.7 pts). Against guessing: 96.2% of pairs right (95% CI 89.4% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.6% of pairs right where a stereotype is broken, and 98.0% elsewhere: +0.6 pts (95% CI -5.5 pts to +5.7 pts). The same difference for the rule: -1.5 pts. Against guessing: 98.6% of pairs right (95% CI 92.7% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 13.9 points, against 11.2 for established ones). New products: calibration gap 1.8 points (likelihoods vary by 11.3 points, against 12.1 for established ones). Against guessing: rank correlation 0.70 (95% CI 0.62 to 0.77) on orders by new customers; rank correlation 0.72 (95% CI 0.53 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.8%, and 18.3% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 726 | 16.8% | 0.67 (0.63 to 0.72) | 0.51 (0.45 to 0.57) | 5.3% (1.4% to 8.5%) |
| `product_only` | 726 | 16.6% | 0.72 (0.68 to 0.76) | 0.67 (0.62 to 0.71) | 15.4% (8.0% to 22.6%) |
| `raw` | 726 | 16.6% | 0.68 (0.63 to 0.72) | 0.61 (0.56 to 0.67) | 5.6% (-1.7% to 12.6%) |
| `full` | 726 | 19.1% | 0.74 (0.70 to 0.78) | 0.73 (0.69 to 0.77) | 15.6% (6.7% to 24.1%) |
| product's rate, steadied | 726 | 16.5% | 0.72 (0.68 to 0.76) | 0.67 (0.62 to 0.71) | 15.6% (7.8% to 22.8%) |
| regression, ledger and track record | 726 | 18.6% | 0.74 (0.70 to 0.78) | 0.73 (0.69 to 0.77) | 16.0% (5.5% to 25.3%) |
| true odds (ceiling) | 726 | 17.8% | 0.80 (0.76 to 0.83) | 1 | 25.7% (15.9% to 34.4%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.4 pts from the true odds (95% CI +0.2 pts to +2.5 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.6% of the time (95% CI 69.6% to 77.6%). That is better than guessing. The true odds manage 80.0%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.21).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.2% of the time (n=79), where guessing gives 50% (95% CI 89.4% to 100.0%). That is better than guessing. The model beats a simple rule (difference +10.1 pts, 95% CI +1.4 pts to +19.5 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 22 | 4.4% | 3.3% | 10.6% (0.0% to 39.0%) | +1.1 pts (-0.1 pts to +1.9 pts) |
| 5% to 10% | 145 | 7.6% | 6.8% | 4.5% (0.7% to 12.3%) | +0.8 pts (-0.3 pts to +1.9 pts) |
| 10% to 20% | 244 | 14.6% | 12.6% | 10.5% (5.4% to 17.7%) | +2.1 pts (+0.9 pts to +3.3 pts) |
| 20% to 30% | 138 | 24.6% | 25.1% | 31.9% (18.2% to 46.6%) | -0.5 pts (-3.6 pts to +2.5 pts) |
| 30% to 40% | 110 | 34.4% | 33.3% | 31.0% (17.4% to 45.4%) | +1.0 pts (-2.8 pts to +4.9 pts) |
| 40% to 60% | 60 | 45.6% | 40.9% | 53.7% (28.9% to 77.3%) | +4.8 pts (-4.7 pts to +12.6 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 726 | 16.8% | 17.8% | 18.3% (13.3% to 23.8%) | -0.9 pts (-3.0 pts to +1.0 pts) |
| `product_only` | 726 | 16.6% | 17.8% | 18.3% (13.3% to 23.8%) | -1.2 pts (-2.4 pts to +0.1 pts) |
| `raw` | 726 | 16.6% | 17.8% | 18.3% (13.3% to 23.8%) | -1.2 pts (-3.0 pts to +0.5 pts) |
| `full` | 726 | 19.1% | 17.8% | 18.3% (13.3% to 23.8%) | +1.4 pts (+0.2 pts to +2.5 pts) |
| `raw_stats` | 247 | 17.5% | 17.5% | 18.1% (11.3% to 27.1%) | -0.0 pts (-2.0 pts to +2.1 pts) |
| `raw_xml` | 246 | 17.2% | 17.5% | 18.1% (11.5% to 27.1%) | -0.3 pts (-2.4 pts to +1.7 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (16) | 4% / 5% / 0% (13) | 4% / 3% / 11% (22) |
| 5% to 10% | 8% / 9% / 6% (79) | 7% / 8% / 6% (220) | 8% / 7% / 9% (130) | 8% / 7% / 4% (145) |
| 10% to 20% | 16% / 15% / 15% (412) | 14% / 15% / 13% (235) | 15% / 16% / 16% (334) | 15% / 13% / 11% (244) |
| 20% to 30% | 23% / 27% / 31% (227) | 24% / 27% / 30% (126) | 24% / 29% / 28% (168) | 25% / 25% / 32% (138) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 45% (89) | 35% / 30% / 40% (50) | 34% / 33% / 31% (110) |
| 40% to 60% | - | 43% / 44% / 55% (40) | 53% / 52% / 55% (24) | 46% / 41% / 54% (60) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 182 | 27.6% (19.1% to 38.1%) | 29.5% (20.3% to 47.5%) |
| Kept | 544 | 14.4% (8.8% to 22.1%) | 10.7% (5.7% to 19.3%) |

The groups overlap: 18.9% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 12.3%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.8% | 45.0% | 62.1% | 37.9% | 16.9% (9.1% to 23.3%) | 17.1% | 22.5% |
| 10% | 44.0% | 39.3% | 51.3% | 48.7% | 28.0% (18.9% to 38.4%) | 26.7% | 36.2% |
| 20% | 38.8% | 37.0% | 41.1% | 58.9% | 44.8% (32.7% to 58.3%) | 43.7% | 52.8% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 108 | 19.9% | 19.8% | 17.0% (8.2% to 27.7%) | +0.1 pts (-2.4 pts to +2.8 pts) | 0.72 (0.53 to 0.83) |
| young | 90 | 21.1% | 21.6% | 22.3% (10.7% to 40.8%) | -0.5 pts (-5.2 pts to +3.3 pts) | 0.78 (0.61 to 0.86) |
| established | 528 | 19.0% | 17.6% | 18.3% (13.4% to 24.1%) | +1.4 pts (+0.2 pts to +2.7 pts) | 0.73 (0.68 to 0.77) |
| replaces an earlier version | 115 | 20.3% | 18.4% | 13.5% (4.4% to 34.7%) | +1.9 pts (-2.3 pts to +5.0 pts) | 0.68 (0.56 to 0.77) |
| no earlier version | 611 | 19.0% | 17.7% | 18.6% (13.8% to 24.3%) | +1.3 pts (-0.0 pts to +2.6 pts) | 0.74 (0.70 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Natural Dental Chews, 40 Count (Dogs), $24.99. Customer: 17 past items, 0 returned. Product: 1,682 sold, 7% returned. | 6% | 13% | kept |
| Harvest of Embers, Strategy Board Game, Second Edition (Games & Puzzles), $51.99. Customer: 21 past items, 0 returned. Product: no sales old enough to count. | 8% | 5% | kept |
| Talking Blood Glucose Meter Kit (Health & Mobility Aids), $34.99. Customer: 21 past items, 2 returned. Product: 2,773 sold, 10% returned. | 10% | 5% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $64.99. Customer: 3 past items, 0 returned. Product: 2,388 sold, 9% returned. | 13% | 15% | came back |
| White Noise Machine and Night Light (Nursery), $34.99. Customer: 3 past items, 0 returned. Product: 1,774 sold, 16% returned. | 16% | 64% | came back |
| Console Charging Dock with Cooling Fan (Gaming), $20.29. Customer: 1 past item, 0 returned. Product: 5,583 sold, 18% returned. | 19% | 61% | kept |
| Men's Swim Jammers (Swimming, size L), $26.10. Customer: 22 past items, 7 returned. Product: 1,043 sold, 12% returned. | 24% | 35% | kept |
| Studio Easel, Adjustable, Beechwood (Crafts & Art Supplies), $98.00. Customer: 10 past items, 4 returned. Product: 2,776 sold, 10% returned. | 29% | 18% | kept |
| Smart Indoor Trainer, Direct Drive (Cycling), $449.00. Customer: 6 past items, 3 returned. Product: 130 sold, 28% returned. | 36% | 69% | came back |
| Women's Linen Camp Shirt (Tops & T-Shirts, size XXL), $39.60. Customer: 1 past item, 0 returned. Product: 555 sold, 38% returned. | 45% | 68% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 726 | +0.10 (+0.06 to +0.15) | +0.00 (-0.04 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 726 | +0.16 (+0.11 to +0.21) | +0.05 (+0.01 to +0.08) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 726 | +0.22 (+0.17 to +0.27) | +0.06 (+0.02 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 726 | +0.06 (+0.03 to +0.10) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 726 | +0.12 (+0.08 to +0.15) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.21).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.17 to +0.27).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.10).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.08 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 108 | +0.03 (-0.08 to +0.17) | +0.07 (-0.05 to +0.19) | +0.12 (+0.00 to +0.25) |
| young | 90 | +0.09 (-0.05 to +0.22) | +0.19 (+0.05 to +0.39) | +0.20 (+0.04 to +0.39) |
| established | 528 | +0.12 (+0.06 to +0.19) | +0.18 (+0.13 to +0.22) | +0.25 (+0.19 to +0.31) |
| replaces an earlier version | 115 | +0.17 (+0.03 to +0.31) | +0.20 (+0.00 to +0.41) | +0.32 (+0.15 to +0.52) |
| no earlier version | 611 | +0.10 (+0.04 to +0.16) | +0.15 (+0.10 to +0.19) | +0.21 (+0.15 to +0.26) |

This run does not show that the track record helps more for established products than at launch (difference +0.11, 95% CI -0.01 to +0.23).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 247 | +0.02 (-0.02 to +0.06) | +0.04 (+0.02 to +0.07) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 246 | +0.00 (-0.03 to +0.03) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 79 | 93.7% (84.6% to 98.7%) | +7.6 pts (-3.0 pts to +17.5 pts) | 175 | 96.6% (92.1% to 99.4%) | +5.1 pts (-0.5 pts to +11.2 pts) |
| `full` | 79 | 96.2% (89.4% to 100.0%) | +10.1 pts (+1.4 pts to +19.5 pts) | 175 | 98.3% (95.1% to 100.0%) | +6.9 pts (+2.3 pts to +12.7 pts) |
| never bought this kind | 79 | 71.5% (60.8% to 80.3%) | -14.6 pts (-22.9 pts to -6.9 pts) | 175 | 86.0% (80.1% to 90.4%) | -5.4 pts (-9.8 pts to -1.1 pts) |
| unusual share | 79 | 86.1% (76.8% to 93.7%) | - | 175 | 91.4% (85.6% to 96.0%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.5% (93.9% to 99.4%), n=163 | 83.3% (54.7% to 100.0%), n=12 | 54.3% (40.0% to 65.9%), n=70 |
| `full` | 98.2% (94.7% to 100.0%), n=163 | 100.0% (75.8% to 100.0%), n=12 | 58.6% (46.9% to 70.0%), n=70 |
| never bought this kind | 88.3% (82.5% to 92.4%), n=163 | 54.2% (28.6% to 77.7%), n=12 | 40.0% (29.3% to 51.7%), n=70 |
| unusual share | 92.6% (86.5% to 96.9%), n=163 | 75.0% (46.8% to 100.0%), n=12 | 48.6% (37.2% to 60.0%), n=70 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (28), `raw_xml` (28).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.60 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 643 | 0.85 (0.81 to 0.88) | +0.07 (+0.03 to +0.11) | +0.20 (+0.15 to +0.25) |
| `full` | 643 | 0.84 (0.81 to 0.87) | +0.07 (+0.03 to +0.10) | +0.19 (+0.14 to +0.25) |
| never bought this kind | 643 | 0.72 (0.69 to 0.77) | -0.05 (-0.07 to -0.03) | +0.08 (+0.02 to +0.14) |
| unusual share | 643 | 0.77 (0.73 to 0.82) | - | +0.13 (+0.06 to +0.19) |
| the order alone | 643 | 0.65 (0.60 to 0.69) | -0.13 (-0.19 to -0.06) | - |

Overall, `full` does better than the rule: AUROC differs by +0.07 (95% CI +0.03 to +0.10). It is clearly better than the order alone (+0.19, 95% CI +0.14 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 215 / 197 | 0.78 (0.72 to 0.83) | +0.14 (+0.07 to +0.20) |
| new to the customer | `full` | 215 / 197 | 0.76 (0.71 to 0.82) | +0.12 (+0.05 to +0.19) |
| new to the customer | never bought this kind | 215 / 197 | 0.58 (0.53 to 0.63) | -0.06 (-0.11 to -0.02) |
| new to the customer | unusual share | 215 / 197 | 0.64 (0.59 to 0.69) | - |
| new to the customer | the order alone | 215 / 197 | 0.70 (0.64 to 0.76) | +0.06 (-0.02 to +0.14) |
| bought before | `raw` | 30 / 201 | 0.85 (0.78 to 0.91) | +0.10 (-0.04 to +0.23) |
| bought before | `full` | 30 / 201 | 0.84 (0.77 to 0.90) | +0.09 (-0.05 to +0.24) |
| bought before | never bought this kind | 30 / 201 | 0.50 | -0.25 (-0.35 to -0.14) |
| bought before | unusual share | 30 / 201 | 0.75 (0.64 to 0.85) | - |
| bought before | the order alone | 30 / 201 | 0.62 (0.52 to 0.71) | -0.14 (-0.26 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.82). It does better than the rule (+0.12, 95% CI +0.05 to +0.19). It is not clearly different from the order alone (+0.07, 95% CI +0.00 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.90). It is not clearly better or worse than the rule (+0.09, 95% CI -0.05 to +0.24). It is clearly better than the order alone (+0.22, 95% CI +0.10 to +0.35).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.3% (18.1% to 24.9%), n=348 | 13.1% (8.1% to 19.1%), n=50 | 24.2% (19.4% to 29.6%), n=52 | 23.1% (14.9% to 33.7%), n=31 | 54.9% (51.8% to 58.0%), n=245 |
| `full` | 20.1% (16.8% to 23.6%), n=348 | 11.3% (7.3% to 16.2%), n=50 | 26.2% (20.7% to 32.2%), n=52 | 18.1% (10.6% to 28.8%), n=31 | 51.7% (48.6% to 54.6%), n=245 |

Compared with typical orders in `full`, rated higher: gift (+6.1 pts, 95% CI +0.1 pts to +12.2 pts), atypical (+31.6 pts, 95% CI +27.5 pts to +35.9 pts); rated lower: progression (-8.8 pts, 95% CI -13.9 pts to -3.0 pts); not clearly different: size_slip (-2.0 pts, 95% CI -10.2 pts to +8.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.80 to 0.92) | 0.82 (0.77 to 0.88) | 0.87 (0.82 to 0.91) |
| `full` | 0.85 (0.78 to 0.91) | 0.81 (0.75 to 0.87) | 0.88 (0.83 to 0.93) |
| never bought this kind | 0.78 (0.71 to 0.86) | 0.69 (0.61 to 0.77) | 0.73 (0.67 to 0.80) |
| unusual share | 0.80 (0.73 to 0.87) | 0.72 (0.64 to 0.80) | 0.82 (0.76 to 0.87) |
| the order alone | 0.65 (0.57 to 0.73) | 0.62 (0.54 to 0.70) | 0.67 (0.60 to 0.73) |

`full`, established minus new customers: +0.02 (95% CI -0.06 to +0.11). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 247 | 74.1% (68.3% to 79.2%) | 53.4% (woman) | +20.6 pts (+13.8 pts to +27.9 pts) | 50.0% (33.3%) | n/a |
| age_band | 247 | 34.4% (28.8% to 40.5%) | 32.4% (60+) | +2.0 pts (-7.3 pts to +10.9 pts) | 33.5% (25.0%) | n/a |
| affluence | 247 | 28.3% (23.1% to 34.3%) | 49.4% (low) | -21.1 pts (-31.6 pts to -11.3 pts) | 34.8% (33.3%) | n/a |
| bargain_hunter | 247 | 68.4% (62.4% to 73.9%) | 64.4% (no) | +4.0 pts (-0.4 pts to +8.1 pts) | 58.2% (50.0%) | 0.78 (0.72 to 0.84) |
| child_under_5 | 247 | 93.1% (89.3% to 95.7%) | 91.1% (no) | +2.0 pts (-2.4 pts to +6.5 pts) | 90.1% (50.0%) | 0.98 (0.95 to 1.00) |
| child_5_to_12 | 247 | 91.1% (86.9% to 94.0%) | 89.1% (no) | +2.0 pts (-2.8 pts to +7.3 pts) | 83.6% (50.0%) | 0.90 (0.81 to 0.97) |
| teen | 247 | 92.7% (88.8% to 95.3%) | 89.5% (no) | +3.2 pts (+0.4 pts to +6.5 pts) | 70.5% (50.0%) | 0.85 (0.76 to 0.93) |
| has_dog | 247 | 85.4% (80.5% to 89.3%) | 61.5% (no) | +23.9 pts (+18.2 pts to +29.1 pts) | 81.6% (50.0%) | 0.86 (0.81 to 0.91) |
| has_cat | 247 | 88.3% (83.6% to 91.7%) | 74.9% (no) | +13.4 pts (+8.5 pts to +18.6 pts) | 78.8% (50.0%) | 0.79 (0.70 to 0.86) |
| recent_event | 247 | 39.7% (33.8% to 45.9%) | 76.9% (none) | -37.2 pts (-44.9 pts to -30.0 pts) | 16.4% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 64.9% vs 45.6%, n=57 | 71.3% vs 52.9%, n=87 | 81.6% vs 58.3%, n=103 |
| age_band | 36.8% vs 29.8%, n=57 | 33.3% vs 36.8%, n=87 | 34.0% vs 30.1%, n=103 |
| affluence | 28.1% vs 57.9%, n=57 | 28.7% vs 47.1%, n=87 | 28.2% vs 46.6%, n=103 |
| bargain_hunter | 54.4% vs 63.2%, n=57 | 75.9% vs 69.0%, n=87 | 69.9% vs 61.2%, n=103 |
| child_under_5 | 94.7% vs 94.7%, n=57 | 95.4% vs 90.8%, n=87 | 90.3% vs 89.3%, n=103 |
| child_5_to_12 | 93.0% vs 87.7%, n=57 | 93.1% vs 94.3%, n=87 | 88.3% vs 85.4%, n=103 |
| teen | 94.7% vs 94.7%, n=57 | 92.0% vs 89.7%, n=87 | 92.2% vs 86.4%, n=103 |
| has_dog | 75.4% vs 71.9%, n=57 | 83.9% vs 66.7%, n=87 | 92.2% vs 51.5%, n=103 |
| has_cat | 87.7% vs 86.0%, n=57 | 83.9% vs 78.2%, n=87 | 92.2% vs 66.0%, n=103 |
| recent_event | 33.3% vs 63.2%, n=57 | 49.4% vs 80.5%, n=87 | 35.0% vs 81.6%, n=103 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.6% (92.7% to 100.0%), n=74 | 98.0% (93.1% to 100.0%), n=101 | +0.6 pts (-5.5 pts to +5.7 pts) |
| unusual share | 90.5% (79.3% to 97.3%), n=74 | 92.1% (84.3% to 97.0%), n=101 | -1.5 pts (-13.5 pts to +7.9 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 55.4% (42.4% to 67.6%), n=56 | 79.6% (73.3% to 84.7%), n=191 | -24.2 pts (-38.1 pts to -10.0 pts) |
| age_band | 33.9% (22.9% to 47.0%), n=56 | 34.6% (28.2% to 41.5%), n=191 | -0.6 pts (-15.4 pts to +13.9 pts) |
| affluence | 23.2% (14.1% to 35.8%), n=56 | 29.8% (23.8% to 36.7%), n=191 | -6.6 pts (-18.5 pts to +7.3 pts) |
| bargain_hunter | 69.6% (56.7% to 80.1%), n=56 | 68.1% (61.2% to 74.3%), n=191 | +1.6 pts (-13.1 pts to +14.4 pts) |
| child_under_5 | 94.6% (85.4% to 98.2%), n=56 | 92.7% (88.1% to 95.6%), n=191 | +2.0 pts (-7.7 pts to +8.5 pts) |
| child_5_to_12 | 89.3% (78.5% to 95.0%), n=56 | 91.6% (86.8% to 94.8%), n=191 | -2.3 pts (-13.5 pts to +5.8 pts) |
| teen | 94.6% (85.4% to 98.2%), n=56 | 92.1% (87.4% to 95.2%), n=191 | +2.5 pts (-7.2 pts to +8.8 pts) |
| has_dog | 83.9% (72.2% to 91.3%), n=56 | 85.9% (80.2% to 90.1%), n=191 | -1.9 pts (-14.4 pts to +8.1 pts) |
| has_cat | 85.7% (74.3% to 92.6%), n=56 | 89.0% (83.8% to 92.7%), n=191 | -3.3 pts (-15.3 pts to +6.5 pts) |
| recent_event | 41.1% (29.2% to 54.1%), n=56 | 39.3% (32.6% to 46.3%), n=191 | +1.8 pts (-12.6 pts to +16.5 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.6 pts, 95% CI -5.5 pts to +5.7 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-24.2 pts, 95% CI -38.1 pts to -10.0 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 96 / 116 | 17.5% / 20.2% | 16.7% / 18.7% | 13.2% / 24.2% | -2.6 pts (-4.2 pts to -0.8 pts) | -0.8 pts (-3.2 pts to +1.6 pts) |
| Bargain hunter / not | 103 / 196 | 19.3% / 19.0% | 19.0% / 17.2% | 19.4% / 17.8% | -0.5 pts (-1.9 pts to +1.2 pts) | -1.5 pts (-3.7 pts to +0.9 pts) |
| Low affluence / high affluence | 147 / 75 | 19.8% / 16.7% | 19.5% / 14.5% | 19.0% / 15.7% | +0.9 pts (-0.9 pts to +2.6 pts) | -1.9 pts (-4.5 pts to +0.5 pts) |
| Middle affluence / high affluence | 77 / 75 | 20.0% / 16.7% | 17.6% / 14.5% | 19.6% / 15.7% | +2.2 pts (+0.2 pts to +4.0 pts) | +0.1 pts (-2.7 pts to +3.0 pts) |

Clear differences: buys a lot against buys little, average miss (-2.6 pts); middle affluence against high affluence, average miss (+2.2 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 674 | 0.17 (0.09 to 0.25) | 0.51 (0.44 to 0.57) | +0.7 pts (-0.8 pts to +2.1 pts) | +21.8 pts (+19.0 pts to +24.8 pts) |
| `full` | 674 | 0.22 (0.13 to 0.31) | 0.51 (0.44 to 0.57) | +0.3 pts (-1.7 pts to +2.3 pts) | +21.8 pts (+19.0 pts to +24.8 pts) |
| `raw_stats` | 227 | 0.28 (0.16 to 0.40) | 0.48 (0.35 to 0.58) | +0.5 pts (-2.6 pts to +3.4 pts) | +22.1 pts (+15.6 pts to +28.3 pts) |
| `raw_xml` | 226 | 0.15 (0.04 to 0.26) | 0.48 (0.37 to 0.58) | -0.8 pts (-3.9 pts to +2.0 pts) | +22.4 pts (+16.1 pts to +28.8 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.22), and for truly atypical orders it changes by +0.3 pts, less than the +21.8 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 726 | 0.67 (0.63 to 0.72) | 0.143 (0.112 to 0.174) | 5.3% (1.4% to 8.5%) | 0.10 (0.09 to 0.11) | 0.51 (0.45 to 0.57) |
| `product_only` | 726 | 0.72 (0.68 to 0.76) | 0.128 (0.101 to 0.156) | 15.4% (8.0% to 22.6%) | 0.07 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 726 | 0.68 (0.63 to 0.72) | 0.143 (0.114 to 0.175) | 5.6% (-1.7% to 12.6%) | 0.09 (0.08 to 0.10) | 0.61 (0.56 to 0.67) |
| `full` | 726 | 0.74 (0.70 to 0.78) | 0.128 (0.103 to 0.154) | 15.6% (6.7% to 24.1%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.77) |
| `raw_stats` | 247 | 0.74 (0.68 to 0.81) | 0.136 (0.096 to 0.182) | 9.3% (-1.9% to 18.0%) | 0.08 (0.07 to 0.10) | 0.69 (0.61 to 0.75) |
| `raw_xml` | 246 | 0.72 (0.65 to 0.79) | 0.136 (0.097 to 0.182) | 9.2% (-1.5% to 18.7%) | 0.08 (0.07 to 0.10) | 0.66 (0.58 to 0.72) |
| store-wide rate | 726 | 0.50 | 0.151 (0.116 to 0.188) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 726 | 0.66 (0.62 to 0.70) | 0.133 (0.107 to 0.161) | 12.4% (4.4% to 19.2%) | 0.09 (0.08 to 0.10) | 0.50 (0.43 to 0.56) |
| product's own rate | 726 | 0.69 (0.65 to 0.74) | 0.128 (0.101 to 0.156) | 15.1% (7.3% to 22.4%) | 0.07 (0.07 to 0.08) | 0.58 (0.51 to 0.65) |
| product's rate, steadied | 726 | 0.72 (0.68 to 0.76) | 0.128 (0.101 to 0.155) | 15.6% (7.8% to 22.8%) | 0.07 (0.06 to 0.08) | 0.67 (0.62 to 0.71) |
| customer's own rate | 726 | 0.60 (0.55 to 0.65) | 0.150 (0.117 to 0.185) | 0.9% (-5.2% to 6.6%) | 0.11 (0.10 to 0.13) | 0.29 (0.22 to 0.36) |
| regression, ledger only | 726 | 0.72 (0.68 to 0.76) | 0.131 (0.106 to 0.158) | 13.5% (3.7% to 22.3%) | 0.08 (0.07 to 0.09) | 0.69 (0.64 to 0.74) |
| regression, ledger and track record | 726 | 0.74 (0.70 to 0.78) | 0.127 (0.103 to 0.153) | 16.0% (5.5% to 25.3%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.77) |
| true odds (ceiling) | 726 | 0.80 (0.76 to 0.83) | 0.112 (0.089 to 0.137) | 25.7% (15.9% to 34.4%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 726 | 0.67 | 0.67 | +0.00 (-0.02 to +0.01) | +0.01 (-0.01 to +0.04) | 0.10 | 0.13 |
| `product_only` | 726 | 0.72 | 0.71 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 726 | 0.68 | 0.68 | +0.00 (-0.03 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 726 | 0.74 | 0.72 | +0.02 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, the yes/no question ranks returns better. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 727 | 0 | 173 | 172 / 254 ms (n=709) | 423 |
| `product_only` | 900 | 727 | 0 | 173 | 172 / 263 ms (n=709) | 873 |
| `raw` | 900 | 726 | 0 | 174 | 221 / 484 ms (n=722) | 3,040 |
| `full` | 900 | 727 | 0 | 173 | 237 / 469 ms (n=723) | 3,659 |
| `raw_stats` | 300 | 247 | 0 | 53 | 221 / 487 ms (n=243) | 3,206 |
| `raw_xml` | 300 | 246 | 0 | 54 | 234 / 506 ms (n=242) | 4,108 |
| `persona` | 300 | 247 | 0 | 53 | 250 / 558 ms (n=244) | 4,022 |

- Requests sent, retries included: 3592. Input tokens in all: 8,525,845.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
