# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,474 of 4,500 requests are answered, the last one at 2026-12-26 00:49 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 292.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.7 points; not steadily too high or too low (on average +0.7 pts, 95% CI -1.2 pts to +2.4 pts). Against guessing: rank correlation 0.75 (95% CI 0.68 to 0.80) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.03 to +0.04), +0.23 against the category rate (95% CI +0.13 to +0.37). Against guessing: rank correlation 0.75 (95% CI 0.68 to 0.80) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.09 (95% CI +0.01 to +0.17). Against guessing: rank correlation 0.64 (95% CI 0.55 to 0.71, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.13 (95% CI +0.05 to +0.21). Against guessing: rank correlation 0.69 (95% CI 0.61 to 0.75) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | `full` gets 97.1% of 34 pairs right, +8.8 pts against the rule (95% CI -1.8 pts to +23.1 pts). On all 71 hinted pairs: 98.6%, +8.5 pts (95% CI +1.4 pts to +19.2 pts). Against guessing: 97.1% of pairs right (95% CI 85.1% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 26 pairs in which a stereotype is broken and 45 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.9 points (likelihoods vary by 12.9 points, against 10.6 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 12.9 points, against 11.4 for established ones). Against guessing: rank correlation 0.73 (95% CI 0.54 to 0.85, so the exact figure is uncertain) on orders by new customers; rank correlation 0.61 (95% CI 0.32 to 0.82, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.8%, and 20.3% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 292 | 16.3% | 0.67 (0.60 to 0.74) | 0.56 (0.44 to 0.65) | 3.5% (-1.6% to 7.8%) |
| `product_only` | 292 | 15.8% | 0.72 (0.65 to 0.78) | 0.69 (0.61 to 0.75) | 12.7% (2.0% to 23.2%) |
| `raw` | 292 | 15.9% | 0.65 (0.58 to 0.72) | 0.64 (0.55 to 0.71) | 5.5% (-2.4% to 13.8%) |
| `full` | 292 | 18.4% | 0.73 (0.66 to 0.79) | 0.75 (0.68 to 0.80) | 15.5% (4.4% to 25.4%) |
| product's rate, steadied | 292 | 15.8% | 0.72 (0.65 to 0.79) | 0.68 (0.60 to 0.75) | 12.6% (1.3% to 23.1%) |
| regression, ledger and track record | 292 | 17.7% | 0.72 (0.65 to 0.78) | 0.75 (0.68 to 0.79) | 12.4% (-1.2% to 24.0%) |
| true odds (ceiling) | 292 | 17.8% | 0.81 (0.75 to 0.87) | 1 | 24.5% (10.5% to 36.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.7 pts from the true odds (95% CI -1.2 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.5%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.0% of the time (95% CI 66.0% to 79.5%). That is better than guessing. The true odds manage 81.3%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.03 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.01 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.05 to +0.21).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.1% of the time (n=34), where guessing gives 50% (95% CI 85.1% to 100.0%). That is better than guessing. This run does not separate it from a simple rule (difference +8.8 pts, 95% CI -1.8 pts to +23.1 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 9 | 4.5% | 3.0% | 27.8% | +1.5 pts |
| 5% to 10% | 66 | 7.6% | 6.3% | 3.9% (0.1% to 17.4%) | +1.3 pts (-0.1 pts to +2.4 pts) |
| 10% to 20% | 88 | 14.3% | 12.4% | 11.4% (2.4% to 25.3%) | +1.9 pts (-0.2 pts to +3.8 pts) |
| 20% to 30% | 48 | 25.1% | 28.2% | 40.7% (18.7% to 63.9%) | -3.1 pts (-7.3 pts to +1.0 pts) |
| 30% to 40% | 56 | 34.3% | 33.3% | 35.2% (14.6% to 58.8%) | +1.0 pts (-5.1 pts to +7.5 pts) |
| 40% to 60% | 22 | 43.1% | 44.7% | 55.2% (16.0% to 93.8%) | -1.7 pts (-20.7 pts to +16.4 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 292 | 16.3% | 17.8% | 20.3% (13.2% to 29.1%) | -1.5 pts (-5.0 pts to +1.3 pts) |
| `product_only` | 292 | 15.8% | 17.8% | 20.3% (13.2% to 29.1%) | -1.9 pts (-3.7 pts to -0.3 pts) |
| `raw` | 292 | 15.9% | 17.8% | 20.3% (13.2% to 29.1%) | -1.9 pts (-4.9 pts to +0.9 pts) |
| `full` | 292 | 18.4% | 17.8% | 20.3% (13.2% to 29.1%) | +0.7 pts (-1.2 pts to +2.4 pts) |
| `raw_stats` | 101 | 16.8% | 16.7% | 15.1% (6.4% to 29.5%) | +0.2 pts (-4.5 pts to +4.0 pts) |
| `raw_xml` | 101 | 15.8% | 16.2% | 14.7% (5.2% to 28.8%) | -0.5 pts (-4.0 pts to +2.6 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 6% / 0% (10) | 4% / 8% / 0% (7) | 4% / 3% / 28% (9) |
| 5% to 10% | 8% / 7% / 7% (36) | 8% / 8% / 10% (98) | 8% / 6% / 9% (55) | 8% / 6% / 4% (66) |
| 10% to 20% | 16% / 17% / 21% (168) | 14% / 16% / 20% (74) | 15% / 19% / 23% (133) | 14% / 12% / 11% (88) |
| 20% to 30% | 23% / 28% / 29% (83) | 24% / 29% / 26% (45) | 24% / 27% / 23% (67) | 25% / 28% / 41% (48) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 36% / 42% (57) | 35% / 28% / 30% (20) | 34% / 33% / 35% (56) |
| 40% to 60% | - | 43% / 71% / 99% (8) | 51% / 57% / 87% (8) | 43% / 45% / 55% (22) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 74 | 26.1% (16.3% to 38.1%) | 28.0% (22.4% to 40.9%) |
| Kept | 218 | 13.1% (8.1% to 22.3%) | 10.4% (5.3% to 17.5%) |

The groups overlap: 20.8% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 14.9%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.7% | 46.2% | 57.7% | 42.3% | 14.2% (6.3% to 26.5%) | 11.1% | 17.6% |
| 10% | 41.0% | 40.2% | 62.5% | 37.5% | 30.8% (15.7% to 45.0%) | 16.4% | 28.9% |
| 20% | 37.0% | 36.5% | 42.4% | 57.6% | 41.8% (24.1% to 64.2%) | 39.1% | 46.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 65 | 22.8% | 22.6% | 19.0% (8.6% to 33.0%) | +0.2 pts (-2.8 pts to +3.4 pts) | 0.61 (0.32 to 0.82) |
| young | 30 | 15.4% | 13.0% | 13.1% (0.5% to 32.2%) | +2.4 pts (-0.3 pts to +5.1 pts) | 0.85 (0.64 to 0.93) |
| established | 197 | 18.3% | 17.6% | 20.5% (12.3% to 30.0%) | +0.6 pts (-1.3 pts to +2.4 pts) | 0.74 (0.67 to 0.80) |
| replaces an earlier version | 49 | 22.4% | 20.2% | 14.7% (2.7% to 51.2%) | +2.2 pts (-1.4 pts to +4.8 pts) | 0.74 (0.55 to 0.86) |
| no earlier version | 243 | 18.2% | 17.6% | 20.6% (13.2% to 29.8%) | +0.6 pts (-1.4 pts to +2.3 pts) | 0.75 (0.69 to 0.80) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Freeze-Dried Beef Liver Treats, 16 oz (Dogs), $28.04. Customer: 6 past items, 0 returned. Product: 1,075 sold, 4% returned. | 5% | 7% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $15.99. Customer: 7 past items, 0 returned. Product: 52 sold, 12% returned. | 8% | 7% | kept |
| Corporate Finance: Models and Cases, 5th Edition (Business & Careers), $95.00. Customer: 477 past items, 35 returned. Product: 150 sold, 5% returned. | 10% | 15% | kept |
| Tough Rubber Chew Toy (Dogs), $13.99. Customer: 7 past items, 2 returned. Product: 4,450 sold, 6% returned. | 12% | 33% | came back |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 16 past items, 1 returned. Product: 11,257 sold, 13% returned. | 15% | 11% | kept |
| Steel Toe Work Boots, Slip Resistant (Work & Safety Clothing, size 42), $99.95. Customer: 67 past items, 2 returned. Product: 802 sold, 25% returned. | 20% | 10% | kept |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 8 past items, 5 returned. Product: 6,798 sold, 9% returned. | 25% | 52% | kept |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 18 past items, 7 returned. Product: 6,798 sold, 9% returned. | 31% | 18% | kept |
| Wireless Game Controller, PC and Console (Gaming), $39.99. Customer: 7 past items, 1 returned. Product: 1,076 sold, 37% returned. | 37% | 41% | came back |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size XS), $13.49. Customer: 6 past items, 3 returned. Product: 32,177 sold, 34% returned. | 44% | 60% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 292 | +0.09 (+0.01 to +0.17) | -0.02 (-0.08 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 292 | +0.13 (+0.05 to +0.21) | +0.05 (+0.00 to +0.10) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 292 | +0.19 (+0.11 to +0.29) | +0.06 (+0.00 to +0.12) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 292 | +0.06 (+0.01 to +0.12) | +0.01 (-0.02 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 292 | +0.10 (+0.05 to +0.16) | +0.08 (+0.04 to +0.12) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.09 (95% CI +0.01 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.05 to +0.21).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.11 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.01 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 65 | +0.03 (-0.16 to +0.24) | -0.03 (-0.19 to +0.13) | +0.06 (-0.14 to +0.28) |
| young | 30 | +0.03 (-0.24 to +0.33) | +0.05 (-0.11 to +0.25) | +0.13 (-0.09 to +0.45) |
| established | 197 | +0.14 (+0.03 to +0.24) | +0.21 (+0.11 to +0.32) | +0.26 (+0.15 to +0.38) |
| replaces an earlier version | 49 | +0.20 (-0.04 to +0.46) | +0.03 (-0.12 to +0.20) | +0.32 (+0.12 to +0.55) |
| no earlier version | 243 | +0.09 (-0.01 to +0.19) | +0.15 (+0.07 to +0.24) | +0.19 (+0.09 to +0.28) |

It helps more for established products than at launch (difference +0.24, 95% CI +0.05 to +0.43).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 101 | +0.01 (-0.04 to +0.07) | +0.03 (-0.02 to +0.08) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 101 | +0.00 (-0.04 to +0.04) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 34 | 91.2% (73.0% to 100.0%) | +2.9 pts (-15.2 pts to +18.2 pts) | 71 | 95.8% (85.3% to 100.0%) | +5.6 pts (-5.4 pts to +16.7 pts) |
| `full` | 34 | 97.1% (85.1% to 100.0%) | +8.8 pts (-1.8 pts to +23.1 pts) | 71 | 98.6% (92.4% to 100.0%) | +8.5 pts (+1.4 pts to +19.2 pts) |
| never bought this kind | 34 | 70.6% (53.8% to 83.2%) | -17.6 pts (-30.9 pts to -5.8 pts) | 71 | 83.8% (73.4% to 90.7%) | -6.3 pts (-14.2 pts to +2.0 pts) |
| unusual share | 34 | 88.2% (73.0% to 97.1%) | - | 71 | 90.1% (79.0% to 97.2%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.5% (91.9% to 100.0%), n=67 | 50.0%, n=4 | 58.3% (37.5% to 79.2%), n=24 |
| `full` | 98.5% (91.9% to 100.0%), n=67 | 100.0%, n=4 | 58.3% (37.5% to 79.2%), n=24 |
| never bought this kind | 84.3% (73.8% to 91.1%), n=67 | 75.0%, n=4 | 33.3% (17.7% to 53.8%), n=24 |
| unusual share | 89.6% (77.8% to 97.0%), n=67 | 100.0%, n=4 | 43.8% (25.0% to 63.1%), n=24 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (14), `raw_xml` (14).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.57 to 0.71). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 262 | 0.87 (0.82 to 0.92) | +0.11 (+0.06 to +0.17) | +0.23 (+0.15 to +0.32) |
| `full` | 262 | 0.87 (0.82 to 0.91) | +0.11 (+0.05 to +0.16) | +0.23 (+0.14 to +0.32) |
| never bought this kind | 262 | 0.71 (0.64 to 0.77) | -0.06 (-0.11 to -0.01) | +0.07 (-0.04 to +0.16) |
| unusual share | 262 | 0.76 (0.70 to 0.83) | - | +0.12 (+0.03 to +0.22) |
| the order alone | 262 | 0.64 (0.57 to 0.71) | -0.12 (-0.22 to -0.03) | - |

Overall, `full` does better than the rule: AUROC differs by +0.11 (95% CI +0.05 to +0.16). It is clearly better than the order alone (+0.23, 95% CI +0.14 to +0.32).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 84 / 90 | 0.82 (0.75 to 0.88) | +0.19 (+0.10 to +0.26) |
| new to the customer | `full` | 84 / 90 | 0.82 (0.75 to 0.89) | +0.19 (+0.10 to +0.28) |
| new to the customer | never bought this kind | 84 / 90 | 0.57 (0.50 to 0.64) | -0.06 (-0.15 to +0.01) |
| new to the customer | unusual share | 84 / 90 | 0.63 (0.55 to 0.71) | - |
| new to the customer | the order alone | 84 / 90 | 0.67 (0.57 to 0.76) | +0.04 (-0.10 to +0.16) |
| bought before | `raw` | 11 / 77 | 0.90 (0.81 to 0.96) | +0.10 (-0.06 to +0.28) |
| bought before | `full` | 11 / 77 | 0.88 (0.78 to 0.96) | +0.08 (-0.08 to +0.25) |
| bought before | never bought this kind | 11 / 77 | 0.50 | -0.30 (-0.45 to -0.13) |
| bought before | unusual share | 11 / 77 | 0.80 (0.63 to 0.95) | - |
| bought before | the order alone | 11 / 77 | 0.64 (0.49 to 0.77) | -0.16 (-0.38 to +0.05) |

- Subcategory new to the customer: `full` has AUROC 0.82 (95% CI 0.75 to 0.89). It does better than the rule (+0.19, 95% CI +0.10 to +0.28). It is clearly better than the order alone (+0.15, 95% CI +0.04 to +0.27).
- Subcategory bought before: `full` has AUROC 0.88 (95% CI 0.78 to 0.96, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.08, 95% CI -0.08 to +0.25). It is clearly better than the order alone (+0.24, 95% CI +0.09 to +0.40).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.2% (15.0% to 23.5%), n=148 | 11.5% (5.7% to 20.6%), n=19 | 27.7% (17.9% to 37.0%), n=15 | 17.5% (12.0% to 25.4%), n=15 | 55.0% (50.6% to 59.9%), n=95 |
| `full` | 18.2% (14.2% to 23.0%), n=148 | 9.8% (5.5% to 16.3%), n=19 | 26.8% (18.3% to 36.3%), n=15 | 13.6% (8.7% to 19.4%), n=15 | 51.7% (47.5% to 56.3%), n=95 |

Compared with typical orders in `full`, rated higher: atypical (+33.5 pts, 95% CI +27.6 pts to +39.2 pts); rated lower: progression (-8.4 pts, 95% CI -14.9 pts to -1.2 pts); not clearly different: gift (+8.6 pts, 95% CI -1.4 pts to +18.5 pts), size_slip (-4.6 pts, 95% CI -11.4 pts to +2.6 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.73 to 0.96) | 0.91 (0.84 to 0.96) | 0.88 (0.79 to 0.94) |
| `full` | 0.87 (0.74 to 0.96) | 0.88 (0.81 to 0.95) | 0.88 (0.80 to 0.95) |
| never bought this kind | 0.79 (0.67 to 0.89) | 0.70 (0.58 to 0.81) | 0.69 (0.60 to 0.79) |
| unusual share | 0.81 (0.69 to 0.91) | 0.70 (0.57 to 0.82) | 0.80 (0.69 to 0.90) |
| the order alone | 0.58 (0.45 to 0.71) | 0.66 (0.53 to 0.79) | 0.66 (0.56 to 0.76) |

`full`, established minus new customers: +0.01 (95% CI -0.10 to +0.15). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 102 | 74.5% (65.3% to 82.0%) | 54.9% (woman) | +19.6 pts (+8.8 pts to +30.4 pts) | 75.2% (50.0%) | n/a |
| age_band | 102 | 38.2% (29.4% to 47.9%) | 37.3% (60+) | +1.0 pts (-14.7 pts to +15.7 pts) | 40.3% (25.0%) | n/a |
| affluence | 102 | 29.4% (21.4% to 38.9%) | 42.2% (low) | -12.7 pts (-28.4 pts to +2.9 pts) | 33.3% (33.3%) | n/a |
| bargain_hunter | 102 | 63.7% (54.1% to 72.4%) | 57.8% (no) | +5.9 pts (-2.0 pts to +13.7 pts) | 58.9% (50.0%) | 0.80 (0.70 to 0.88) |
| child_under_5 | 102 | 96.1% (90.3% to 98.5%) | 88.2% (no) | +7.8 pts (+1.0 pts to +15.7 pts) | 94.2% (50.0%) | 0.99 (0.94 to 1.00) |
| child_5_to_12 | 102 | 93.1% (86.5% to 96.6%) | 87.3% (no) | +5.9 pts (-1.0 pts to +12.8 pts) | 86.2% (50.0%) | 0.94 (0.86 to 1.00) |
| teen | 102 | 91.2% (84.1% to 95.3%) | 86.3% (no) | +4.9 pts (+0.0 pts to +9.8 pts) | 70.9% (50.0%) | 0.79 (0.61 to 0.93) |
| has_dog | 102 | 85.3% (77.1% to 90.9%) | 63.7% (no) | +21.6 pts (+12.7 pts to +31.4 pts) | 81.5% (50.0%) | 0.84 (0.75 to 0.92) |
| has_cat | 102 | 87.3% (79.4% to 92.4%) | 77.5% (no) | +9.8 pts (+2.9 pts to +16.7 pts) | 74.8% (50.0%) | 0.79 (0.66 to 0.90) |
| recent_event | 102 | 34.3% (25.8% to 43.9%) | 76.5% (none) | -42.2 pts (-52.9 pts to -32.4 pts) | 19.2% (33.3%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `has_dog`, `has_cat`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 64.0% vs 44.0%, n=25 | 70.3% vs 51.4%, n=37 | 85.0% vs 65.0%, n=40 |
| age_band | 40.0% vs 28.0%, n=25 | 37.8% vs 51.4%, n=37 | 37.5% vs 30.0%, n=40 |
| affluence | 40.0% vs 48.0%, n=25 | 27.0% vs 35.1%, n=37 | 25.0% vs 45.0%, n=40 |
| bargain_hunter | 44.0% vs 64.0%, n=25 | 73.0% vs 59.5%, n=37 | 67.5% vs 52.5%, n=40 |
| child_under_5 | 96.0% vs 92.0%, n=25 | 97.3% vs 94.6%, n=37 | 95.0% vs 80.0%, n=40 |
| child_5_to_12 | 92.0% vs 84.0%, n=25 | 94.6% vs 97.3%, n=37 | 92.5% vs 80.0%, n=40 |
| teen | 92.0% vs 92.0%, n=25 | 91.9% vs 89.2%, n=37 | 90.0% vs 80.0%, n=40 |
| has_dog | 80.0% vs 76.0%, n=25 | 89.2% vs 75.7%, n=37 | 85.0% vs 45.0%, n=40 |
| has_cat | 84.0% vs 84.0%, n=25 | 86.5% vs 81.1%, n=37 | 90.0% vs 70.0%, n=40 |
| recent_event | 24.0% vs 64.0%, n=25 | 40.5% vs 73.0%, n=37 | 35.0% vs 87.5%, n=40 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (87.1% to 100.0%), n=26 | 97.8% (88.4% to 100.0%), n=45 | +2.2 pts (-10.8 pts to +11.6 pts) |
| unusual share | 88.5% (61.5% to 100.0%), n=26 | 91.1% (79.3% to 97.8%), n=45 | -2.6 pts (-30.1 pts to +15.6 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 47.6% (28.3% to 67.6%), n=21 | 81.5% (71.7% to 88.4%), n=81 | -33.9 pts (-56.5 pts to -11.1 pts) |
| age_band | 38.1% (20.8% to 59.1%), n=21 | 38.3% (28.4% to 49.2%), n=81 | -0.2 pts (-23.8 pts to +23.0 pts) |
| affluence | 14.3% (5.0% to 34.6%), n=21 | 33.3% (24.0% to 44.1%), n=81 | -19.0 pts (-35.7 pts to +3.3 pts) |
| bargain_hunter | 61.9% (40.9% to 79.2%), n=21 | 64.2% (53.3% to 73.8%), n=81 | -2.3 pts (-25.9 pts to +20.6 pts) |
| child_under_5 | 100.0% (84.5% to 100.0%), n=21 | 95.1% (88.0% to 98.1%), n=81 | +4.9 pts (-10.8 pts to +12.0 pts) |
| child_5_to_12 | 90.5% (71.1% to 97.3%), n=21 | 93.8% (86.4% to 97.3%), n=81 | -3.4 pts (-23.1 pts to +8.7 pts) |
| teen | 90.5% (71.1% to 97.3%), n=21 | 91.4% (83.2% to 95.8%), n=81 | -0.9 pts (-20.8 pts to +11.4 pts) |
| has_dog | 85.7% (65.4% to 95.0%), n=21 | 85.2% (75.9% to 91.3%), n=81 | +0.5 pts (-20.7 pts to +15.9 pts) |
| has_cat | 85.7% (65.4% to 95.0%), n=21 | 87.7% (78.7% to 93.2%), n=81 | -1.9 pts (-23.0 pts to +12.9 pts) |
| recent_event | 52.4% (32.4% to 71.7%), n=21 | 29.6% (20.8% to 40.3%), n=81 | +22.8 pts (-1.0 pts to +46.4 pts) |

- Pairs: too few to tell.
- Gender: worse where the stereotype is broken, as leaning on it would look (-33.9 pts, 95% CI -56.5 pts to -11.1 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 70 / 85 | 18.6% / 20.5% | 17.6% / 20.4% | 18.4% / 26.9% | -1.2 pts (-4.2 pts to +1.5 pts) | +0.9 pts (-3.5 pts to +5.0 pts) |
| Bargain hunter / not | 73 / 139 | 19.3% / 17.9% | 20.0% / 16.5% | 19.1% / 20.9% | -0.0 pts (-2.7 pts to +3.2 pts) | -2.1 pts (-5.7 pts to +1.6 pts) |
| Low affluence / high affluence | 100 / 53 | 19.2% / 14.2% | 19.2% / 13.8% | 23.2% / 16.6% | +1.2 pts (-1.5 pts to +3.5 pts) | -0.4 pts (-3.7 pts to +3.7 pts) |
| Middle affluence / high affluence | 59 / 53 | 21.0% / 14.2% | 18.8% / 13.8% | 18.4% / 16.6% | +3.0 pts (-0.7 pts to +6.4 pts) | +1.9 pts (-3.2 pts to +7.1 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 277 | 0.11 (0.01 to 0.23) | 0.52 (0.43 to 0.60) | +1.9 pts (-0.6 pts to +4.2 pts) | +22.5 pts (+17.8 pts to +26.8 pts) |
| `full` | 277 | 0.14 (0.03 to 0.25) | 0.52 (0.43 to 0.60) | +1.2 pts (-2.2 pts to +4.4 pts) | +22.5 pts (+17.8 pts to +26.8 pts) |
| `raw_stats` | 96 | 0.18 (-0.02 to 0.39) | 0.39 (0.21 to 0.56) | -0.0 pts (-4.9 pts to +5.0 pts) | +17.8 pts (+9.2 pts to +28.3 pts) |
| `raw_xml` | 96 | 0.06 (-0.12 to 0.26) | 0.40 (0.22 to 0.57) | -0.9 pts (-4.9 pts to +3.2 pts) | +18.5 pts (+9.7 pts to +28.5 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.14), and for truly atypical orders it changes by +1.2 pts, less than the +22.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 292 | 0.67 (0.60 to 0.74) | 0.159 (0.111 to 0.216) | 3.5% (-1.6% to 7.8%) | 0.10 (0.09 to 0.12) | 0.56 (0.44 to 0.65) |
| `product_only` | 292 | 0.72 (0.65 to 0.78) | 0.144 (0.099 to 0.198) | 12.7% (2.0% to 23.2%) | 0.07 (0.06 to 0.09) | 0.69 (0.61 to 0.75) |
| `raw` | 292 | 0.65 (0.58 to 0.72) | 0.156 (0.110 to 0.212) | 5.5% (-2.4% to 13.8%) | 0.09 (0.08 to 0.11) | 0.64 (0.55 to 0.71) |
| `full` | 292 | 0.73 (0.66 to 0.79) | 0.140 (0.100 to 0.187) | 15.5% (4.4% to 25.4%) | 0.07 (0.06 to 0.08) | 0.75 (0.68 to 0.80) |
| `raw_stats` | 101 | 0.70 (0.58 to 0.82) | 0.124 (0.067 to 0.203) | 2.9% (-17.4% to 17.5%) | 0.09 (0.06 to 0.12) | 0.72 (0.62 to 0.80) |
| `raw_xml` | 101 | 0.70 (0.57 to 0.82) | 0.121 (0.059 to 0.198) | 3.7% (-10.3% to 14.3%) | 0.09 (0.06 to 0.11) | 0.72 (0.61 to 0.79) |
| store-wide rate | 292 | 0.50 | 0.165 (0.114 to 0.226) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 292 | 0.66 (0.59 to 0.73) | 0.146 (0.104 to 0.198) | 11.3% (-2.0% to 22.1%) | 0.09 (0.07 to 0.11) | 0.52 (0.37 to 0.62) |
| product's own rate | 292 | 0.68 (0.60 to 0.76) | 0.146 (0.100 to 0.201) | 11.8% (0.4% to 22.3%) | 0.07 (0.06 to 0.09) | 0.55 (0.40 to 0.66) |
| product's rate, steadied | 292 | 0.72 (0.65 to 0.79) | 0.144 (0.099 to 0.199) | 12.6% (1.3% to 23.1%) | 0.07 (0.06 to 0.09) | 0.68 (0.60 to 0.75) |
| customer's own rate | 292 | 0.60 (0.52 to 0.66) | 0.163 (0.113 to 0.224) | 1.4% (-6.3% to 9.4%) | 0.11 (0.09 to 0.14) | 0.32 (0.21 to 0.43) |
| regression, ledger only | 292 | 0.70 (0.64 to 0.76) | 0.149 (0.106 to 0.199) | 9.8% (-4.1% to 20.4%) | 0.09 (0.07 to 0.11) | 0.70 (0.63 to 0.77) |
| regression, ledger and track record | 292 | 0.72 (0.65 to 0.78) | 0.145 (0.102 to 0.195) | 12.4% (-1.2% to 24.0%) | 0.07 (0.05 to 0.08) | 0.75 (0.68 to 0.79) |
| true odds (ceiling) | 292 | 0.81 (0.75 to 0.87) | 0.125 (0.088 to 0.169) | 24.5% (10.5% to 36.7%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 292 | 0.67 | 0.66 | +0.01 (-0.01 to +0.04) | +0.03 (-0.01 to +0.06) | 0.10 | 0.13 |
| `product_only` | 292 | 0.72 | 0.70 | +0.01 (+0.00 to +0.03) | +0.02 (+0.00 to +0.04) | 0.07 | 0.09 |
| `raw` | 292 | 0.65 | 0.65 | +0.00 (-0.03 to +0.03) | +0.03 (+0.00 to +0.07) | 0.09 | 0.14 |
| `full` | 292 | 0.73 | 0.72 | +0.01 (-0.01 to +0.04) | +0.02 (-0.01 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 293 | 0 | 607 | 169 / 250 ms (n=288) | 424 |
| `product_only` | 900 | 293 | 0 | 607 | 172 / 268 ms (n=288) | 868 |
| `raw` | 900 | 292 | 0 | 608 | 195 / 483 ms (n=291) | 3,004 |
| `full` | 900 | 292 | 0 | 608 | 215 / 499 ms (n=291) | 3,612 |
| `raw_stats` | 300 | 101 | 0 | 199 | 203 / 537 ms (n=100) | 3,242 |
| `raw_xml` | 300 | 101 | 0 | 199 | 211 / 500 ms (n=100) | 4,173 |
| `persona` | 300 | 102 | 0 | 198 | 220 / 547 ms (n=101) | 4,098 |

- Requests sent, retries included: 1459. Input tokens in all: 3,461,544.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
