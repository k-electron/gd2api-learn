# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 401 of 4,500 requests are answered, the last one at 2026-12-25 23:29 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 81.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 3.1 points; not steadily too high or too low (on average -0.4 pts, 95% CI -3.3 pts to +2.5 pts). Against guessing: rank correlation 0.71 (95% CI 0.53 to 0.82, so the exact figure is uncertain) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: -0.01 against the regression (95% CI -0.08 to +0.06), +0.18 against the category rate (95% CI +0.02 to +0.36). Against guessing: rank correlation 0.71 (95% CI 0.53 to 0.82, so the exact figure is uncertain) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.20 (95% CI +0.00 to +0.43). Against guessing: rank correlation 0.64 (95% CI 0.45 to 0.78, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.22 (95% CI +0.07 to +0.37). Against guessing: rank correlation 0.66 (95% CI 0.48 to 0.79, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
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

True odds average 18.3%, and 22.6% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 81 | 15.4% | 0.54 (0.39 to 0.67) | 0.44 (0.18 to 0.65) | 0.3% (-8.5% to 7.3%) |
| `product_only` | 81 | 15.1% | 0.58 (0.43 to 0.71) | 0.66 (0.48 to 0.79) | 4.0% (-17.7% to 26.9%) |
| `raw` | 81 | 16.0% | 0.59 (0.44 to 0.71) | 0.64 (0.45 to 0.78) | 8.7% (-12.1% to 27.9%) |
| `full` | 81 | 18.0% | 0.63 (0.48 to 0.76) | 0.71 (0.53 to 0.82) | 9.4% (-17.4% to 27.6%) |
| product's rate, steadied | 81 | 15.1% | 0.58 (0.43 to 0.71) | 0.62 (0.45 to 0.76) | 1.8% (-23.6% to 23.3%) |
| regression, ledger and track record | 81 | 16.9% | 0.60 (0.46 to 0.74) | 0.71 (0.58 to 0.82) | 4.4% (-28.1% to 29.8%) |
| true odds (ceiling) | 81 | 18.3% | 0.69 (0.56 to 0.80) | 1 | 12.3% (-22.1% to 34.2%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average -0.4 pts from the true odds (95% CI -3.3 pts to +2.5 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 9.4%).
- **Telling returns apart.** `full` rates a returned order above a kept one 63.4% of the time (95% CI 48.4% to 76.2%, so the exact figure is uncertain). That cannot be told apart from guessing. The true odds manage 69.3%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by -0.01 (95% CI -0.08 to +0.06).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.20 (95% CI +0.00 to +0.43).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.07 to +0.37).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 100.0% of the time (n=9), where guessing gives 50% (too few customers for an interval). There is too little data to compare that with guessing. This run does not separate it from a simple rule (difference +0.0 pts, too few customers for an interval).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 2 | 4.2% | 2.9% | 94.9% | +1.4 pts |
| 5% to 10% | 19 | 7.7% | 6.5% | 0.6% (0.0% to 1.9%) | +1.2 pts (-0.4 pts to +2.6 pts) |
| 10% to 20% | 27 | 14.9% | 14.8% | 24.7% (1.4% to 53.6%) | +0.0 pts (-3.2 pts to +2.7 pts) |
| 20% to 30% | 14 | 23.8% | 33.3% | 44.4% (2.3% to 87.0%) | -9.4 pts (-17.2 pts to -2.3 pts) |
| 30% to 40% | 15 | 33.1% | 28.2% | 17.3% (0.6% to 49.8%) | +4.9 pts (-6.0 pts to +13.7 pts) |
| 40% to 60% | 3 | 43.6% | 54.3% | 90.3% | -10.7 pts |
| 60% to 80% | 1 | 61.0% | 58.0% | 100.0% | +3.0 pts |

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 81 | 15.4% | 18.3% | 22.6% (9.0% to 39.3%) | -2.9 pts (-9.0 pts to +1.8 pts) |
| `product_only` | 81 | 15.1% | 18.3% | 22.6% (9.0% to 39.3%) | -3.2 pts (-6.0 pts to -0.5 pts) |
| `raw` | 81 | 16.0% | 18.3% | 22.6% (9.0% to 39.3%) | -2.3 pts (-7.4 pts to +2.4 pts) |
| `full` | 81 | 18.0% | 18.3% | 22.6% (9.0% to 39.3%) | -0.4 pts (-3.3 pts to +2.5 pts) |
| `raw_stats` | 24 | 15.0% | 16.2% | 11.0% (0.8% to 31.6%) | -1.1 pts (-11.6 pts to +7.4 pts) |
| `raw_xml` | 23 | 15.1% | 15.9% | 11.1% (0.9% to 33.2%) | -0.8 pts (-8.7 pts to +5.9 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 4% / 2% / 0% (1) | 4% / 5% / 0% (2) | 4% / 3% / 95% (2) |
| 5% to 10% | 9% / 9% / 0% (9) | 8% / 9% / 19% (31) | 7% / 6% / 12% (14) | 8% / 7% / 1% (19) |
| 10% to 20% | 15% / 18% / 25% (53) | 14% / 19% / 26% (25) | 14% / 20% / 28% (42) | 15% / 15% / 25% (27) |
| 20% to 30% | 22% / 32% / 30% (16) | 21% / 25% / 1% (9) | 25% / 28% / 4% (15) | 24% / 33% / 44% (14) |
| 30% to 40% | 33% / 34% / 6% (3) | 34% / 41% / 39% (14) | 37% / 21% / 47% (6) | 33% / 28% / 17% (15) |
| 40% to 60% | - | 40% / 49% / 0% (1) | 50% / 60% / 100% (1) | 44% / 54% / 90% (3) |
| 60% to 80% | - | - | 68% / 58% / 100% (1) | 61% / 58% / 100% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 23 | 21.2% (13.0% to 38.1%) | 23.3% (15.2% to 33.7%) |
| Kept | 58 | 14.6% (7.9% to 23.6%) | 11.2% (5.9% to 17.5%) |

The groups overlap: 31.1% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 23.5%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 42.3% | 47.2% | 92.4% | 7.6% | 20.5% (1.4% to 40.2%) | 15.3% | 16.5% |
| 10% | 38.8% | 39.1% | 64.3% | 35.7% | 28.5% (1.6% to 58.7%) | 15.3% | 16.9% |
| 20% | 35.3% | 34.3% | 32.7% | 67.3% | 29.0% (3.4% to 67.5%) | 29.8% | 31.9% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 11 | 31.6% | 31.7% | 17.9% (0.0% to 51.6%) | -0.1 pts (-12.0 pts to +11.8 pts) | -0.07 (-0.71 to 0.66) |
| young | 10 | 18.3% | 11.6% | 17.3% (0.0% to 47.4%) | +6.8 pts (+1.8 pts to +10.6 pts) | 0.62 (-0.03 to 0.95) |
| established | 60 | 17.6% | 18.1% | 22.8% (8.4% to 39.5%) | -0.5 pts (-3.5 pts to +2.5 pts) | 0.76 (0.58 to 0.86) |
| replaces an earlier version | 13 | 30.3% | 25.4% | 29.4% (1.4% to 62.4%) | +4.9 pts (-1.8 pts to +10.1 pts) | 0.87 (0.46 to 0.99) |
| no earlier version | 68 | 17.7% | 18.1% | 22.4% (8.2% to 38.6%) | -0.5 pts (-3.4 pts to +2.5 pts) | 0.74 (0.54 to 0.85) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Dry Cat Food, Ocean Fish, 22 lb (Cats), $21.24. Customer: 12 past items, 1 returned. Product: 7,562 sold, 9% returned. | 6% | 5% | kept |
| Whey Protein Powder, Vanilla, 5 lb (Vitamins & Supplements), $64.99. Customer: 1 past item, 0 returned. Product: 2,388 sold, 9% returned. | 9% | 11% | came back |
| Suction-Free Bath Grab Bars, 2-Pack (Health & Mobility Aids), $26.59. Customer: 34 past items, 1 returned. Product: 3,721 sold, 10% returned. | 10% | 16% | came back |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 1 past item, 0 returned. Product: 11,067 sold, 13% returned. | 14% | 22% | came back |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 16 past items, 1 returned. Product: 11,257 sold, 13% returned. | 15% | 11% | kept |
| Lightweight Umbrella Stroller III (Strollers & Car Seats), $80.99. Customer: 3 past items, 0 returned. Product: 22 sold, 18% returned. | 18% | 28% | kept |
| Wireless All-in-One Inkjet Printer, 2026 Model (Office & Stationery), $129.00. Customer: 7 past items, 1 returned. Product: 52 sold, 21% returned. | 23% | 14% | kept |
| Wireless All-in-One Inkjet Printer, 2026 Model (Office & Stationery), $103.20. Customer: 165 past items, 23 returned. Product: 52 sold, 21% returned. | 26% | 12% | came back |
| Wired USB Game Controller (Gaming), $17.99. Customer: 6 past items, 1 returned. Product: 2,672 sold, 33% returned. | 33% | 35% | kept |
| Women's Ballet Flats, Cushioned Insole, Square Toe (Shoes, size 43), $22.74. Customer: 3 past items, 0 returned. Product: no sales old enough to count. | 40% | 49% | kept |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 81 | +0.20 (+0.00 to +0.43) | +0.05 (-0.07 to +0.18) | -0.01 (-0.03 to +0.01) |
| Track record | `product_only` minus `no_history` | 81 | +0.22 (+0.07 to +0.37) | +0.04 (-0.04 to +0.13) | -0.03 (-0.05 to +0.00) |
| Both together | `full` minus `no_history` | 81 | +0.26 (+0.06 to +0.49) | +0.10 (-0.02 to +0.22) | -0.04 (-0.06 to -0.01) |
| History, on top of the track record | `full` minus `product_only` | 81 | +0.05 (-0.08 to +0.18) | +0.05 (-0.03 to +0.15) | -0.01 (-0.02 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 81 | +0.06 (-0.04 to +0.16) | +0.05 (-0.04 to +0.14) | -0.03 (-0.05 to -0.01) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.20 (95% CI +0.00 to +0.43).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.22 (95% CI +0.07 to +0.37).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.26 (95% CI +0.06 to +0.49).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.05 (95% CI -0.08 to +0.18).
- Adding the track record to the ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI -0.04 to +0.16).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 11 | -0.15 (-0.94 to +0.57) | +0.17 (-0.39 to +0.90) | +0.00 (-0.72 to +0.67) |
| young | 10 | +0.27 (-0.28 to +0.77) | +0.07 (-0.37 to +0.71) | +0.22 (-0.42 to +0.79) |
| established | 60 | +0.27 (+0.00 to +0.55) | +0.26 (+0.09 to +0.46) | +0.34 (+0.09 to +0.59) |
| replaces an earlier version | 13 | -0.05 (-0.82 to +0.74) | +0.12 (-0.18 to +0.49) | +0.24 (-0.12 to +0.67) |
| no earlier version | 68 | +0.23 (+0.00 to +0.47) | +0.22 (+0.06 to +0.38) | +0.27 (+0.06 to +0.51) |

This run does not show that the track record helps more for established products than at launch (difference +0.09, 95% CI -0.68 to +0.74).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 24 | +0.00 (-0.16 to +0.14) | +0.14 (+0.02 to +0.31) | +0.00 (-0.01 to +0.02) |
| XML instead of JSON | `raw_xml` minus `raw` | 23 | +0.04 (-0.05 to +0.17) | +0.05 (-0.03 to +0.16) | -0.02 (-0.03 to -0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 9 | 100.0% | +0.0 pts | 25 | 100.0% | +8.0 pts (+0.0 pts to +24.0 pts) |
| never bought this kind | 9 | 83.3% | -16.7 pts | 25 | 90.0% (82.0% to 98.0%) | -2.0 pts (-14.0 pts to +10.0 pts) |
| unusual share | 9 | 100.0% | - | 25 | 92.0% (76.0% to 100.0%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | 100.0%, n=24 | 100.0%, n=1 | 57.1%, n=7 |
| never bought this kind | 89.6% (79.8% to 97.9%), n=24 | 100.0%, n=1 | 57.1%, n=7 |
| unusual share | 91.7% (75.0% to 100.0%), n=24 | 100.0%, n=1 | 85.7%, n=7 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (32), `raw_stats` (4), `raw_xml` (4).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.58 (95% CI 0.45 to 0.71, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 79 | 0.93 (0.87 to 0.98) | +0.14 (+0.05 to +0.25) | +0.35 (+0.22 to +0.49) |
| never bought this kind | 79 | 0.77 (0.68 to 0.86) | -0.02 (-0.10 to +0.06) | +0.19 (+0.04 to +0.36) |
| unusual share | 79 | 0.79 (0.68 to 0.89) | - | +0.21 (+0.05 to +0.37) |
| the order alone | 79 | 0.58 (0.45 to 0.71) | -0.21 (-0.37 to -0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.14 (95% CI +0.05 to +0.25). It is clearly better than the order alone (+0.35, 95% CI +0.22 to +0.49).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 30 / 22 | 0.89 (0.80 to 0.97) | +0.32 (+0.16 to +0.52) |
| new to the customer | never bought this kind | 30 / 22 | 0.59 (0.46 to 0.71) | +0.01 (-0.13 to +0.18) |
| new to the customer | unusual share | 30 / 22 | 0.58 (0.39 to 0.75) | - |
| new to the customer | the order alone | 30 / 22 | 0.70 (0.52 to 0.85) | +0.12 (-0.14 to +0.40) |
| bought before | `full` | 2 / 25 | 0.92 (0.77 to 1.00) | -0.04 (-0.21 to +0.12) |
| bought before | never bought this kind | 2 / 25 | 0.50 | -0.46 (-0.50 to -0.37) |
| bought before | unusual share | 2 / 25 | 0.96 (0.87 to 1.00) | - |
| bought before | the order alone | 2 / 25 | 0.40 (0.19 to 0.59) | -0.56 (-0.76 to -0.38) |

- Subcategory new to the customer: `full` has AUROC 0.89 (95% CI 0.80 to 0.97, so the exact figure is uncertain). It does better than the rule (+0.32, 95% CI +0.16 to +0.52). It is clearly better than the order alone (+0.20, 95% CI +0.02 to +0.38).
- Subcategory bought before: `full` has AUROC 0.92 (95% CI 0.77 to 1.00, so the exact figure is uncertain). It is not clearly better or worse than the rule (-0.04, 95% CI -0.21 to +0.12). It is clearly better than the order alone (+0.52, 95% CI +0.25 to +0.79).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 15.5% (9.7% to 22.4%), n=43 | 15.1%, n=4 | 3.1%, n=1 | 23.1%, n=1 | 56.4% (49.8% to 63.2%), n=32 |

Compared with typical orders in `full`, rated higher: size_slip (+7.6 pts, 95% CI +0.3 pts to +13.7 pts), atypical (+40.9 pts, 95% CI +32.1 pts to +49.8 pts); rated lower: gift (-12.4 pts, 95% CI -19.4 pts to -6.1 pts); not clearly different: progression (-0.4 pts, 95% CI -16.2 pts to +20.8 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | 0.98 (0.92 to 1.00) | 0.90 (0.76 to 0.99) | 0.92 (0.77 to 1.00) |
| never bought this kind | 0.92 (0.83 to 1.00) | 0.72 (0.52 to 0.88) | 0.72 (0.54 to 0.89) |
| unusual share | 0.92 (0.80 to 1.00) | 0.71 (0.49 to 0.90) | 0.77 (0.60 to 0.92) |
| the order alone | 0.48 (0.19 to 0.74) | 0.64 (0.39 to 0.84) | 0.65 (0.45 to 0.83) |

`full`, established minus new customers: -0.07 (95% CI -0.20 to +0.03). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 24 | 70.8% (50.8% to 85.1%) | 62.5% (man) | +8.3 pts (-16.7 pts to +33.3 pts) | 70.0% (50.0%) | n/a |
| age_band | 24 | 50.0% (31.4% to 68.6%) | 37.5% (60+) | +12.5 pts (-20.8 pts to +41.7 pts) | 60.4% (50.0%) | n/a |
| affluence | 24 | 16.7% (6.7% to 35.9%) | 41.7% (low) | -25.0 pts (-50.0 pts to +4.2 pts) | 5.0% (50.0%) | n/a |
| bargain_hunter | 24 | 62.5% (42.7% to 78.8%) | 62.5% (no) | +0.0 pts (-16.7 pts to +16.7 pts) | 54.4% (50.0%) | 0.77 (0.56 to 0.93) |
| child_under_5 | 24 | 91.7% (74.2% to 97.7%) | 87.5% (no) | +4.2 pts (-8.3 pts to +20.8 pts) | n/a | 0.95 (0.78 to 1.00) |
| child_5_to_12 | 24 | 100.0% (86.2% to 100.0%) | 87.5% (no) | +12.5 pts (+0.0 pts to +25.0 pts) | n/a | 1.00 |
| teen | 24 | 91.7% (74.2% to 97.7%) | 83.3% (no) | +8.3 pts (+0.0 pts to +20.8 pts) | n/a | 0.72 (0.30 to 1.00) |
| has_dog | 24 | 79.2% (59.5% to 90.8%) | 58.3% (no) | +20.8 pts (+8.3 pts to +37.5 pts) | 75.0% (50.0%) | 0.76 (0.54 to 0.95) |
| has_cat | 24 | 91.7% (74.2% to 97.7%) | 75.0% (no) | +16.7 pts (+4.2 pts to +33.3 pts) | 83.3% (50.0%) | 0.94 (0.80 to 1.00) |
| recent_event | 24 | 45.8% (27.9% to 64.9%) | 79.2% (none) | -33.3 pts (-54.2 pts to -12.5 pts) | n/a | n/a |

- Clearly more often right than the commonest answer: `has_dog`, `has_cat`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 40.0% vs 80.0%, n=5 | 77.8% vs 55.6%, n=9 | 80.0% vs 60.0%, n=10 |
| age_band | 80.0% vs 20.0%, n=5 | 33.3% vs 55.6%, n=9 | 50.0% vs 30.0%, n=10 |
| affluence | 40.0% vs 80.0%, n=5 | 11.1% vs 33.3%, n=9 | 10.0% vs 30.0%, n=10 |
| bargain_hunter | 60.0% vs 100.0%, n=5 | 55.6% vs 44.4%, n=9 | 70.0% vs 60.0%, n=10 |
| child_under_5 | 80.0% vs 80.0%, n=5 | 100.0% vs 88.9%, n=9 | 90.0% vs 90.0%, n=10 |
| child_5_to_12 | 100.0% vs 60.0%, n=5 | 100.0% vs 100.0%, n=9 | 100.0% vs 90.0%, n=10 |
| teen | 80.0% vs 80.0%, n=5 | 88.9% vs 88.9%, n=9 | 100.0% vs 80.0%, n=10 |
| has_dog | 100.0% vs 100.0%, n=5 | 66.7% vs 55.6%, n=9 | 80.0% vs 40.0%, n=10 |
| has_cat | 80.0% vs 80.0%, n=5 | 88.9% vs 77.8%, n=9 | 100.0% vs 70.0%, n=10 |
| recent_event | 40.0% vs 60.0%, n=5 | 55.6% vs 66.7%, n=9 | 40.0% vs 100.0%, n=10 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0%, n=9 | 100.0%, n=16 | +0.0 pts |
| unusual share | 77.8%, n=9 | 100.0%, n=16 | -22.2 pts (-62.3 pts to +0.0 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 57.1% (25.0% to 84.2%), n=7 | 76.5% (52.7% to 90.4%), n=17 | too few to tell |
| age_band | 28.6% (8.2% to 64.1%), n=7 | 58.8% (36.0% to 78.4%), n=17 | too few to tell |
| affluence | 14.3% (2.6% to 51.3%), n=7 | 17.6% (6.2% to 41.0%), n=17 | too few to tell |
| bargain_hunter | 57.1% (25.0% to 84.2%), n=7 | 64.7% (41.3% to 82.7%), n=17 | too few to tell |
| child_under_5 | 100.0% (64.6% to 100.0%), n=7 | 88.2% (65.7% to 96.7%), n=17 | too few to tell |
| child_5_to_12 | 100.0% (64.6% to 100.0%), n=7 | 100.0% (81.6% to 100.0%), n=17 | too few to tell |
| teen | 85.7% (48.7% to 97.4%), n=7 | 94.1% (73.0% to 99.0%), n=17 | too few to tell |
| has_dog | 71.4% (35.9% to 91.8%), n=7 | 82.4% (59.0% to 93.8%), n=17 | too few to tell |
| has_cat | 85.7% (48.7% to 97.4%), n=7 | 94.1% (73.0% to 99.0%), n=17 | too few to tell |
| recent_event | 85.7% (48.7% to 97.4%), n=7 | 29.4% (13.3% to 53.1%), n=17 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 25 / 27 | 18.5% / 17.6% | 19.0% / 18.1% | 26.4% / 24.0% | +0.1 pts (-4.4 pts to +5.4 pts) | -0.0 pts (-7.1 pts to +6.3 pts) |
| Bargain hunter / not | 24 / 50 | 18.2% / 17.9% | 20.6% / 17.4% | 14.0% / 26.2% | -0.3 pts (-3.9 pts to +3.9 pts) | -2.9 pts (-9.0 pts to +2.0 pts) |
| Low affluence / high affluence | 39 / 21 | 20.4% / 16.7% | 21.1% / 18.8% | 30.5% / 12.4% | -0.3 pts (-6.6 pts to +4.6 pts) | +1.4 pts (-5.3 pts to +9.4 pts) |

No clear difference, which is not evidence that there is none. With 6 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

Not compared, with fewer than 20 customers on one side: middle affluence against high affluence (14 and 21 customers).

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 80 | 0.02 (-0.15 to 0.24) | 0.58 (0.44 to 0.70) | +2.2 pts (-2.2 pts to +7.0 pts) | +23.9 pts (+16.7 pts to +31.2 pts) |
| `full` | 80 | 0.08 (-0.12 to 0.29) | 0.58 (0.44 to 0.70) | +1.6 pts (-3.3 pts to +6.8 pts) | +23.9 pts (+16.7 pts to +31.2 pts) |
| `raw_stats` | 24 | -0.07 (-0.47 to 0.45) | 0.45 (0.07 to 0.72) | +0.2 pts (-9.6 pts to +8.6 pts) | +20.2 pts (+2.4 pts to +38.1 pts) |
| `raw_xml` | 23 | -0.19 (-0.57 to 0.31) | 0.40 (-0.03 to 0.72) | -1.4 pts (-8.8 pts to +5.3 pts) | +15.8 pts (-0.5 pts to +33.4 pts) |

In `full`, P(returned) shows no clear link with its own P(atypical) (correlation 0.08), and for truly atypical orders it changes by +1.6 pts, less than the +23.9 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 81 | 0.54 (0.39 to 0.67) | 0.181 (0.087 to 0.297) | 0.3% (-8.5% to 7.3%) | 0.10 (0.07 to 0.14) | 0.44 (0.18 to 0.65) |
| `product_only` | 81 | 0.58 (0.43 to 0.71) | 0.174 (0.081 to 0.288) | 4.0% (-17.7% to 26.9%) | 0.07 (0.05 to 0.09) | 0.66 (0.48 to 0.79) |
| `raw` | 81 | 0.59 (0.44 to 0.71) | 0.166 (0.078 to 0.274) | 8.7% (-12.1% to 27.9%) | 0.09 (0.06 to 0.13) | 0.64 (0.45 to 0.78) |
| `full` | 81 | 0.63 (0.48 to 0.76) | 0.165 (0.082 to 0.264) | 9.4% (-17.4% to 27.6%) | 0.06 (0.04 to 0.08) | 0.71 (0.53 to 0.82) |
| `raw_stats` | 24 | 0.58 (0.31 to 0.85) | 0.098 (0.026 to 0.222) | 1.2% (-102.0% to 21.4%) | 0.10 (0.04 to 0.17) | 0.75 (0.45 to 0.89) |
| `raw_xml` | 23 | 0.52 (0.19 to 0.80) | 0.109 (0.031 to 0.260) | -9.4% (-90.3% to 13.2%) | 0.07 (0.02 to 0.14) | 0.78 (0.40 to 0.91) |
| store-wide rate | 81 | 0.50 | 0.182 (0.085 to 0.301) | 0 (reference) | 0.11 (0.07 to 0.16) | n/a |
| category rate | 81 | 0.59 (0.45 to 0.72) | 0.163 (0.076 to 0.269) | 10.5% (-12.5% to 32.7%) | 0.08 (0.06 to 0.11) | 0.53 (0.31 to 0.71) |
| product's own rate | 81 | 0.57 (0.41 to 0.72) | 0.179 (0.084 to 0.293) | 1.5% (-24.1% to 23.7%) | 0.08 (0.06 to 0.10) | 0.53 (0.29 to 0.71) |
| product's rate, steadied | 81 | 0.58 (0.43 to 0.71) | 0.178 (0.085 to 0.294) | 1.8% (-23.6% to 23.3%) | 0.08 (0.06 to 0.10) | 0.62 (0.45 to 0.76) |
| customer's own rate | 81 | 0.60 (0.46 to 0.74) | 0.177 (0.083 to 0.292) | 2.6% (-15.7% to 21.1%) | 0.11 (0.07 to 0.15) | 0.37 (0.15 to 0.58) |
| regression, ledger only | 81 | 0.64 (0.50 to 0.76) | 0.166 (0.078 to 0.274) | 8.4% (-14.7% to 29.7%) | 0.08 (0.05 to 0.11) | 0.72 (0.57 to 0.82) |
| regression, ledger and track record | 81 | 0.60 (0.46 to 0.74) | 0.174 (0.082 to 0.285) | 4.4% (-28.1% to 29.8%) | 0.06 (0.04 to 0.09) | 0.71 (0.58 to 0.82) |
| true odds (ceiling) | 81 | 0.69 (0.56 to 0.80) | 0.159 (0.083 to 0.254) | 12.3% (-22.1% to 34.2%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 81 | 0.54 | 0.52 | +0.02 (-0.05 to +0.08) | +0.02 (-0.07 to +0.11) | 0.10 | 0.12 |
| `product_only` | 81 | 0.58 | 0.55 | +0.03 (-0.01 to +0.08) | +0.05 (+0.01 to +0.10) | 0.07 | 0.08 |
| `raw` | 81 | 0.59 | 0.58 | +0.01 (-0.04 to +0.06) | +0.02 (-0.05 to +0.10) | 0.09 | 0.13 |
| `full` | 81 | 0.63 | 0.62 | +0.02 (-0.02 to +0.06) | +0.00 (-0.05 to +0.06) | 0.06 | 0.10 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 83 | 0 | 817 | 170 / 218 ms (n=81) | 425 |
| `product_only` | 900 | 83 | 0 | 817 | 170 / 207 ms (n=81) | 875 |
| `raw` | 900 | 82 | 0 | 818 | 187 / 443 ms (n=82) | 3,016 |
| `full` | 900 | 82 | 0 | 818 | 215 / 412 ms (n=82) | 3,630 |
| `raw_stats` | 300 | 24 | 0 | 276 | 190 / 428 ms (n=24) | 3,433 |
| `raw_xml` | 300 | 23 | 0 | 277 | 191 / 496 ms (n=23) | 4,201 |
| `persona` | 300 | 24 | 0 | 276 | 218 / 426 ms (n=24) | 4,258 |

- Requests sent, retries included: 397. Input tokens in all: 931,461.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
