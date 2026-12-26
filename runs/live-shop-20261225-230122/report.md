# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 2,209 of 4,500 requests are answered, the last one at 2026-12-26 01:39 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 431.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.7 points; not steadily too high or too low (on average +1.0 pts, 95% CI -0.4 pts to +2.4 pts). Against guessing: rank correlation 0.73 (95% CI 0.68 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.04), +0.28 against the category rate (95% CI +0.19 to +0.39). Against guessing: rank correlation 0.73 (95% CI 0.68 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.11 (95% CI +0.04 to +0.19). Against guessing: rank correlation 0.63 (95% CI 0.55 to 0.69) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.13 (95% CI +0.08 to +0.19). Against guessing: rank correlation 0.65 (95% CI 0.58 to 0.70) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 97.9% of 48 pairs right, +14.6 pts against the rule (95% CI +4.8 pts to +27.1 pts). On all 106 hinted pairs: 99.1%, +9.4 pts (95% CI +3.8 pts to +17.4 pts). Against guessing: 97.9% of pairs right (95% CI 89.1% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.4% elsewhere: +1.6 pts (95% CI -6.5 pts to +8.6 pts). The same difference for the rule: -5.6 pts. Against guessing: 100.0% of pairs right (95% CI 92.0% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.5 points (likelihoods vary by 12.4 points, against 10.4 for established ones). New products: calibration gap 1.6 points (likelihoods vary by 12.2 points, against 11.3 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.60 to 0.80, so the exact figure is uncertain) on orders by new customers; rank correlation 0.67 (95% CI 0.41 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.7%, and 16.8% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 431 | 16.4% | 0.66 (0.60 to 0.72) | 0.51 (0.42 to 0.59) | 2.3% (-3.0% to 6.6%) |
| `product_only` | 431 | 15.8% | 0.69 (0.62 to 0.74) | 0.65 (0.58 to 0.70) | 10.3% (-0.4% to 19.2%) |
| `raw` | 431 | 16.2% | 0.67 (0.60 to 0.73) | 0.63 (0.55 to 0.69) | 1.3% (-8.4% to 8.6%) |
| `full` | 431 | 18.6% | 0.72 (0.67 to 0.77) | 0.73 (0.68 to 0.77) | 10.4% (-2.5% to 19.8%) |
| product's rate, steadied | 431 | 15.8% | 0.69 (0.63 to 0.74) | 0.64 (0.58 to 0.70) | 10.2% (-1.4% to 20.1%) |
| regression, ledger and track record | 431 | 17.6% | 0.72 (0.67 to 0.77) | 0.72 (0.67 to 0.76) | 9.7% (-3.3% to 19.7%) |
| true odds (ceiling) | 431 | 17.7% | 0.81 (0.76 to 0.86) | 1 | 24.0% (10.6% to 34.5%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +1.0 pts from the true odds (95% CI -0.4 pts to +2.4 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 10.4%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.3% of the time (95% CI 66.7% to 77.5%). That is better than guessing. The true odds manage 81.5%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.04 to +0.19).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.08 to +0.19).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.9% of the time (n=48), where guessing gives 50% (95% CI 89.1% to 100.0%). That is better than guessing. The model beats a simple rule (difference +14.6 pts, 95% CI +4.8 pts to +27.1 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 11 | 4.6% | 3.1% | 22.4% (0.0% to 66.8%) | +1.5 pts (-0.1 pts to +2.0 pts) |
| 5% to 10% | 92 | 7.7% | 6.5% | 2.8% (0.1% to 12.7%) | +1.2 pts (-0.1 pts to +2.4 pts) |
| 10% to 20% | 143 | 14.7% | 12.9% | 9.7% (3.3% to 19.7%) | +1.8 pts (+0.4 pts to +3.3 pts) |
| 20% to 30% | 80 | 24.6% | 26.9% | 36.2% (19.6% to 54.6%) | -2.3 pts (-6.0 pts to +0.9 pts) |
| 30% to 40% | 72 | 34.3% | 33.5% | 28.9% (11.6% to 49.2%) | +0.7 pts (-4.2 pts to +5.8 pts) |
| 40% to 60% | 30 | 44.3% | 39.2% | 39.8% (11.7% to 75.7%) | +5.1 pts (-11.5 pts to +17.7 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 431 | 16.4% | 17.7% | 16.8% (11.1% to 23.6%) | -1.3 pts (-3.7 pts to +0.9 pts) |
| `product_only` | 431 | 15.8% | 17.7% | 16.8% (11.1% to 23.6%) | -1.9 pts (-3.3 pts to -0.5 pts) |
| `raw` | 431 | 16.2% | 17.7% | 16.8% (11.1% to 23.6%) | -1.4 pts (-3.8 pts to +0.8 pts) |
| `full` | 431 | 18.6% | 17.7% | 16.8% (11.1% to 23.6%) | +1.0 pts (-0.4 pts to +2.4 pts) |
| `raw_stats` | 158 | 16.5% | 15.8% | 11.6% (5.2% to 21.8%) | +0.7 pts (-2.4 pts to +3.4 pts) |
| `raw_xml` | 158 | 15.9% | 15.8% | 11.6% (5.2% to 21.8%) | +0.2 pts (-2.6 pts to +2.6 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 7% / 4% (11) | 4% / 7% / 0% (8) | 5% / 3% / 22% (11) |
| 5% to 10% | 8% / 8% / 10% (50) | 8% / 8% / 7% (138) | 8% / 7% / 10% (80) | 8% / 6% / 3% (92) |
| 10% to 20% | 16% / 16% / 15% (262) | 14% / 16% / 15% (139) | 15% / 17% / 16% (207) | 15% / 13% / 10% (143) |
| 20% to 30% | 23% / 28% / 27% (114) | 23% / 27% / 26% (67) | 23% / 27% / 24% (90) | 25% / 27% / 36% (80) |
| 30% to 40% | 31% / 48% / 26% (5) | 34% / 37% / 38% (65) | 35% / 28% / 28% (30) | 34% / 34% / 29% (72) |
| 40% to 60% | - | 42% / 53% / 59% (11) | 50% / 47% / 47% (12) | 44% / 39% / 40% (30) |
| 60% to 80% | - | - | 62% / 22% / 1% (4) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 104 | 25.9% (16.3% to 36.7%) | 31.8% (22.4% to 41.2%) |
| Kept | 327 | 14.5% (8.5% to 23.5%) | 11.2% (5.8% to 19.1%) |

The groups overlap: 21.3% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.6%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 44.6% | 39.5% | 39.7% | 60.3% | 11.8% (4.8% to 24.0%) | 9.8% | 19.5% |
| 10% | 41.1% | 39.7% | 50.1% | 49.9% | 29.8% (14.3% to 42.3%) | 22.0% | 36.1% |
| 20% | 37.0% | 35.0% | 32.1% | 67.9% | 38.1% (20.5% to 58.1%) | 37.1% | 51.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 77 | 21.0% | 20.9% | 17.1% (8.2% to 30.7%) | +0.2 pts (-2.4 pts to +2.7 pts) | 0.67 (0.41 to 0.82) |
| young | 47 | 16.4% | 14.4% | 17.4% (5.5% to 34.2%) | +2.0 pts (-0.2 pts to +4.0 pts) | 0.82 (0.66 to 0.91) |
| established | 307 | 18.6% | 17.6% | 16.8% (10.3% to 24.1%) | +1.0 pts (-0.5 pts to +2.6 pts) | 0.73 (0.67 to 0.77) |
| replaces an earlier version | 66 | 21.6% | 19.5% | 16.1% (4.0% to 47.1%) | +2.1 pts (-0.9 pts to +4.8 pts) | 0.72 (0.55 to 0.82) |
| no earlier version | 365 | 18.5% | 17.6% | 16.9% (11.4% to 23.9%) | +0.9 pts (-0.5 pts to +2.4 pts) | 0.73 (0.68 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Natural Dental Chews, 40 Count (Dogs), $24.99. Customer: 17 past items, 0 returned. Product: 1,682 sold, 7% returned. | 6% | 13% | kept |
| What the Tide Kept: A Novel (Fiction), $26.00. Customer: 2 past items, 0 returned. Product: 10 sold, 0% returned. | 8% | 4% | kept |
| Move Well After Sixty (Nonfiction), $14.95. Customer: 21 past items, 2 returned. Product: 33,325 sold, 11% returned. | 10% | 6% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $46.74. Customer: 169 past items, 20 returned. Product: 5,293 sold, 8% returned. | 13% | 7% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $62.99. Customer: 676 past items, 62 returned. Product: 22 sold, 18% returned. | 16% | 8% | kept |
| Kids' Insulated Snow Boots (Kids' Shoes, size 37), $44.99. Customer: 111 past items, 15 returned. Product: 24 sold, 29% returned. | 19% | 58% | kept |
| Camera Sling Bag, Weather Resistant (Cameras), $48.00. Customer: 9 past items, 1 returned. Product: 20,404 sold, 20% returned. | 24% | 11% | kept |
| Adult Dry Dog Food, Chicken and Rice, 30 lb (Dogs), $43.99. Customer: 61 past items, 21 returned. Product: 5,293 sold, 8% returned. | 29% | 61% | came back |
| Carbon Fiber Pickleball Paddle (Team Sports), $149.00. Customer: 10 past items, 4 returned. Product: 376 sold, 18% returned. | 35% | 24% | kept |
| Women's Wireless T-Shirt Bra (Underwear & Sleepwear, size S), $28.00. Customer: 47 past items, 6 returned. Product: no sales old enough to count. | 43% | 47% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 431 | +0.11 (+0.04 to +0.19) | +0.01 (-0.04 to +0.07) | -0.01 (-0.01 to +0.00) |
| Track record | `product_only` minus `no_history` | 431 | +0.13 (+0.08 to +0.19) | +0.03 (-0.01 to +0.06) | -0.03 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 431 | +0.22 (+0.15 to +0.29) | +0.06 (+0.02 to +0.12) | -0.03 (-0.04 to -0.01) |
| History, on top of the track record | `full` minus `product_only` | 431 | +0.08 (+0.04 to +0.14) | +0.04 (+0.00 to +0.08) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 431 | +0.10 (+0.06 to +0.15) | +0.05 (+0.02 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.04 to +0.19).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.08 to +0.19).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.15 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.04 to +0.14).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.06 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 77 | +0.03 (-0.12 to +0.21) | -0.01 (-0.13 to +0.11) | +0.06 (-0.10 to +0.21) |
| young | 47 | +0.03 (-0.19 to +0.27) | +0.11 (-0.01 to +0.33) | +0.16 (-0.05 to +0.42) |
| established | 307 | +0.17 (+0.07 to +0.26) | +0.19 (+0.12 to +0.27) | +0.29 (+0.20 to +0.37) |
| replaces an earlier version | 66 | +0.15 (-0.03 to +0.33) | +0.05 (-0.12 to +0.23) | +0.27 (+0.11 to +0.44) |
| no earlier version | 365 | +0.12 (+0.04 to +0.21) | +0.15 (+0.09 to +0.21) | +0.22 (+0.14 to +0.30) |

It helps more for established products than at launch (difference +0.21, 95% CI +0.05 to +0.36).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 158 | +0.03 (-0.02 to +0.07) | +0.03 (+0.00 to +0.06) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 158 | +0.00 (-0.03 to +0.03) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 48 | 93.8% (79.9% to 100.0%) | +10.4 pts (-4.8 pts to +23.7 pts) | 106 | 97.2% (89.9% to 100.0%) | +7.5 pts (-0.7 pts to +15.7 pts) |
| `full` | 48 | 97.9% (89.1% to 100.0%) | +14.6 pts (+4.8 pts to +27.1 pts) | 106 | 99.1% (94.8% to 100.0%) | +9.4 pts (+3.8 pts to +17.4 pts) |
| never bought this kind | 48 | 68.8% (54.7% to 80.1%) | -14.6 pts (-25.1 pts to -4.6 pts) | 106 | 84.4% (76.1% to 90.2%) | -5.2 pts (-11.2 pts to +0.7 pts) |
| unusual share | 48 | 83.3% (70.4% to 93.8%) | - | 106 | 89.6% (81.4% to 95.3%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 99.0% (94.4% to 100.0%), n=98 | 75.0%, n=8 | 56.4% (41.0% to 71.8%), n=39 |
| `full` | 99.0% (94.4% to 100.0%), n=98 | 100.0%, n=8 | 53.8% (38.3% to 69.2%), n=39 |
| never bought this kind | 87.2% (78.7% to 92.7%), n=98 | 50.0%, n=8 | 39.7% (26.0% to 55.3%), n=39 |
| unusual share | 91.8% (83.1% to 96.9%), n=98 | 62.5%, n=8 | 46.2% (31.6% to 61.4%), n=39 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (19), `raw_xml` (19).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.59 to 0.70). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 388 | 0.86 (0.83 to 0.90) | +0.10 (+0.05 to +0.14) | +0.22 (+0.16 to +0.28) |
| `full` | 388 | 0.86 (0.82 to 0.89) | +0.09 (+0.04 to +0.13) | +0.21 (+0.15 to +0.28) |
| never bought this kind | 388 | 0.72 (0.67 to 0.77) | -0.04 (-0.08 to -0.01) | +0.08 (+0.00 to +0.15) |
| unusual share | 388 | 0.77 (0.72 to 0.82) | - | +0.12 (+0.05 to +0.20) |
| the order alone | 388 | 0.65 (0.59 to 0.70) | -0.12 (-0.20 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.09 (95% CI +0.04 to +0.13). It is clearly better than the order alone (+0.21, 95% CI +0.15 to +0.28).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 130 / 125 | 0.80 (0.74 to 0.85) | +0.15 (+0.08 to +0.22) |
| new to the customer | `full` | 130 / 125 | 0.79 (0.73 to 0.85) | +0.14 (+0.06 to +0.21) |
| new to the customer | never bought this kind | 130 / 125 | 0.59 (0.53 to 0.65) | -0.06 (-0.12 to -0.01) |
| new to the customer | unusual share | 130 / 125 | 0.65 (0.59 to 0.72) | - |
| new to the customer | the order alone | 130 / 125 | 0.68 (0.60 to 0.75) | +0.03 (-0.09 to +0.13) |
| bought before | `raw` | 17 / 116 | 0.88 (0.82 to 0.94) | +0.20 (+0.03 to +0.40) |
| bought before | `full` | 17 / 116 | 0.88 (0.81 to 0.94) | +0.20 (+0.02 to +0.38) |
| bought before | never bought this kind | 17 / 116 | 0.50 | -0.18 (-0.33 to +0.00) |
| bought before | unusual share | 17 / 116 | 0.68 (0.50 to 0.83) | - |
| bought before | the order alone | 17 / 116 | 0.65 (0.53 to 0.75) | -0.03 (-0.20 to +0.16) |

- Subcategory new to the customer: `full` has AUROC 0.79 (95% CI 0.73 to 0.85). It does better than the rule (+0.14, 95% CI +0.06 to +0.21). It is clearly better than the order alone (+0.11, 95% CI +0.03 to +0.20).
- Subcategory bought before: `full` has AUROC 0.88 (95% CI 0.81 to 0.94). It does better than the rule (+0.20, 95% CI +0.02 to +0.38). It is clearly better than the order alone (+0.23, 95% CI +0.09 to +0.38).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 21.0% (17.6% to 25.3%), n=209 | 10.2% (6.1% to 15.7%), n=32 | 27.3% (20.2% to 34.7%), n=23 | 18.0% (13.2% to 24.5%), n=20 | 56.4% (52.5% to 60.1%), n=147 |
| `full` | 20.1% (16.5% to 24.5%), n=209 | 8.6% (5.6% to 13.1%), n=32 | 27.6% (20.9% to 34.8%), n=23 | 13.6% (9.7% to 17.8%), n=20 | 52.6% (48.9% to 56.2%), n=147 |

Compared with typical orders in `full`, rated higher: atypical (+32.6 pts, 95% CI +28.0 pts to +37.0 pts); rated lower: progression (-11.4 pts, 95% CI -16.8 pts to -5.7 pts), size_slip (-6.5 pts, 95% CI -12.2 pts to -0.9 pts); not clearly different: gift (+7.5 pts, 95% CI -0.2 pts to +15.4 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.84 (0.74 to 0.92) | 0.86 (0.80 to 0.91) | 0.90 (0.85 to 0.94) |
| `full` | 0.82 (0.72 to 0.91) | 0.84 (0.78 to 0.90) | 0.91 (0.86 to 0.95) |
| never bought this kind | 0.75 (0.65 to 0.84) | 0.71 (0.61 to 0.81) | 0.74 (0.67 to 0.82) |
| unusual share | 0.77 (0.67 to 0.86) | 0.73 (0.63 to 0.82) | 0.82 (0.74 to 0.89) |
| the order alone | 0.63 (0.51 to 0.74) | 0.62 (0.51 to 0.72) | 0.68 (0.60 to 0.77) |

`full`, established minus new customers: +0.09 (95% CI -0.01 to +0.19). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 158 | 72.2% (64.7% to 78.6%) | 50.0% (woman) | +22.2 pts (+12.7 pts to +31.0 pts) | 73.9% (50.0%) | n/a |
| age_band | 158 | 36.1% (29.0% to 43.8%) | 34.2% (60+) | +1.9 pts (-10.1 pts to +14.6 pts) | 35.8% (25.0%) | n/a |
| affluence | 158 | 27.2% (20.9% to 34.6%) | 47.5% (low) | -20.3 pts (-32.3 pts to -8.2 pts) | 33.5% (33.3%) | n/a |
| bargain_hunter | 158 | 66.5% (58.8% to 73.3%) | 63.3% (no) | +3.2 pts (-2.5 pts to +8.9 pts) | 57.2% (50.0%) | 0.77 (0.69 to 0.84) |
| child_under_5 | 158 | 96.2% (92.0% to 98.2%) | 90.5% (no) | +5.7 pts (+0.6 pts to +11.4 pts) | 94.9% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 158 | 93.0% (88.0% to 96.1%) | 89.2% (no) | +3.8 pts (-1.9 pts to +9.5 pts) | 88.3% (50.0%) | 0.95 (0.88 to 1.00) |
| teen | 158 | 92.4% (87.2% to 95.6%) | 88.0% (no) | +4.4 pts (+1.3 pts to +8.2 pts) | 70.7% (50.0%) | 0.82 (0.69 to 0.93) |
| has_dog | 158 | 84.2% (77.7% to 89.0%) | 62.7% (no) | +21.5 pts (+14.6 pts to +28.5 pts) | 79.8% (50.0%) | 0.83 (0.75 to 0.90) |
| has_cat | 158 | 89.2% (83.4% to 93.2%) | 77.8% (no) | +11.4 pts (+6.3 pts to +17.1 pts) | 77.8% (50.0%) | 0.79 (0.69 to 0.88) |
| recent_event | 158 | 39.9% (32.6% to 47.7%) | 77.8% (none) | -38.0 pts (-45.6 pts to -28.5 pts) | 25.0% (33.3%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 65.0% vs 42.5%, n=40 | 68.4% vs 49.1%, n=57 | 80.3% vs 55.7%, n=61 |
| age_band | 37.5% vs 32.5%, n=40 | 33.3% vs 43.9%, n=57 | 37.7% vs 26.2%, n=61 |
| affluence | 27.5% vs 55.0%, n=40 | 29.8% vs 42.1%, n=57 | 24.6% vs 47.5%, n=61 |
| bargain_hunter | 42.5% vs 60.0%, n=40 | 78.9% vs 70.2%, n=57 | 70.5% vs 59.0%, n=61 |
| child_under_5 | 95.0% vs 95.0%, n=40 | 98.2% vs 93.0%, n=57 | 95.1% vs 85.2%, n=61 |
| child_5_to_12 | 95.0% vs 90.0%, n=40 | 94.7% vs 96.5%, n=57 | 90.2% vs 82.0%, n=61 |
| teen | 95.0% vs 95.0%, n=40 | 91.2% vs 89.5%, n=57 | 91.8% vs 82.0%, n=61 |
| has_dog | 77.5% vs 72.5%, n=40 | 84.2% vs 71.9%, n=57 | 88.5% vs 47.5%, n=61 |
| has_cat | 82.5% vs 82.5%, n=40 | 89.5% vs 80.7%, n=57 | 93.4% vs 72.1%, n=61 |
| recent_event | 32.5% vs 67.5%, n=40 | 50.9% vs 78.9%, n=57 | 34.4% vs 83.6%, n=61 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (92.0% to 100.0%), n=44 | 98.4% (91.4% to 100.0%), n=62 | +1.6 pts (-6.5 pts to +8.6 pts) |
| unusual share | 86.4% (69.7% to 97.7%), n=44 | 91.9% (82.5% to 98.4%), n=62 | -5.6 pts (-22.9 pts to +7.9 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 51.4% (35.6% to 67.0%), n=35 | 78.0% (69.9% to 84.5%), n=123 | -26.6 pts (-45.4 pts to -8.0 pts) |
| age_band | 34.3% (20.8% to 50.8%), n=35 | 36.6% (28.6% to 45.4%), n=123 | -2.3 pts (-19.9 pts to +16.7 pts) |
| affluence | 11.4% (4.5% to 26.0%), n=35 | 31.7% (24.1% to 40.4%), n=123 | -20.3 pts (-33.0 pts to -3.9 pts) |
| bargain_hunter | 68.6% (52.0% to 81.4%), n=35 | 65.9% (57.1% to 73.6%), n=123 | +2.7 pts (-15.6 pts to +19.5 pts) |
| child_under_5 | 97.1% (85.5% to 99.5%), n=35 | 95.9% (90.8% to 98.3%), n=123 | +1.2 pts (-10.7 pts to +6.9 pts) |
| child_5_to_12 | 91.4% (77.6% to 97.0%), n=35 | 93.5% (87.7% to 96.7%), n=123 | -2.1 pts (-16.2 pts to +7.1 pts) |
| teen | 94.3% (81.4% to 98.4%), n=35 | 91.9% (85.7% to 95.5%), n=123 | +2.4 pts (-11.0 pts to +10.9 pts) |
| has_dog | 88.6% (74.0% to 95.5%), n=35 | 82.9% (75.3% to 88.6%), n=123 | +5.6 pts (-9.9 pts to +17.1 pts) |
| has_cat | 91.4% (77.6% to 97.0%), n=35 | 88.6% (81.8% to 93.1%), n=123 | +2.8 pts (-11.7 pts to +12.6 pts) |
| recent_event | 48.6% (33.0% to 64.4%), n=35 | 37.4% (29.4% to 46.2%), n=123 | +11.2 pts (-7.9 pts to +30.4 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+1.6 pts, 95% CI -6.5 pts to +8.6 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-26.6 pts, 95% CI -45.4 pts to -8.0 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 87 / 102 | 18.4% / 20.0% | 17.4% / 19.6% | 15.0% / 22.6% | -2.5 pts (-4.7 pts to -0.1 pts) | +0.5 pts (-2.8 pts to +3.9 pts) |
| Bargain hunter / not | 88 / 173 | 18.5% / 18.7% | 19.3% / 16.8% | 18.1% / 16.2% | +0.0 pts (-2.2 pts to +2.4 pts) | -2.7 pts (-6.0 pts to +0.5 pts) |
| Low affluence / high affluence | 127 / 66 | 19.4% / 15.6% | 19.6% / 14.0% | 18.6% / 12.8% | +1.3 pts (-1.2 pts to +3.6 pts) | -1.8 pts (-4.9 pts to +1.6 pts) |
| Middle affluence / high affluence | 68 / 66 | 19.9% / 15.6% | 17.2% / 14.0% | 16.9% / 12.8% | +2.2 pts (-0.7 pts to +5.1 pts) | +1.1 pts (-3.1 pts to +5.1 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 408 | 0.12 (0.04 to 0.21) | 0.54 (0.47 to 0.60) | +1.7 pts (-0.2 pts to +3.6 pts) | +22.7 pts (+19.0 pts to +26.1 pts) |
| `full` | 408 | 0.17 (0.08 to 0.26) | 0.54 (0.47 to 0.60) | +1.2 pts (-1.2 pts to +3.5 pts) | +22.7 pts (+19.0 pts to +26.1 pts) |
| `raw_stats` | 147 | 0.22 (0.09 to 0.38) | 0.45 (0.31 to 0.57) | +1.1 pts (-3.1 pts to +5.3 pts) | +20.8 pts (+13.5 pts to +28.8 pts) |
| `raw_xml` | 147 | 0.10 (-0.03 to 0.25) | 0.45 (0.31 to 0.57) | +0.2 pts (-3.7 pts to +4.6 pts) | +20.8 pts (+13.5 pts to +28.8 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.17), and for truly atypical orders it changes by +1.2 pts, less than the +22.7 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 431 | 0.66 (0.60 to 0.72) | 0.137 (0.100 to 0.177) | 2.3% (-3.0% to 6.6%) | 0.10 (0.08 to 0.11) | 0.51 (0.42 to 0.59) |
| `product_only` | 431 | 0.69 (0.62 to 0.74) | 0.126 (0.091 to 0.163) | 10.3% (-0.4% to 19.2%) | 0.07 (0.06 to 0.08) | 0.65 (0.58 to 0.70) |
| `raw` | 431 | 0.67 (0.60 to 0.73) | 0.139 (0.100 to 0.178) | 1.3% (-8.4% to 8.6%) | 0.09 (0.08 to 0.11) | 0.63 (0.55 to 0.69) |
| `full` | 431 | 0.72 (0.67 to 0.77) | 0.126 (0.095 to 0.160) | 10.4% (-2.5% to 19.8%) | 0.07 (0.06 to 0.08) | 0.73 (0.68 to 0.77) |
| `raw_stats` | 158 | 0.74 (0.64 to 0.82) | 0.107 (0.064 to 0.161) | -3.7% (-21.9% to 10.6%) | 0.08 (0.07 to 0.10) | 0.71 (0.64 to 0.78) |
| `raw_xml` | 158 | 0.73 (0.63 to 0.82) | 0.106 (0.062 to 0.161) | -2.8% (-17.9% to 8.3%) | 0.08 (0.07 to 0.10) | 0.69 (0.61 to 0.76) |
| store-wide rate | 431 | 0.50 | 0.141 (0.100 to 0.183) | 0 (reference) | 0.11 (0.09 to 0.13) | n/a |
| category rate | 431 | 0.63 (0.57 to 0.69) | 0.130 (0.096 to 0.166) | 7.8% (-3.1% to 16.7%) | 0.09 (0.08 to 0.10) | 0.45 (0.34 to 0.55) |
| product's own rate | 431 | 0.65 (0.59 to 0.72) | 0.127 (0.092 to 0.164) | 9.7% (-1.5% to 19.5%) | 0.07 (0.06 to 0.08) | 0.54 (0.43 to 0.63) |
| product's rate, steadied | 431 | 0.69 (0.63 to 0.74) | 0.126 (0.091 to 0.163) | 10.2% (-1.4% to 20.1%) | 0.07 (0.06 to 0.08) | 0.64 (0.58 to 0.70) |
| customer's own rate | 431 | 0.65 (0.58 to 0.71) | 0.138 (0.098 to 0.181) | 1.8% (-5.1% to 9.0%) | 0.11 (0.09 to 0.13) | 0.34 (0.25 to 0.43) |
| regression, ledger only | 431 | 0.72 (0.66 to 0.77) | 0.130 (0.098 to 0.167) | 7.6% (-5.3% to 16.9%) | 0.08 (0.07 to 0.10) | 0.68 (0.62 to 0.73) |
| regression, ledger and track record | 431 | 0.72 (0.67 to 0.77) | 0.127 (0.096 to 0.164) | 9.7% (-3.3% to 19.7%) | 0.07 (0.06 to 0.08) | 0.72 (0.67 to 0.76) |
| true odds (ceiling) | 431 | 0.81 (0.76 to 0.86) | 0.107 (0.078 to 0.138) | 24.0% (10.6% to 34.5%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 431 | 0.66 | 0.65 | +0.01 (-0.01 to +0.03) | +0.01 (-0.02 to +0.05) | 0.10 | 0.13 |
| `product_only` | 431 | 0.69 | 0.67 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 431 | 0.67 | 0.68 | -0.01 (-0.03 to +0.02) | +0.03 (+0.00 to +0.06) | 0.09 | 0.14 |
| `full` | 431 | 0.72 | 0.72 | +0.00 (-0.02 to +0.02) | +0.02 (+0.00 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 435 | 0 | 465 | 171 / 251 ms (n=424) | 422 |
| `product_only` | 900 | 435 | 0 | 465 | 174 / 257 ms (n=424) | 868 |
| `raw` | 900 | 433 | 0 | 467 | 207 / 483 ms (n=430) | 2,951 |
| `full` | 900 | 432 | 0 | 468 | 225 / 489 ms (n=429) | 3,550 |
| `raw_stats` | 300 | 158 | 0 | 142 | 221 / 498 ms (n=155) | 3,123 |
| `raw_xml` | 300 | 158 | 0 | 142 | 231 / 493 ms (n=155) | 4,017 |
| `persona` | 300 | 158 | 0 | 142 | 237 / 560 ms (n=156) | 3,941 |

- Requests sent, retries included: 2173. Input tokens in all: 5,059,704.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
