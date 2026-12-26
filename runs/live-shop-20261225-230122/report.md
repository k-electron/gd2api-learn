# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,091 of 4,500 requests are answered, the last one at 2026-12-26 00:10 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 217.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.5 pts, 95% CI -1.5 pts to +2.5 pts). Against guessing: rank correlation 0.76 (95% CI 0.68 to 0.82) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.04 to +0.04), +0.23 against the category rate (95% CI +0.10 to +0.42). Against guessing: rank correlation 0.76 (95% CI 0.68 to 0.82) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.08 (95% CI -0.02 to +0.18). Against guessing: rank correlation 0.65 (95% CI 0.55 to 0.74, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.16 (95% CI +0.07 to +0.25). Against guessing: rank correlation 0.73 (95% CI 0.64 to 0.80, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | Cannot be judged: 25 pairs of the main test are answered, and a verdict needs 30. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 19 pairs in which a stereotype is broken and 35 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 2.0 points (likelihoods vary by 12.9 points, against 10.3 for established ones). New products: calibration gap 2.4 points (likelihoods vary by 13.3 points, against 11.4 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.51 to 0.84, so the exact figure is uncertain) on orders by new customers; rank correlation 0.60 (95% CI 0.21 to 0.84, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.5%, and 21.6% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 217 | 16.9% | 0.67 (0.58 to 0.77) | 0.57 (0.44 to 0.69) | 2.9% (-3.2% to 8.1%) |
| `product_only` | 217 | 16.4% | 0.74 (0.66 to 0.82) | 0.73 (0.64 to 0.80) | 12.5% (-1.4% to 24.7%) |
| `raw` | 217 | 16.2% | 0.65 (0.56 to 0.73) | 0.65 (0.55 to 0.74) | 5.1% (-3.7% to 13.9%) |
| `full` | 217 | 19.0% | 0.74 (0.66 to 0.82) | 0.76 (0.68 to 0.82) | 14.9% (-0.3% to 25.5%) |
| product's rate, steadied | 217 | 16.5% | 0.74 (0.66 to 0.82) | 0.72 (0.64 to 0.79) | 12.0% (-2.5% to 24.5%) |
| regression, ledger and track record | 217 | 18.4% | 0.73 (0.64 to 0.81) | 0.76 (0.69 to 0.81) | 10.9% (-6.6% to 23.4%) |
| true odds (ceiling) | 217 | 18.5% | 0.79 (0.72 to 0.86) | 1 | 23.4% (6.7% to 36.9%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.5 pts from the true odds (95% CI -1.5 pts to +2.5 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 14.9%).
- **Telling returns apart.** `full` rates a returned order above a kept one 74.2% of the time (95% CI 66.1% to 81.6%, so the exact figure is uncertain). That is better than guessing. The true odds manage 79.3%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.04 to +0.04).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI -0.02 to +0.18).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.07 to +0.25).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.0% of the time (n=25), where guessing gives 50% (95% CI 80.5% to 100.0%, so the exact figure is uncertain). That is better than guessing. This run does not separate it from a simple rule (difference +8.0 pts, 95% CI -5.0 pts to +24.4 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 6 | 4.5% | 2.9% | 30.6% | +1.6 pts |
| 5% to 10% | 54 | 7.8% | 6.8% | 5.0% (0.1% to 21.4%) | +1.0 pts (-0.6 pts to +2.4 pts) |
| 10% to 20% | 63 | 14.5% | 12.5% | 12.1% (1.2% to 28.1%) | +2.0 pts (-0.3 pts to +4.3 pts) |
| 20% to 30% | 36 | 25.1% | 27.9% | 38.3% (14.3% to 66.6%) | -2.9 pts (-7.7 pts to +2.0 pts) |
| 30% to 40% | 41 | 34.4% | 34.0% | 37.5% (13.9% to 64.2%) | +0.3 pts (-5.5 pts to +6.4 pts) |
| 40% to 60% | 15 | 42.7% | 44.8% | 55.5% (12.9% to 97.5%) | -2.1 pts (-22.4 pts to +17.3 pts) |
| 60% to 80% | 2 | 61.2% | 48.6% | 14.6% | +12.6 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 217 | 16.9% | 18.5% | 21.6% (12.9% to 31.5%) | -1.6 pts (-5.0 pts to +1.5 pts) |
| `product_only` | 217 | 16.4% | 18.5% | 21.6% (12.9% to 31.5%) | -2.1 pts (-3.9 pts to -0.2 pts) |
| `raw` | 217 | 16.2% | 18.5% | 21.6% (12.9% to 31.5%) | -2.3 pts (-5.5 pts to +0.5 pts) |
| `full` | 217 | 19.0% | 18.5% | 21.6% (12.9% to 31.5%) | +0.5 pts (-1.5 pts to +2.5 pts) |
| `raw_stats` | 72 | 17.6% | 17.8% | 15.9% (4.7% to 32.4%) | -0.2 pts (-5.7 pts to +4.3 pts) |
| `raw_xml` | 72 | 16.6% | 17.8% | 15.9% (4.7% to 32.4%) | -1.2 pts (-5.6 pts to +2.7 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 6% / 0% (9) | 4% / 8% / 0% (6) | 4% / 3% / 31% (6) |
| 5% to 10% | 8% / 7% / 12% (21) | 8% / 8% / 12% (73) | 8% / 6% / 12% (39) | 8% / 7% / 5% (54) |
| 10% to 20% | 16% / 17% / 21% (132) | 14% / 16% / 20% (56) | 15% / 19% / 24% (102) | 15% / 13% / 12% (63) |
| 20% to 30% | 23% / 28% / 30% (59) | 24% / 29% / 20% (31) | 23% / 26% / 21% (51) | 25% / 28% / 38% (36) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 36% / 44% (41) | 36% / 33% / 40% (15) | 34% / 34% / 38% (41) |
| 40% to 60% | - | 43% / 71% / 99% (7) | 51% / 58% / 91% (3) | 43% / 45% / 56% (15) |
| 60% to 80% | - | - | 68% / 58% / 100% (1) | 61% / 49% / 15% (2) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 56 | 27.6% (16.3% to 38.1%) | 27.2% (22.4% to 40.9%) |
| Kept | 161 | 14.4% (8.6% to 23.5%) | 11.0% (5.5% to 18.8%) |

The groups overlap: 21.8% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 18.0%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.4% | 49.5% | 64.5% | 35.5% | 14.9% (5.0% to 26.8%) | 9.0% | 16.6% |
| 10% | 41.2% | 38.9% | 57.8% | 42.2% | 26.7% (12.3% to 45.5%) | 15.0% | 28.6% |
| 20% | 37.4% | 38.6% | 47.2% | 52.8% | 43.6% (23.2% to 66.5%) | 35.1% | 44.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 42 | 24.8% | 24.5% | 22.6% (10.2% to 40.2%) | +0.3 pts (-4.0 pts to +4.6 pts) | 0.60 (0.21 to 0.84) |
| young | 23 | 13.3% | 10.3% | 16.0% (0.0% to 39.9%) | +3.0 pts (-0.2 pts to +6.1 pts) | 0.77 (0.46 to 0.90) |
| established | 152 | 18.9% | 18.4% | 21.7% (13.1% to 32.3%) | +0.5 pts (-1.6 pts to +2.5 pts) | 0.74 (0.65 to 0.80) |
| replaces an earlier version | 31 | 23.5% | 21.0% | 17.0% (2.8% to 59.3%) | +2.5 pts (-2.3 pts to +5.9 pts) | 0.79 (0.58 to 0.88) |
| no earlier version | 186 | 18.7% | 18.3% | 21.9% (13.3% to 32.2%) | +0.4 pts (-1.7 pts to +2.4 pts) | 0.76 (0.69 to 0.82) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Laundry Detergent Sheets, 120 Loads (Household Supplies), $19.99. Customer: 340 past items, 35 returned. Product: 35 sold, 6% returned. | 5% | 5% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $15.99. Customer: 7 past items, 0 returned. Product: 52 sold, 12% returned. | 8% | 7% | kept |
| Longwear Matte Foundation, 1 oz (Makeup), $26.00. Customer: 1 past item, 0 returned. Product: 3,503 sold, 7% returned. | 10% | 17% | kept |
| Banneton Proofing Basket and Lame Set (Bakeware), $25.99. Customer: 16 past items, 1 returned. Product: 15,250 sold, 12% returned. | 13% | 19% | kept |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 16 past items, 1 returned. Product: 11,257 sold, 13% returned. | 15% | 11% | kept |
| Kids' Insulated Snow Boots (Kids' Shoes, size 37), $44.99. Customer: 111 past items, 15 returned. Product: 24 sold, 29% returned. | 19% | 58% | kept |
| True Wireless Earbuds, 3rd Gen, Charging Case, 40 h (Audio), $44.99. Customer: 46 past items, 5 returned. Product: no sales old enough to count. | 25% | 10% | kept |
| Fly Fishing Outfit, 5 Weight, 9 ft (Fishing), $198.00. Customer: 374 past items, 59 returned. Product: 1,064 sold, 27% returned. | 31% | 34% | kept |
| Women's Half-Zip Fleece Pullover (Knitwear & Sweatshirts, size M), $38.99. Customer: 1 past item, 0 returned. Product: no sales old enough to count. | 37% | 43% | kept |
| Women's Ballet Flats, Cushioned Insole, Square Toe (Shoes, size 39), $34.99. Customer: 3 past items, 1 returned. Product: no sales old enough to count. | 43% | 50% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 217 | +0.08 (-0.02 to +0.18) | -0.03 (-0.09 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 217 | +0.16 (+0.07 to +0.25) | +0.07 (+0.01 to +0.13) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 217 | +0.19 (+0.08 to +0.29) | +0.07 (+0.01 to +0.13) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 217 | +0.03 (-0.02 to +0.09) | +0.00 (-0.04 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 217 | +0.11 (+0.03 to +0.18) | +0.09 (+0.04 to +0.15) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI -0.02 to +0.18).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.16 (95% CI +0.07 to +0.25).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.08 to +0.29).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.03 (95% CI -0.02 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.03 to +0.18).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 42 | +0.04 (-0.18 to +0.34) | -0.07 (-0.26 to +0.12) | +0.02 (-0.28 to +0.40) |
| young | 23 | -0.07 (-0.46 to +0.20) | +0.09 (-0.05 to +0.31) | +0.04 (-0.23 to +0.29) |
| established | 152 | +0.16 (+0.03 to +0.28) | +0.27 (+0.13 to +0.42) | +0.30 (+0.17 to +0.45) |
| replaces an earlier version | 31 | +0.10 (-0.27 to +0.50) | +0.12 (-0.21 to +0.43) | +0.38 (+0.07 to +0.69) |
| no earlier version | 186 | +0.09 (-0.01 to +0.21) | +0.17 (+0.07 to +0.27) | +0.18 (+0.08 to +0.32) |

It helps more for established products than at launch (difference +0.34, 95% CI +0.12 to +0.58).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 72 | +0.00 (-0.08 to +0.08) | +0.06 (+0.00 to +0.13) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 72 | +0.01 (-0.04 to +0.07) | +0.04 (+0.00 to +0.09) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 25 | 92.0% (67.3% to 100.0%) | +4.0 pts (-19.2 pts to +20.9 pts) | 54 | 96.3% (82.0% to 100.0%) | +7.4 pts (-6.8 pts to +20.8 pts) |
| `full` | 25 | 96.0% (80.5% to 100.0%) | +8.0 pts (-5.0 pts to +24.4 pts) | 54 | 98.1% (90.2% to 100.0%) | +9.3 pts (+1.2 pts to +22.5 pts) |
| never bought this kind | 25 | 68.0% (47.4% to 83.4%) | -20.0 pts (-35.8 pts to -7.5 pts) | 54 | 82.4% (69.4% to 90.6%) | -6.5 pts (-16.2 pts to +3.5 pts) |
| unusual share | 25 | 88.0% (70.0% to 100.0%) | - | 54 | 88.9% (75.1% to 96.3%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.1% (89.7% to 100.0%), n=52 | 50.0%, n=2 | 57.1% (35.8% to 76.2%), n=21 |
| `full` | 98.1% (89.7% to 100.0%), n=52 | 100.0%, n=2 | 57.1% (33.3% to 76.9%), n=21 |
| never bought this kind | 82.7% (70.2% to 90.7%), n=52 | 75.0%, n=2 | 33.3% (16.9% to 55.1%), n=21 |
| unusual share | 88.5% (74.2% to 98.1%), n=52 | 100.0%, n=2 | 45.2% (26.2% to 65.6%), n=21 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (9), `raw_xml` (9).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.63 (95% CI 0.55 to 0.71, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 204 | 0.86 (0.81 to 0.91) | +0.12 (+0.06 to +0.19) | +0.23 (+0.14 to +0.32) |
| `full` | 204 | 0.86 (0.80 to 0.91) | +0.11 (+0.05 to +0.18) | +0.23 (+0.13 to +0.32) |
| never bought this kind | 204 | 0.70 (0.62 to 0.77) | -0.05 (-0.09 to +0.00) | +0.06 (-0.04 to +0.18) |
| unusual share | 204 | 0.74 (0.66 to 0.82) | - | +0.11 (+0.00 to +0.22) |
| the order alone | 204 | 0.63 (0.55 to 0.71) | -0.11 (-0.22 to +0.00) | - |

Overall, `full` does better than the rule: AUROC differs by +0.11 (95% CI +0.05 to +0.18). It is clearly better than the order alone (+0.23, 95% CI +0.13 to +0.32).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 67 / 69 | 0.80 (0.72 to 0.88) | +0.19 (+0.09 to +0.29) |
| new to the customer | `full` | 67 / 69 | 0.81 (0.73 to 0.89) | +0.20 (+0.10 to +0.31) |
| new to the customer | never bought this kind | 67 / 69 | 0.54 (0.45 to 0.63) | -0.07 (-0.16 to +0.02) |
| new to the customer | unusual share | 67 / 69 | 0.61 (0.51 to 0.70) | - |
| new to the customer | the order alone | 67 / 69 | 0.66 (0.55 to 0.76) | +0.05 (-0.11 to +0.22) |
| bought before | `raw` | 8 / 60 | 0.88 (0.78 to 0.96) | +0.14 (-0.06 to +0.36) |
| bought before | `full` | 8 / 60 | 0.86 (0.73 to 0.95) | +0.11 (-0.11 to +0.33) |
| bought before | never bought this kind | 8 / 60 | 0.50 | -0.25 (-0.44 to -0.01) |
| bought before | unusual share | 8 / 60 | 0.75 (0.51 to 0.94) | - |
| bought before | the order alone | 8 / 60 | 0.58 (0.40 to 0.75) | -0.17 (-0.45 to +0.13) |

- Subcategory new to the customer: `full` has AUROC 0.81 (95% CI 0.73 to 0.89, so the exact figure is uncertain). It does better than the rule (+0.20, 95% CI +0.10 to +0.31). It is clearly better than the order alone (+0.15, 95% CI +0.05 to +0.27).
- Subcategory bought before: `full` has AUROC 0.86 (95% CI 0.73 to 0.95, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.11, 95% CI -0.11 to +0.33). It is clearly better than the order alone (+0.28, 95% CI +0.04 to +0.49).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.8% (15.1% to 24.6%), n=119 | 17.4% (7.0% to 32.8%), n=10 | 27.7% (16.9% to 40.5%), n=11 | 14.1%, n=2 | 54.7% (49.2% to 59.6%), n=75 |
| `full` | 19.1% (14.3% to 24.2%), n=119 | 13.6% (5.7% to 24.5%), n=10 | 26.1% (16.9% to 37.0%), n=11 | 19.3%, n=2 | 52.5% (47.2% to 57.4%), n=75 |

Compared with typical orders in `full`, rated higher: atypical (+33.4 pts, 95% CI +26.6 pts to +40.4 pts); not clearly different: progression (-5.5 pts, 95% CI -15.3 pts to +5.8 pts), gift (+7.1 pts, 95% CI -4.8 pts to +19.0 pts), size_slip (+0.2 pts, 95% CI -7.4 pts to +8.0 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.71 to 0.97) | 0.88 (0.80 to 0.95) | 0.88 (0.79 to 0.96) |
| `full` | 0.86 (0.73 to 0.96) | 0.86 (0.78 to 0.94) | 0.89 (0.79 to 0.96) |
| never bought this kind | 0.78 (0.65 to 0.89) | 0.66 (0.51 to 0.79) | 0.70 (0.57 to 0.83) |
| unusual share | 0.80 (0.68 to 0.91) | 0.66 (0.50 to 0.79) | 0.80 (0.67 to 0.93) |
| the order alone | 0.58 (0.45 to 0.71) | 0.67 (0.51 to 0.79) | 0.65 (0.52 to 0.77) |

`full`, established minus new customers: +0.02 (95% CI -0.10 to +0.18). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 72 | 72.2% (61.0% to 81.2%) | 48.6% (man) | +23.6 pts (+8.3 pts to +38.9 pts) | 74.3% (50.0%) | n/a |
| age_band | 72 | 37.5% (27.2% to 49.0%) | 40.3% (60+) | -2.8 pts (-22.2 pts to +15.3 pts) | 42.6% (25.0%) | n/a |
| affluence | 72 | 26.4% (17.6% to 37.6%) | 44.4% (low) | -18.1 pts (-36.1 pts to +1.4 pts) | 32.8% (33.3%) | n/a |
| bargain_hunter | 72 | 56.9% (45.4% to 67.7%) | 54.2% (no) | +2.8 pts (-6.9 pts to +13.9 pts) | 54.4% (50.0%) | 0.72 (0.60 to 0.84) |
| child_under_5 | 72 | 94.4% (86.6% to 97.8%) | 91.7% (no) | +2.8 pts (-4.2 pts to +9.7 pts) | 89.4% (50.0%) | 0.97 (0.90 to 1.00) |
| child_5_to_12 | 72 | 94.4% (86.6% to 97.8%) | 84.7% (no) | +9.7 pts (+2.8 pts to +18.1 pts) | 85.5% (50.0%) | 0.94 (0.85 to 1.00) |
| teen | 72 | 90.3% (81.3% to 95.2%) | 84.7% (no) | +5.6 pts (+1.4 pts to +11.1 pts) | 68.2% (50.0%) | 0.73 (0.52 to 0.90) |
| has_dog | 72 | 81.9% (71.5% to 89.1%) | 62.5% (no) | +19.4 pts (+9.7 pts to +29.2 pts) | 76.7% (50.0%) | 0.76 (0.63 to 0.88) |
| has_cat | 72 | 83.3% (73.1% to 90.2%) | 75.0% (no) | +8.3 pts (+1.4 pts to +16.7 pts) | 68.5% (50.0%) | 0.73 (0.56 to 0.87) |
| recent_event | 72 | 30.6% (21.1% to 42.0%) | 76.4% (none) | -45.8 pts (-59.7 pts to -33.3 pts) | 27.3% (50.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_5_to_12`, `teen`, `has_dog`, `has_cat`. Clearly less often: `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 58.3%, n=24 | 73.1% vs 46.2%, n=26 | 77.3% vs 40.9%, n=22 |
| age_band | 41.7% vs 29.2%, n=24 | 30.8% vs 57.7%, n=26 | 40.9% vs 31.8%, n=22 |
| affluence | 37.5% vs 50.0%, n=24 | 23.1% vs 38.5%, n=26 | 18.2% vs 45.5%, n=22 |
| bargain_hunter | 45.8% vs 66.7%, n=24 | 69.2% vs 53.8%, n=26 | 54.5% vs 40.9%, n=22 |
| child_under_5 | 95.8% vs 91.7%, n=24 | 96.2% vs 96.2%, n=26 | 90.9% vs 86.4%, n=22 |
| child_5_to_12 | 91.7% vs 83.3%, n=24 | 96.2% vs 100.0%, n=26 | 95.5% vs 68.2%, n=22 |
| teen | 91.7% vs 91.7%, n=24 | 88.5% vs 88.5%, n=26 | 90.9% vs 72.7%, n=22 |
| has_dog | 79.2% vs 75.0%, n=24 | 84.6% vs 76.9%, n=26 | 81.8% vs 31.8%, n=22 |
| has_cat | 83.3% vs 83.3%, n=24 | 80.8% vs 76.9%, n=26 | 86.4% vs 63.6%, n=22 |
| recent_event | 25.0% vs 66.7%, n=24 | 34.6% vs 73.1%, n=26 | 31.8% vs 90.9%, n=22 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (83.2% to 100.0%), n=19 | 97.1% (85.5% to 100.0%), n=35 | +2.9 pts (-14.1 pts to +14.5 pts) |
| unusual share | 84.2% (52.7% to 100.0%), n=19 | 91.4% (77.6% to 100.0%), n=35 | -7.2 pts (-39.2 pts to +17.1 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 41.2% (21.6% to 64.0%), n=17 | 81.8% (69.7% to 89.8%), n=55 | too few to tell |
| age_band | 35.3% (17.3% to 58.7%), n=17 | 38.2% (26.5% to 51.4%), n=55 | too few to tell |
| affluence | 5.9% (1.0% to 27.0%), n=17 | 32.7% (21.8% to 45.9%), n=55 | too few to tell |
| bargain_hunter | 52.9% (31.0% to 73.8%), n=17 | 58.2% (45.0% to 70.3%), n=55 | too few to tell |
| child_under_5 | 100.0% (81.6% to 100.0%), n=17 | 92.7% (82.7% to 97.1%), n=55 | too few to tell |
| child_5_to_12 | 100.0% (81.6% to 100.0%), n=17 | 92.7% (82.7% to 97.1%), n=55 | too few to tell |
| teen | 88.2% (65.7% to 96.7%), n=17 | 90.9% (80.4% to 96.1%), n=55 | too few to tell |
| has_dog | 88.2% (65.7% to 96.7%), n=17 | 80.0% (67.6% to 88.4%), n=55 | too few to tell |
| has_cat | 82.4% (59.0% to 93.8%), n=17 | 83.6% (71.7% to 91.1%), n=55 | too few to tell |
| recent_event | 52.9% (31.0% to 73.8%), n=17 | 23.6% (14.4% to 36.3%), n=55 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 58 / 64 | 18.3% / 20.2% | 17.8% / 20.5% | 18.4% / 28.2% | -1.3 pts (-4.2 pts to +1.7 pts) | +0.8 pts (-3.7 pts to +5.0 pts) |
| Bargain hunter / not | 59 / 114 | 20.8% / 18.0% | 21.8% / 16.7% | 22.8% / 21.0% | +0.1 pts (-2.6 pts to +3.1 pts) | -2.2 pts (-6.3 pts to +2.0 pts) |
| Low affluence / high affluence | 77 / 46 | 19.7% / 15.1% | 20.0% / 15.0% | 23.2% / 19.1% | +1.0 pts (-2.0 pts to +3.6 pts) | -0.3 pts (-4.2 pts to +4.0 pts) |
| Middle affluence / high affluence | 50 / 46 | 20.9% / 15.1% | 18.7% / 15.0% | 20.9% / 19.1% | +2.0 pts (-1.7 pts to +5.6 pts) | +2.2 pts (-2.8 pts to +7.7 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 206 | 0.18 (0.06 to 0.33) | 0.56 (0.46 to 0.65) | +4.0 pts (+1.5 pts to +6.8 pts) | +24.1 pts (+18.8 pts to +29.1 pts) |
| `full` | 206 | 0.21 (0.08 to 0.34) | 0.56 (0.46 to 0.65) | +3.4 pts (-0.4 pts to +7.0 pts) | +24.1 pts (+18.8 pts to +29.1 pts) |
| `raw_stats` | 68 | 0.23 (-0.04 to 0.51) | 0.51 (0.30 to 0.69) | +4.6 pts (-0.6 pts to +9.7 pts) | +24.5 pts (+12.9 pts to +36.8 pts) |
| `raw_xml` | 68 | 0.12 (-0.18 to 0.41) | 0.51 (0.30 to 0.69) | +3.5 pts (-0.4 pts to +7.4 pts) | +24.5 pts (+12.9 pts to +36.8 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.21), and for truly atypical orders it changes by +3.4 pts, less than the +24.1 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 217 | 0.67 (0.58 to 0.77) | 0.170 (0.113 to 0.223) | 2.9% (-3.2% to 8.1%) | 0.10 (0.09 to 0.12) | 0.57 (0.44 to 0.69) |
| `product_only` | 217 | 0.74 (0.66 to 0.82) | 0.153 (0.097 to 0.208) | 12.5% (-1.4% to 24.7%) | 0.07 (0.06 to 0.09) | 0.73 (0.64 to 0.80) |
| `raw` | 217 | 0.65 (0.56 to 0.73) | 0.166 (0.107 to 0.224) | 5.1% (-3.7% to 13.9%) | 0.10 (0.08 to 0.12) | 0.65 (0.55 to 0.74) |
| `full` | 217 | 0.74 (0.66 to 0.82) | 0.149 (0.099 to 0.200) | 14.9% (-0.3% to 25.5%) | 0.07 (0.06 to 0.08) | 0.76 (0.68 to 0.82) |
| `raw_stats` | 72 | 0.68 (0.52 to 0.82) | 0.133 (0.062 to 0.217) | 0.2% (-31.8% to 16.4%) | 0.10 (0.07 to 0.13) | 0.69 (0.55 to 0.79) |
| `raw_xml` | 72 | 0.66 (0.49 to 0.81) | 0.132 (0.057 to 0.225) | 1.0% (-17.8% to 14.0%) | 0.09 (0.07 to 0.13) | 0.71 (0.56 to 0.81) |
| store-wide rate | 217 | 0.50 | 0.175 (0.113 to 0.233) | 0 (reference) | 0.12 (0.09 to 0.14) | n/a |
| category rate | 217 | 0.69 (0.60 to 0.77) | 0.155 (0.102 to 0.206) | 11.5% (-3.7% to 23.9%) | 0.09 (0.08 to 0.11) | 0.53 (0.33 to 0.67) |
| product's own rate | 217 | 0.71 (0.62 to 0.79) | 0.155 (0.100 to 0.212) | 11.3% (-2.5% to 23.2%) | 0.07 (0.06 to 0.09) | 0.61 (0.43 to 0.73) |
| product's rate, steadied | 217 | 0.74 (0.66 to 0.82) | 0.154 (0.098 to 0.209) | 12.0% (-2.5% to 24.5%) | 0.07 (0.06 to 0.09) | 0.72 (0.64 to 0.79) |
| customer's own rate | 217 | 0.55 (0.46 to 0.63) | 0.173 (0.111 to 0.235) | 1.1% (-7.9% to 10.4%) | 0.12 (0.09 to 0.14) | 0.26 (0.13 to 0.37) |
| regression, ledger only | 217 | 0.72 (0.63 to 0.79) | 0.160 (0.106 to 0.214) | 8.5% (-7.4% to 20.3%) | 0.09 (0.07 to 0.11) | 0.71 (0.61 to 0.77) |
| regression, ledger and track record | 217 | 0.73 (0.64 to 0.81) | 0.156 (0.102 to 0.209) | 10.9% (-6.6% to 23.4%) | 0.07 (0.06 to 0.09) | 0.76 (0.69 to 0.81) |
| true odds (ceiling) | 217 | 0.79 (0.72 to 0.86) | 0.134 (0.086 to 0.180) | 23.4% (6.7% to 36.9%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 217 | 0.67 | 0.65 | +0.02 (-0.01 to +0.05) | +0.04 (-0.01 to +0.09) | 0.10 | 0.13 |
| `product_only` | 217 | 0.74 | 0.73 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.09 |
| `raw` | 217 | 0.65 | 0.63 | +0.02 (-0.01 to +0.06) | +0.05 (+0.01 to +0.10) | 0.10 | 0.14 |
| `full` | 217 | 0.74 | 0.71 | +0.03 (+0.01 to +0.05) | +0.03 (+0.01 to +0.06) | 0.07 | 0.11 |

In `full`, the yes/no question ranks returns better. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 220 | 0 | 680 | 168 / 234 ms (n=216) | 424 |
| `product_only` | 900 | 220 | 0 | 680 | 168 / 248 ms (n=216) | 869 |
| `raw` | 900 | 218 | 0 | 682 | 185 / 446 ms (n=218) | 2,657 |
| `full` | 900 | 217 | 0 | 683 | 203 / 427 ms (n=217) | 3,235 |
| `raw_stats` | 300 | 72 | 0 | 228 | 187 / 439 ms (n=72) | 2,736 |
| `raw_xml` | 300 | 72 | 0 | 228 | 197 / 464 ms (n=72) | 3,465 |
| `persona` | 300 | 72 | 0 | 228 | 199 / 440 ms (n=71) | 3,553 |

- Requests sent, retries included: 1079. Input tokens in all: 2,250,543.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
