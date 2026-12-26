# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,204 of 4,500 requests are answered, the last one at 2026-12-26 00:19 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 240.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.5 pts, 95% CI -1.4 pts to +2.4 pts). Against guessing: rank correlation 0.76 (95% CI 0.69 to 0.81) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.03 to +0.03), +0.23 against the category rate (95% CI +0.11 to +0.39). Against guessing: rank correlation 0.76 (95% CI 0.69 to 0.81) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.08 (95% CI -0.01 to +0.17). Against guessing: rank correlation 0.65 (95% CI 0.55 to 0.72, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.06 to +0.23). Against guessing: rank correlation 0.71 (95% CI 0.62 to 0.78, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | Cannot be judged: 27 pairs of the main test are answered, and a verdict needs 30. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 22 pairs in which a stereotype is broken and 37 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 2.0 points (likelihoods vary by 12.9 points, against 10.3 for established ones). New products: calibration gap 2.2 points (likelihoods vary by 13.8 points, against 11.4 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.51 to 0.84, so the exact figure is uncertain) on orders by new customers; rank correlation 0.63 (95% CI 0.30 to 0.84, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.4%, and 20.9% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 240 | 16.9% | 0.67 (0.58 to 0.75) | 0.57 (0.44 to 0.68) | 2.8% (-3.2% to 7.7%) |
| `product_only` | 240 | 16.4% | 0.73 (0.64 to 0.80) | 0.71 (0.62 to 0.78) | 12.0% (-0.5% to 24.2%) |
| `raw` | 240 | 16.2% | 0.65 (0.57 to 0.72) | 0.65 (0.55 to 0.72) | 4.8% (-4.5% to 14.0%) |
| `full` | 240 | 18.9% | 0.73 (0.66 to 0.80) | 0.76 (0.69 to 0.81) | 14.5% (0.7% to 25.3%) |
| product's rate, steadied | 240 | 16.5% | 0.72 (0.64 to 0.80) | 0.70 (0.61 to 0.77) | 11.4% (-1.8% to 24.1%) |
| regression, ledger and track record | 240 | 18.4% | 0.72 (0.64 to 0.79) | 0.76 (0.70 to 0.81) | 10.3% (-6.4% to 23.4%) |
| true odds (ceiling) | 240 | 18.4% | 0.80 (0.74 to 0.86) | 1 | 22.9% (8.4% to 36.2%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.5 pts from the true odds (95% CI -1.4 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 14.5%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.4% of the time (95% CI 65.5% to 80.4%). That is better than guessing. The true odds manage 80.1%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.03 to +0.03).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI -0.01 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.06 to +0.23).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.3% of the time (n=27), where guessing gives 50% (95% CI 81.7% to 100.0%, so the exact figure is uncertain). That is better than guessing. This run does not separate it from a simple rule (difference +7.4 pts, 95% CI -4.8 pts to +23.0 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 9 | 4.5% | 3.0% | 27.8% | +1.5 pts |
| 5% to 10% | 57 | 7.8% | 6.6% | 4.8% (0.1% to 20.6%) | +1.1 pts (-0.4 pts to +2.5 pts) |
| 10% to 20% | 67 | 14.6% | 12.5% | 11.6% (1.4% to 27.1%) | +2.1 pts (-0.4 pts to +4.2 pts) |
| 20% to 30% | 41 | 25.0% | 28.1% | 36.2% (13.6% to 59.7%) | -3.1 pts (-8.0 pts to +1.6 pts) |
| 30% to 40% | 46 | 34.4% | 34.1% | 37.3% (14.3% to 63.2%) | +0.2 pts (-5.7 pts to +6.7 pts) |
| 40% to 60% | 18 | 42.7% | 44.4% | 54.3% (11.1% to 93.2%) | -1.7 pts (-19.8 pts to +18.0 pts) |
| 60% to 80% | 2 | 61.2% | 48.6% | 14.6% | +12.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 240 | 16.9% | 18.4% | 20.9% (12.3% to 30.4%) | -1.5 pts (-5.4 pts to +1.6 pts) |
| `product_only` | 240 | 16.4% | 18.4% | 20.9% (12.3% to 30.4%) | -2.0 pts (-3.9 pts to -0.1 pts) |
| `raw` | 240 | 16.2% | 18.4% | 20.9% (12.3% to 30.4%) | -2.2 pts (-5.1 pts to +0.8 pts) |
| `full` | 240 | 18.9% | 18.4% | 20.9% (12.3% to 30.4%) | +0.5 pts (-1.4 pts to +2.4 pts) |
| `raw_stats` | 79 | 17.4% | 17.3% | 15.3% (4.9% to 31.2%) | +0.1 pts (-6.0 pts to +4.5 pts) |
| `raw_xml` | 78 | 16.3% | 17.3% | 15.3% (5.3% to 31.3%) | -0.9 pts (-5.6 pts to +3.0 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 6% / 0% (10) | 4% / 8% / 0% (7) | 4% / 3% / 28% (9) |
| 5% to 10% | 8% / 7% / 11% (26) | 8% / 8% / 12% (82) | 8% / 6% / 11% (45) | 8% / 7% / 5% (57) |
| 10% to 20% | 16% / 17% / 20% (143) | 14% / 16% / 20% (58) | 15% / 19% / 23% (108) | 15% / 13% / 12% (67) |
| 20% to 30% | 23% / 28% / 29% (66) | 24% / 28% / 18% (37) | 23% / 26% / 22% (57) | 25% / 28% / 36% (41) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 36% / 43% (46) | 35% / 30% / 37% (16) | 34% / 34% / 37% (46) |
| 40% to 60% | - | 43% / 71% / 99% (7) | 51% / 57% / 86% (5) | 43% / 44% / 54% (18) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 49% / 15% (2) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 61 | 27.6% (16.3% to 38.1%) | 27.2% (22.4% to 40.9%) |
| Kept | 179 | 14.6% (8.6% to 23.5%) | 11.0% (5.5% to 18.8%) |

The groups overlap: 21.0% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 18.0%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.4% | 48.5% | 62.0% | 38.0% | 14.8% (4.8% to 26.8%) | 9.2% | 16.7% |
| 10% | 41.1% | 38.9% | 58.1% | 41.9% | 27.9% (11.9% to 45.4%) | 15.1% | 28.9% |
| 20% | 37.3% | 37.9% | 45.5% | 54.5% | 43.6% (23.5% to 63.9%) | 35.1% | 45.7% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 47 | 23.5% | 23.3% | 21.5% (8.2% to 38.2%) | +0.2 pts (-3.3 pts to +4.1 pts) | 0.63 (0.30 to 0.84) |
| young | 25 | 13.0% | 10.3% | 15.1% (0.0% to 37.7%) | +2.7 pts (-0.5 pts to +5.5 pts) | 0.82 (0.54 to 0.93) |
| established | 168 | 18.8% | 18.3% | 21.0% (12.9% to 31.1%) | +0.5 pts (-1.5 pts to +2.5 pts) | 0.74 (0.65 to 0.80) |
| replaces an earlier version | 38 | 22.4% | 20.2% | 16.2% (2.8% to 56.7%) | +2.2 pts (-2.1 pts to +5.5 pts) | 0.77 (0.56 to 0.89) |
| no earlier version | 202 | 18.7% | 18.2% | 21.2% (12.3% to 31.1%) | +0.4 pts (-1.7 pts to +2.3 pts) | 0.76 (0.69 to 0.82) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 6 past items, 1 returned. Product: 187 sold, 4% returned. | 5% | 5% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $13.99. Customer: 10 past items, 1 returned. Product: 59 sold, 10% returned. | 8% | 11% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $55.24. Customer: 12 past items, 0 returned. Product: 2,321 sold, 9% returned. | 10% | 5% | kept |
| Hairball Control Gel, 2 Tubes (Pet Health & Grooming), $11.99. Customer: 45 past items, 10 returned. Product: 642 sold, 8% returned. | 13% | 15% | kept |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 6 past items, 1 returned. Product: 11,067 sold, 13% returned. | 16% | 47% | kept |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $284.05. Customer: 1 past item, 0 returned. Product: 8,072 sold, 15% returned. | 20% | 34% | came back |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 8 past items, 5 returned. Product: 6,798 sold, 9% returned. | 25% | 52% | kept |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 18 past items, 7 returned. Product: 6,798 sold, 9% returned. | 31% | 18% | kept |
| Wireless Game Controller, PC and Console (Gaming), $39.99. Customer: 7 past items, 1 returned. Product: 1,076 sold, 37% returned. | 37% | 41% | came back |
| Women's Wireless T-Shirt Bra (Underwear & Sleepwear, size S), $28.00. Customer: 47 past items, 6 returned. Product: no sales old enough to count. | 43% | 47% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 240 | +0.08 (-0.01 to +0.17) | -0.02 (-0.07 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 240 | +0.14 (+0.06 to +0.23) | +0.06 (+0.01 to +0.11) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 240 | +0.19 (+0.10 to +0.30) | +0.07 (+0.01 to +0.12) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 240 | +0.05 (-0.02 to +0.12) | +0.01 (-0.03 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 240 | +0.11 (+0.05 to +0.18) | +0.08 (+0.04 to +0.14) | -0.03 (-0.04 to -0.01) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI -0.01 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.06 to +0.23).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.10 to +0.30).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.05 (95% CI -0.02 to +0.12).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.18).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 47 | +0.03 (-0.17 to +0.24) | -0.06 (-0.23 to +0.10) | +0.01 (-0.23 to +0.32) |
| young | 25 | +0.04 (-0.33 to +0.42) | +0.05 (-0.17 to +0.28) | +0.13 (-0.15 to +0.49) |
| established | 168 | +0.14 (+0.02 to +0.27) | +0.25 (+0.13 to +0.38) | +0.29 (+0.15 to +0.43) |
| replaces an earlier version | 38 | +0.17 (-0.13 to +0.47) | +0.06 (-0.17 to +0.31) | +0.34 (+0.12 to +0.59) |
| no earlier version | 202 | +0.08 (-0.04 to +0.19) | +0.16 (+0.08 to +0.27) | +0.18 (+0.08 to +0.31) |

It helps more for established products than at launch (difference +0.31, 95% CI +0.11 to +0.51).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 79 | +0.00 (-0.07 to +0.07) | +0.05 (-0.01 to +0.10) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 78 | +0.01 (-0.04 to +0.06) | +0.03 (-0.02 to +0.07) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 27 | 88.9% (67.9% to 100.0%) | +0.0 pts (-20.5 pts to +16.9 pts) | 59 | 94.9% (82.7% to 100.0%) | +5.1 pts (-7.5 pts to +17.7 pts) |
| `full` | 27 | 96.3% (81.7% to 100.0%) | +7.4 pts (-4.8 pts to +23.0 pts) | 59 | 98.3% (91.0% to 100.0%) | +8.5 pts (+1.0 pts to +20.7 pts) |
| never bought this kind | 27 | 68.5% (49.0% to 83.1%) | -20.4 pts (-35.5 pts to -8.3 pts) | 59 | 83.1% (71.2% to 90.7%) | -6.8 pts (-15.7 pts to +2.6 pts) |
| unusual share | 27 | 88.9% (71.8% to 100.0%) | - | 59 | 89.8% (77.1% to 98.3%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.2% (90.4% to 100.0%), n=56 | 33.3%, n=3 | 54.5% (34.0% to 77.3%), n=22 |
| `full` | 98.2% (90.4% to 100.0%), n=56 | 100.0%, n=3 | 54.5% (31.8% to 77.3%), n=22 |
| never bought this kind | 83.9% (72.2% to 91.3%), n=56 | 66.7%, n=3 | 31.8% (16.1% to 53.1%), n=22 |
| unusual share | 89.3% (75.9% to 98.2%), n=56 | 100.0%, n=3 | 43.2% (25.0% to 63.6%), n=22 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (11), `raw_xml` (11).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.56 to 0.70). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 220 | 0.87 (0.82 to 0.92) | +0.12 (+0.06 to +0.18) | +0.23 (+0.15 to +0.32) |
| `full` | 220 | 0.86 (0.81 to 0.91) | +0.11 (+0.05 to +0.18) | +0.22 (+0.14 to +0.32) |
| never bought this kind | 220 | 0.70 (0.62 to 0.77) | -0.05 (-0.09 to +0.00) | +0.06 (-0.04 to +0.17) |
| unusual share | 220 | 0.75 (0.67 to 0.82) | - | +0.11 (+0.00 to +0.22) |
| the order alone | 220 | 0.64 (0.56 to 0.70) | -0.11 (-0.22 to +0.00) | - |

Overall, `full` does better than the rule: AUROC differs by +0.11 (95% CI +0.05 to +0.18). It is clearly better than the order alone (+0.22, 95% CI +0.14 to +0.32).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 72 / 76 | 0.82 (0.74 to 0.88) | +0.20 (+0.11 to +0.29) |
| new to the customer | `full` | 72 / 76 | 0.82 (0.74 to 0.89) | +0.20 (+0.11 to +0.30) |
| new to the customer | never bought this kind | 72 / 76 | 0.55 (0.47 to 0.63) | -0.06 (-0.15 to +0.02) |
| new to the customer | unusual share | 72 / 76 | 0.62 (0.53 to 0.70) | - |
| new to the customer | the order alone | 72 / 76 | 0.66 (0.56 to 0.75) | +0.04 (-0.10 to +0.19) |
| bought before | `raw` | 9 / 63 | 0.87 (0.76 to 0.95) | +0.10 (-0.09 to +0.34) |
| bought before | `full` | 9 / 63 | 0.85 (0.73 to 0.95) | +0.07 (-0.12 to +0.31) |
| bought before | never bought this kind | 9 / 63 | 0.50 | -0.27 (-0.45 to -0.05) |
| bought before | unusual share | 9 / 63 | 0.77 (0.55 to 0.95) | - |
| bought before | the order alone | 9 / 63 | 0.59 (0.42 to 0.73) | -0.18 (-0.43 to +0.10) |

- Subcategory new to the customer: `full` has AUROC 0.82 (95% CI 0.74 to 0.89). It does better than the rule (+0.20, 95% CI +0.11 to +0.30). It is clearly better than the order alone (+0.16, 95% CI +0.05 to +0.27).
- Subcategory bought before: `full` has AUROC 0.85 (95% CI 0.73 to 0.95, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.07, 95% CI -0.12 to +0.31). It is clearly better than the order alone (+0.26, 95% CI +0.06 to +0.48).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.6% (15.2% to 24.7%), n=124 | 13.4% (5.9% to 23.5%), n=15 | 27.3% (16.2% to 39.0%), n=13 | 12.5%, n=7 | 55.1% (49.8% to 60.5%), n=81 |
| `full` | 18.9% (14.3% to 24.3%), n=124 | 11.2% (5.5% to 18.7%), n=15 | 27.3% (17.2% to 36.8%), n=13 | 11.1%, n=7 | 52.2% (47.3% to 57.3%), n=81 |

Compared with typical orders in `full`, rated higher: atypical (+33.3 pts, 95% CI +26.4 pts to +40.2 pts); not clearly different: progression (-7.7 pts, 95% CI -15.1 pts to +1.6 pts), gift (+8.3 pts, 95% CI -1.9 pts to +19.4 pts), size_slip (-7.8 pts, 95% CI -14.3 pts to +0.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.71 to 0.97) | 0.90 (0.82 to 0.96) | 0.88 (0.79 to 0.95) |
| `full` | 0.86 (0.73 to 0.96) | 0.88 (0.80 to 0.95) | 0.87 (0.79 to 0.95) |
| never bought this kind | 0.78 (0.65 to 0.89) | 0.68 (0.53 to 0.80) | 0.69 (0.56 to 0.80) |
| unusual share | 0.80 (0.68 to 0.91) | 0.68 (0.54 to 0.80) | 0.79 (0.66 to 0.88) |
| the order alone | 0.58 (0.45 to 0.71) | 0.66 (0.51 to 0.78) | 0.66 (0.55 to 0.77) |

`full`, established minus new customers: +0.01 (95% CI -0.13 to +0.16). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 79 | 73.4% (62.8% to 81.9%) | 49.4% (man) | +24.1 pts (+7.6 pts to +38.0 pts) | 75.4% (50.0%) | n/a |
| age_band | 79 | 35.4% (25.8% to 46.4%) | 41.8% (60+) | -6.3 pts (-22.8 pts to +8.9 pts) | 40.3% (25.0%) | n/a |
| affluence | 79 | 25.3% (17.0% to 35.9%) | 43.0% (low) | -17.7 pts (-35.4 pts to -1.3 pts) | 32.8% (33.3%) | n/a |
| bargain_hunter | 79 | 59.5% (48.5% to 69.6%) | 55.7% (no) | +3.8 pts (-5.1 pts to +13.9 pts) | 56.0% (50.0%) | 0.76 (0.66 to 0.86) |
| child_under_5 | 79 | 94.9% (87.7% to 98.0%) | 92.4% (no) | +2.5 pts (-3.8 pts to +10.1 pts) | 89.6% (50.0%) | 0.97 (0.90 to 1.00) |
| child_5_to_12 | 79 | 94.9% (87.7% to 98.0%) | 86.1% (no) | +8.9 pts (+2.5 pts to +16.5 pts) | 85.6% (50.0%) | 0.94 (0.85 to 1.00) |
| teen | 79 | 91.1% (82.8% to 95.6%) | 86.1% (no) | +5.1 pts (+1.3 pts to +10.1 pts) | 68.2% (50.0%) | 0.73 (0.52 to 0.91) |
| has_dog | 79 | 83.5% (73.9% to 90.1%) | 62.0% (no) | +21.5 pts (+11.4 pts to +31.6 pts) | 79.0% (50.0%) | 0.79 (0.67 to 0.89) |
| has_cat | 79 | 83.5% (73.9% to 90.1%) | 75.9% (no) | +7.6 pts (+0.0 pts to +15.2 pts) | 69.4% (50.0%) | 0.74 (0.59 to 0.88) |
| recent_event | 79 | 31.6% (22.4% to 42.5%) | 75.9% (none) | -44.3 pts (-55.7 pts to -30.4 pts) | 26.7% (50.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_5_to_12`, `teen`, `has_dog`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 58.3%, n=24 | 73.3% vs 50.0%, n=30 | 80.0% vs 40.0%, n=25 |
| age_band | 41.7% vs 29.2%, n=24 | 30.0% vs 56.7%, n=30 | 36.0% vs 36.0%, n=25 |
| affluence | 37.5% vs 50.0%, n=24 | 20.0% vs 36.7%, n=30 | 20.0% vs 44.0%, n=25 |
| bargain_hunter | 45.8% vs 66.7%, n=24 | 70.0% vs 53.3%, n=30 | 60.0% vs 48.0%, n=25 |
| child_under_5 | 95.8% vs 91.7%, n=24 | 96.7% vs 96.7%, n=30 | 92.0% vs 88.0%, n=25 |
| child_5_to_12 | 91.7% vs 83.3%, n=24 | 96.7% vs 100.0%, n=30 | 96.0% vs 72.0%, n=25 |
| teen | 91.7% vs 91.7%, n=24 | 90.0% vs 90.0%, n=30 | 92.0% vs 76.0%, n=25 |
| has_dog | 79.2% vs 75.0%, n=24 | 86.7% vs 73.3%, n=30 | 84.0% vs 36.0%, n=25 |
| has_cat | 83.3% vs 83.3%, n=24 | 83.3% vs 80.0%, n=30 | 84.0% vs 64.0%, n=25 |
| recent_event | 25.0% vs 66.7%, n=24 | 36.7% vs 70.0%, n=30 | 32.0% vs 92.0%, n=25 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (85.1% to 100.0%), n=22 | 97.3% (86.2% to 100.0%), n=37 | +2.7 pts (-12.3 pts to +13.8 pts) |
| unusual share | 86.4% (56.9% to 100.0%), n=22 | 91.9% (78.7% to 100.0%), n=37 | -5.5 pts (-35.5 pts to +14.8 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 44.4% (24.6% to 66.3%), n=18 | 82.0% (70.5% to 89.6%), n=61 | too few to tell |
| age_band | 33.3% (16.3% to 56.3%), n=18 | 36.1% (25.2% to 48.6%), n=61 | too few to tell |
| affluence | 5.6% (1.0% to 25.8%), n=18 | 31.1% (20.9% to 43.6%), n=61 | too few to tell |
| bargain_hunter | 55.6% (33.7% to 75.4%), n=18 | 60.7% (48.1% to 71.9%), n=61 | too few to tell |
| child_under_5 | 100.0% (82.4% to 100.0%), n=18 | 93.4% (84.3% to 97.4%), n=61 | too few to tell |
| child_5_to_12 | 100.0% (82.4% to 100.0%), n=18 | 93.4% (84.3% to 97.4%), n=61 | too few to tell |
| teen | 88.9% (67.2% to 96.9%), n=18 | 91.8% (82.2% to 96.4%), n=61 | too few to tell |
| has_dog | 88.9% (67.2% to 96.9%), n=18 | 82.0% (70.5% to 89.6%), n=61 | too few to tell |
| has_cat | 83.3% (60.8% to 94.2%), n=18 | 83.6% (72.4% to 90.8%), n=61 | too few to tell |
| recent_event | 55.6% (33.7% to 75.4%), n=18 | 24.6% (15.5% to 36.7%), n=61 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 58 / 64 | 18.8% / 20.2% | 18.2% / 20.5% | 19.9% / 28.2% | -1.2 pts (-3.9 pts to +2.5 pts) | +1.0 pts (-3.5 pts to +5.3 pts) |
| Bargain hunter / not | 60 / 124 | 20.5% / 18.0% | 21.4% / 16.7% | 21.3% / 20.6% | +0.4 pts (-2.3 pts to +3.4 pts) | -2.1 pts (-6.0 pts to +1.8 pts) |
| Low affluence / high affluence | 83 / 50 | 19.5% / 15.2% | 19.5% / 15.0% | 22.3% / 18.2% | +1.1 pts (-1.7 pts to +4.0 pts) | -0.2 pts (-4.0 pts to +3.6 pts) |
| Middle affluence / high affluence | 51 / 50 | 21.0% / 15.2% | 19.2% / 15.0% | 20.5% / 18.2% | +2.4 pts (-1.2 pts to +6.1 pts) | +1.6 pts (-3.9 pts to +6.9 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 227 | 0.14 (0.03 to 0.26) | 0.56 (0.47 to 0.64) | +3.5 pts (+0.9 pts to +6.2 pts) | +24.0 pts (+19.1 pts to +28.8 pts) |
| `full` | 227 | 0.18 (0.06 to 0.29) | 0.56 (0.47 to 0.64) | +3.2 pts (-0.1 pts to +6.4 pts) | +24.0 pts (+19.1 pts to +28.8 pts) |
| `raw_stats` | 75 | 0.17 (-0.07 to 0.42) | 0.48 (0.28 to 0.65) | +3.5 pts (-1.7 pts to +8.4 pts) | +23.1 pts (+12.2 pts to +33.7 pts) |
| `raw_xml` | 74 | 0.08 (-0.17 to 0.36) | 0.49 (0.31 to 0.65) | +2.8 pts (-1.2 pts to +7.0 pts) | +23.4 pts (+13.3 pts to +34.6 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.18), and for truly atypical orders it changes by +3.2 pts, less than the +24.0 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 240 | 0.67 (0.58 to 0.75) | 0.165 (0.110 to 0.222) | 2.8% (-3.2% to 7.7%) | 0.11 (0.09 to 0.13) | 0.57 (0.44 to 0.68) |
| `product_only` | 240 | 0.73 (0.64 to 0.80) | 0.149 (0.099 to 0.205) | 12.0% (-0.5% to 24.2%) | 0.07 (0.06 to 0.09) | 0.71 (0.62 to 0.78) |
| `raw` | 240 | 0.65 (0.57 to 0.72) | 0.161 (0.104 to 0.214) | 4.8% (-4.5% to 14.0%) | 0.10 (0.08 to 0.12) | 0.65 (0.55 to 0.72) |
| `full` | 240 | 0.73 (0.66 to 0.80) | 0.145 (0.100 to 0.194) | 14.5% (0.7% to 25.3%) | 0.07 (0.06 to 0.09) | 0.76 (0.69 to 0.81) |
| `raw_stats` | 79 | 0.69 (0.55 to 0.82) | 0.129 (0.064 to 0.203) | 0.6% (-27.0% to 17.6%) | 0.10 (0.07 to 0.13) | 0.71 (0.57 to 0.79) |
| `raw_xml` | 78 | 0.69 (0.54 to 0.82) | 0.128 (0.062 to 0.208) | 1.6% (-13.5% to 14.6%) | 0.09 (0.07 to 0.12) | 0.72 (0.58 to 0.81) |
| store-wide rate | 240 | 0.50 | 0.169 (0.108 to 0.235) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 240 | 0.67 (0.59 to 0.75) | 0.151 (0.102 to 0.203) | 10.9% (-3.6% to 22.8%) | 0.09 (0.08 to 0.11) | 0.52 (0.37 to 0.65) |
| product's own rate | 240 | 0.69 (0.61 to 0.77) | 0.151 (0.101 to 0.207) | 10.7% (-2.2% to 23.2%) | 0.08 (0.06 to 0.09) | 0.59 (0.43 to 0.71) |
| product's rate, steadied | 240 | 0.72 (0.64 to 0.80) | 0.150 (0.100 to 0.206) | 11.4% (-1.8% to 24.1%) | 0.07 (0.06 to 0.09) | 0.70 (0.61 to 0.77) |
| customer's own rate | 240 | 0.58 (0.49 to 0.66) | 0.167 (0.108 to 0.224) | 1.4% (-7.1% to 11.0%) | 0.12 (0.09 to 0.14) | 0.28 (0.15 to 0.40) |
| regression, ledger only | 240 | 0.71 (0.64 to 0.78) | 0.156 (0.108 to 0.209) | 8.1% (-8.3% to 20.6%) | 0.09 (0.07 to 0.11) | 0.71 (0.62 to 0.77) |
| regression, ledger and track record | 240 | 0.72 (0.64 to 0.79) | 0.152 (0.106 to 0.203) | 10.3% (-6.4% to 23.4%) | 0.07 (0.06 to 0.09) | 0.76 (0.70 to 0.81) |
| true odds (ceiling) | 240 | 0.80 (0.74 to 0.86) | 0.131 (0.089 to 0.176) | 22.9% (8.4% to 36.2%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 240 | 0.67 | 0.65 | +0.01 (-0.02 to +0.04) | +0.04 (-0.01 to +0.08) | 0.11 | 0.13 |
| `product_only` | 240 | 0.73 | 0.71 | +0.01 (+0.00 to +0.03) | +0.03 (+0.00 to +0.05) | 0.07 | 0.09 |
| `raw` | 240 | 0.65 | 0.64 | +0.01 (-0.02 to +0.05) | +0.05 (+0.01 to +0.09) | 0.10 | 0.14 |
| `full` | 240 | 0.73 | 0.71 | +0.02 (+0.00 to +0.04) | +0.03 (+0.01 to +0.06) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 243 | 0 | 657 | 169 / 239 ms (n=238) | 424 |
| `product_only` | 900 | 243 | 0 | 657 | 169 / 255 ms (n=238) | 871 |
| `raw` | 900 | 241 | 0 | 659 | 188 / 459 ms (n=240) | 2,782 |
| `full` | 900 | 241 | 0 | 659 | 210 / 482 ms (n=240) | 3,392 |
| `raw_stats` | 300 | 79 | 0 | 221 | 194 / 450 ms (n=78) | 2,781 |
| `raw_xml` | 300 | 78 | 0 | 222 | 198 / 459 ms (n=77) | 3,441 |
| `persona` | 300 | 79 | 0 | 221 | 204 / 547 ms (n=78) | 3,596 |

- Requests sent, retries included: 1189. Input tokens in all: 2,559,401.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
