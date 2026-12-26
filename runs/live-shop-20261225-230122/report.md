# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,714 of 4,500 requests are answered, the last one at 2026-12-26 01:10 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 337.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.4 points; not steadily too high or too low (on average +0.8 pts, 95% CI -0.9 pts to +2.4 pts). Against guessing: rank correlation 0.75 (95% CI 0.70 to 0.80) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.04), +0.24 against the category rate (95% CI +0.14 to +0.36). Against guessing: rank correlation 0.75 (95% CI 0.70 to 0.80) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.03 to +0.19). Against guessing: rank correlation 0.66 (95% CI 0.58 to 0.72) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.07 to +0.20). Against guessing: rank correlation 0.69 (95% CI 0.61 to 0.75) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 97.3% of 37 pairs right, +13.5 pts against the rule (95% CI +2.3 pts to +28.1 pts). On all 81 hinted pairs: 98.8%, +9.9 pts (95% CI +3.4 pts to +19.6 pts). Against guessing: 97.3% of pairs right (95% CI 86.2% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.0% elsewhere: +2.0 pts (95% CI -9.5 pts to +10.3 pts). The same difference for the rule: -8.8 pts. Against guessing: 100.0% of pairs right (95% CI 88.6% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.6 points (likelihoods vary by 12.7 points, against 11.1 for established ones). New products: calibration gap 1.9 points (likelihoods vary by 12.3 points, against 11.7 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.55 to 0.80, so the exact figure is uncertain) on orders by new customers; rank correlation 0.63 (95% CI 0.36 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.2%, and 18.6% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 337 | 16.3% | 0.66 (0.59 to 0.73) | 0.55 (0.45 to 0.64) | 3.2% (-1.9% to 7.5%) |
| `product_only` | 337 | 16.4% | 0.70 (0.63 to 0.77) | 0.69 (0.61 to 0.75) | 11.0% (-1.0% to 21.3%) |
| `raw` | 337 | 16.1% | 0.66 (0.59 to 0.72) | 0.66 (0.58 to 0.72) | 4.2% (-4.1% to 12.1%) |
| `full` | 337 | 19.0% | 0.73 (0.66 to 0.79) | 0.75 (0.70 to 0.80) | 13.2% (-0.2% to 23.4%) |
| product's rate, steadied | 337 | 16.5% | 0.70 (0.64 to 0.77) | 0.68 (0.61 to 0.74) | 11.3% (-1.0% to 22.5%) |
| regression, ledger and track record | 337 | 18.2% | 0.71 (0.65 to 0.77) | 0.75 (0.69 to 0.79) | 10.9% (-4.1% to 22.7%) |
| true odds (ceiling) | 337 | 18.2% | 0.82 (0.76 to 0.87) | 1 | 24.5% (9.5% to 37.0%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.8 pts from the true odds (95% CI -0.9 pts to +2.4 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 13.2%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.7% of the time (95% CI 66.0% to 78.8%). That is better than guessing. The true odds manage 81.8%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.03 to +0.19).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.07 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.3% of the time (n=37), where guessing gives 50% (95% CI 86.2% to 100.0%). That is better than guessing. The model beats a simple rule (difference +13.5 pts, 95% CI +2.3 pts to +28.1 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 11 | 4.6% | 3.1% | 22.4% (0.0% to 66.8%) | +1.5 pts (-0.1 pts to +2.0 pts) |
| 5% to 10% | 74 | 7.5% | 6.3% | 3.6% (0.1% to 16.2%) | +1.2 pts (-0.1 pts to +2.4 pts) |
| 10% to 20% | 103 | 14.4% | 12.3% | 10.1% (1.7% to 22.6%) | +2.1 pts (+0.3 pts to +3.8 pts) |
| 20% to 30% | 57 | 25.1% | 27.0% | 36.5% (16.5% to 58.4%) | -1.9 pts (-6.1 pts to +2.4 pts) |
| 30% to 40% | 63 | 34.4% | 34.5% | 31.8% (11.4% to 53.2%) | -0.1 pts (-5.1 pts to +5.6 pts) |
| 40% to 60% | 26 | 43.2% | 41.9% | 46.5% (12.6% to 87.0%) | +1.3 pts (-16.2 pts to +15.9 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 337 | 16.3% | 18.2% | 18.6% (11.5% to 26.8%) | -1.9 pts (-4.9 pts to +0.7 pts) |
| `product_only` | 337 | 16.4% | 18.2% | 18.6% (11.5% to 26.8%) | -1.8 pts (-3.5 pts to -0.2 pts) |
| `raw` | 337 | 16.1% | 18.2% | 18.6% (11.5% to 26.8%) | -2.1 pts (-5.0 pts to +0.6 pts) |
| `full` | 337 | 19.0% | 18.2% | 18.6% (11.5% to 26.8%) | +0.8 pts (-0.9 pts to +2.4 pts) |
| `raw_stats` | 121 | 16.7% | 16.4% | 13.1% (5.4% to 25.6%) | +0.3 pts (-3.4 pts to +3.7 pts) |
| `raw_xml` | 120 | 16.1% | 16.4% | 13.1% (5.3% to 25.7%) | -0.3 pts (-3.6 pts to +2.5 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 7% / 4% (11) | 4% / 7% / 0% (8) | 5% / 3% / 22% (11) |
| 5% to 10% | 8% / 7% / 6% (47) | 8% / 8% / 9% (112) | 8% / 6% / 8% (65) | 8% / 6% / 4% (74) |
| 10% to 20% | 16% / 17% / 18% (190) | 14% / 16% / 18% (89) | 14% / 18% / 20% (154) | 14% / 12% / 10% (103) |
| 20% to 30% | 23% / 30% / 30% (95) | 24% / 28% / 23% (50) | 23% / 28% / 24% (74) | 25% / 27% / 37% (57) |
| 30% to 40% | 31% / 48% / 26% (5) | 34% / 37% / 38% (64) | 35% / 28% / 31% (24) | 34% / 34% / 32% (63) |
| 40% to 60% | - | 42% / 53% / 59% (11) | 50% / 46% / 48% (10) | 43% / 42% / 46% (26) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 82 | 27.6% (16.3% to 38.1%) | 28.0% (22.4% to 46.3%) |
| Kept | 255 | 14.4% (8.5% to 24.3%) | 10.6% (5.6% to 19.7%) |

The groups overlap: 22.8% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 16.0%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.9% | 44.6% | 51.1% | 48.9% | 13.7% (4.4% to 26.5%) | 10.9% | 22.0% |
| 10% | 41.2% | 39.3% | 50.0% | 50.0% | 26.9% (13.8% to 43.7%) | 20.4% | 32.2% |
| 20% | 37.6% | 37.9% | 41.2% | 58.8% | 44.3% (24.6% to 62.7%) | 37.3% | 48.5% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 69 | 21.9% | 21.8% | 16.4% (6.6% to 31.5%) | +0.1 pts (-2.6 pts to +3.0 pts) | 0.63 (0.36 to 0.83) |
| young | 35 | 15.7% | 13.1% | 10.9% (0.4% to 27.3%) | +2.6 pts (+0.4 pts to +4.8 pts) | 0.83 (0.62 to 0.92) |
| established | 233 | 18.9% | 18.1% | 18.9% (11.1% to 27.8%) | +0.8 pts (-1.1 pts to +2.5 pts) | 0.75 (0.69 to 0.80) |
| replaces an earlier version | 54 | 22.1% | 19.8% | 13.7% (2.6% to 48.0%) | +2.3 pts (-1.2 pts to +5.1 pts) | 0.76 (0.58 to 0.87) |
| no earlier version | 283 | 18.8% | 18.1% | 18.9% (12.0% to 27.5%) | +0.7 pts (-1.0 pts to +2.4 pts) | 0.76 (0.70 to 0.80) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Laundry Detergent Sheets, 120 Loads (Household Supplies), $19.99. Customer: 340 past items, 35 returned. Product: 35 sold, 6% returned. | 5% | 5% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $13.99. Customer: 10 past items, 1 returned. Product: 59 sold, 10% returned. | 8% | 11% | kept |
| Suction-Free Bath Grab Bars, 2-Pack (Health & Mobility Aids), $26.59. Customer: 34 past items, 1 returned. Product: 3,721 sold, 10% returned. | 10% | 16% | came back |
| Tough Rubber Chew Toy (Dogs), $13.99. Customer: 7 past items, 2 returned. Product: 4,450 sold, 6% returned. | 12% | 33% | came back |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 6 past items, 1 returned. Product: 11,067 sold, 13% returned. | 16% | 47% | kept |
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $21.24. Customer: 10 past items, 4 returned. Product: 7,562 sold, 9% returned. | 20% | 43% | kept |
| Mosaic Sticker Art Kit, 8 Pictures (Games & Building Toys), $8.00. Customer: 359 past items, 60 returned. Product: no sales old enough to count. | 25% | 16% | kept |
| Double Electric Breast Pump, Rechargeable, 2nd Gen (Feeding), $119.00. Customer: 11 past items, 2 returned. Product: 16 sold, 12% returned. | 31% | 19% | kept |
| Men's Corduroy Overshirt (Tops & T-Shirts, size S), $64.00. Customer: 19 past items, 3 returned. Product: no sales old enough to count. | 37% | 55% | came back |
| Women's Elastic Waist Twill Pants (Pants & Jeans, size L), $19.46. Customer: 260 past items, 22 returned. Product: 4,699 sold, 35% returned. | 44% | 31% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 337 | +0.11 (+0.03 to +0.19) | +0.00 (-0.06 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 337 | +0.14 (+0.07 to +0.20) | +0.04 (+0.00 to +0.08) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 337 | +0.20 (+0.13 to +0.29) | +0.06 (+0.01 to +0.12) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 337 | +0.07 (+0.02 to +0.12) | +0.02 (-0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 337 | +0.09 (+0.04 to +0.14) | +0.07 (+0.02 to +0.11) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.03 to +0.19).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.07 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.20 (95% CI +0.13 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI +0.02 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.04 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 69 | +0.03 (-0.13 to +0.23) | -0.01 (-0.16 to +0.15) | +0.05 (-0.13 to +0.25) |
| young | 35 | +0.07 (-0.19 to +0.34) | +0.07 (-0.05 to +0.24) | +0.16 (-0.07 to +0.45) |
| established | 233 | +0.15 (+0.06 to +0.25) | +0.19 (+0.11 to +0.29) | +0.26 (+0.17 to +0.36) |
| replaces an earlier version | 54 | +0.18 (-0.01 to +0.41) | +0.04 (-0.12 to +0.21) | +0.29 (+0.10 to +0.49) |
| no earlier version | 283 | +0.11 (+0.02 to +0.20) | +0.15 (+0.08 to +0.23) | +0.20 (+0.11 to +0.29) |

It helps more for established products than at launch (difference +0.21, 95% CI +0.02 to +0.37).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 121 | +0.01 (-0.03 to +0.06) | +0.02 (-0.01 to +0.07) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 120 | +0.00 (-0.03 to +0.03) | +0.02 (-0.02 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 37 | 91.9% (74.7% to 100.0%) | +8.1 pts (-10.1 pts to +23.7 pts) | 81 | 96.3% (87.0% to 100.0%) | +7.4 pts (-2.8 pts to +17.4 pts) |
| `full` | 37 | 97.3% (86.2% to 100.0%) | +13.5 pts (+2.3 pts to +28.1 pts) | 81 | 98.8% (93.3% to 100.0%) | +9.9 pts (+3.4 pts to +19.6 pts) |
| never bought this kind | 37 | 67.6% (51.5% to 80.4%) | -16.2 pts (-27.5 pts to -5.8 pts) | 81 | 83.3% (73.8% to 89.9%) | -5.6 pts (-12.2 pts to +1.3 pts) |
| unusual share | 37 | 83.8% (68.5% to 94.6%) | - | 81 | 88.9% (78.9% to 95.1%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.7% (92.7% to 100.0%), n=75 | 66.7%, n=6 | 58.6% (40.6% to 75.9%), n=29 |
| `full` | 98.7% (92.7% to 100.0%), n=75 | 100.0%, n=6 | 55.2% (37.5% to 72.4%), n=29 |
| never bought this kind | 86.0% (76.4% to 92.1%), n=75 | 50.0%, n=6 | 36.2% (21.3% to 54.3%), n=29 |
| unusual share | 90.7% (79.9% to 97.3%), n=75 | 66.7%, n=6 | 46.6% (29.9% to 64.0%), n=29 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (15), `raw_xml` (15).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.59 to 0.72). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 302 | 0.88 (0.84 to 0.91) | +0.12 (+0.07 to +0.18) | +0.22 (+0.15 to +0.30) |
| `full` | 302 | 0.87 (0.83 to 0.91) | +0.11 (+0.05 to +0.17) | +0.21 (+0.14 to +0.29) |
| never bought this kind | 302 | 0.71 (0.65 to 0.77) | -0.04 (-0.08 to +0.00) | +0.06 (-0.03 to +0.15) |
| unusual share | 302 | 0.75 (0.69 to 0.81) | - | +0.10 (+0.01 to +0.20) |
| the order alone | 302 | 0.65 (0.59 to 0.72) | -0.10 (-0.20 to -0.01) | - |

Overall, `full` does better than the rule: AUROC differs by +0.11 (95% CI +0.05 to +0.17). It is clearly better than the order alone (+0.21, 95% CI +0.14 to +0.29).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 98 / 102 | 0.82 (0.76 to 0.89) | +0.19 (+0.11 to +0.26) |
| new to the customer | `full` | 98 / 102 | 0.82 (0.75 to 0.88) | +0.18 (+0.10 to +0.26) |
| new to the customer | never bought this kind | 98 / 102 | 0.58 (0.51 to 0.65) | -0.06 (-0.13 to +0.01) |
| new to the customer | unusual share | 98 / 102 | 0.64 (0.56 to 0.71) | - |
| new to the customer | the order alone | 98 / 102 | 0.68 (0.59 to 0.76) | +0.04 (-0.08 to +0.16) |
| bought before | `raw` | 13 / 89 | 0.89 (0.81 to 0.96) | +0.17 (+0.00 to +0.37) |
| bought before | `full` | 13 / 89 | 0.87 (0.78 to 0.94) | +0.15 (-0.02 to +0.35) |
| bought before | never bought this kind | 13 / 89 | 0.50 | -0.22 (-0.38 to -0.04) |
| bought before | unusual share | 13 / 89 | 0.72 (0.54 to 0.88) | - |
| bought before | the order alone | 13 / 89 | 0.68 (0.56 to 0.80) | -0.04 (-0.24 to +0.18) |

- Subcategory new to the customer: `full` has AUROC 0.82 (95% CI 0.75 to 0.88). It does better than the rule (+0.18, 95% CI +0.10 to +0.26). It is clearly better than the order alone (+0.14, 95% CI +0.04 to +0.24).
- Subcategory bought before: `full` has AUROC 0.87 (95% CI 0.78 to 0.94, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.15, 95% CI -0.02 to +0.35). It is clearly better than the order alone (+0.19, 95% CI +0.03 to +0.34).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.7% (15.7% to 24.3%), n=167 | 10.3% (5.5% to 17.5%), n=24 | 26.8% (18.9% to 35.1%), n=19 | 17.3% (12.1% to 25.2%), n=16 | 56.1% (51.9% to 60.2%), n=111 |
| `full` | 19.2% (14.9% to 23.8%), n=167 | 8.7% (5.1% to 14.1%), n=24 | 27.2% (19.5% to 35.9%), n=19 | 13.4% (8.9% to 18.7%), n=16 | 52.7% (48.6% to 57.1%), n=111 |

Compared with typical orders in `full`, rated higher: atypical (+33.5 pts, 95% CI +28.6 pts to +39.4 pts); rated lower: progression (-10.5 pts, 95% CI -15.8 pts to -4.0 pts); not clearly different: gift (+8.0 pts, 95% CI -0.9 pts to +17.7 pts), size_slip (-5.8 pts, 95% CI -11.8 pts to +1.2 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.85 (0.73 to 0.94) | 0.90 (0.83 to 0.95) | 0.90 (0.83 to 0.95) |
| `full` | 0.84 (0.72 to 0.92) | 0.87 (0.81 to 0.94) | 0.90 (0.84 to 0.95) |
| never bought this kind | 0.77 (0.65 to 0.87) | 0.69 (0.58 to 0.81) | 0.72 (0.63 to 0.81) |
| unusual share | 0.80 (0.68 to 0.90) | 0.69 (0.56 to 0.80) | 0.80 (0.71 to 0.88) |
| the order alone | 0.60 (0.48 to 0.72) | 0.66 (0.53 to 0.77) | 0.68 (0.59 to 0.76) |

`full`, established minus new customers: +0.07 (95% CI -0.05 to +0.19). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 122 | 74.6% (66.2% to 81.5%) | 53.3% (woman) | +21.3 pts (+10.7 pts to +32.0 pts) | 76.0% (50.0%) | n/a |
| age_band | 122 | 39.3% (31.1% to 48.2%) | 35.2% (60+) | +4.1 pts (-9.8 pts to +17.2 pts) | 40.2% (25.0%) | n/a |
| affluence | 122 | 31.1% (23.6% to 39.8%) | 43.4% (low) | -12.3 pts (-26.2 pts to +1.6 pts) | 34.1% (33.3%) | n/a |
| bargain_hunter | 122 | 64.8% (55.9% to 72.7%) | 59.8% (no) | +4.9 pts (-2.5 pts to +12.3 pts) | 58.5% (50.0%) | 0.76 (0.67 to 0.84) |
| child_under_5 | 122 | 96.7% (91.9% to 98.7%) | 88.5% (no) | +8.2 pts (+2.5 pts to +14.8 pts) | 95.0% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 122 | 92.6% (86.6% to 96.1%) | 87.7% (no) | +4.9 pts (-1.6 pts to +11.5 pts) | 87.2% (50.0%) | 0.95 (0.87 to 1.00) |
| teen | 122 | 91.0% (84.6% to 94.9%) | 86.1% (no) | +4.9 pts (+0.8 pts to +9.8 pts) | 70.1% (50.0%) | 0.81 (0.67 to 0.94) |
| has_dog | 122 | 82.8% (75.1% to 88.5%) | 61.5% (no) | +21.3 pts (+13.9 pts to +30.3 pts) | 78.9% (50.0%) | 0.83 (0.74 to 0.91) |
| has_cat | 122 | 86.9% (79.8% to 91.8%) | 77.0% (no) | +9.8 pts (+4.1 pts to +15.6 pts) | 73.9% (50.0%) | 0.77 (0.65 to 0.87) |
| recent_event | 122 | 33.6% (25.8% to 42.4%) | 76.2% (none) | -42.6 pts (-52.5 pts to -33.6 pts) | 22.5% (33.3%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `teen`, `has_dog`, `has_cat`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 65.6% vs 40.6%, n=32 | 70.7% vs 51.2%, n=41 | 83.7% vs 63.3%, n=49 |
| age_band | 43.8% vs 28.1%, n=32 | 36.6% vs 48.8%, n=41 | 38.8% vs 28.6%, n=49 |
| affluence | 34.4% vs 50.0%, n=32 | 31.7% vs 36.6%, n=41 | 28.6% vs 44.9%, n=49 |
| bargain_hunter | 43.8% vs 62.5%, n=32 | 75.6% vs 63.4%, n=41 | 69.4% vs 55.1%, n=49 |
| child_under_5 | 96.9% vs 93.8%, n=32 | 97.6% vs 92.7%, n=41 | 95.9% vs 81.6%, n=49 |
| child_5_to_12 | 93.8% vs 87.5%, n=32 | 95.1% vs 97.6%, n=41 | 89.8% vs 79.6%, n=49 |
| teen | 93.8% vs 93.8%, n=32 | 90.2% vs 87.8%, n=41 | 89.8% vs 79.6%, n=49 |
| has_dog | 78.1% vs 75.0%, n=32 | 82.9% vs 70.7%, n=41 | 85.7% vs 44.9%, n=49 |
| has_cat | 81.2% vs 81.2%, n=32 | 85.4% vs 80.5%, n=41 | 91.8% vs 71.4%, n=49 |
| recent_event | 28.1% vs 65.6%, n=32 | 39.0% vs 75.6%, n=41 | 32.7% vs 83.7%, n=49 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (88.6% to 100.0%), n=30 | 98.0% (89.7% to 100.0%), n=51 | +2.0 pts (-9.5 pts to +10.3 pts) |
| unusual share | 83.3% (61.3% to 96.7%), n=30 | 92.2% (81.5% to 100.0%), n=51 | -8.8 pts (-31.4 pts to +9.5 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 50.0% (31.4% to 68.6%), n=24 | 80.6% (71.7% to 87.2%), n=98 | -30.6 pts (-51.6 pts to -7.7 pts) |
| age_band | 41.7% (24.5% to 61.2%), n=24 | 38.8% (29.7% to 48.7%), n=98 | +2.9 pts (-19.9 pts to +25.3 pts) |
| affluence | 16.7% (6.7% to 35.9%), n=24 | 34.7% (26.0% to 44.5%), n=98 | -18.0 pts (-34.5 pts to +3.0 pts) |
| bargain_hunter | 66.7% (46.7% to 82.0%), n=24 | 64.3% (54.4% to 73.1%), n=98 | +2.4 pts (-19.4 pts to +23.3 pts) |
| child_under_5 | 100.0% (86.2% to 100.0%), n=24 | 95.9% (90.0% to 98.4%), n=98 | +4.1 pts (-9.9 pts to +10.0 pts) |
| child_5_to_12 | 87.5% (69.0% to 95.7%), n=24 | 93.9% (87.3% to 97.2%), n=98 | -6.4 pts (-25.2 pts to +6.3 pts) |
| teen | 91.7% (74.2% to 97.7%), n=24 | 90.8% (83.5% to 95.1%), n=98 | +0.9 pts (-17.2 pts to +11.7 pts) |
| has_dog | 87.5% (69.0% to 95.7%), n=24 | 81.6% (72.8% to 88.1%), n=98 | +5.9 pts (-13.7 pts to +20.6 pts) |
| has_cat | 87.5% (69.0% to 95.7%), n=24 | 86.7% (78.6% to 92.1%), n=98 | +0.8 pts (-18.5 pts to +14.1 pts) |
| recent_event | 45.8% (27.9% to 64.9%), n=24 | 30.6% (22.4% to 40.3%), n=98 | +15.2 pts (-8.0 pts to +36.0 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+2.0 pts, 95% CI -9.5 pts to +10.3 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-30.6 pts, 95% CI -51.6 pts to -7.7 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 73 / 90 | 19.6% / 20.5% | 18.8% / 20.4% | 15.4% / 26.0% | -1.9 pts (-4.5 pts to +0.9 pts) | +0.7 pts (-3.4 pts to +4.6 pts) |
| Bargain hunter / not | 77 / 152 | 18.6% / 19.2% | 19.3% / 17.7% | 17.8% / 19.0% | -0.7 pts (-3.2 pts to +2.1 pts) | -2.1 pts (-5.6 pts to +1.3 pts) |
| Low affluence / high affluence | 110 / 57 | 20.2% / 13.5% | 20.4% / 13.1% | 22.0% / 15.1% | +1.8 pts (-0.5 pts to +4.0 pts) | -0.6 pts (-3.6 pts to +2.9 pts) |
| Middle affluence / high affluence | 62 / 57 | 21.5% / 13.5% | 18.6% / 13.1% | 15.5% / 15.1% | +3.4 pts (+0.2 pts to +6.4 pts) | +2.5 pts (-1.5 pts to +6.7 pts) |

Clear differences: middle affluence against high affluence, average miss (+3.4 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 318 | 0.12 (0.03 to 0.23) | 0.53 (0.46 to 0.60) | +2.1 pts (-0.0 pts to +4.4 pts) | +23.1 pts (+19.2 pts to +27.2 pts) |
| `full` | 318 | 0.18 (0.08 to 0.29) | 0.53 (0.46 to 0.60) | +1.4 pts (-1.4 pts to +4.6 pts) | +23.1 pts (+19.2 pts to +27.2 pts) |
| `raw_stats` | 112 | 0.24 (0.05 to 0.42) | 0.48 (0.32 to 0.62) | +2.2 pts (-2.6 pts to +6.9 pts) | +23.1 pts (+14.2 pts to +32.0 pts) |
| `raw_xml` | 111 | 0.09 (-0.08 to 0.28) | 0.47 (0.31 to 0.62) | +1.7 pts (-2.8 pts to +6.1 pts) | +22.9 pts (+13.9 pts to +31.9 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.18), and for truly atypical orders it changes by +1.4 pts, less than the +23.1 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 337 | 0.66 (0.59 to 0.73) | 0.148 (0.100 to 0.197) | 3.2% (-1.9% to 7.5%) | 0.10 (0.09 to 0.12) | 0.55 (0.45 to 0.64) |
| `product_only` | 337 | 0.70 (0.63 to 0.77) | 0.136 (0.093 to 0.181) | 11.0% (-1.0% to 21.3%) | 0.07 (0.06 to 0.09) | 0.69 (0.61 to 0.75) |
| `raw` | 337 | 0.66 (0.59 to 0.72) | 0.147 (0.102 to 0.194) | 4.2% (-4.1% to 12.1%) | 0.09 (0.08 to 0.11) | 0.66 (0.58 to 0.72) |
| `full` | 337 | 0.73 (0.66 to 0.79) | 0.133 (0.096 to 0.175) | 13.2% (-0.2% to 23.4%) | 0.07 (0.06 to 0.08) | 0.75 (0.70 to 0.80) |
| `raw_stats` | 121 | 0.74 (0.63 to 0.84) | 0.113 (0.062 to 0.180) | 1.0% (-21.1% to 15.2%) | 0.08 (0.06 to 0.11) | 0.75 (0.66 to 0.81) |
| `raw_xml` | 120 | 0.73 (0.62 to 0.83) | 0.113 (0.061 to 0.180) | 0.5% (-17.9% to 13.4%) | 0.09 (0.06 to 0.11) | 0.73 (0.64 to 0.80) |
| store-wide rate | 337 | 0.50 | 0.153 (0.102 to 0.207) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 337 | 0.65 (0.58 to 0.72) | 0.137 (0.093 to 0.180) | 10.5% (-2.6% to 21.4%) | 0.09 (0.07 to 0.11) | 0.52 (0.40 to 0.62) |
| product's own rate | 337 | 0.67 (0.60 to 0.73) | 0.137 (0.094 to 0.181) | 10.6% (-1.7% to 21.8%) | 0.07 (0.06 to 0.09) | 0.57 (0.44 to 0.68) |
| product's rate, steadied | 337 | 0.70 (0.64 to 0.77) | 0.136 (0.092 to 0.180) | 11.3% (-1.0% to 22.5%) | 0.07 (0.06 to 0.08) | 0.68 (0.61 to 0.74) |
| customer's own rate | 337 | 0.60 (0.53 to 0.67) | 0.152 (0.102 to 0.204) | 0.8% (-6.8% to 8.5%) | 0.12 (0.10 to 0.14) | 0.32 (0.22 to 0.42) |
| regression, ledger only | 337 | 0.71 (0.64 to 0.76) | 0.140 (0.098 to 0.182) | 8.6% (-5.9% to 19.4%) | 0.09 (0.07 to 0.10) | 0.71 (0.64 to 0.77) |
| regression, ledger and track record | 337 | 0.71 (0.65 to 0.77) | 0.137 (0.095 to 0.180) | 10.9% (-4.1% to 22.7%) | 0.07 (0.05 to 0.08) | 0.75 (0.69 to 0.79) |
| true odds (ceiling) | 337 | 0.82 (0.76 to 0.87) | 0.116 (0.080 to 0.152) | 24.5% (9.5% to 37.0%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 337 | 0.66 | 0.65 | +0.01 (-0.01 to +0.04) | +0.03 (-0.01 to +0.07) | 0.10 | 0.13 |
| `product_only` | 337 | 0.70 | 0.69 | +0.01 (+0.00 to +0.03) | +0.02 (+0.00 to +0.04) | 0.07 | 0.09 |
| `raw` | 337 | 0.66 | 0.66 | +0.00 (-0.03 to +0.03) | +0.04 (+0.00 to +0.07) | 0.09 | 0.14 |
| `full` | 337 | 0.73 | 0.72 | +0.01 (-0.01 to +0.03) | +0.02 (-0.01 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 338 | 0 | 562 | 169 / 244 ms (n=333) | 423 |
| `product_only` | 900 | 338 | 0 | 562 | 171 / 258 ms (n=333) | 867 |
| `raw` | 900 | 338 | 0 | 562 | 197 / 481 ms (n=337) | 3,043 |
| `full` | 900 | 337 | 0 | 563 | 215 / 497 ms (n=336) | 3,650 |
| `raw_stats` | 300 | 121 | 0 | 179 | 195 / 529 ms (n=120) | 3,283 |
| `raw_xml` | 300 | 120 | 0 | 180 | 210 / 493 ms (n=119) | 4,192 |
| `persona` | 300 | 122 | 0 | 178 | 222 / 547 ms (n=121) | 4,133 |

- Requests sent, retries included: 1699. Input tokens in all: 4,083,737.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
