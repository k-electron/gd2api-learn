# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 4,387 of 4,500 requests are answered, the last one at 2026-12-26 04:29 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 877.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.4 points; not steadily too high or too low (on average +1.3 pts, 95% CI +0.2 pts to +2.4 pts). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.77) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.02 to +0.02), +0.21 against the category rate (95% CI +0.15 to +0.27). Against guessing: rank correlation 0.73 (95% CI 0.70 to 0.77) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.05 to +0.14). Against guessing: rank correlation 0.62 (95% CI 0.57 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.11 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.63 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | `full` gets 95.8% of 95 pairs right, +8.4 pts against the rule (95% CI +0.0 pts to +16.8 pts). On all 210 hinted pairs: 97.6%, +5.2 pts (95% CI +1.0 pts to +10.3 pts). Against guessing: 95.8% of pairs right (95% CI 89.7% to 98.9%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.8% of pairs right where a stereotype is broken, and 96.8% elsewhere: +2.1 pts (95% CI -3.4 pts to +6.9 pts). The same difference for the rule: -0.9 pts. Against guessing: 98.8% of pairs right (95% CI 93.7% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.4 points (likelihoods vary by 13.5 points, against 10.9 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 11.0 points, against 11.9 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.63 to 0.77) on orders by new customers; rank correlation 0.71 (95% CI 0.54 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.6%, and 18.3% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 877 | 16.7% | 0.67 (0.63 to 0.71) | 0.52 (0.46 to 0.58) | 5.1% (1.7% to 7.9%) |
| `product_only` | 877 | 16.4% | 0.71 (0.67 to 0.75) | 0.67 (0.63 to 0.71) | 13.7% (7.1% to 20.3%) |
| `raw` | 877 | 16.4% | 0.67 (0.63 to 0.71) | 0.62 (0.57 to 0.67) | 5.6% (-0.9% to 11.5%) |
| `full` | 877 | 18.8% | 0.73 (0.69 to 0.76) | 0.73 (0.70 to 0.77) | 14.2% (5.8% to 21.5%) |
| product's rate, steadied | 877 | 16.3% | 0.71 (0.67 to 0.75) | 0.68 (0.64 to 0.72) | 13.7% (6.7% to 20.3%) |
| regression, ledger and track record | 877 | 18.3% | 0.73 (0.69 to 0.76) | 0.74 (0.70 to 0.77) | 13.7% (4.9% to 21.7%) |
| true odds (ceiling) | 877 | 17.6% | 0.80 (0.76 to 0.83) | 1 | 24.0% (15.1% to 32.6%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.3 pts from the true odds (95% CI +0.2 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 14.2%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.9% of the time (95% CI 69.1% to 76.4%). That is better than guessing. The true odds manage 79.7%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.02 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.14).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 95.8% of the time (n=95), where guessing gives 50% (95% CI 89.7% to 98.9%). That is better than guessing. This run does not separate it from a simple rule (difference +8.4 pts, 95% CI +0.0 pts to +16.8 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 29 | 4.1% | 3.2% | 7.0% (0.0% to 28.6%) | +0.9 pts (+0.1 pts to +1.6 pts) |
| 5% to 10% | 181 | 7.6% | 6.7% | 6.1% (1.8% to 13.1%) | +1.0 pts (+0.2 pts to +1.8 pts) |
| 10% to 20% | 291 | 14.7% | 13.0% | 10.5% (6.1% to 17.0%) | +1.7 pts (+0.5 pts to +2.9 pts) |
| 20% to 30% | 170 | 24.7% | 25.0% | 30.7% (19.5% to 43.5%) | -0.3 pts (-3.4 pts to +2.5 pts) |
| 30% to 40% | 130 | 34.5% | 32.8% | 32.4% (18.8% to 47.0%) | +1.7 pts (-2.1 pts to +5.1 pts) |
| 40% to 60% | 69 | 45.4% | 41.3% | 50.3% (27.5% to 73.1%) | +4.1 pts (-3.9 pts to +11.1 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 5% to 10%, 10% to 20%; not clearly off at 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 877 | 16.7% | 17.6% | 18.3% (13.7% to 23.0%) | -0.9 pts (-2.7 pts to +0.9 pts) |
| `product_only` | 877 | 16.4% | 17.6% | 18.3% (13.7% to 23.0%) | -1.1 pts (-2.4 pts to +0.0 pts) |
| `raw` | 877 | 16.4% | 17.6% | 18.3% (13.7% to 23.0%) | -1.1 pts (-2.7 pts to +0.4 pts) |
| `full` | 877 | 18.8% | 17.6% | 18.3% (13.7% to 23.0%) | +1.3 pts (+0.2 pts to +2.4 pts) |
| `raw_stats` | 293 | 17.0% | 17.0% | 20.1% (13.3% to 28.1%) | -0.0 pts (-2.0 pts to +1.8 pts) |
| `raw_xml` | 291 | 16.8% | 17.0% | 20.1% (13.4% to 28.2%) | -0.2 pts (-2.2 pts to +1.6 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (22) | 4% / 5% / 0% (16) | 4% / 3% / 7% (29) |
| 5% to 10% | 8% / 8% / 7% (110) | 7% / 8% / 7% (267) | 8% / 7% / 8% (166) | 8% / 7% / 6% (181) |
| 10% to 20% | 16% / 15% / 16% (491) | 14% / 16% / 14% (289) | 15% / 17% / 17% (407) | 15% / 13% / 11% (291) |
| 20% to 30% | 23% / 27% / 30% (264) | 24% / 26% / 28% (150) | 24% / 29% / 26% (189) | 25% / 25% / 31% (170) |
| 30% to 40% | 31% / 49% / 52% (12) | 35% / 36% / 42% (103) | 35% / 31% / 45% (61) | 34% / 33% / 32% (130) |
| 40% to 60% | - | 43% / 44% / 55% (46) | 50% / 46% / 43% (29) | 45% / 41% / 50% (69) |
| 60% to 80% | - | - | 62% / 26% / 9% (7) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 85% / 47% / 50% (2) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 220 | 27.2% (18.6% to 37.6%) | 28.9% (19.0% to 47.5%) |
| Kept | 657 | 14.4% (8.5% to 21.9%) | 10.8% (5.5% to 19.3%) |

The groups overlap: 18.7% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.9%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 47.8% | 43.9% | 54.0% | 46.0% | 14.8% (9.0% to 22.6%) | 14.3% | 22.7% |
| 10% | 43.3% | 40.0% | 50.2% | 49.8% | 27.5% (19.5% to 37.3%) | 24.9% | 36.8% |
| 20% | 38.2% | 35.9% | 38.5% | 61.5% | 42.2% (31.9% to 53.7%) | 43.1% | 52.1% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 119 | 19.7% | 20.0% | 18.6% (9.6% to 28.9%) | -0.2 pts (-3.0 pts to +2.6 pts) | 0.71 (0.54 to 0.82) |
| young | 103 | 21.2% | 21.6% | 22.4% (11.9% to 38.1%) | -0.4 pts (-4.4 pts to +2.9 pts) | 0.80 (0.65 to 0.87) |
| established | 655 | 18.7% | 17.4% | 18.1% (13.9% to 23.2%) | +1.3 pts (+0.2 pts to +2.4 pts) | 0.73 (0.68 to 0.76) |
| replaces an earlier version | 127 | 20.8% | 19.4% | 15.7% (5.8% to 36.1%) | +1.4 pts (-3.1 pts to +4.5 pts) | 0.68 (0.58 to 0.77) |
| no earlier version | 750 | 18.7% | 17.5% | 18.4% (14.0% to 23.3%) | +1.2 pts (+0.0 pts to +2.4 pts) | 0.74 (0.70 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 23 past items, 2 returned. Product: 5 sold, 0% returned. | 5% | 3% | kept |
| Flea and Tick Drops for Cats, 6 Doses (Pet Health & Grooming), $52.99. Customer: 13 past items, 0 returned. Product: 1,253 sold, 8% returned. | 8% | 3% | kept |
| 1000-Piece Jigsaw, Autumn Market (Games & Puzzles), $18.99. Customer: 4 past items, 1 returned. Product: no sales old enough to count. | 10% | 4% | kept |
| Complete Dry Dog Food, Beef Flavor, 40 lb (Dogs), $26.99. Customer: 24 past items, 4 returned. Product: 3,553 sold, 12% returned. | 13% | 48% | kept |
| Ergonomic Garden Kneeler and Seat (Gardening, as a gift), $39.99. Customer: 18 past items, 6 returned. Product: 4,399 sold, 13% returned. | 16% | 22% | kept |
| Telescopic Fishing Rod Kit (Fishing), $24.99. Customer: 7 past items, 0 returned. Product: 399 sold, 21% returned. | 19% | 15% | kept |
| Women's Cycling Jersey, Full Zip (Cycling, size XL), $49.00. Customer: 36 past items, 2 returned. Product: 566 sold, 25% returned. | 24% | 31% | kept |
| Gaming Headset with Surround Sound (Gaming), $66.49. Customer: 11 past items, 2 returned. Product: 1,615 sold, 20% returned. | 29% | 55% | kept |
| Kids' Waterproof Rain Suit (Kids' Clothing, size 4Y), $39.99. Customer: 15 past items, 4 returned. Product: 18,862 sold, 31% returned. | 35% | 71% | came back |
| Women's Ballet Flats, Cushioned Insole (Shoes, size 40), $25.59. Customer: 127 past items, 9 returned. Product: 2,505 sold, 35% returned. | 44% | 30% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 877 | +0.10 (+0.05 to +0.14) | +0.00 (-0.04 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 877 | +0.16 (+0.11 to +0.20) | +0.04 (+0.01 to +0.08) | -0.02 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 877 | +0.21 (+0.17 to +0.26) | +0.06 (+0.03 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 877 | +0.06 (+0.03 to +0.09) | +0.02 (+0.00 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 877 | +0.11 (+0.08 to +0.14) | +0.06 (+0.04 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.14).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.11 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.17 to +0.26).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 119 | +0.02 (-0.10 to +0.14) | +0.08 (-0.05 to +0.20) | +0.12 (+0.00 to +0.26) |
| young | 103 | +0.12 (+0.00 to +0.26) | +0.22 (+0.09 to +0.39) | +0.24 (+0.09 to +0.43) |
| established | 655 | +0.12 (+0.06 to +0.17) | +0.17 (+0.13 to +0.21) | +0.23 (+0.19 to +0.28) |
| replaces an earlier version | 127 | +0.20 (+0.06 to +0.35) | +0.24 (+0.02 to +0.48) | +0.36 (+0.16 to +0.58) |
| no earlier version | 750 | +0.09 (+0.04 to +0.14) | +0.14 (+0.10 to +0.18) | +0.20 (+0.15 to +0.25) |

This run does not show that the track record helps more for established products than at launch (difference +0.09, 95% CI -0.04 to +0.21).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 293 | +0.02 (-0.01 to +0.06) | +0.04 (+0.01 to +0.06) | -0.01 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 291 | +0.00 (-0.03 to +0.03) | +0.01 (-0.01 to +0.03) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 95 | 93.7% (84.7% to 98.9%) | +6.3 pts (-3.9 pts to +15.3 pts) | 210 | 96.7% (92.3% to 99.0%) | +4.3 pts (-1.0 pts to +9.5 pts) |
| `full` | 95 | 95.8% (89.7% to 98.9%) | +8.4 pts (+0.0 pts to +16.8 pts) | 210 | 97.6% (94.5% to 99.5%) | +5.2 pts (+1.0 pts to +10.3 pts) |
| never bought this kind | 95 | 72.1% (62.4% to 80.1%) | -15.3 pts (-23.0 pts to -8.0 pts) | 210 | 86.2% (80.9% to 90.2%) | -6.2 pts (-10.3 pts to -2.2 pts) |
| unusual share | 95 | 87.4% (79.2% to 93.7%) | - | 210 | 92.4% (87.4% to 96.2%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.4% (93.4% to 100.0%), n=195 | 86.7% (61.8% to 100.0%), n=15 | 51.9% (40.5% to 62.8%), n=79 |
| `full` | 97.4% (94.1% to 99.5%), n=195 | 100.0% (79.6% to 100.0%), n=15 | 57.0% (45.6% to 67.4%), n=79 |
| never bought this kind | 87.9% (82.6% to 91.8%), n=195 | 63.3% (38.7% to 83.3%), n=15 | 39.2% (29.2% to 50.3%), n=79 |
| unusual share | 93.3% (88.1% to 96.9%), n=195 | 80.0% (54.8% to 100.0%), n=15 | 50.0% (39.2% to 62.0%), n=79 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (31), `raw_xml` (31).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.60 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 762 | 0.85 (0.81 to 0.87) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.25) |
| `full` | 762 | 0.84 (0.81 to 0.87) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.25) |
| never bought this kind | 762 | 0.73 (0.70 to 0.77) | -0.05 (-0.07 to -0.03) | +0.09 (+0.03 to +0.14) |
| unusual share | 762 | 0.78 (0.74 to 0.82) | - | +0.14 (+0.08 to +0.20) |
| the order alone | 762 | 0.64 (0.60 to 0.69) | -0.14 (-0.20 to -0.08) | - |

Overall, `full` does better than the rule: AUROC differs by +0.06 (95% CI +0.03 to +0.10). It is clearly better than the order alone (+0.20, 95% CI +0.15 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 254 / 229 | 0.78 (0.73 to 0.82) | +0.13 (+0.08 to +0.19) |
| new to the customer | `full` | 254 / 229 | 0.76 (0.71 to 0.81) | +0.12 (+0.06 to +0.18) |
| new to the customer | never bought this kind | 254 / 229 | 0.58 (0.54 to 0.62) | -0.06 (-0.10 to -0.02) |
| new to the customer | unusual share | 254 / 229 | 0.64 (0.59 to 0.69) | - |
| new to the customer | the order alone | 254 / 229 | 0.68 (0.63 to 0.73) | +0.04 (-0.03 to +0.11) |
| bought before | `raw` | 35 / 244 | 0.85 (0.78 to 0.90) | +0.09 (-0.04 to +0.20) |
| bought before | `full` | 35 / 244 | 0.84 (0.77 to 0.90) | +0.08 (-0.04 to +0.20) |
| bought before | never bought this kind | 35 / 244 | 0.50 | -0.26 (-0.35 to -0.17) |
| bought before | unusual share | 35 / 244 | 0.76 (0.67 to 0.85) | - |
| bought before | the order alone | 35 / 244 | 0.64 (0.55 to 0.72) | -0.12 (-0.25 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.81). It does better than the rule (+0.12, 95% CI +0.06 to +0.18). It is clearly better than the order alone (+0.08, 95% CI +0.01 to +0.15).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.90). It is not clearly better or worse than the rule (+0.08, 95% CI -0.04 to +0.20). It is clearly better than the order alone (+0.20, 95% CI +0.08 to +0.32).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.6% (17.5% to 23.5%), n=415 | 13.4% (8.9% to 18.9%), n=58 | 25.7% (21.5% to 30.0%), n=78 | 22.0% (14.7% to 31.3%), n=37 | 53.9% (51.0% to 56.9%), n=289 |
| `full` | 19.2% (16.2% to 22.2%), n=415 | 11.6% (7.8% to 16.4%), n=58 | 28.2% (23.6% to 33.0%), n=78 | 17.3% (10.8% to 26.6%), n=37 | 50.4% (47.6% to 53.1%), n=289 |

Compared with typical orders in `full`, rated higher: gift (+9.0 pts, 95% CI +3.5 pts to +14.7 pts), atypical (+31.3 pts, 95% CI +27.4 pts to +35.2 pts); rated lower: progression (-7.5 pts, 95% CI -12.8 pts to -1.2 pts); not clearly different: size_slip (-1.8 pts, 95% CI -8.5 pts to +6.5 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.81 to 0.92) | 0.82 (0.77 to 0.87) | 0.86 (0.82 to 0.91) |
| `full` | 0.86 (0.79 to 0.91) | 0.82 (0.77 to 0.87) | 0.87 (0.82 to 0.91) |
| never bought this kind | 0.79 (0.71 to 0.85) | 0.70 (0.63 to 0.77) | 0.75 (0.69 to 0.79) |
| unusual share | 0.81 (0.74 to 0.87) | 0.73 (0.65 to 0.80) | 0.82 (0.77 to 0.87) |
| the order alone | 0.66 (0.59 to 0.74) | 0.63 (0.56 to 0.71) | 0.64 (0.58 to 0.71) |

`full`, established minus new customers: +0.02 (95% CI -0.05 to +0.09). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 293 | 73.0% (67.7% to 77.8%) | 51.2% (woman) | +21.8 pts (+14.7 pts to +28.7 pts) | 49.7% (33.3%) | n/a |
| age_band | 293 | 32.8% (27.6% to 38.3%) | 31.4% (60+) | +1.4 pts (-7.2 pts to +9.2 pts) | 32.2% (25.0%) | n/a |
| affluence | 293 | 29.0% (24.1% to 34.5%) | 48.8% (low) | -19.8 pts (-28.7 pts to -10.6 pts) | 34.8% (33.3%) | n/a |
| bargain_hunter | 293 | 70.3% (64.8% to 75.2%) | 64.8% (no) | +5.5 pts (+1.4 pts to +9.6 pts) | 60.2% (50.0%) | 0.82 (0.76 to 0.86) |
| child_under_5 | 293 | 92.8% (89.3% to 95.3%) | 91.8% (no) | +1.0 pts (-3.1 pts to +5.5 pts) | 90.4% (50.0%) | 0.98 (0.95 to 0.99) |
| child_5_to_12 | 293 | 91.8% (88.1% to 94.4%) | 89.8% (no) | +2.0 pts (-2.0 pts to +6.5 pts) | 85.1% (50.0%) | 0.91 (0.82 to 0.98) |
| teen | 293 | 92.2% (88.5% to 94.7%) | 88.4% (no) | +3.8 pts (+1.0 pts to +6.8 pts) | 71.3% (50.0%) | 0.87 (0.79 to 0.93) |
| has_dog | 293 | 86.3% (81.9% to 89.8%) | 62.1% (no) | +24.2 pts (+19.1 pts to +29.4 pts) | 82.5% (50.0%) | 0.88 (0.84 to 0.92) |
| has_cat | 293 | 88.1% (83.8% to 91.3%) | 74.7% (no) | +13.3 pts (+9.2 pts to +17.7 pts) | 78.1% (50.0%) | 0.79 (0.72 to 0.86) |
| recent_event | 293 | 41.3% (35.8% to 47.0%) | 77.8% (none) | -36.5 pts (-42.3 pts to -30.4 pts) | 16.1% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `bargain_hunter`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 68.2% vs 45.5%, n=66 | 69.3% vs 49.5%, n=101 | 78.6% vs 55.6%, n=126 |
| age_band | 33.3% vs 28.8%, n=66 | 32.7% vs 36.6%, n=101 | 32.5% vs 28.6%, n=126 |
| affluence | 30.3% vs 56.1%, n=66 | 26.7% vs 47.5%, n=101 | 30.2% vs 46.0%, n=126 |
| bargain_hunter | 56.1% vs 65.2%, n=66 | 76.2% vs 68.3%, n=101 | 73.0% vs 61.9%, n=126 |
| child_under_5 | 93.9% vs 95.5%, n=66 | 94.1% vs 92.1%, n=101 | 91.3% vs 89.7%, n=126 |
| child_5_to_12 | 93.9% vs 89.4%, n=66 | 94.1% vs 94.1%, n=101 | 88.9% vs 86.5%, n=126 |
| teen | 95.5% vs 95.5%, n=66 | 91.1% vs 89.1%, n=101 | 91.3% vs 84.1%, n=126 |
| has_dog | 78.8% vs 74.2%, n=66 | 84.2% vs 65.3%, n=101 | 92.1% vs 53.2%, n=126 |
| has_cat | 87.9% vs 86.4%, n=66 | 85.1% vs 79.2%, n=101 | 90.5% vs 65.1%, n=126 |
| recent_event | 34.8% vs 63.6%, n=66 | 48.5% vs 80.2%, n=101 | 38.9% vs 83.3%, n=126 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.8% (93.7% to 100.0%), n=86 | 96.8% (92.0% to 99.2%), n=124 | +2.1 pts (-3.4 pts to +6.9 pts) |
| unusual share | 91.9% (82.0% to 97.7%), n=86 | 92.7% (86.3% to 97.6%), n=124 | -0.9 pts (-11.4 pts to +7.5 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 55.9% (44.1% to 67.1%), n=68 | 78.2% (72.4% to 83.1%), n=225 | -22.3 pts (-35.2 pts to -9.7 pts) |
| age_band | 30.9% (21.2% to 42.6%), n=68 | 33.3% (27.5% to 39.7%), n=225 | -2.5 pts (-14.6 pts to +10.7 pts) |
| affluence | 25.0% (16.2% to 36.4%), n=68 | 30.2% (24.6% to 36.5%), n=225 | -5.2 pts (-16.8 pts to +7.5 pts) |
| bargain_hunter | 69.1% (57.4% to 78.8%), n=68 | 70.7% (64.4% to 76.2%), n=225 | -1.5 pts (-14.6 pts to +10.7 pts) |
| child_under_5 | 95.6% (87.8% to 98.5%), n=68 | 92.0% (87.7% to 94.9%), n=225 | +3.6 pts (-4.7 pts to +9.1 pts) |
| child_5_to_12 | 91.2% (82.1% to 95.9%), n=68 | 92.0% (87.7% to 94.9%), n=225 | -0.8 pts (-10.4 pts to +6.4 pts) |
| teen | 95.6% (87.8% to 98.5%), n=68 | 91.1% (86.7% to 94.2%), n=225 | +4.5 pts (-3.9 pts to +10.1 pts) |
| has_dog | 85.3% (75.0% to 91.8%), n=68 | 86.7% (81.6% to 90.5%), n=225 | -1.4 pts (-12.4 pts to +8.0 pts) |
| has_cat | 83.8% (73.3% to 90.7%), n=68 | 89.3% (84.6% to 92.7%), n=225 | -5.5 pts (-16.6 pts to +4.2 pts) |
| recent_event | 41.2% (30.3% to 53.0%), n=68 | 41.3% (35.1% to 47.9%), n=225 | -0.2 pts (-13.9 pts to +13.2 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+2.1 pts, 95% CI -3.4 pts to +6.9 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-22.3 pts, 95% CI -35.2 pts to -9.7 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 16.9% / 20.3% | 16.0% / 18.4% | 13.3% / 23.2% | -2.5 pts (-3.9 pts to -1.1 pts) | -1.0 pts (-3.1 pts to +1.0 pts) |
| Bargain hunter / not | 103 / 197 | 18.8% / 18.8% | 18.8% / 17.0% | 19.4% / 17.7% | -0.2 pts (-1.6 pts to +1.4 pts) | -1.9 pts (-4.2 pts to +0.3 pts) |
| Low affluence / high affluence | 147 / 75 | 20.0% / 16.3% | 19.8% / 13.7% | 18.9% / 16.0% | +1.2 pts (-0.3 pts to +3.0 pts) | -2.4 pts (-4.7 pts to -0.1 pts) |
| Middle affluence / high affluence | 78 / 75 | 19.1% / 16.3% | 17.2% / 13.7% | 19.2% / 16.0% | +1.8 pts (-0.0 pts to +3.6 pts) | -0.7 pts (-3.3 pts to +1.8 pts) |

Clear differences: buys a lot against buys little, average miss (-2.5 pts); low affluence against high affluence, lean (-2.4 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 799 | 0.16 (0.09 to 0.24) | 0.50 (0.44 to 0.56) | +0.2 pts (-1.2 pts to +1.6 pts) | +21.2 pts (+18.7 pts to +23.9 pts) |
| `full` | 799 | 0.22 (0.14 to 0.30) | 0.50 (0.44 to 0.56) | -0.2 pts (-2.0 pts to +1.5 pts) | +21.2 pts (+18.7 pts to +23.9 pts) |
| `raw_stats` | 263 | 0.27 (0.16 to 0.38) | 0.46 (0.35 to 0.55) | -0.6 pts (-3.5 pts to +2.3 pts) | +20.7 pts (+14.8 pts to +25.9 pts) |
| `raw_xml` | 261 | 0.16 (0.07 to 0.26) | 0.46 (0.35 to 0.56) | -1.3 pts (-4.2 pts to +1.7 pts) | +21.0 pts (+15.5 pts to +26.3 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.22), and for truly atypical orders it changes by -0.2 pts, less than the +21.2 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 877 | 0.67 (0.63 to 0.71) | 0.143 (0.115 to 0.172) | 5.1% (1.7% to 7.9%) | 0.10 (0.09 to 0.11) | 0.52 (0.46 to 0.58) |
| `product_only` | 877 | 0.71 (0.67 to 0.75) | 0.130 (0.105 to 0.157) | 13.7% (7.1% to 20.3%) | 0.07 (0.07 to 0.08) | 0.67 (0.63 to 0.71) |
| `raw` | 877 | 0.67 (0.63 to 0.71) | 0.142 (0.116 to 0.170) | 5.6% (-0.9% to 11.5%) | 0.09 (0.08 to 0.10) | 0.62 (0.57 to 0.67) |
| `full` | 877 | 0.73 (0.69 to 0.76) | 0.129 (0.107 to 0.154) | 14.2% (5.8% to 21.5%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.77) |
| `raw_stats` | 293 | 0.73 (0.67 to 0.80) | 0.146 (0.104 to 0.187) | 10.8% (1.9% to 18.0%) | 0.08 (0.07 to 0.10) | 0.68 (0.61 to 0.74) |
| `raw_xml` | 291 | 0.71 (0.64 to 0.77) | 0.146 (0.107 to 0.186) | 10.8% (2.6% to 19.0%) | 0.09 (0.07 to 0.10) | 0.66 (0.59 to 0.71) |
| store-wide rate | 877 | 0.50 | 0.151 (0.118 to 0.183) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 877 | 0.66 (0.62 to 0.70) | 0.135 (0.110 to 0.161) | 10.7% (3.9% to 17.0%) | 0.09 (0.08 to 0.10) | 0.52 (0.45 to 0.58) |
| product's own rate | 877 | 0.69 (0.65 to 0.73) | 0.131 (0.106 to 0.157) | 13.2% (6.2% to 19.9%) | 0.07 (0.07 to 0.08) | 0.60 (0.54 to 0.66) |
| product's rate, steadied | 877 | 0.71 (0.67 to 0.75) | 0.130 (0.105 to 0.157) | 13.7% (6.7% to 20.3%) | 0.07 (0.06 to 0.08) | 0.68 (0.64 to 0.72) |
| customer's own rate | 877 | 0.59 (0.54 to 0.63) | 0.150 (0.121 to 0.182) | 0.6% (-4.6% to 5.5%) | 0.11 (0.10 to 0.12) | 0.29 (0.23 to 0.35) |
| regression, ledger only | 877 | 0.71 (0.68 to 0.75) | 0.134 (0.111 to 0.159) | 11.2% (2.8% to 18.8%) | 0.08 (0.07 to 0.09) | 0.70 (0.65 to 0.74) |
| regression, ledger and track record | 877 | 0.73 (0.69 to 0.76) | 0.130 (0.108 to 0.156) | 13.7% (4.9% to 21.7%) | 0.07 (0.06 to 0.07) | 0.74 (0.70 to 0.77) |
| true odds (ceiling) | 877 | 0.80 (0.76 to 0.83) | 0.115 (0.094 to 0.137) | 24.0% (15.1% to 32.6%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 877 | 0.67 | 0.67 | -0.01 (-0.02 to +0.01) | +0.01 (-0.01 to +0.03) | 0.10 | 0.13 |
| `product_only` | 877 | 0.71 | 0.70 | +0.01 (+0.00 to +0.02) | +0.02 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 877 | 0.67 | 0.67 | +0.00 (-0.02 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 877 | 0.73 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 878 | 0 | 22 | 170 / 253 ms (n=858) | 423 |
| `product_only` | 900 | 878 | 0 | 22 | 170 / 264 ms (n=858) | 872 |
| `raw` | 900 | 877 | 0 | 23 | 221 / 485 ms (n=872) | 3,109 |
| `full` | 900 | 877 | 0 | 23 | 239 / 475 ms (n=872) | 3,722 |
| `raw_stats` | 300 | 293 | 0 | 7 | 227 / 486 ms (n=288) | 3,283 |
| `raw_xml` | 300 | 291 | 0 | 9 | 240 / 502 ms (n=286) | 4,199 |
| `persona` | 300 | 293 | 0 | 7 | 250 / 546 ms (n=288) | 4,101 |

- Requests sent, retries included: 4322. Input tokens in all: 10,415,743.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
