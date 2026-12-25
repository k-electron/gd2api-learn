# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 233 of 4,500 requests are answered, the last one at 2026-12-25 23:20 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 46.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 3.8 points; not steadily too high or too low (on average -1.8 pts, 95% CI -5.5 pts to +1.2 pts). Against guessing: rank correlation 0.70 (95% CI 0.48 to 0.83, so the exact figure is uncertain) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: -0.01 against the regression (95% CI -0.13 to +0.12), +0.22 against the category rate (95% CI +0.01 to +0.42). Against guessing: rank correlation 0.70 (95% CI 0.48 to 0.83, so the exact figure is uncertain) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.24 (95% CI -0.03 to +0.55). Against guessing: rank correlation 0.68 (95% CI 0.46 to 0.82, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.19 (95% CI +0.03 to +0.38). Against guessing: rank correlation 0.63 (95% CI 0.38 to 0.78, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
| 7 | Does it cope with little data? (new customers, new products) | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.6%, and 11.8% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 46 | 15.5% | 0.56 (0.36 to 0.76) | 0.44 (0.13 to 0.68) | -4.8% (-21.8% to 2.6%) |
| `product_only` | 46 | 14.2% | 0.54 (0.35 to 0.73) | 0.63 (0.38 to 0.78) | -13.1% (-83.2% to 12.2%) |
| `raw` | 46 | 13.2% | 0.63 (0.43 to 0.80) | 0.68 (0.46 to 0.82) | -5.5% (-21.8% to 12.2%) |
| `full` | 46 | 15.8% | 0.63 (0.40 to 0.85) | 0.70 (0.48 to 0.83) | -14.2% (-68.4% to 9.5%) |
| product's rate, steadied | 46 | 14.3% | 0.55 (0.36 to 0.72) | 0.57 (0.33 to 0.73) | -14.8% (-95.3% to 11.2%) |
| regression, ledger and track record | 46 | 15.2% | 0.59 (0.36 to 0.78) | 0.71 (0.50 to 0.84) | -20.5% (-106.7% to 9.8%) |
| true odds (ceiling) | 46 | 17.6% | 0.75 (0.55 to 0.91) | 1 | -14.9% (-148.6% to 27.9%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average -1.8 pts from the true odds (95% CI -5.5 pts to +1.2 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill -14.2%).
- **Telling returns apart.** `full` rates a returned order above a kept one 63.1% of the time (95% CI 39.7% to 84.6%, so the exact figure is uncertain). That cannot be told apart from guessing. The true odds manage 74.7%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by -0.01 (95% CI -0.13 to +0.12).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.24 (95% CI -0.03 to +0.55).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.03 to +0.38).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 100.0% of the time (n=6), where guessing gives 50% (too few customers for an interval). There is too little data to compare that with guessing. This run does not separate it from a simple rule (difference +0.0 pts, too few customers for an interval).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 1 | 4.3% | 2.9% | 100.0% | +1.4 pts |
| 5% to 10% | 11 | 7.0% | 5.9% | 0.5% (0.0% to 2.5%) | +1.1 pts (-0.4 pts to +2.8 pts) |
| 10% to 20% | 19 | 15.4% | 14.0% | 2.3% (0.0% to 10.0%) | +1.5 pts (-5.2 pts to +4.4 pts) |
| 20% to 30% | 8 | 22.8% | 35.5% | 32.9% | -12.8 pts |
| 30% to 40% | 5 | 32.2% | 36.5% | 2.4% | -4.3 pts |
| 40% to 60% | 1 | 44.0% | 15.5% | 0.0% | +28.5 pts |
| 60% to 80% | 1 | 61.0% | 58.0% | 100.0% | +3.0 pts |

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 46 | 15.5% | 17.6% | 11.8% (1.1% to 27.0%) | -2.1 pts (-10.2 pts to +4.2 pts) |
| `product_only` | 46 | 14.2% | 17.6% | 11.8% (1.1% to 27.0%) | -3.3 pts (-7.3 pts to +0.2 pts) |
| `raw` | 46 | 13.2% | 17.6% | 11.8% (1.1% to 27.0%) | -4.4 pts (-11.9 pts to +2.4 pts) |
| `full` | 46 | 15.8% | 17.6% | 11.8% (1.1% to 27.0%) | -1.8 pts (-5.5 pts to +1.2 pts) |
| `raw_stats` | 15 | 10.6% | 17.5% | 1.7% (0.0% to 6.1%) | -6.9 pts (-19.5 pts to +3.3 pts) |
| `raw_xml` | 15 | 12.5% | 17.5% | 1.7% (0.0% to 6.1%) | -5.0 pts (-14.3 pts to +3.1 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | - | 4% / 5% / 0% (1) | 4% / 3% / 100% (1) |
| 5% to 10% | 9% / 6% / 0% (5) | 8% / 7% / 11% (17) | 7% / 6% / 14% (10) | 7% / 6% / 1% (11) |
| 10% to 20% | 16% / 18% / 14% (29) | 14% / 20% / 21% (18) | 15% / 25% / 15% (25) | 15% / 14% / 2% (19) |
| 20% to 30% | 22% / 25% / 3% (12) | 20% / 28% / 3% (6) | 25% / 31% / 1% (8) | 23% / 36% / 33% (8) |
| 30% to 40% | - | 31% / 41% / 1% (5) | 40% / 15% / 0% (1) | 32% / 36% / 2% (5) |
| 40% to 60% | - | - | - | 44% / 15% / 0% (1) |
| 60% to 80% | - | - | 68% / 58% / 100% (1) | 61% / 58% / 100% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 11 | 19.7% (4.3% to 21.2%) | 33.7% (2.9% to 33.7%) |
| Kept | 35 | 15.0% (7.4% to 21.5%) | 12.0% (5.9% to 32.7%) |

The groups overlap: 30.9% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 19.3%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 34.7% | 32.7% | 1.1% | 98.9% | 0.5% (0.0% to 9.4%) | 0.5% | 4.0% |
| 10% | 33.3% | 32.9% | 0.6% | 99.4% | 0.5% (0.0% to 17.4%) | 0.5% | 5.6% |
| 20% | 31.5% | 37.6% | 2.4% | 97.6% | 4.0% (0.0% to 67.3%) | 4.0% | 25.1% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 6 | 24.9% | 25.0% | 2.1% | -0.2 pts | 0.14 |
| young | 7 | 17.6% | 11.1% | 3.5% | +6.5 pts | 0.88 |
| established | 33 | 15.6% | 17.5% | 12.1% (1.1% to 27.5%) | -2.0 pts (-5.6 pts to +1.1 pts) | 0.74 (0.50 to 0.87) |
| replaces an earlier version | 6 | 21.0% | 13.1% | 4.9% | +7.9 pts | 0.81 |
| no earlier version | 40 | 15.7% | 17.6% | 11.9% (1.2% to 26.4%) | -1.9 pts (-6.1 pts to +1.2 pts) | 0.72 (0.47 to 0.85) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Natural Dental Chews, 40 Count (Dogs), $24.99. Customer: 17 past items, 0 returned. Product: 1,682 sold, 7% returned. | 6% | 13% | kept |
| Natural Dental Chews, 40 Count (Dogs), $24.99. Customer: 6 past items, 0 returned. Product: 1,737 sold, 7% returned. | 7% | 3% | kept |
| Suction-Free Bath Grab Bars, 2-Pack (Health & Mobility Aids), $26.59. Customer: 34 past items, 1 returned. Product: 3,721 sold, 10% returned. | 10% | 16% | came back |
| Energy Drink, Zero Sugar, 24 x 12 oz (Snacks & Sweets), $37.99. Customer: 19 past items, 6 returned. Product: 686 sold, 5% returned. | 14% | 9% | kept |
| Clay Diya Lamps, Painted, Set of 12 (Party & Seasonal), $16.19. Customer: 7 past items, 2 returned. Product: 11,748 sold, 15% returned. | 15% | 7% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $89.99. Customer: 45 past items, 5 returned. Product: 22 sold, 18% returned. | 16% | 28% | kept |
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $21.24. Customer: 10 past items, 4 returned. Product: 7,562 sold, 9% returned. | 20% | 43% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $80.99. Customer: 4 past items, 1 returned. Product: 22 sold, 18% returned. | 23% | 10% | kept |
| Suction-Free Bath Grab Bars, 2-Pack (Health & Mobility Aids), $27.99. Customer: 404 past items, 150 returned. Product: 3,530 sold, 10% returned. | 31% | 63% | came back |
| Wired USB Game Controller (Gaming), $17.99. Customer: 6 past items, 1 returned. Product: 2,672 sold, 33% returned. | 33% | 35% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 46 | +0.24 (-0.03 to +0.55) | +0.06 (-0.11 to +0.28) | -0.01 (-0.03 to +0.02) |
| Track record | `product_only` minus `no_history` | 46 | +0.19 (+0.03 to +0.38) | -0.02 (-0.13 to +0.09) | -0.04 (-0.07 to +0.00) |
| Both together | `full` minus `no_history` | 46 | +0.26 (+0.00 to +0.57) | +0.07 (-0.14 to +0.28) | -0.05 (-0.08 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 46 | +0.07 (-0.12 to +0.31) | +0.09 (-0.05 to +0.27) | -0.02 (-0.04 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 46 | +0.02 (-0.12 to +0.15) | +0.01 (-0.15 to +0.17) | -0.04 (-0.08 to -0.01) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.24 (95% CI -0.03 to +0.55).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.03 to +0.38).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.26 (95% CI +0.00 to +0.57).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI -0.12 to +0.31).
- Adding the track record to the ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.02 (95% CI -0.12 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 6 | -0.03 | +0.17 | +0.26 |
| young | 7 | +0.29 | +0.04 | +0.32 |
| established | 33 | +0.26 (-0.15 to +0.70) | +0.22 (-0.01 to +0.49) | +0.30 (+0.00 to +0.67) |
| replaces an earlier version | 6 | +0.46 | +0.06 | +0.52 |
| no earlier version | 40 | +0.19 (-0.12 to +0.54) | +0.17 (-0.03 to +0.37) | +0.20 (-0.07 to +0.55) |

This run does not show that the track record helps more for established products than at launch (difference +0.05, 95% CI -1.88 to +2.18).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 15 | +0.02 (-0.15 to +0.20) | +0.06 (+0.00 to +0.18) | +0.01 (+0.00 to +0.03) |
| XML instead of JSON | `raw_xml` minus `raw` | 15 | +0.01 (-0.10 to +0.12) | +0.00 (-0.14 to +0.15) | -0.01 (-0.03 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 6 | 100.0% | +0.0 pts | 14 | 100.0% | +0.0 pts |
| never bought this kind | 6 | 75.0% | -25.0 pts | 14 | 89.3% (78.6% to 100.0%) | -10.7 pts (-21.4 pts to +0.0 pts) |
| unusual share | 6 | 100.0% | - | 14 | 100.0% | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | 100.0%, n=14 | n/a, n=0 | 50.0%, n=6 |
| never bought this kind | 89.3% (78.6% to 100.0%), n=14 | n/a, n=0 | 50.0%, n=6 |
| unusual share | 100.0%, n=14 | n/a, n=0 | 83.3%, n=6 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (20), `raw_stats` (2), `raw_xml` (2).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.56 (95% CI 0.39 to 0.71, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 46 | 0.89 (0.80 to 0.97) | +0.08 (-0.02 to +0.18) | +0.34 (+0.15 to +0.52) |
| never bought this kind | 46 | 0.75 (0.60 to 0.87) | -0.07 (-0.17 to +0.04) | +0.19 (-0.02 to +0.42) |
| unusual share | 46 | 0.81 (0.67 to 0.93) | - | +0.26 (+0.06 to +0.46) |
| the order alone | 46 | 0.56 (0.39 to 0.71) | -0.26 (-0.46 to -0.06) | - |

Overall, `full` is not clearly better or worse than the rule: AUROC differs by +0.08 (95% CI -0.02 to +0.18). It is clearly better than the order alone (+0.34, 95% CI +0.15 to +0.52).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 18 / 12 | 0.80 (0.63 to 0.93) | +0.14 (-0.10 to +0.37) |
| new to the customer | never bought this kind | 18 / 12 | 0.57 (0.40 to 0.74) | -0.09 (-0.29 to +0.11) |
| new to the customer | unusual share | 18 / 12 | 0.66 (0.35 to 0.92) | - |
| new to the customer | the order alone | 18 / 12 | 0.71 (0.46 to 0.91) | +0.05 (-0.34 to +0.44) |
| bought before | `full` | 2 / 14 | 0.96 (0.80 to 1.00) | +0.04 (-0.13 to +0.21) |
| bought before | never bought this kind | 2 / 14 | 0.50 | -0.43 (-0.50 to -0.27) |
| bought before | unusual share | 2 / 14 | 0.93 (0.77 to 1.00) | - |
| bought before | the order alone | 2 / 14 | 0.25 (0.04 to 0.51) | -0.68 (-0.92 to -0.43) |

- Subcategory new to the customer: `full` has AUROC 0.80 (95% CI 0.63 to 0.93, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.14, 95% CI -0.10 to +0.37). It is not clearly different from the order alone (+0.09, 95% CI -0.16 to +0.35).
- Subcategory bought before: `full` has AUROC 0.96 (95% CI 0.80 to 1.00, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.04, 95% CI -0.13 to +0.21). It is clearly better than the order alone (+0.71, 95% CI +0.46 to +0.93).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 17.2% (8.1% to 28.4%), n=24 | 24.1%, n=2 | n/a, n=0 | n/a, n=0 | 55.6% (47.0% to 64.3%), n=20 |

Compared with typical orders in `full`, rated higher: atypical (+38.4 pts, 95% CI +25.8 pts to +50.1 pts); not clearly different: progression (+6.8 pts, 95% CI -20.2 pts to +32.8 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | 1.00 | 0.85 (0.55 to 1.00) | 0.89 (0.73 to 1.00) |
| never bought this kind | 0.90 | 0.69 (0.42 to 0.92) | 0.73 (0.53 to 0.92) |
| unusual share | 0.95 | 0.72 (0.41 to 0.98) | 0.84 (0.65 to 0.98) |
| the order alone | 0.50 | 0.68 (0.31 to 0.96) | 0.55 (0.31 to 0.78) |

`full`, established minus new customers: -0.11 (95% CI -0.29 to +0.00). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 14 | 78.6% (52.4% to 92.4%) | 64.3% (man) | +14.3 pts (-21.4 pts to +42.9 pts) | 78.9% (50.0%) | n/a |
| age_band | 14 | 35.7% (16.3% to 61.2%) | 42.9% (60+) | -7.1 pts (-35.7 pts to +21.4 pts) | n/a | n/a |
| affluence | 14 | 7.1% (1.3% to 31.5%) | 42.9% (low) | -35.7 pts (-64.3 pts to +0.0 pts) | 0.0% (50.0%) | n/a |
| bargain_hunter | 14 | 64.3% (38.8% to 83.7%) | 57.1% (no) | +7.1 pts (+0.0 pts to +21.4 pts) | 58.3% (50.0%) | 0.88 (0.64 to 1.00) |
| child_under_5 | 14 | 92.9% (68.5% to 98.7%) | 92.9% (no) | +0.0 pts (-21.4 pts to +21.4 pts) | n/a | 1.00 |
| child_5_to_12 | 14 | 100.0% (78.5% to 100.0%) | 85.7% (no) | +14.3 pts (+0.0 pts to +35.7 pts) | n/a | 1.00 |
| teen | 14 | 92.9% (68.5% to 98.7%) | 85.7% (no) | +7.1 pts (+0.0 pts to +21.4 pts) | n/a | 0.83 (0.46 to 1.00) |
| has_dog | 14 | 78.6% (52.4% to 92.4%) | 57.1% (no) | +21.4 pts (+0.0 pts to +42.9 pts) | 75.0% (50.0%) | 0.81 (0.50 to 1.00) |
| has_cat | 14 | 92.9% (68.5% to 98.7%) | 71.4% (no) | +21.4 pts (+0.0 pts to +42.9 pts) | n/a | 0.97 (0.88 to 1.00) |
| recent_event | 14 | 50.0% (26.8% to 73.2%) | 92.9% (none) | -42.9 pts (-71.4 pts to -14.3 pts) | n/a | n/a |

- Clearly more often right than the commonest answer: none. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 0.0% vs 100.0%, n=1 | 80.0% vs 60.0%, n=5 | 87.5% vs 62.5%, n=8 |
| age_band | 100.0% vs 0.0%, n=1 | 20.0% vs 60.0%, n=5 | 37.5% vs 37.5%, n=8 |
| affluence | 0.0% vs 100.0%, n=1 | 0.0% vs 40.0%, n=5 | 12.5% vs 37.5%, n=8 |
| bargain_hunter | 100.0% vs 100.0%, n=1 | 40.0% vs 40.0%, n=5 | 75.0% vs 62.5%, n=8 |
| child_under_5 | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=5 | 87.5% vs 87.5%, n=8 |
| child_5_to_12 | 100.0% vs 0.0%, n=1 | 100.0% vs 100.0%, n=5 | 100.0% vs 87.5%, n=8 |
| teen | 100.0% vs 100.0%, n=1 | 80.0% vs 80.0%, n=5 | 100.0% vs 87.5%, n=8 |
| has_dog | 100.0% vs 100.0%, n=1 | 80.0% vs 80.0%, n=5 | 75.0% vs 37.5%, n=8 |
| has_cat | 100.0% vs 100.0%, n=1 | 80.0% vs 60.0%, n=5 | 100.0% vs 75.0%, n=8 |
| recent_event | 100.0% vs 100.0%, n=1 | 80.0% vs 80.0%, n=5 | 25.0% vs 100.0%, n=8 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0%, n=3 | 100.0%, n=11 | +0.0 pts |
| unusual share | 100.0%, n=3 | 100.0%, n=11 | +0.0 pts |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 66.7% (20.8% to 93.9%), n=3 | 81.8% (52.3% to 94.9%), n=11 | too few to tell |
| age_band | 0.0% (0.0% to 56.1%), n=3 | 45.5% (21.3% to 72.0%), n=11 | too few to tell |
| affluence | 0.0% (0.0% to 56.1%), n=3 | 9.1% (1.6% to 37.7%), n=11 | too few to tell |
| bargain_hunter | 66.7% (20.8% to 93.9%), n=3 | 63.6% (35.4% to 84.8%), n=11 | too few to tell |
| child_under_5 | 100.0% (43.9% to 100.0%), n=3 | 90.9% (62.3% to 98.4%), n=11 | too few to tell |
| child_5_to_12 | 100.0% (43.9% to 100.0%), n=3 | 100.0% (74.1% to 100.0%), n=11 | too few to tell |
| teen | 66.7% (20.8% to 93.9%), n=3 | 100.0% (74.1% to 100.0%), n=11 | too few to tell |
| has_dog | 66.7% (20.8% to 93.9%), n=3 | 81.8% (52.3% to 94.9%), n=11 | too few to tell |
| has_cat | 66.7% (20.8% to 93.9%), n=3 | 100.0% (74.1% to 100.0%), n=11 | too few to tell |
| recent_event | 100.0% (43.9% to 100.0%), n=3 | 36.4% (15.2% to 64.6%), n=11 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

Not compared, with fewer than 20 customers on one side: buys a lot against buys little (14 and 18 customers); bargain hunter against not (13 and 30 customers); low affluence against high affluence (21 and 12 customers); middle affluence against high affluence (10 and 12 customers).

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 46 | 0.03 (-0.18 to 0.41) | 0.64 (0.44 to 0.79) | +5.4 pts (-0.2 pts to +12.7 pts) | +25.1 pts (+15.5 pts to +33.5 pts) |
| `full` | 46 | 0.11 (-0.14 to 0.42) | 0.64 (0.44 to 0.79) | +3.4 pts (-3.1 pts to +10.4 pts) | +25.1 pts (+15.5 pts to +33.5 pts) |
| `raw_stats` | 15 | -0.06 (-0.58 to 0.61) | 0.36 (-0.19 to 0.76) | +0.4 pts (-13.0 pts to +11.2 pts) | +13.5 pts (-5.6 pts to +32.7 pts) |
| `raw_xml` | 15 | -0.13 (-0.71 to 0.50) | 0.36 (-0.19 to 0.76) | -0.9 pts (-11.6 pts to +7.9 pts) | +13.5 pts (-5.6 pts to +32.7 pts) |

In `full`, P(returned) shows no clear link with its own P(atypical) (correlation 0.11), and for truly atypical orders it changes by +3.4 pts, less than the +25.1 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 46 | 0.56 (0.36 to 0.76) | 0.110 (0.032 to 0.220) | -4.8% (-21.8% to 2.6%) | 0.10 (0.07 to 0.15) | 0.44 (0.13 to 0.68) |
| `product_only` | 46 | 0.54 (0.35 to 0.73) | 0.118 (0.033 to 0.236) | -13.1% (-83.2% to 12.2%) | 0.07 (0.05 to 0.09) | 0.63 (0.38 to 0.78) |
| `raw` | 46 | 0.63 (0.43 to 0.80) | 0.110 (0.028 to 0.223) | -5.5% (-21.8% to 12.2%) | 0.09 (0.05 to 0.15) | 0.68 (0.46 to 0.82) |
| `full` | 46 | 0.63 (0.40 to 0.85) | 0.120 (0.037 to 0.229) | -14.2% (-68.4% to 9.5%) | 0.05 (0.03 to 0.08) | 0.70 (0.48 to 0.83) |
| `raw_stats` | 15 | 0.64 (0.25 to 1.00) | 0.027 (0.012 to 0.062) | 15.7% (-40.2% to 52.9%) | 0.10 (0.02 to 0.23) | 0.80 (0.41 to 0.98) |
| `raw_xml` | 15 | 0.58 (0.18 to 0.93) | 0.035 (0.015 to 0.074) | -7.2% (-101.7% to 48.0%) | 0.08 (0.02 to 0.18) | 0.78 (0.07 to 0.96) |
| store-wide rate | 46 | 0.50 | 0.105 (0.028 to 0.213) | 0 (reference) | 0.12 (0.07 to 0.17) | n/a |
| category rate | 46 | 0.60 (0.40 to 0.78) | 0.105 (0.030 to 0.206) | 0.2% (-31.3% to 20.1%) | 0.09 (0.06 to 0.12) | 0.48 (0.23 to 0.67) |
| product's own rate | 46 | 0.56 (0.37 to 0.73) | 0.120 (0.033 to 0.236) | -14.9% (-94.2% to 10.7%) | 0.07 (0.05 to 0.10) | 0.50 (0.22 to 0.71) |
| product's rate, steadied | 46 | 0.55 (0.36 to 0.72) | 0.120 (0.033 to 0.236) | -14.8% (-95.3% to 11.2%) | 0.07 (0.05 to 0.10) | 0.57 (0.33 to 0.73) |
| customer's own rate | 46 | 0.56 (0.36 to 0.81) | 0.120 (0.030 to 0.245) | -14.9% (-33.8% to 4.4%) | 0.11 (0.06 to 0.18) | 0.41 (0.06 to 0.67) |
| regression, ledger only | 46 | 0.63 (0.41 to 0.81) | 0.113 (0.029 to 0.225) | -7.6% (-31.6% to 11.7%) | 0.09 (0.05 to 0.14) | 0.68 (0.42 to 0.84) |
| regression, ledger and track record | 46 | 0.59 (0.36 to 0.78) | 0.126 (0.037 to 0.244) | -20.5% (-106.7% to 9.8%) | 0.06 (0.04 to 0.10) | 0.71 (0.50 to 0.84) |
| true odds (ceiling) | 46 | 0.75 (0.55 to 0.91) | 0.120 (0.043 to 0.226) | -14.9% (-148.6% to 27.9%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 46 | 0.56 | 0.58 | -0.02 (-0.17 to +0.12) | -0.03 (-0.14 to +0.08) | 0.10 | 0.13 |
| `product_only` | 46 | 0.54 | 0.50 | +0.05 (-0.02 to +0.13) | +0.05 (+0.00 to +0.12) | 0.07 | 0.08 |
| `raw` | 46 | 0.63 | 0.58 | +0.04 (-0.05 to +0.14) | +0.07 (-0.03 to +0.21) | 0.09 | 0.13 |
| `full` | 46 | 0.63 | 0.60 | +0.03 (-0.06 to +0.13) | +0.01 (-0.08 to +0.12) | 0.05 | 0.10 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 48 | 0 | 852 | 173 / 217 ms (n=47) | 421 |
| `product_only` | 900 | 48 | 0 | 852 | 173 / 278 ms (n=47) | 865 |
| `raw` | 900 | 47 | 0 | 853 | 209 / 406 ms (n=47) | 3,415 |
| `full` | 900 | 46 | 0 | 854 | 225 / 441 ms (n=46) | 3,917 |
| `raw_stats` | 300 | 15 | 0 | 285 | 194 / 476 ms (n=15) | 4,196 |
| `raw_xml` | 300 | 15 | 0 | 285 | 251 / 505 ms (n=15) | 5,551 |
| `persona` | 300 | 14 | 0 | 286 | 311 / 486 ms (n=14) | 4,787 |

- Requests sent, retries included: 231. Input tokens in all: 614,362.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
