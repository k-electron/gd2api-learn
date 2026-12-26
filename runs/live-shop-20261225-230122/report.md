# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 3,385 of 4,500 requests are answered, the last one at 2026-12-26 03:09 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 676.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.4 points; not steadily too high or too low (on average +1.2 pts, 95% CI -0.2 pts to +2.4 pts). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.22 against the category rate (95% CI +0.16 to +0.29). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.05 to +0.17). Against guessing: rank correlation 0.61 (95% CI 0.56 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.11 to +0.21). Against guessing: rank correlation 0.67 (95% CI 0.62 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 95.9% of 73 pairs right, +9.6 pts against the rule (95% CI +0.7 pts to +19.4 pts). On all 162 hinted pairs: 98.1%, +6.8 pts (95% CI +1.9 pts to +13.0 pts). Against guessing: 95.9% of pairs right (95% CI 88.6% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.6% of pairs right where a stereotype is broken, and 97.8% elsewhere: +0.7 pts (95% CI -5.8 pts to +6.2 pts). The same difference for the rule: -2.6 pts. Against guessing: 98.6% of pairs right (95% CI 92.2% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 14.1 points, against 11.2 for established ones). New products: calibration gap 1.8 points (likelihoods vary by 11.3 points, against 12.4 for established ones). Against guessing: rank correlation 0.70 (95% CI 0.61 to 0.77, so the exact figure is uncertain) on orders by new customers; rank correlation 0.72 (95% CI 0.53 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.2%, and 19.0% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 676 | 16.9% | 0.66 (0.61 to 0.71) | 0.51 (0.43 to 0.58) | 5.2% (1.3% to 8.5%) |
| `product_only` | 676 | 16.8% | 0.71 (0.67 to 0.76) | 0.67 (0.62 to 0.71) | 15.8% (8.0% to 22.7%) |
| `raw` | 676 | 16.7% | 0.67 (0.62 to 0.72) | 0.61 (0.56 to 0.67) | 4.9% (-2.0% to 11.8%) |
| `full` | 676 | 19.4% | 0.73 (0.69 to 0.77) | 0.73 (0.69 to 0.76) | 15.7% (6.1% to 24.0%) |
| product's rate, steadied | 676 | 16.8% | 0.71 (0.67 to 0.76) | 0.67 (0.62 to 0.71) | 16.0% (8.0% to 23.1%) |
| regression, ledger and track record | 676 | 18.9% | 0.73 (0.69 to 0.77) | 0.73 (0.69 to 0.76) | 16.1% (5.4% to 24.3%) |
| true odds (ceiling) | 676 | 18.2% | 0.80 (0.77 to 0.84) | 1 | 26.6% (17.4% to 35.4%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +1.2 pts from the true odds (95% CI -0.2 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.7%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.1% of the time (95% CI 69.3% to 77.3%). That is better than guessing. The true odds manage 80.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.21).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 95.9% of the time (n=73), where guessing gives 50% (95% CI 88.6% to 100.0%). That is better than guessing. The model beats a simple rule (difference +9.6 pts, 95% CI +0.7 pts to +19.4 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 21 | 4.4% | 3.3% | 11.7% (0.0% to 41.8%) | +1.1 pts (-0.2 pts to +1.9 pts) |
| 5% to 10% | 135 | 7.7% | 7.0% | 4.8% (0.7% to 13.2%) | +0.7 pts (-0.4 pts to +1.8 pts) |
| 10% to 20% | 225 | 14.6% | 12.7% | 10.5% (5.2% to 18.1%) | +1.9 pts (+0.5 pts to +3.1 pts) |
| 20% to 30% | 128 | 24.7% | 25.6% | 34.3% (18.3% to 49.9%) | -0.9 pts (-4.1 pts to +2.6 pts) |
| 30% to 40% | 106 | 34.4% | 33.6% | 31.0% (17.6% to 45.8%) | +0.8 pts (-3.5 pts to +4.4 pts) |
| 40% to 60% | 56 | 45.6% | 40.7% | 53.6% (30.3% to 79.5%) | +4.9 pts (-4.6 pts to +12.8 pts) |
| 60% to 80% | 5 | 64.6% | 67.2% | 94.6% | -2.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 676 | 16.9% | 18.2% | 19.0% (13.9% to 24.8%) | -1.3 pts (-3.5 pts to +0.7 pts) |
| `product_only` | 676 | 16.8% | 18.2% | 19.0% (13.9% to 24.8%) | -1.4 pts (-2.8 pts to -0.1 pts) |
| `raw` | 676 | 16.7% | 18.2% | 19.0% (13.9% to 24.8%) | -1.5 pts (-3.3 pts to +0.2 pts) |
| `full` | 676 | 19.4% | 18.2% | 19.0% (13.9% to 24.8%) | +1.2 pts (-0.2 pts to +2.4 pts) |
| `raw_stats` | 225 | 17.3% | 17.5% | 18.6% (11.1% to 28.2%) | -0.2 pts (-2.6 pts to +2.1 pts) |
| `raw_xml` | 225 | 17.0% | 17.5% | 18.6% (11.1% to 28.2%) | -0.5 pts (-2.6 pts to +1.6 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 4% / 1% (14) | 4% / 6% / 0% (12) | 4% / 3% / 12% (21) |
| 5% to 10% | 8% / 8% / 7% (73) | 8% / 8% / 6% (209) | 8% / 8% / 10% (122) | 8% / 7% / 5% (135) |
| 10% to 20% | 16% / 16% / 16% (384) | 14% / 15% / 13% (216) | 15% / 16% / 17% (310) | 15% / 13% / 10% (225) |
| 20% to 30% | 23% / 28% / 32% (211) | 24% / 28% / 32% (116) | 24% / 29% / 27% (156) | 25% / 26% / 34% (128) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 44% (87) | 35% / 30% / 40% (48) | 34% / 34% / 31% (106) |
| 40% to 60% | - | 42% / 43% / 55% (34) | 53% / 51% / 55% (21) | 46% / 41% / 54% (56) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 65% / 67% / 95% (5) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 170 | 28.2% (17.9% to 38.1%) | 29.5% (21.5% to 47.5%) |
| Kept | 506 | 14.5% (8.8% to 22.3%) | 10.9% (5.8% to 19.3%) |

The groups overlap: 19.5% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 13.4%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 49.1% | 45.8% | 65.3% | 34.7% | 17.2% (8.2% to 23.3%) | 15.9% | 23.1% |
| 10% | 44.4% | 39.9% | 52.5% | 47.5% | 27.6% (17.0% to 37.5%) | 27.1% | 34.9% |
| 20% | 39.2% | 37.7% | 43.1% | 56.9% | 45.3% (31.1% to 57.9%) | 43.6% | 49.8% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 108 | 19.9% | 19.8% | 17.0% (8.2% to 27.7%) | +0.1 pts (-2.4 pts to +2.8 pts) | 0.72 (0.53 to 0.83) |
| young | 84 | 19.3% | 19.4% | 19.4% (8.6% to 38.0%) | -0.1 pts (-5.2 pts to +3.9 pts) | 0.75 (0.59 to 0.85) |
| established | 484 | 19.3% | 18.1% | 19.1% (14.0% to 25.3%) | +1.2 pts (-0.2 pts to +2.6 pts) | 0.73 (0.68 to 0.77) |
| replaces an earlier version | 115 | 20.3% | 18.4% | 13.5% (4.4% to 34.7%) | +1.9 pts (-2.3 pts to +5.0 pts) | 0.68 (0.56 to 0.77) |
| no earlier version | 561 | 19.3% | 18.2% | 19.4% (14.3% to 25.5%) | +1.1 pts (-0.2 pts to +2.4 pts) | 0.74 (0.70 to 0.78) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 165 past items, 23 returned. Product: 2,088 sold, 6% returned. | 6% | 6% | kept |
| Piping Bag and Tip Kit, 48 Pieces (Bakeware), $13.87. Customer: 45 past items, 1 returned. Product: 7,147 sold, 16% returned. | 8% | 18% | kept |
| Longwear Matte Foundation, 1 oz, New Formula (Makeup), $27.00. Customer: 31 past items, 2 returned. Product: 17 sold, 0% returned. | 11% | 13% | kept |
| Move Well After Sixty (Nonfiction), $14.95. Customer: 46 past items, 5 returned. Product: 33,325 sold, 11% returned. | 13% | 19% | kept |
| Professional Watercolor Half Pans, 36 Colors (Crafts & Art Supplies), $50.40. Customer: 12 past items, 3 returned. Product: 7,072 sold, 9% returned. | 16% | 8% | kept |
| Steel Toe Work Boots, Slip Resistant (Work & Safety Clothing, size 42), $99.95. Customer: 67 past items, 2 returned. Product: 802 sold, 25% returned. | 20% | 10% | kept |
| Carbon Fiber Rollator, 11 lb (Health & Mobility Aids), $429.00. Customer: 1 past item, 0 returned. Product: 921 sold, 20% returned. | 24% | 11% | kept |
| Women's Scrub Set, 4-Way Stretch, 8 Pockets (Work & Safety Clothing, size XXL), $49.99. Customer: 14 past items, 3 returned. Product: no sales old enough to count. | 29% | 55% | kept |
| Smart Indoor Trainer, Direct Drive (Cycling), $449.00. Customer: 6 past items, 3 returned. Product: 130 sold, 28% returned. | 36% | 69% | came back |
| Men's Short Sleeve Snap-Front Shirt (Tops & T-Shirts, size L), $27.95. Customer: 9 past items, 1 returned. Product: 17,444 sold, 45% returned. | 44% | 25% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 676 | +0.11 (+0.05 to +0.17) | +0.01 (-0.03 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 676 | +0.16 (+0.11 to +0.21) | +0.05 (+0.02 to +0.09) | -0.03 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 676 | +0.22 (+0.16 to +0.29) | +0.07 (+0.03 to +0.11) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 676 | +0.07 (+0.03 to +0.10) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 676 | +0.12 (+0.08 to +0.16) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.21).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.16 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI +0.03 to +0.10).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI +0.08 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 108 | +0.03 (-0.08 to +0.17) | +0.07 (-0.05 to +0.19) | +0.12 (+0.00 to +0.25) |
| young | 84 | +0.07 (-0.07 to +0.22) | +0.20 (+0.04 to +0.43) | +0.21 (+0.03 to +0.40) |
| established | 484 | +0.13 (+0.06 to +0.19) | +0.18 (+0.13 to +0.23) | +0.25 (+0.19 to +0.31) |
| replaces an earlier version | 115 | +0.17 (+0.03 to +0.31) | +0.20 (+0.00 to +0.41) | +0.32 (+0.15 to +0.52) |
| no earlier version | 561 | +0.10 (+0.04 to +0.17) | +0.15 (+0.10 to +0.20) | +0.21 (+0.15 to +0.28) |

This run does not show that the track record helps more for established products than at launch (difference +0.11, 95% CI -0.02 to +0.23).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 225 | +0.03 (-0.01 to +0.07) | +0.04 (+0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 225 | +0.00 (-0.03 to +0.03) | +0.01 (-0.01 to +0.03) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 73 | 93.2% (83.5% to 98.6%) | +6.8 pts (-4.3 pts to +17.2 pts) | 162 | 96.3% (91.5% to 98.8%) | +4.9 pts (-1.0 pts to +11.4 pts) |
| `full` | 73 | 95.9% (88.6% to 100.0%) | +9.6 pts (+0.7 pts to +19.4 pts) | 162 | 98.1% (94.7% to 100.0%) | +6.8 pts (+1.9 pts to +13.0 pts) |
| never bought this kind | 73 | 70.5% (59.3% to 79.8%) | -15.8 pts (-24.7 pts to -7.4 pts) | 162 | 85.5% (79.2% to 90.1%) | -5.9 pts (-10.6 pts to -1.1 pts) |
| unusual share | 73 | 86.3% (76.6% to 94.5%) | - | 162 | 91.4% (85.1% to 95.7%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.3% (93.3% to 99.3%), n=150 | 83.3% (54.7% to 100.0%), n=12 | 53.0% (40.9% to 65.2%), n=66 |
| `full` | 98.0% (94.3% to 100.0%), n=150 | 100.0% (75.8% to 100.0%), n=12 | 57.6% (45.2% to 69.1%), n=66 |
| never bought this kind | 88.0% (81.6% to 92.4%), n=150 | 54.2% (28.6% to 77.7%), n=12 | 38.6% (27.8% to 50.7%), n=66 |
| unusual share | 92.7% (86.0% to 97.3%), n=150 | 75.0% (46.8% to 100.0%), n=12 | 46.2% (34.1% to 58.3%), n=66 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (25), `raw_xml` (25).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.61 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 602 | 0.85 (0.82 to 0.88) | +0.08 (+0.03 to +0.12) | +0.20 (+0.15 to +0.25) |
| `full` | 602 | 0.84 (0.81 to 0.88) | +0.07 (+0.03 to +0.11) | +0.19 (+0.14 to +0.24) |
| never bought this kind | 602 | 0.72 (0.68 to 0.76) | -0.05 (-0.08 to -0.03) | +0.07 (+0.01 to +0.13) |
| unusual share | 602 | 0.77 (0.73 to 0.82) | - | +0.12 (+0.06 to +0.18) |
| the order alone | 602 | 0.65 (0.61 to 0.69) | -0.12 (-0.18 to -0.06) | - |

Overall, `full` does better than the rule: AUROC differs by +0.07 (95% CI +0.03 to +0.11). It is clearly better than the order alone (+0.19, 95% CI +0.14 to +0.24).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 198 / 185 | 0.79 (0.74 to 0.84) | +0.14 (+0.08 to +0.21) |
| new to the customer | `full` | 198 / 185 | 0.77 (0.72 to 0.82) | +0.12 (+0.05 to +0.19) |
| new to the customer | never bought this kind | 198 / 185 | 0.58 (0.53 to 0.63) | -0.06 (-0.11 to -0.02) |
| new to the customer | unusual share | 198 / 185 | 0.65 (0.59 to 0.70) | - |
| new to the customer | the order alone | 198 / 185 | 0.70 (0.64 to 0.76) | +0.05 (-0.02 to +0.13) |
| bought before | `raw` | 30 / 189 | 0.85 (0.78 to 0.91) | +0.10 (-0.02 to +0.24) |
| bought before | `full` | 30 / 189 | 0.84 (0.77 to 0.91) | +0.10 (-0.03 to +0.24) |
| bought before | never bought this kind | 30 / 189 | 0.50 | -0.25 (-0.35 to -0.14) |
| bought before | unusual share | 30 / 189 | 0.75 (0.64 to 0.85) | - |
| bought before | the order alone | 30 / 189 | 0.61 (0.52 to 0.70) | -0.13 (-0.27 to +0.02) |

- Subcategory new to the customer: `full` has AUROC 0.77 (95% CI 0.72 to 0.82). It does better than the rule (+0.12, 95% CI +0.05 to +0.19). It is clearly better than the order alone (+0.07, 95% CI +0.01 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.91). It is not clearly better or worse than the rule (+0.10, 95% CI -0.03 to +0.24). It is clearly better than the order alone (+0.23, 95% CI +0.11 to +0.35).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.9% (17.8% to 24.3%), n=326 | 12.8% (7.7% to 18.8%), n=48 | 24.2% (18.9% to 29.1%), n=46 | 18.4% (14.5% to 23.5%), n=28 | 54.9% (51.3% to 58.1%), n=228 |
| `full` | 19.7% (16.6% to 22.9%), n=326 | 11.2% (6.9% to 16.4%), n=48 | 25.7% (20.0% to 31.4%), n=46 | 13.7% (10.7% to 17.5%), n=28 | 51.5% (48.1% to 54.5%), n=228 |

Compared with typical orders in `full`, rated higher: gift (+6.1 pts, 95% CI +0.0 pts to +11.9 pts), atypical (+31.8 pts, 95% CI +27.4 pts to +35.7 pts); rated lower: progression (-8.5 pts, 95% CI -14.6 pts to -2.6 pts), size_slip (-6.0 pts, 95% CI -10.6 pts to -1.6 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.80 to 0.92) | 0.82 (0.77 to 0.88) | 0.88 (0.82 to 0.92) |
| `full` | 0.86 (0.78 to 0.92) | 0.81 (0.74 to 0.87) | 0.89 (0.84 to 0.93) |
| never bought this kind | 0.79 (0.71 to 0.86) | 0.68 (0.61 to 0.76) | 0.74 (0.67 to 0.80) |
| unusual share | 0.81 (0.74 to 0.88) | 0.71 (0.63 to 0.80) | 0.82 (0.75 to 0.88) |
| the order alone | 0.66 (0.57 to 0.73) | 0.63 (0.55 to 0.70) | 0.66 (0.59 to 0.73) |

`full`, established minus new customers: +0.03 (95% CI -0.04 to +0.12). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 225 | 74.2% (68.1% to 79.5%) | 52.9% (woman) | +21.3 pts (+13.8 pts to +28.9 pts) | 50.1% (33.3%) | n/a |
| age_band | 225 | 34.7% (28.8% to 41.1%) | 32.9% (60+) | +1.8 pts (-7.6 pts to +11.6 pts) | 33.8% (25.0%) | n/a |
| affluence | 225 | 26.7% (21.3% to 32.8%) | 51.6% (low) | -24.9 pts (-35.1 pts to -13.8 pts) | 34.1% (33.3%) | n/a |
| bargain_hunter | 225 | 66.7% (60.3% to 72.5%) | 62.7% (no) | +4.0 pts (-0.4 pts to +8.9 pts) | 57.8% (50.0%) | 0.77 (0.70 to 0.83) |
| child_under_5 | 225 | 94.2% (90.4% to 96.6%) | 91.1% (no) | +3.1 pts (-1.3 pts to +8.0 pts) | 94.6% (50.0%) | 0.99 (0.97 to 1.00) |
| child_5_to_12 | 225 | 91.1% (86.7% to 94.2%) | 88.9% (no) | +2.2 pts (-3.1 pts to +7.1 pts) | 84.5% (50.0%) | 0.92 (0.85 to 0.98) |
| teen | 225 | 93.3% (89.3% to 95.9%) | 89.3% (no) | +4.0 pts (+0.9 pts to +7.1 pts) | 72.4% (50.0%) | 0.85 (0.74 to 0.94) |
| has_dog | 225 | 84.9% (79.6% to 89.0%) | 61.3% (no) | +23.6 pts (+17.8 pts to +29.3 pts) | 81.1% (50.0%) | 0.86 (0.81 to 0.91) |
| has_cat | 225 | 88.0% (83.1% to 91.6%) | 74.2% (no) | +13.8 pts (+8.9 pts to +18.7 pts) | 78.4% (50.0%) | 0.78 (0.69 to 0.85) |
| recent_event | 225 | 39.1% (33.0% to 45.6%) | 76.0% (none) | -36.9 pts (-44.0 pts to -29.8 pts) | 16.6% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 46.3%, n=54 | 70.5% vs 51.3%, n=78 | 81.7% vs 58.1%, n=93 |
| age_band | 33.3% vs 29.6%, n=54 | 34.6% vs 39.7%, n=78 | 35.5% vs 29.0%, n=93 |
| affluence | 27.8% vs 59.3%, n=54 | 26.9% vs 50.0%, n=78 | 25.8% vs 48.4%, n=93 |
| bargain_hunter | 51.9% vs 61.1%, n=54 | 74.4% vs 67.9%, n=78 | 68.8% vs 59.1%, n=93 |
| child_under_5 | 94.4% vs 94.4%, n=54 | 97.4% vs 92.3%, n=78 | 91.4% vs 88.2%, n=93 |
| child_5_to_12 | 92.6% vs 87.0%, n=54 | 94.9% vs 94.9%, n=78 | 87.1% vs 84.9%, n=93 |
| teen | 94.4% vs 94.4%, n=54 | 92.3% vs 89.7%, n=78 | 93.5% vs 86.0%, n=93 |
| has_dog | 75.9% vs 72.2%, n=54 | 83.3% vs 67.9%, n=78 | 91.4% vs 49.5%, n=93 |
| has_cat | 87.0% vs 85.2%, n=54 | 84.6% vs 78.2%, n=78 | 91.4% vs 64.5%, n=93 |
| recent_event | 31.5% vs 61.1%, n=54 | 50.0% vs 79.5%, n=78 | 34.4% vs 81.7%, n=93 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.6% (92.2% to 100.0%), n=69 | 97.8% (92.5% to 100.0%), n=93 | +0.7 pts (-5.8 pts to +6.2 pts) |
| unusual share | 89.9% (78.0% to 97.1%), n=69 | 92.5% (84.2% to 97.8%), n=93 | -2.6 pts (-15.2 pts to +8.6 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 54.0% (40.4% to 67.0%), n=50 | 80.0% (73.5% to 85.3%), n=175 | -26.0 pts (-41.6 pts to -11.4 pts) |
| age_band | 34.0% (22.4% to 47.8%), n=50 | 34.9% (28.2% to 42.2%), n=175 | -0.9 pts (-16.2 pts to +14.5 pts) |
| affluence | 18.0% (9.8% to 30.8%), n=50 | 29.1% (22.9% to 36.3%), n=175 | -11.1 pts (-23.5 pts to +3.1 pts) |
| bargain_hunter | 68.0% (54.2% to 79.2%), n=50 | 66.3% (59.0% to 72.9%), n=175 | +1.7 pts (-13.6 pts to +15.9 pts) |
| child_under_5 | 94.0% (83.8% to 97.9%), n=50 | 94.3% (89.8% to 96.9%), n=175 | -0.3 pts (-10.8 pts to +6.6 pts) |
| child_5_to_12 | 88.0% (76.2% to 94.4%), n=50 | 92.0% (87.0% to 95.2%), n=175 | -4.0 pts (-16.2 pts to +5.2 pts) |
| teen | 94.0% (83.8% to 97.9%), n=50 | 93.1% (88.4% to 96.0%), n=175 | +0.9 pts (-9.8 pts to +8.1 pts) |
| has_dog | 84.0% (71.5% to 91.7%), n=50 | 85.1% (79.1% to 89.7%), n=175 | -1.1 pts (-14.4 pts to +10.8 pts) |
| has_cat | 88.0% (76.2% to 94.4%), n=50 | 88.0% (82.4% to 92.0%), n=175 | +0.0 pts (-12.5 pts to +9.5 pts) |
| recent_event | 42.0% (29.4% to 55.8%), n=50 | 38.3% (31.4% to 45.7%), n=175 | +3.7 pts (-11.1 pts to +19.1 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.7 pts, 95% CI -5.8 pts to +6.2 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-26.0 pts, 95% CI -41.6 pts to -11.4 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 94 / 115 | 17.8% / 20.6% | 17.1% / 19.4% | 13.9% / 25.1% | -2.5 pts (-4.1 pts to -0.7 pts) | -0.5 pts (-2.8 pts to +2.0 pts) |
| Bargain hunter / not | 103 / 193 | 19.7% / 19.2% | 19.6% / 17.5% | 19.4% / 18.8% | -0.4 pts (-2.1 pts to +1.2 pts) | -1.6 pts (-4.1 pts to +0.9 pts) |
| Low affluence / high affluence | 146 / 75 | 19.9% / 17.4% | 19.6% / 15.2% | 19.4% / 18.0% | +0.6 pts (-1.3 pts to +2.7 pts) | -1.9 pts (-4.6 pts to +1.0 pts) |
| Middle affluence / high affluence | 75 / 75 | 20.1% / 17.4% | 18.1% / 15.2% | 19.2% / 18.0% | +2.0 pts (-0.2 pts to +4.1 pts) | -0.1 pts (-3.4 pts to +3.3 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 630 | 0.14 (0.07 to 0.21) | 0.53 (0.47 to 0.59) | +1.1 pts (-0.4 pts to +2.6 pts) | +22.8 pts (+20.0 pts to +25.9 pts) |
| `full` | 630 | 0.19 (0.12 to 0.27) | 0.53 (0.47 to 0.59) | +0.8 pts (-1.3 pts to +2.8 pts) | +22.8 pts (+20.0 pts to +25.9 pts) |
| `raw_stats` | 208 | 0.27 (0.15 to 0.39) | 0.49 (0.37 to 0.60) | +0.8 pts (-2.5 pts to +4.1 pts) | +23.4 pts (+16.8 pts to +30.2 pts) |
| `raw_xml` | 208 | 0.15 (0.04 to 0.27) | 0.49 (0.37 to 0.60) | -0.1 pts (-3.1 pts to +3.1 pts) | +23.4 pts (+16.8 pts to +30.2 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.19), and for truly atypical orders it changes by +0.8 pts, less than the +22.8 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 676 | 0.66 (0.61 to 0.71) | 0.148 (0.116 to 0.182) | 5.2% (1.3% to 8.5%) | 0.10 (0.09 to 0.12) | 0.51 (0.43 to 0.58) |
| `product_only` | 676 | 0.71 (0.67 to 0.76) | 0.132 (0.104 to 0.163) | 15.8% (8.0% to 22.7%) | 0.08 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| `raw` | 676 | 0.67 (0.62 to 0.72) | 0.149 (0.117 to 0.182) | 4.9% (-2.0% to 11.8%) | 0.09 (0.08 to 0.11) | 0.61 (0.56 to 0.67) |
| `full` | 676 | 0.73 (0.69 to 0.77) | 0.132 (0.107 to 0.159) | 15.7% (6.1% to 24.0%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.76) |
| `raw_stats` | 225 | 0.74 (0.67 to 0.81) | 0.140 (0.095 to 0.190) | 9.0% (-2.9% to 18.3%) | 0.08 (0.07 to 0.10) | 0.70 (0.63 to 0.76) |
| `raw_xml` | 225 | 0.72 (0.64 to 0.79) | 0.140 (0.095 to 0.189) | 8.7% (-2.9% to 18.6%) | 0.09 (0.07 to 0.10) | 0.67 (0.59 to 0.73) |
| store-wide rate | 676 | 0.50 | 0.156 (0.119 to 0.195) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 676 | 0.66 (0.62 to 0.70) | 0.136 (0.108 to 0.167) | 13.2% (5.0% to 19.9%) | 0.09 (0.08 to 0.10) | 0.51 (0.43 to 0.57) |
| product's own rate | 676 | 0.69 (0.64 to 0.73) | 0.132 (0.105 to 0.163) | 15.5% (7.2% to 22.6%) | 0.08 (0.07 to 0.09) | 0.57 (0.50 to 0.64) |
| product's rate, steadied | 676 | 0.71 (0.67 to 0.76) | 0.131 (0.104 to 0.162) | 16.0% (8.0% to 23.1%) | 0.07 (0.07 to 0.08) | 0.67 (0.62 to 0.71) |
| customer's own rate | 676 | 0.60 (0.55 to 0.65) | 0.156 (0.120 to 0.192) | 0.3% (-5.6% to 6.2%) | 0.11 (0.10 to 0.13) | 0.30 (0.23 to 0.37) |
| regression, ledger only | 676 | 0.72 (0.68 to 0.76) | 0.135 (0.107 to 0.165) | 13.4% (3.7% to 21.1%) | 0.08 (0.07 to 0.09) | 0.70 (0.65 to 0.74) |
| regression, ledger and track record | 676 | 0.73 (0.69 to 0.77) | 0.131 (0.104 to 0.159) | 16.1% (5.4% to 24.3%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.76) |
| true odds (ceiling) | 676 | 0.80 (0.77 to 0.84) | 0.115 (0.092 to 0.141) | 26.6% (17.4% to 35.4%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 676 | 0.66 | 0.66 | +0.00 (-0.01 to +0.02) | +0.01 (-0.01 to +0.04) | 0.10 | 0.13 |
| `product_only` | 676 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.08 | 0.09 |
| `raw` | 676 | 0.67 | 0.67 | -0.01 (-0.03 to +0.02) | +0.03 (+0.00 to +0.05) | 0.09 | 0.14 |
| `full` | 676 | 0.73 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 678 | 0 | 222 | 173 / 255 ms (n=661) | 423 |
| `product_only` | 900 | 678 | 0 | 222 | 174 / 265 ms (n=661) | 874 |
| `raw` | 900 | 677 | 0 | 223 | 226 / 485 ms (n=673) | 3,035 |
| `full` | 900 | 676 | 0 | 224 | 238 / 470 ms (n=672) | 3,643 |
| `raw_stats` | 300 | 226 | 0 | 74 | 229 / 487 ms (n=222) | 3,241 |
| `raw_xml` | 300 | 225 | 0 | 75 | 240 / 512 ms (n=221) | 4,160 |
| `persona` | 300 | 225 | 0 | 75 | 251 / 567 ms (n=222) | 4,043 |

- Requests sent, retries included: 3332. Input tokens in all: 7,896,710.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
