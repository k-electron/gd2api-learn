# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 544 of 4,500 requests are answered, the last one at 2026-12-25 23:39 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 108.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 2.6 points; not steadily too high or too low (on average +0.4 pts, 95% CI -2.4 pts to +3.4 pts). Against guessing: rank correlation 0.74 (95% CI 0.58 to 0.84, so the exact figure is uncertain) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.06 to +0.05), +0.17 against the category rate (95% CI +0.03 to +0.38). Against guessing: rank correlation 0.74 (95% CI 0.58 to 0.84, so the exact figure is uncertain) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.12 (95% CI -0.04 to +0.29). Against guessing: rank correlation 0.63 (95% CI 0.46 to 0.76, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.18 (95% CI +0.05 to +0.32). Against guessing: rank correlation 0.70 (95% CI 0.55 to 0.80, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | `full` gets 100.0% of 13 pairs right, +0.0 pts against the rule (95% CI no variation to estimate from). On all 32 hinted pairs: 100.0%, +9.4 pts (95% CI +0.0 pts to +21.9 pts). Against guessing: 100.0% of pairs right (95% CI no variation to estimate from) on these harder pairs. |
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

True odds average 18.4%, and 19.9% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 108 | 15.8% | 0.61 (0.48 to 0.73) | 0.51 (0.29 to 0.70) | 0.1% (-9.6% to 7.4%) |
| `product_only` | 108 | 16.0% | 0.65 (0.52 to 0.77) | 0.70 (0.55 to 0.80) | 2.5% (-22.9% to 25.6%) |
| `raw` | 108 | 16.2% | 0.61 (0.48 to 0.72) | 0.63 (0.46 to 0.76) | 7.4% (-10.8% to 25.5%) |
| `full` | 108 | 18.8% | 0.68 (0.55 to 0.79) | 0.74 (0.58 to 0.84) | 6.0% (-24.0% to 25.9%) |
| product's rate, steadied | 108 | 16.0% | 0.64 (0.51 to 0.76) | 0.67 (0.54 to 0.77) | 0.1% (-28.0% to 22.3%) |
| regression, ledger and track record | 108 | 18.0% | 0.65 (0.52 to 0.76) | 0.74 (0.61 to 0.83) | 1.3% (-34.9% to 25.9%) |
| true odds (ceiling) | 108 | 18.4% | 0.73 (0.61 to 0.83) | 1 | 11.2% (-28.0% to 33.0%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.4 pts from the true odds (95% CI -2.4 pts to +3.4 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 6.0%).
- **Telling returns apart.** `full` rates a returned order above a kept one 68.0% of the time (95% CI 55.1% to 79.2%, so the exact figure is uncertain). That is better than guessing. The true odds manage 73.4%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.06 to +0.05).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI -0.04 to +0.29).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.18 (95% CI +0.05 to +0.32).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 100.0% of the time (n=13), where guessing gives 50% (95% CI no variation to estimate from). That is better than guessing. This run does not separate it from a simple rule (difference +0.0 pts, 95% CI no variation to estimate from).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 2 | 4.2% | 2.9% | 94.9% | +1.4 pts |
| 5% to 10% | 26 | 7.8% | 6.3% | 0.6% (0.0% to 1.7%) | +1.4 pts (-0.1 pts to +2.9 pts) |
| 10% to 20% | 33 | 14.4% | 14.0% | 21.9% (1.6% to 50.4%) | +0.4 pts (-2.8 pts to +2.8 pts) |
| 20% to 30% | 19 | 24.5% | 31.9% | 38.6% (4.1% to 73.8%) | -7.4 pts (-13.7 pts to -0.1 pts) |
| 30% to 40% | 20 | 32.9% | 29.2% | 14.6% (0.6% to 44.4%) | +3.7 pts (-5.0 pts to +11.3 pts) |
| 40% to 60% | 7 | 42.9% | 40.1% | 53.4% | +2.9 pts |
| 60% to 80% | 1 | 61.0% | 58.0% | 100.0% | +3.0 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 10% to 20%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 108 | 15.8% | 18.4% | 19.9% (7.9% to 33.7%) | -2.5 pts (-7.7 pts to +2.0 pts) |
| `product_only` | 108 | 16.0% | 18.4% | 19.9% (7.9% to 33.7%) | -2.4 pts (-5.1 pts to +0.1 pts) |
| `raw` | 108 | 16.2% | 18.4% | 19.9% (7.9% to 33.7%) | -2.1 pts (-6.4 pts to +2.1 pts) |
| `full` | 108 | 18.8% | 18.4% | 19.9% (7.9% to 33.7%) | +0.4 pts (-2.4 pts to +3.4 pts) |
| `raw_stats` | 36 | 16.3% | 16.2% | 10.2% (1.1% to 25.4%) | +0.1 pts (-8.7 pts to +7.7 pts) |
| `raw_xml` | 35 | 15.8% | 16.2% | 10.3% (1.2% to 27.2%) | -0.5 pts (-8.2 pts to +5.0 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 4% / 0% (2) | 4% / 5% / 0% (2) | 4% / 3% / 95% (2) |
| 5% to 10% | 9% / 9% / 0% (10) | 8% / 9% / 17% (40) | 7% / 6% / 9% (19) | 8% / 6% / 1% (26) |
| 10% to 20% | 15% / 17% / 22% (68) | 14% / 17% / 23% (29) | 14% / 20% / 26% (53) | 14% / 14% / 22% (33) |
| 20% to 30% | 23% / 30% / 26% (27) | 22% / 28% / 1% (12) | 25% / 28% / 6% (26) | 25% / 32% / 39% (19) |
| 30% to 40% | 33% / 34% / 6% (3) | 35% / 38% / 34% (21) | 37% / 21% / 47% (6) | 33% / 29% / 15% (20) |
| 40% to 60% | - | 42% / 62% / 73% (4) | 50% / 60% / 100% (1) | 43% / 40% / 53% (7) |
| 60% to 80% | - | - | 68% / 58% / 100% (1) | 61% / 58% / 100% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 29 | 21.2% (13.0% to 38.1%) | 23.3% (15.2% to 33.7%) |
| Kept | 79 | 14.6% (8.6% to 29.2%) | 11.8% (5.9% to 20.0%) |

The groups overlap: 35.3% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 24.7%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.2% | 42.5% | 58.7% | 41.3% | 14.8% (1.2% to 39.7%) | 16.3% | 17.9% |
| 10% | 40.7% | 35.9% | 58.7% | 41.3% | 29.5% (2.4% to 55.6%) | 16.3% | 18.9% |
| 20% | 36.4% | 33.4% | 29.8% | 70.2% | 29.9% (4.5% to 67.2%) | 23.4% | 33.2% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 19 | 32.2% | 33.1% | 28.3% (2.8% to 54.5%) | -0.9 pts (-7.3 pts to +6.6 pts) | 0.09 (-0.46 to 0.66) |
| young | 16 | 13.6% | 9.8% | 9.0% (0.0% to 26.4%) | +3.7 pts (-1.1 pts to +8.3 pts) | 0.69 (0.22 to 0.91) |
| established | 73 | 18.4% | 18.1% | 19.9% (6.5% to 35.7%) | +0.4 pts (-2.7 pts to +3.3 pts) | 0.74 (0.58 to 0.83) |
| replaces an earlier version | 15 | 29.4% | 25.5% | 34.2% (3.8% to 64.5%) | +3.9 pts (-1.1 pts to +8.1 pts) | 0.83 (0.33 to 0.99) |
| no earlier version | 93 | 18.5% | 18.2% | 19.5% (7.6% to 33.3%) | +0.3 pts (-2.4 pts to +3.2 pts) | 0.77 (0.63 to 0.85) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $21.24. Customer: 12 past items, 1 returned. Product: 7,562 sold, 9% returned. | 6% | 5% | kept |
| Submersible Heater, 100 W (Fish & Aquatics), $24.99. Customer: 1 past item, 0 returned. Product: 1,612 sold, 7% returned. | 9% | 3% | kept |
| Suction-Free Bath Grab Bars, 2-Pack (Health & Mobility Aids), $26.59. Customer: 34 past items, 1 returned. Product: 3,721 sold, 10% returned. | 10% | 16% | came back |
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 49 past items, 8 returned. Product: 2,024 sold, 6% returned. | 13% | 40% | came back |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 16 past items, 1 returned. Product: 11,257 sold, 13% returned. | 15% | 11% | kept |
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $21.24. Customer: 10 past items, 4 returned. Product: 7,562 sold, 9% returned. | 20% | 43% | kept |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 8 past items, 5 returned. Product: 6,798 sold, 9% returned. | 25% | 52% | kept |
| Suction-Free Bath Grab Bars, 2-Pack (Health & Mobility Aids), $27.99. Customer: 404 past items, 150 returned. Product: 3,530 sold, 10% returned. | 31% | 63% | came back |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size M), $13.49. Customer: 94 past items, 24 returned. Product: 33,712 sold, 34% returned. | 36% | 80% | kept |
| Women's Ballet Flats, Cushioned Insole, Square Toe (Shoes, size 39), $34.99. Customer: 3 past items, 1 returned. Product: no sales old enough to count. | 43% | 50% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 108 | +0.12 (-0.04 to +0.29) | +0.00 (-0.11 to +0.12) | -0.01 (-0.03 to +0.01) |
| Track record | `product_only` minus `no_history` | 108 | +0.18 (+0.05 to +0.32) | +0.03 (-0.03 to +0.11) | -0.02 (-0.05 to +0.00) |
| Both together | `full` minus `no_history` | 108 | +0.23 (+0.08 to +0.40) | +0.07 (-0.02 to +0.17) | -0.03 (-0.06 to -0.01) |
| History, on top of the track record | `full` minus `product_only` | 108 | +0.04 (-0.05 to +0.14) | +0.03 (-0.05 to +0.12) | -0.01 (-0.02 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 108 | +0.10 (+0.02 to +0.22) | +0.07 (+0.00 to +0.15) | -0.02 (-0.04 to +0.00) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.12 (95% CI -0.04 to +0.29).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.18 (95% CI +0.05 to +0.32).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.23 (95% CI +0.08 to +0.40).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.04 (95% CI -0.05 to +0.14).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.02 to +0.22).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 19 | +0.13 (-0.50 to +0.72) | +0.09 (-0.44 to +0.59) | +0.02 (-0.47 to +0.56) |
| young | 16 | +0.11 (-0.07 to +0.31) | +0.09 (-0.15 to +0.35) | +0.09 (-0.23 to +0.38) |
| established | 73 | +0.22 (-0.02 to +0.46) | +0.28 (+0.10 to +0.44) | +0.33 (+0.13 to +0.53) |
| replaces an earlier version | 15 | -0.07 (-0.85 to +0.58) | +0.04 (-0.23 to +0.38) | +0.18 (-0.16 to +0.60) |
| no earlier version | 93 | +0.13 (-0.06 to +0.33) | +0.18 (+0.05 to +0.32) | +0.22 (+0.05 to +0.41) |

This run does not show that the track record helps more for established products than at launch (difference +0.20, 95% CI -0.37 to +0.70).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 36 | +0.00 (-0.09 to +0.11) | +0.11 (+0.01 to +0.23) | +0.01 (-0.01 to +0.02) |
| XML instead of JSON | `raw_xml` minus `raw` | 35 | +0.04 (-0.02 to +0.12) | +0.05 (-0.02 to +0.14) | -0.01 (-0.03 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 13 | 100.0% | +0.0 pts | 32 | 100.0% | +9.4 pts (+0.0 pts to +21.9 pts) |
| never bought this kind | 13 | 80.8% (65.4% to 92.3%) | -19.2 pts (-34.6 pts to -7.7 pts) | 32 | 87.5% (79.7% to 95.3%) | -3.1 pts (-14.1 pts to +7.8 pts) |
| unusual share | 13 | 100.0% | - | 32 | 90.6% (78.1% to 100.0%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | 100.0%, n=31 | 100.0%, n=1 | 50.0%, n=8 |
| never bought this kind | 87.1% (79.0% to 93.6%), n=31 | 100.0%, n=1 | 56.2%, n=8 |
| unusual share | 90.3% (77.4% to 100.0%), n=31 | 100.0%, n=1 | 81.2%, n=8 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (40), `raw_stats` (5), `raw_xml` (5).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.62 (95% CI 0.52 to 0.72, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 104 | 0.91 (0.84 to 0.96) | +0.12 (+0.03 to +0.21) | +0.29 (+0.17 to +0.42) |
| never bought this kind | 104 | 0.76 (0.69 to 0.84) | -0.03 (-0.09 to +0.05) | +0.14 (+0.02 to +0.27) |
| unusual share | 104 | 0.79 (0.71 to 0.87) | - | +0.17 (+0.03 to +0.31) |
| the order alone | 104 | 0.62 (0.52 to 0.72) | -0.17 (-0.31 to -0.03) | - |

Overall, `full` does better than the rule: AUROC differs by +0.12 (95% CI +0.03 to +0.21). It is clearly better than the order alone (+0.29, 95% CI +0.17 to +0.42).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 38 / 33 | 0.86 (0.75 to 0.94) | +0.24 (+0.08 to +0.40) |
| new to the customer | never bought this kind | 38 / 33 | 0.59 (0.48 to 0.70) | -0.03 (-0.15 to +0.10) |
| new to the customer | unusual share | 38 / 33 | 0.62 (0.47 to 0.75) | - |
| new to the customer | the order alone | 38 / 33 | 0.70 (0.56 to 0.84) | +0.08 (-0.15 to +0.32) |
| bought before | `full` | 2 / 31 | 0.94 (0.81 to 1.00) | -0.03 (-0.17 to +0.07) |
| bought before | never bought this kind | 2 / 31 | 0.50 | -0.47 (-0.50 to -0.40) |
| bought before | unusual share | 2 / 31 | 0.97 (0.90 to 1.00) | - |
| bought before | the order alone | 2 / 31 | 0.52 (0.29 to 0.71) | -0.45 (-0.66 to -0.28) |

- Subcategory new to the customer: `full` has AUROC 0.86 (95% CI 0.75 to 0.94, so the exact figure is uncertain). It does better than the rule (+0.24, 95% CI +0.08 to +0.40). It is not clearly different from the order alone (+0.16, 95% CI -0.02 to +0.33).
- Subcategory bought before: `full` has AUROC 0.94 (95% CI 0.81 to 1.00, so the exact figure is uncertain). It is not clearly better or worse than the rule (-0.03, 95% CI -0.17 to +0.07). It is clearly better than the order alone (+0.42, 95% CI +0.16 to +0.68).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 15.5% (10.6% to 21.6%), n=58 | 11.5%, n=6 | 30.7%, n=3 | 23.1%, n=1 | 52.9% (46.9% to 59.2%), n=40 |

Compared with typical orders in `full`, rated higher: size_slip (+7.5 pts, 95% CI +1.3 pts to +12.2 pts), atypical (+37.3 pts, 95% CI +28.6 pts to +45.3 pts); not clearly different: progression (-4.0 pts, 95% CI -15.5 pts to +10.7 pts), gift (+15.2 pts, 95% CI -13.3 pts to +35.0 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | 0.96 (0.86 to 1.00) | 0.89 (0.74 to 0.98) | 0.91 (0.81 to 0.98) |
| never bought this kind | 0.89 (0.79 to 0.97) | 0.70 (0.51 to 0.86) | 0.74 (0.60 to 0.87) |
| unusual share | 0.87 (0.74 to 0.98) | 0.69 (0.49 to 0.88) | 0.81 (0.67 to 0.93) |
| the order alone | 0.47 (0.25 to 0.68) | 0.70 (0.47 to 0.89) | 0.69 (0.54 to 0.83) |

`full`, established minus new customers: -0.05 (95% CI -0.17 to +0.06). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 35 | 71.4% (54.9% to 83.7%) | 60.0% (man) | +11.4 pts (-11.4 pts to +31.4 pts) | 71.4% (50.0%) | n/a |
| age_band | 35 | 42.9% (28.0% to 59.1%) | 37.1% (60+) | +5.7 pts (-20.0 pts to +31.4 pts) | 45.5% (25.0%) | n/a |
| affluence | 35 | 17.1% (8.1% to 32.7%) | 48.6% (low) | -31.4 pts (-54.3 pts to -8.6 pts) | 29.7% (33.3%) | n/a |
| bargain_hunter | 35 | 60.0% (43.6% to 74.4%) | 60.0% (no) | +0.0 pts (-14.3 pts to +14.3 pts) | 53.6% (50.0%) | 0.74 (0.57 to 0.89) |
| child_under_5 | 35 | 91.4% (77.6% to 97.0%) | 91.4% (no) | +0.0 pts (-11.4 pts to +11.4 pts) | n/a | 0.96 (0.85 to 1.00) |
| child_5_to_12 | 35 | 97.1% (85.5% to 99.5%) | 85.7% (no) | +11.4 pts (+2.9 pts to +22.9 pts) | 90.0% (50.0%) | 0.92 (0.71 to 1.00) |
| teen | 35 | 91.4% (77.6% to 97.0%) | 82.9% (no) | +8.6 pts (+0.0 pts to +20.0 pts) | 75.0% (50.0%) | 0.71 (0.38 to 1.00) |
| has_dog | 35 | 80.0% (64.1% to 90.0%) | 60.0% (no) | +20.0 pts (+8.6 pts to +34.3 pts) | 75.0% (50.0%) | 0.72 (0.51 to 0.91) |
| has_cat | 35 | 88.6% (74.0% to 95.5%) | 74.3% (no) | +14.3 pts (+2.9 pts to +25.7 pts) | 77.8% (50.0%) | 0.86 (0.66 to 0.99) |
| recent_event | 35 | 37.1% (23.2% to 53.7%) | 80.0% (none) | -42.9 pts (-62.9 pts to -22.9 pts) | n/a | n/a |

- Clearly more often right than the commonest answer: `child_5_to_12`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 54.5% vs 72.7%, n=11 | 72.7% vs 54.5%, n=11 | 84.6% vs 53.8%, n=13 |
| age_band | 63.6% vs 27.3%, n=11 | 27.3% vs 54.5%, n=11 | 38.5% vs 30.8%, n=13 |
| affluence | 36.4% vs 63.6%, n=11 | 9.1% vs 36.4%, n=11 | 7.7% vs 46.2%, n=13 |
| bargain_hunter | 54.5% vs 81.8%, n=11 | 63.6% vs 45.5%, n=11 | 61.5% vs 53.8%, n=13 |
| child_under_5 | 90.9% vs 90.9%, n=11 | 100.0% vs 90.9%, n=11 | 84.6% vs 92.3%, n=13 |
| child_5_to_12 | 90.9% vs 72.7%, n=11 | 100.0% vs 100.0%, n=11 | 100.0% vs 84.6%, n=13 |
| teen | 81.8% vs 81.8%, n=11 | 90.9% vs 90.9%, n=11 | 100.0% vs 76.9%, n=13 |
| has_dog | 90.9% vs 81.8%, n=11 | 72.7% vs 63.6%, n=11 | 76.9% vs 38.5%, n=13 |
| has_cat | 81.8% vs 81.8%, n=11 | 81.8% vs 72.7%, n=11 | 100.0% vs 69.2%, n=13 |
| recent_event | 36.4% vs 72.7%, n=11 | 45.5% vs 72.7%, n=11 | 30.8% vs 92.3%, n=13 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0%, n=12 | 100.0%, n=20 | +0.0 pts |
| unusual share | 83.3% (58.3% to 100.0%), n=12 | 95.0% (85.0% to 100.0%), n=20 | -11.7 pts (-46.1 pts to +11.1 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 50.0% (23.7% to 76.3%), n=10 | 80.0% (60.9% to 91.1%), n=25 | too few to tell |
| age_band | 30.0% (10.8% to 60.3%), n=10 | 48.0% (30.0% to 66.5%), n=25 | too few to tell |
| affluence | 10.0% (1.8% to 40.4%), n=10 | 20.0% (8.9% to 39.1%), n=25 | too few to tell |
| bargain_hunter | 70.0% (39.7% to 89.2%), n=10 | 56.0% (37.1% to 73.3%), n=25 | too few to tell |
| child_under_5 | 100.0% (72.2% to 100.0%), n=10 | 88.0% (70.0% to 95.8%), n=25 | too few to tell |
| child_5_to_12 | 100.0% (72.2% to 100.0%), n=10 | 96.0% (80.5% to 99.3%), n=25 | too few to tell |
| teen | 90.0% (59.6% to 98.2%), n=10 | 92.0% (75.0% to 97.8%), n=25 | too few to tell |
| has_dog | 80.0% (49.0% to 94.3%), n=10 | 80.0% (60.9% to 91.1%), n=25 | too few to tell |
| has_cat | 80.0% (49.0% to 94.3%), n=10 | 92.0% (75.0% to 97.8%), n=25 | too few to tell |
| recent_event | 60.0% (31.3% to 83.2%), n=10 | 28.0% (14.3% to 47.6%), n=25 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 32 / 39 | 19.3% / 18.8% | 20.3% / 17.5% | 23.9% / 19.7% | -0.8 pts (-5.3 pts to +3.6 pts) | -2.3 pts (-9.4 pts to +4.3 pts) |
| Bargain hunter / not | 33 / 67 | 18.8% / 18.8% | 20.8% / 17.4% | 12.7% / 22.7% | -0.6 pts (-4.4 pts to +3.4 pts) | -3.5 pts (-8.7 pts to +1.1 pts) |
| Low affluence / high affluence | 51 / 28 | 19.8% / 16.7% | 20.2% / 17.8% | 27.5% / 12.0% | -0.3 pts (-5.1 pts to +4.1 pts) | +0.8 pts (-4.7 pts to +7.3 pts) |
| Middle affluence / high affluence | 21 / 28 | 19.2% / 16.7% | 15.0% / 17.8% | 13.4% / 12.0% | +0.4 pts (-5.3 pts to +6.6 pts) | +5.3 pts (-1.9 pts to +13.2 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 105 | 0.06 (-0.10 to 0.23) | 0.59 (0.45 to 0.71) | +2.3 pts (-1.4 pts to +6.2 pts) | +24.7 pts (+17.6 pts to +31.7 pts) |
| `full` | 105 | 0.13 (-0.05 to 0.30) | 0.59 (0.45 to 0.71) | +3.0 pts (-2.1 pts to +7.8 pts) | +24.7 pts (+17.6 pts to +31.7 pts) |
| `raw_stats` | 34 | -0.01 (-0.32 to 0.39) | 0.52 (0.22 to 0.73) | +2.4 pts (-4.5 pts to +9.2 pts) | +25.3 pts (+8.9 pts to +40.5 pts) |
| `raw_xml` | 33 | -0.09 (-0.41 to 0.29) | 0.52 (0.22 to 0.75) | +1.5 pts (-4.3 pts to +7.2 pts) | +25.0 pts (+9.4 pts to +41.3 pts) |

In `full`, P(returned) shows no clear link with its own P(atypical) (correlation 0.13), and for truly atypical orders it changes by +3.0 pts, less than the +24.7 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 108 | 0.61 (0.48 to 0.73) | 0.162 (0.080 to 0.258) | 0.1% (-9.6% to 7.4%) | 0.10 (0.07 to 0.13) | 0.51 (0.29 to 0.70) |
| `product_only` | 108 | 0.65 (0.52 to 0.77) | 0.159 (0.077 to 0.255) | 2.5% (-22.9% to 25.6%) | 0.07 (0.06 to 0.10) | 0.70 (0.55 to 0.80) |
| `raw` | 108 | 0.61 (0.48 to 0.72) | 0.151 (0.070 to 0.240) | 7.4% (-10.8% to 25.5%) | 0.09 (0.06 to 0.11) | 0.63 (0.46 to 0.76) |
| `full` | 108 | 0.68 (0.55 to 0.79) | 0.153 (0.080 to 0.237) | 6.0% (-24.0% to 25.9%) | 0.06 (0.05 to 0.09) | 0.74 (0.58 to 0.84) |
| `raw_stats` | 36 | 0.63 (0.43 to 0.83) | 0.096 (0.035 to 0.202) | -2.2% (-83.2% to 16.2%) | 0.10 (0.05 to 0.16) | 0.73 (0.51 to 0.85) |
| `raw_xml` | 35 | 0.56 (0.32 to 0.77) | 0.102 (0.035 to 0.223) | -8.7% (-67.9% to 10.0%) | 0.08 (0.04 to 0.13) | 0.76 (0.53 to 0.88) |
| store-wide rate | 108 | 0.50 | 0.163 (0.077 to 0.261) | 0 (reference) | 0.11 (0.08 to 0.15) | n/a |
| category rate | 108 | 0.62 (0.50 to 0.74) | 0.149 (0.074 to 0.239) | 8.1% (-19.7% to 30.3%) | 0.08 (0.06 to 0.11) | 0.57 (0.37 to 0.71) |
| product's own rate | 108 | 0.61 (0.48 to 0.73) | 0.164 (0.083 to 0.260) | -0.8% (-28.5% to 20.0%) | 0.08 (0.06 to 0.10) | 0.60 (0.43 to 0.73) |
| product's rate, steadied | 108 | 0.64 (0.51 to 0.76) | 0.162 (0.082 to 0.259) | 0.1% (-28.0% to 22.3%) | 0.08 (0.06 to 0.10) | 0.67 (0.54 to 0.77) |
| customer's own rate | 108 | 0.59 (0.46 to 0.70) | 0.159 (0.075 to 0.253) | 2.1% (-14.7% to 19.4%) | 0.11 (0.08 to 0.15) | 0.31 (0.11 to 0.49) |
| regression, ledger only | 108 | 0.66 (0.55 to 0.77) | 0.155 (0.078 to 0.246) | 4.5% (-23.6% to 24.5%) | 0.08 (0.05 to 0.11) | 0.73 (0.59 to 0.82) |
| regression, ledger and track record | 108 | 0.65 (0.52 to 0.76) | 0.160 (0.083 to 0.257) | 1.3% (-34.9% to 25.9%) | 0.06 (0.05 to 0.09) | 0.74 (0.61 to 0.83) |
| true odds (ceiling) | 108 | 0.73 (0.61 to 0.83) | 0.144 (0.077 to 0.227) | 11.2% (-28.0% to 33.0%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 108 | 0.61 | 0.59 | +0.02 (-0.04 to +0.07) | +0.01 (-0.07 to +0.08) | 0.10 | 0.12 |
| `product_only` | 108 | 0.65 | 0.61 | +0.03 (+0.00 to +0.07) | +0.03 (+0.00 to +0.08) | 0.07 | 0.09 |
| `raw` | 108 | 0.61 | 0.62 | -0.01 (-0.05 to +0.04) | +0.02 (-0.04 to +0.08) | 0.09 | 0.13 |
| `full` | 108 | 0.68 | 0.65 | +0.03 (+0.00 to +0.06) | +0.01 (-0.03 to +0.06) | 0.06 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 110 | 0 | 790 | 168 / 216 ms (n=108) | 424 |
| `product_only` | 900 | 110 | 0 | 790 | 168 / 220 ms (n=108) | 868 |
| `raw` | 900 | 110 | 0 | 790 | 187 / 467 ms (n=110) | 3,036 |
| `full` | 900 | 108 | 0 | 792 | 201 / 438 ms (n=108) | 3,561 |
| `raw_stats` | 300 | 36 | 0 | 264 | 187 / 417 ms (n=36) | 3,119 |
| `raw_xml` | 300 | 35 | 0 | 265 | 192 / 482 ms (n=35) | 3,825 |
| `persona` | 300 | 35 | 0 | 265 | 198 / 436 ms (n=35) | 3,992 |

- Requests sent, retries included: 540. Input tokens in all: 1,244,061.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
