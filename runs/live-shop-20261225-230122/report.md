# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 739 of 4,500 requests are answered, the last one at 2026-12-25 23:49 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 151.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.1 pts, 95% CI -2.1 pts to +2.3 pts). Against guessing: rank correlation 0.76 (95% CI 0.66 to 0.83, so the exact figure is uncertain) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.04 to +0.05), +0.16 against the category rate (95% CI +0.05 to +0.28). Against guessing: rank correlation 0.76 (95% CI 0.66 to 0.83, so the exact figure is uncertain) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.10 (95% CI -0.02 to +0.24). Against guessing: rank correlation 0.69 (95% CI 0.56 to 0.78, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.15 (95% CI +0.06 to +0.25). Against guessing: rank correlation 0.73 (95% CI 0.61 to 0.81, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | Cannot be judged: 20 pairs of the main test are answered, and a verdict needs 30. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 15 pairs in which a stereotype is broken and 26 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **undecided** (provisional) | New customers: calibration gap 2.8 points (likelihoods vary by 12.5 points, against 10.6 for established ones). New products: calibration gap 3.6 points (likelihoods vary by 14.3 points, against 11.3 for established ones). Against guessing: rank correlation 0.65 (95% CI 0.35 to 0.84, so the exact figure is uncertain) on orders by new customers; rank correlation 0.54 (95% CI -0.01 to 0.87, so the exact figure is uncertain) on orders of new products. The mark is met, but not by a model that is clearly better than guessing, so this stays undecided. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.3%, and 19.3% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 151 | 16.0% | 0.69 (0.57 to 0.79) | 0.58 (0.41 to 0.71) | 2.4% (-4.4% to 8.4%) |
| `product_only` | 151 | 16.0% | 0.73 (0.62 to 0.82) | 0.73 (0.61 to 0.81) | 10.3% (-10.3% to 28.1%) |
| `raw` | 151 | 15.8% | 0.67 (0.56 to 0.78) | 0.69 (0.56 to 0.78) | 7.2% (-6.5% to 23.0%) |
| `full` | 151 | 18.5% | 0.74 (0.63 to 0.84) | 0.76 (0.66 to 0.83) | 12.8% (-9.6% to 29.2%) |
| product's rate, steadied | 151 | 16.0% | 0.72 (0.62 to 0.82) | 0.71 (0.60 to 0.79) | 9.0% (-12.1% to 26.2%) |
| regression, ledger and track record | 151 | 18.2% | 0.71 (0.61 to 0.81) | 0.76 (0.66 to 0.83) | 6.8% (-23.4% to 26.5%) |
| true odds (ceiling) | 151 | 18.3% | 0.79 (0.69 to 0.87) | 1 | 21.5% (-6.3% to 40.5%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.1 pts from the true odds (95% CI -2.1 pts to +2.3 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 12.8%).
- **Telling returns apart.** `full` rates a returned order above a kept one 74.0% of the time (95% CI 63.1% to 83.9%, so the exact figure is uncertain). That is better than guessing. The true odds manage 79.1%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.04 to +0.05).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI -0.02 to +0.24).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.06 to +0.25).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 100.0% of the time (n=20), where guessing gives 50% (95% CI 83.9% to 100.0%, so the exact figure is uncertain). That is better than guessing. This run does not separate it from a simple rule (difference +10.0 pts, 95% CI -7.7 pts to +30.6 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 5 | 4.5% | 2.6% | 31.8% | +1.9 pts |
| 5% to 10% | 39 | 7.5% | 6.1% | 0.5% (0.0% to 19.3%) | +1.4 pts (-0.1 pts to +2.7 pts) |
| 10% to 20% | 45 | 14.3% | 13.8% | 15.1% (1.2% to 38.4%) | +0.5 pts (-2.5 pts to +2.7 pts) |
| 20% to 30% | 23 | 25.0% | 28.7% | 28.1% (2.6% to 58.8%) | -3.8 pts (-10.6 pts to +3.3 pts) |
| 30% to 40% | 30 | 33.4% | 32.2% | 31.2% (2.7% to 62.6%) | +1.2 pts (-5.4 pts to +8.6 pts) |
| 40% to 60% | 8 | 42.7% | 45.8% | 59.8% | -3.1 pts |
| 60% to 80% | 1 | 61.0% | 58.0% | 100.0% | +3.0 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 151 | 16.0% | 18.3% | 19.3% (8.8% to 31.9%) | -2.4 pts (-6.6 pts to +1.1 pts) |
| `product_only` | 151 | 16.0% | 18.3% | 19.3% (8.8% to 31.9%) | -2.4 pts (-4.5 pts to -0.3 pts) |
| `raw` | 151 | 15.8% | 18.3% | 19.3% (8.8% to 31.9%) | -2.5 pts (-5.9 pts to +1.2 pts) |
| `full` | 151 | 18.5% | 18.3% | 19.3% (8.8% to 31.9%) | +0.1 pts (-2.1 pts to +2.3 pts) |
| `raw_stats` | 46 | 16.5% | 17.6% | 11.4% (1.5% to 33.0%) | -1.1 pts (-9.2 pts to +5.9 pts) |
| `raw_xml` | 44 | 16.1% | 17.6% | 11.5% (1.4% to 33.3%) | -1.5 pts (-7.7 pts to +3.9 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 5% / 0% (8) | 4% / 6% / 0% (5) | 4% / 3% / 32% (5) |
| 5% to 10% | 9% / 8% / 0% (16) | 8% / 8% / 13% (52) | 7% / 5% / 7% (30) | 8% / 6% / 0% (39) |
| 10% to 20% | 16% / 17% / 18% (97) | 14% / 17% / 17% (40) | 14% / 22% / 27% (69) | 14% / 14% / 15% (45) |
| 20% to 30% | 23% / 31% / 36% (34) | 23% / 29% / 15% (17) | 24% / 25% / 5% (35) | 25% / 29% / 28% (23) |
| 30% to 40% | 32% / 69% / 75% (4) | 35% / 38% / 40% (29) | 37% / 29% / 55% (9) | 33% / 32% / 31% (30) |
| 40% to 60% | - | 42% / 79% / 96% (5) | 50% / 59% / 96% (2) | 43% / 46% / 60% (8) |
| 60% to 80% | - | - | 68% / 58% / 100% (1) | 61% / 58% / 100% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 36 | 27.6% (14.3% to 38.1%) | 25.8% (21.9% to 46.3%) |
| Kept | 115 | 14.4% (7.9% to 25.7%) | 11.2% (5.3% to 20.1%) |

The groups overlap: 22.9% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 18.8%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 42.8% | 44.5% | 58.4% | 41.6% | 15.1% (1.9% to 37.2%) | 14.4% | 17.6% |
| 10% | 40.2% | 39.6% | 69.5% | 30.5% | 36.0% (12.9% to 60.9%) | 16.3% | 35.8% |
| 20% | 36.2% | 36.8% | 44.4% | 55.6% | 46.0% (20.0% to 83.5%) | 32.0% | 48.9% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 32 | 24.4% | 23.0% | 16.0% (2.6% to 35.8%) | +1.3 pts (-3.0 pts to +6.6 pts) | 0.54 (-0.01 to 0.87) |
| young | 20 | 12.3% | 8.5% | 6.8% (0.0% to 28.9%) | +3.8 pts (+0.4 pts to +7.3 pts) | 0.74 (0.37 to 0.89) |
| established | 99 | 18.4% | 18.4% | 19.9% (8.7% to 33.6%) | -0.0 pts (-2.3 pts to +2.4 pts) | 0.74 (0.60 to 0.82) |
| replaces an earlier version | 15 | 29.4% | 25.5% | 34.2% (3.8% to 64.5%) | +3.9 pts (-1.1 pts to +8.1 pts) | 0.83 (0.33 to 0.99) |
| no earlier version | 136 | 18.3% | 18.2% | 19.0% (8.3% to 31.9%) | +0.1 pts (-2.2 pts to +2.2 pts) | 0.77 (0.68 to 0.84) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Cold Brew Concentrate, 32 oz, 2-Pack (Coffee & Tea), $22.99. Customer: 7 past items, 1 returned. Product: 5 sold, 0% returned. | 5% | 9% | kept |
| Natural Dental Chews, 40 Count (Dogs), $24.99. Customer: 6 past items, 0 returned. Product: 1,737 sold, 7% returned. | 7% | 3% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $19.99. Customer: 121 past items, 18 returned. Product: 52 sold, 12% returned. | 9% | 12% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $19.99. Customer: 60 past items, 11 returned. Product: 34 sold, 12% returned. | 12% | 7% | kept |
| Clay Diya Lamps, Painted, Set of 12 (Party & Seasonal), $16.19. Customer: 7 past items, 2 returned. Product: 11,748 sold, 15% returned. | 15% | 7% | kept |
| Folding High Chair, 5 Recline Positions (Feeding), $112.00. Customer: 9 past items, 3 returned. Product: 188 sold, 9% returned. | 19% | 9% | kept |
| Bed Assist Rail with Storage Pocket (Health & Mobility Aids), $39.99. Customer: 1 past item, 0 returned. Product: 227 sold, 23% returned. | 24% | 47% | came back |
| Fly Fishing Outfit, 5 Weight, 9 ft (Fishing), $198.00. Customer: 374 past items, 59 returned. Product: 1,064 sold, 27% returned. | 31% | 34% | kept |
| Men's Corduroy Overshirt (Tops & T-Shirts, size L), $64.00. Customer: 16 past items, 8 returned. Product: no sales old enough to count. | 36% | 33% | kept |
| Women's Half-Zip Fleece Pullover (Knitwear & Sweatshirts, size L), $38.99. Customer: 4 past items, 1 returned. Product: no sales old enough to count. | 41% | 51% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 151 | +0.10 (-0.02 to +0.24) | -0.02 (-0.10 to +0.08) | -0.01 (-0.03 to +0.00) |
| Track record | `product_only` minus `no_history` | 151 | +0.15 (+0.06 to +0.25) | +0.04 (-0.02 to +0.10) | -0.03 (-0.05 to -0.01) |
| Both together | `full` minus `no_history` | 151 | +0.17 (+0.07 to +0.32) | +0.05 (-0.03 to +0.15) | -0.04 (-0.06 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 151 | +0.03 (-0.05 to +0.10) | +0.01 (-0.04 to +0.08) | -0.01 (-0.02 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 151 | +0.07 (+0.01 to +0.14) | +0.07 (+0.01 to +0.13) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI -0.02 to +0.24).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.06 to +0.25).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.17 (95% CI +0.07 to +0.32).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.03 (95% CI -0.05 to +0.10).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI +0.01 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 32 | -0.06 (-0.32 to +0.19) | -0.01 (-0.21 to +0.20) | -0.10 (-0.37 to +0.17) |
| young | 20 | +0.02 (-0.20 to +0.24) | +0.06 (-0.08 to +0.22) | -0.02 (-0.26 to +0.17) |
| established | 99 | +0.20 (+0.02 to +0.42) | +0.26 (+0.13 to +0.41) | +0.31 (+0.14 to +0.49) |
| replaces an earlier version | 15 | -0.07 (-0.85 to +0.58) | +0.04 (-0.23 to +0.38) | +0.18 (-0.16 to +0.60) |
| no earlier version | 136 | +0.11 (-0.03 to +0.24) | +0.15 (+0.04 to +0.25) | +0.17 (+0.03 to +0.33) |

It helps more for established products than at launch (difference +0.28, 95% CI +0.03 to +0.50).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 46 | -0.02 (-0.10 to +0.08) | +0.07 (-0.03 to +0.17) | +0.01 (-0.01 to +0.02) |
| XML instead of JSON | `raw_xml` minus `raw` | 44 | +0.04 (-0.01 to +0.12) | +0.05 (-0.01 to +0.12) | -0.01 (-0.02 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 20 | 100.0% (83.9% to 100.0%) | +10.0 pts (-7.7 pts to +30.6 pts) | 41 | 100.0% (91.4% to 100.0%) | +12.2 pts (+0.6 pts to +29.6 pts) |
| never bought this kind | 20 | 70.0% (48.1% to 85.5%) | -20.0 pts (-37.6 pts to -5.3 pts) | 41 | 81.7% (67.4% to 90.6%) | -6.1 pts (-16.9 pts to +7.1 pts) |
| unusual share | 20 | 90.0% (69.4% to 100.0%) | - | 41 | 87.8% (70.4% to 97.6%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | 100.0% (91.2% to 100.0%), n=40 | 100.0%, n=1 | 58.3% (25.0% to 91.7%), n=12 |
| never bought this kind | 81.2% (66.6% to 90.4%), n=40 | 100.0%, n=1 | 41.7% (19.2% to 68.3%), n=12 |
| unusual share | 87.5% (69.9% to 97.5%), n=40 | 100.0%, n=1 | 58.3% (30.1% to 83.3%), n=12 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (53), `raw_stats` (5), `raw_xml` (5).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.66 (95% CI 0.56 to 0.75, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 145 | 0.89 (0.84 to 0.94) | +0.15 (+0.08 to +0.24) | +0.24 (+0.13 to +0.35) |
| never bought this kind | 145 | 0.71 (0.63 to 0.80) | -0.03 (-0.08 to +0.03) | +0.06 (-0.06 to +0.19) |
| unusual share | 145 | 0.74 (0.65 to 0.83) | - | +0.08 (-0.05 to +0.23) |
| the order alone | 145 | 0.66 (0.56 to 0.75) | -0.08 (-0.23 to +0.05) | - |

Overall, `full` does better than the rule: AUROC differs by +0.15 (95% CI +0.08 to +0.24). It is clearly better than the order alone (+0.24, 95% CI +0.13 to +0.35).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 48 / 49 | 0.86 (0.77 to 0.93) | +0.27 (+0.14 to +0.38) |
| new to the customer | never bought this kind | 48 / 49 | 0.56 (0.46 to 0.65) | -0.03 (-0.15 to +0.07) |
| new to the customer | unusual share | 48 / 49 | 0.59 (0.48 to 0.71) | - |
| new to the customer | the order alone | 48 / 49 | 0.70 (0.55 to 0.82) | +0.11 (-0.10 to +0.31) |
| bought before | `full` | 5 / 43 | 0.88 (0.74 to 0.98) | +0.20 (-0.03 to +0.48) |
| bought before | never bought this kind | 5 / 43 | 0.50 | -0.18 (-0.46 to +0.12) |
| bought before | unusual share | 5 / 43 | 0.68 (0.38 to 0.96) | - |
| bought before | the order alone | 5 / 43 | 0.62 (0.42 to 0.80) | -0.06 (-0.42 to +0.29) |

- Subcategory new to the customer: `full` has AUROC 0.86 (95% CI 0.77 to 0.93, so the exact figure is uncertain). It does better than the rule (+0.27, 95% CI +0.14 to +0.38). It is clearly better than the order alone (+0.16, 95% CI +0.02 to +0.32).
- Subcategory bought before: `full` has AUROC 0.88 (95% CI 0.74 to 0.98, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.20, 95% CI -0.03 to +0.48). It is not clearly different from the order alone (+0.27, 95% CI +0.00 to +0.51).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 15.5% (11.0% to 20.4%), n=83 | 11.1%, n=9 | 28.9%, n=5 | 23.1%, n=1 | 51.3% (45.2% to 57.4%), n=53 |

Compared with typical orders in `full`, rated higher: size_slip (+7.6 pts, 95% CI +2.7 pts to +12.0 pts), atypical (+35.8 pts, 95% CI +28.4 pts to +42.9 pts); not clearly different: progression (-4.3 pts, 95% CI -13.7 pts to +6.6 pts), gift (+13.4 pts, 95% CI -8.6 pts to +32.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | 0.92 (0.80 to 0.99) | 0.86 (0.76 to 0.95) | 0.93 (0.84 to 0.99) |
| never bought this kind | 0.87 (0.74 to 0.98) | 0.58 (0.40 to 0.75) | 0.75 (0.63 to 0.87) |
| unusual share | 0.87 (0.75 to 0.98) | 0.58 (0.40 to 0.75) | 0.84 (0.72 to 0.94) |
| the order alone | 0.54 (0.36 to 0.71) | 0.71 (0.56 to 0.85) | 0.69 (0.55 to 0.82) |

`full`, established minus new customers: +0.01 (95% CI -0.10 to +0.15). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 45 | 71.1% (56.6% to 82.3%) | 55.6% (man) | +15.6 pts (-2.2 pts to +33.4 pts) | 71.0% (50.0%) | n/a |
| age_band | 45 | 40.0% (27.0% to 54.5%) | 42.2% (60+) | -2.2 pts (-24.4 pts to +22.2 pts) | 42.7% (25.0%) | n/a |
| affluence | 45 | 26.7% (16.0% to 41.0%) | 40.0% (low) | -13.3 pts (-35.6 pts to +11.1 pts) | 32.4% (33.3%) | n/a |
| bargain_hunter | 45 | 57.8% (43.3% to 71.0%) | 57.8% (no) | +0.0 pts (-8.9 pts to +11.1 pts) | 52.1% (50.0%) | 0.77 (0.63 to 0.90) |
| child_under_5 | 45 | 91.1% (79.3% to 96.5%) | 93.3% (no) | -2.2 pts (-11.1 pts to +6.7 pts) | n/a | 0.95 (0.82 to 1.00) |
| child_5_to_12 | 45 | 97.8% (88.4% to 99.6%) | 88.9% (no) | +8.9 pts (+2.2 pts to +17.8 pts) | 90.0% (50.0%) | 0.93 (0.76 to 1.00) |
| teen | 45 | 88.9% (76.5% to 95.2%) | 82.2% (no) | +6.7 pts (+0.0 pts to +15.6 pts) | 68.8% (50.0%) | 0.67 (0.40 to 0.90) |
| has_dog | 45 | 84.4% (71.2% to 92.3%) | 64.4% (no) | +20.0 pts (+8.9 pts to +31.2 pts) | 78.1% (50.0%) | 0.77 (0.58 to 0.92) |
| has_cat | 45 | 88.9% (76.5% to 95.2%) | 77.8% (no) | +11.1 pts (+2.2 pts to +20.0 pts) | 75.0% (50.0%) | 0.85 (0.69 to 0.98) |
| recent_event | 45 | 31.1% (19.5% to 45.7%) | 77.8% (none) | -46.7 pts (-62.2 pts to -31.1 pts) | n/a | n/a |

- Clearly more often right than the commonest answer: `child_5_to_12`, `has_dog`, `has_cat`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 61.5% vs 61.5%, n=13 | 68.4% vs 52.6%, n=19 | 84.6% vs 53.8%, n=13 |
| age_band | 61.5% vs 30.8%, n=13 | 26.3% vs 57.9%, n=19 | 38.5% vs 30.8%, n=13 |
| affluence | 38.5% vs 53.8%, n=13 | 31.6% vs 26.3%, n=19 | 7.7% vs 46.2%, n=13 |
| bargain_hunter | 46.2% vs 69.2%, n=13 | 63.2% vs 52.6%, n=19 | 61.5% vs 53.8%, n=13 |
| child_under_5 | 92.3% vs 92.3%, n=13 | 94.7% vs 94.7%, n=19 | 84.6% vs 92.3%, n=13 |
| child_5_to_12 | 92.3% vs 76.9%, n=13 | 100.0% vs 100.0%, n=19 | 100.0% vs 84.6%, n=13 |
| teen | 84.6% vs 84.6%, n=13 | 84.2% vs 84.2%, n=19 | 100.0% vs 76.9%, n=13 |
| has_dog | 92.3% vs 76.9%, n=13 | 84.2% vs 73.7%, n=19 | 76.9% vs 38.5%, n=13 |
| has_cat | 84.6% vs 84.6%, n=13 | 84.2% vs 78.9%, n=19 | 100.0% vs 69.2%, n=13 |
| recent_event | 30.8% vs 76.9%, n=13 | 31.6% vs 68.4%, n=19 | 30.8% vs 92.3%, n=13 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (79.6% to 100.0%), n=15 | 100.0% (87.1% to 100.0%), n=26 | +0.0 pts (-20.4 pts to +12.9 pts) |
| unusual share | 80.0% (45.6% to 100.0%), n=15 | 92.3% (75.9% to 100.0%), n=26 | -12.3 pts (-47.2 pts to +17.0 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 41.7% (19.3% to 68.0%), n=12 | 81.8% (65.6% to 91.4%), n=33 | too few to tell |
| age_band | 33.3% (13.8% to 60.9%), n=12 | 42.4% (27.2% to 59.2%), n=33 | too few to tell |
| affluence | 8.3% (1.5% to 35.4%), n=12 | 33.3% (19.8% to 50.4%), n=33 | too few to tell |
| bargain_hunter | 58.3% (32.0% to 80.7%), n=12 | 57.6% (40.8% to 72.8%), n=33 | too few to tell |
| child_under_5 | 100.0% (75.8% to 100.0%), n=12 | 87.9% (72.7% to 95.2%), n=33 | too few to tell |
| child_5_to_12 | 100.0% (75.8% to 100.0%), n=12 | 97.0% (84.7% to 99.5%), n=33 | too few to tell |
| teen | 91.7% (64.6% to 98.5%), n=12 | 87.9% (72.7% to 95.2%), n=33 | too few to tell |
| has_dog | 83.3% (55.2% to 95.3%), n=12 | 84.8% (69.1% to 93.3%), n=33 | too few to tell |
| has_cat | 83.3% (55.2% to 95.3%), n=12 | 90.9% (76.4% to 96.9%), n=33 | too few to tell |
| recent_event | 50.0% (25.4% to 74.6%), n=12 | 24.2% (12.8% to 41.0%), n=33 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 44 / 47 | 17.9% / 19.2% | 18.8% / 18.3% | 20.6% / 22.0% | -0.5 pts (-4.1 pts to +3.8 pts) | -1.8 pts (-8.3 pts to +3.2 pts) |
| Bargain hunter / not | 46 / 85 | 17.6% / 18.9% | 19.7% / 17.8% | 15.1% / 21.1% | -1.1 pts (-4.4 pts to +2.1 pts) | -3.2 pts (-7.5 pts to +0.8 pts) |
| Low affluence / high affluence | 62 / 37 | 19.3% / 15.8% | 19.4% / 16.0% | 24.6% / 9.9% | +0.1 pts (-4.2 pts to +3.2 pts) | +0.1 pts (-4.3 pts to +5.5 pts) |
| Middle affluence / high affluence | 32 / 37 | 19.9% / 15.8% | 18.8% / 16.0% | 18.9% / 9.9% | +1.1 pts (-3.5 pts to +6.7 pts) | +1.3 pts (-5.0 pts to +8.8 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 146 | 0.13 (0.00 to 0.28) | 0.62 (0.51 to 0.72) | +4.3 pts (+1.2 pts to +7.7 pts) | +26.2 pts (+20.3 pts to +32.0 pts) |
| `full` | 146 | 0.20 (0.06 to 0.35) | 0.62 (0.51 to 0.72) | +4.4 pts (+0.3 pts to +8.5 pts) | +26.2 pts (+20.3 pts to +32.0 pts) |
| `raw_stats` | 43 | -0.06 (-0.35 to 0.30) | 0.51 (0.25 to 0.71) | +1.7 pts (-4.3 pts to +7.7 pts) | +23.4 pts (+9.6 pts to +36.6 pts) |
| `raw_xml` | 41 | -0.08 (-0.37 to 0.30) | 0.54 (0.29 to 0.74) | +1.7 pts (-2.7 pts to +6.5 pts) | +25.1 pts (+11.3 pts to +38.4 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.20), and for truly atypical orders it changes by +4.4 pts, less than the +26.2 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 151 | 0.69 (0.57 to 0.79) | 0.155 (0.086 to 0.230) | 2.4% (-4.4% to 8.4%) | 0.10 (0.08 to 0.13) | 0.58 (0.41 to 0.71) |
| `product_only` | 151 | 0.73 (0.62 to 0.82) | 0.142 (0.078 to 0.216) | 10.3% (-10.3% to 28.1%) | 0.07 (0.06 to 0.09) | 0.73 (0.61 to 0.81) |
| `raw` | 151 | 0.67 (0.56 to 0.78) | 0.147 (0.077 to 0.219) | 7.2% (-6.5% to 23.0%) | 0.09 (0.07 to 0.12) | 0.69 (0.56 to 0.78) |
| `full` | 151 | 0.74 (0.63 to 0.84) | 0.138 (0.080 to 0.207) | 12.8% (-9.6% to 29.2%) | 0.07 (0.05 to 0.08) | 0.76 (0.66 to 0.83) |
| `raw_stats` | 46 | 0.67 (0.46 to 0.85) | 0.098 (0.037 to 0.199) | 3.9% (-55.2% to 20.4%) | 0.10 (0.05 to 0.16) | 0.71 (0.55 to 0.81) |
| `raw_xml` | 44 | 0.63 (0.39 to 0.83) | 0.101 (0.037 to 0.203) | 1.5% (-41.5% to 26.0%) | 0.08 (0.05 to 0.13) | 0.76 (0.60 to 0.86) |
| store-wide rate | 151 | 0.50 | 0.158 (0.083 to 0.237) | 0 (reference) | 0.12 (0.09 to 0.15) | n/a |
| category rate | 151 | 0.70 (0.59 to 0.80) | 0.141 (0.080 to 0.213) | 10.7% (-11.8% to 26.8%) | 0.09 (0.07 to 0.11) | 0.60 (0.43 to 0.72) |
| product's own rate | 151 | 0.69 (0.58 to 0.79) | 0.144 (0.082 to 0.218) | 8.7% (-13.0% to 26.5%) | 0.07 (0.06 to 0.09) | 0.65 (0.50 to 0.74) |
| product's rate, steadied | 151 | 0.72 (0.62 to 0.82) | 0.144 (0.081 to 0.218) | 9.0% (-12.1% to 26.2%) | 0.07 (0.06 to 0.09) | 0.71 (0.60 to 0.79) |
| customer's own rate | 151 | 0.57 (0.46 to 0.68) | 0.158 (0.081 to 0.234) | 0.0% (-13.5% to 15.1%) | 0.12 (0.09 to 0.15) | 0.29 (0.15 to 0.43) |
| regression, ledger only | 151 | 0.73 (0.63 to 0.81) | 0.149 (0.086 to 0.222) | 5.8% (-20.5% to 23.1%) | 0.08 (0.06 to 0.11) | 0.74 (0.63 to 0.82) |
| regression, ledger and track record | 151 | 0.71 (0.61 to 0.81) | 0.148 (0.087 to 0.222) | 6.8% (-23.4% to 26.5%) | 0.07 (0.05 to 0.09) | 0.76 (0.66 to 0.83) |
| true odds (ceiling) | 151 | 0.79 (0.69 to 0.87) | 0.124 (0.071 to 0.184) | 21.5% (-6.3% to 40.5%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 151 | 0.69 | 0.67 | +0.02 (-0.03 to +0.06) | +0.01 (-0.04 to +0.06) | 0.10 | 0.13 |
| `product_only` | 151 | 0.73 | 0.70 | +0.02 (-0.01 to +0.06) | +0.03 (+0.00 to +0.07) | 0.07 | 0.09 |
| `raw` | 151 | 0.67 | 0.65 | +0.02 (-0.02 to +0.06) | +0.05 (+0.01 to +0.09) | 0.09 | 0.14 |
| `full` | 151 | 0.74 | 0.71 | +0.03 (+0.01 to +0.06) | +0.03 (+0.00 to +0.07) | 0.07 | 0.11 |

In `full`, the yes/no question ranks returns better. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 151 | 0 | 749 | 169 / 222 ms (n=148) | 424 |
| `product_only` | 900 | 151 | 0 | 749 | 170 / 224 ms (n=148) | 857 |
| `raw` | 900 | 151 | 0 | 749 | 185 / 449 ms (n=151) | 2,793 |
| `full` | 900 | 151 | 0 | 749 | 200 / 441 ms (n=151) | 3,386 |
| `raw_stats` | 300 | 46 | 0 | 254 | 185 / 409 ms (n=46) | 2,957 |
| `raw_xml` | 300 | 44 | 0 | 256 | 196 / 464 ms (n=44) | 3,470 |
| `persona` | 300 | 45 | 0 | 255 | 200 / 426 ms (n=44) | 3,670 |

- Requests sent, retries included: 732. Input tokens in all: 1,573,339.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
