# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,367 of 4,500 requests are answered, the last one at 2026-12-26 00:39 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 271.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.6 points; not steadily too high or too low (on average +0.5 pts, 95% CI -1.2 pts to +2.2 pts). Against guessing: rank correlation 0.75 (95% CI 0.68 to 0.80) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.03 to +0.04), +0.23 against the category rate (95% CI +0.12 to +0.37). Against guessing: rank correlation 0.75 (95% CI 0.68 to 0.80) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.08 (95% CI +0.00 to +0.17). Against guessing: rank correlation 0.64 (95% CI 0.54 to 0.72, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.13 (95% CI +0.05 to +0.22). Against guessing: rank correlation 0.69 (95% CI 0.61 to 0.76, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** (provisional) | `full` gets 97.0% of 33 pairs right, +6.1 pts against the rule (95% CI -4.2 pts to +19.5 pts). On all 67 hinted pairs: 98.5%, +7.5 pts (95% CI +0.0 pts to +18.7 pts). Against guessing: 97.0% of pairs right (95% CI 84.7% to 100.0%, so the exact figure is uncertain) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **undecided** (provisional) | Cannot be judged: 25 pairs in which a stereotype is broken and 42 others are answered, and a verdict needs 30 of each. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 2.0 points (likelihoods vary by 12.9 points, against 10.6 for established ones). New products: calibration gap 1.9 points (likelihoods vary by 13.0 points, against 11.4 for established ones). Against guessing: rank correlation 0.72 (95% CI 0.51 to 0.84, so the exact figure is uncertain) on orders by new customers; rank correlation 0.56 (95% CI 0.25 to 0.79, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 18.1%, and 20.6% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 271 | 16.5% | 0.67 (0.60 to 0.74) | 0.56 (0.45 to 0.65) | 3.1% (-2.8% to 7.9%) |
| `product_only` | 271 | 16.1% | 0.72 (0.64 to 0.78) | 0.69 (0.61 to 0.76) | 12.1% (-1.1% to 23.8%) |
| `raw` | 271 | 16.1% | 0.65 (0.57 to 0.72) | 0.64 (0.54 to 0.72) | 5.7% (-2.5% to 14.3%) |
| `full` | 271 | 18.6% | 0.73 (0.65 to 0.79) | 0.75 (0.68 to 0.80) | 15.3% (2.5% to 26.0%) |
| product's rate, steadied | 271 | 16.1% | 0.72 (0.64 to 0.78) | 0.68 (0.60 to 0.75) | 11.7% (-1.7% to 23.5%) |
| regression, ledger and track record | 271 | 18.1% | 0.71 (0.63 to 0.78) | 0.74 (0.68 to 0.80) | 11.7% (-4.6% to 24.4%) |
| true odds (ceiling) | 271 | 18.1% | 0.81 (0.75 to 0.87) | 1 | 24.0% (9.5% to 36.6%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.5 pts from the true odds (95% CI -1.2 pts to +2.2 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.3%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.6% of the time (95% CI 64.9% to 79.3%). That is better than guessing. The true odds manage 81.0%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.03 to +0.04).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.00 to +0.17).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.05 to +0.22).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.0% of the time (n=33), where guessing gives 50% (95% CI 84.7% to 100.0%, so the exact figure is uncertain). That is better than guessing. This run does not separate it from a simple rule (difference +6.1 pts, 95% CI -4.2 pts to +19.5 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 9 | 4.5% | 3.0% | 27.8% | +1.5 pts |
| 5% to 10% | 61 | 7.7% | 6.3% | 4.4% (0.1% to 19.2%) | +1.3 pts (-0.1 pts to +2.6 pts) |
| 10% to 20% | 79 | 14.4% | 12.4% | 11.8% (2.9% to 26.4%) | +1.9 pts (-0.1 pts to +3.9 pts) |
| 20% to 30% | 47 | 25.1% | 28.2% | 36.2% (14.8% to 59.5%) | -3.1 pts (-7.5 pts to +1.4 pts) |
| 30% to 40% | 52 | 34.4% | 34.6% | 37.8% (16.3% to 61.3%) | -0.2 pts (-5.6 pts to +6.1 pts) |
| 40% to 60% | 20 | 42.9% | 44.4% | 54.8% (14.9% to 93.4%) | -1.5 pts (-19.8 pts to +17.7 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is not clearly off at 5% to 10%, 10% to 20%, 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 271 | 16.5% | 18.1% | 20.6% (12.5% to 29.7%) | -1.7 pts (-5.0 pts to +1.0 pts) |
| `product_only` | 271 | 16.1% | 18.1% | 20.6% (12.5% to 29.7%) | -2.0 pts (-3.8 pts to -0.3 pts) |
| `raw` | 271 | 16.1% | 18.1% | 20.6% (12.5% to 29.7%) | -2.1 pts (-5.1 pts to +0.7 pts) |
| `full` | 271 | 18.6% | 18.1% | 20.6% (12.5% to 29.7%) | +0.5 pts (-1.2 pts to +2.2 pts) |
| `raw_stats` | 96 | 16.8% | 16.6% | 15.2% (6.0% to 29.8%) | +0.2 pts (-4.0 pts to +3.9 pts) |
| `raw_xml` | 94 | 16.0% | 16.5% | 15.3% (5.9% to 29.9%) | -0.5 pts (-4.4 pts to +2.8 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 6% / 0% (10) | 4% / 8% / 0% (7) | 4% / 3% / 28% (9) |
| 5% to 10% | 8% / 7% / 7% (34) | 8% / 8% / 10% (91) | 8% / 6% / 11% (50) | 8% / 6% / 4% (61) |
| 10% to 20% | 16% / 17% / 21% (156) | 14% / 16% / 21% (66) | 15% / 18% / 22% (123) | 14% / 12% / 12% (79) |
| 20% to 30% | 23% / 28% / 30% (76) | 24% / 29% / 21% (42) | 24% / 27% / 23% (64) | 25% / 28% / 36% (47) |
| 30% to 40% | 31% / 48% / 26% (5) | 35% / 36% / 42% (55) | 35% / 30% / 36% (17) | 34% / 35% / 38% (52) |
| 40% to 60% | - | 43% / 71% / 99% (7) | 51% / 57% / 87% (8) | 43% / 44% / 55% (20) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 70 | 27.6% (16.3% to 38.1%) | 27.2% (22.4% to 40.9%) |
| Kept | 201 | 14.4% (8.5% to 22.3%) | 10.6% (5.3% to 18.5%) |

The groups overlap: 20.2% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 17.2%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.6% | 47.6% | 60.6% | 39.4% | 14.7% (5.8% to 26.8%) | 10.8% | 18.2% |
| 10% | 41.2% | 39.9% | 60.8% | 39.2% | 29.5% (14.7% to 45.3%) | 16.9% | 30.1% |
| 20% | 37.3% | 37.9% | 45.1% | 54.9% | 43.9% (25.7% to 64.9%) | 35.8% | 48.0% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 61 | 23.5% | 23.3% | 20.5% (9.5% to 35.2%) | +0.2 pts (-3.3 pts to +3.6 pts) | 0.56 (0.25 to 0.79) |
| young | 26 | 13.8% | 10.9% | 14.4% (0.6% to 36.0%) | +2.9 pts (-0.2 pts to +5.8 pts) | 0.82 (0.62 to 0.93) |
| established | 184 | 18.5% | 18.0% | 20.7% (12.6% to 30.5%) | +0.5 pts (-1.5 pts to +2.5 pts) | 0.75 (0.67 to 0.81) |
| replaces an earlier version | 45 | 22.0% | 19.8% | 15.0% (2.7% to 52.7%) | +2.2 pts (-1.6 pts to +5.1 pts) | 0.72 (0.51 to 0.85) |
| no earlier version | 226 | 18.4% | 18.0% | 21.0% (12.6% to 30.5%) | +0.4 pts (-1.7 pts to +2.2 pts) | 0.76 (0.68 to 0.82) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Laundry Detergent Sheets, 120 Loads (Household Supplies), $19.99. Customer: 340 past items, 35 returned. Product: 35 sold, 6% returned. | 5% | 5% | kept |
| Hammer, Pliers and Screwdriver Starter Kit, 39 Pieces (Tools & Hardware), $15.99. Customer: 7 past items, 0 returned. Product: 52 sold, 12% returned. | 8% | 7% | kept |
| Interactive Ball Track Toy (Cats), $9.99. Customer: 12 past items, 2 returned. Product: 24,232 sold, 8% returned. | 10% | 17% | kept |
| 3D Wooden Mechanical Clock Kit (Games & Puzzles, as a gift), $46.00. Customer: 10 past items, 1 returned. Product: 7,229 sold, 9% returned. | 12% | 6% | kept |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 6 past items, 1 returned. Product: 11,067 sold, 13% returned. | 16% | 47% | kept |
| Lightweight Duffel Bag, 40 L (Bags & Luggage), $17.99. Customer: 46 past items, 5 returned. Product: 377 sold, 26% returned. | 20% | 14% | kept |
| GPS Multisport Watch 3, Heart Rate, 20 Day Battery (Wearables), $259.00. Customer: 21 past items, 2 returned. Product: 4 sold, 25% returned. | 25% | 46% | came back |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 18 past items, 7 returned. Product: 6,798 sold, 9% returned. | 31% | 18% | kept |
| Men's Corduroy Overshirt (Tops & T-Shirts, size S), $64.00. Customer: 19 past items, 3 returned. Product: no sales old enough to count. | 37% | 55% | came back |
| High-Visibility Safety Vest, Class 2 (Work & Safety Clothing, size XS), $13.49. Customer: 6 past items, 3 returned. Product: 32,177 sold, 34% returned. | 44% | 60% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 271 | +0.08 (+0.00 to +0.17) | -0.03 (-0.09 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 271 | +0.13 (+0.05 to +0.22) | +0.05 (+0.00 to +0.09) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 271 | +0.19 (+0.10 to +0.29) | +0.05 (+0.00 to +0.11) | -0.03 (-0.05 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 271 | +0.06 (+0.01 to +0.11) | +0.01 (-0.03 to +0.05) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 271 | +0.11 (+0.05 to +0.17) | +0.08 (+0.03 to +0.12) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI +0.00 to +0.17).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.13 (95% CI +0.05 to +0.22).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.19 (95% CI +0.10 to +0.29).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.01 to +0.11).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.05 to +0.17).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 61 | -0.02 (-0.20 to +0.21) | -0.08 (-0.23 to +0.07) | +0.00 (-0.18 to +0.23) |
| young | 26 | +0.05 (-0.27 to +0.42) | +0.06 (-0.12 to +0.30) | +0.14 (-0.10 to +0.51) |
| established | 184 | +0.14 (+0.04 to +0.26) | +0.23 (+0.12 to +0.34) | +0.28 (+0.17 to +0.41) |
| replaces an earlier version | 45 | +0.21 (-0.05 to +0.50) | +0.07 (-0.13 to +0.27) | +0.34 (+0.11 to +0.59) |
| no earlier version | 226 | +0.07 (-0.02 to +0.18) | +0.15 (+0.06 to +0.25) | +0.18 (+0.09 to +0.29) |

It helps more for established products than at launch (difference +0.31, 95% CI +0.15 to +0.48).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 96 | +0.02 (-0.04 to +0.07) | +0.03 (-0.02 to +0.08) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 94 | +0.00 (-0.04 to +0.04) | +0.02 (-0.01 to +0.06) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 33 | 90.9% (72.3% to 100.0%) | +0.0 pts (-18.0 pts to +14.4 pts) | 67 | 95.5% (84.5% to 100.0%) | +4.5 pts (-6.8 pts to +16.0 pts) |
| `full` | 33 | 97.0% (84.7% to 100.0%) | +6.1 pts (-4.2 pts to +19.5 pts) | 67 | 98.5% (92.0% to 100.0%) | +7.5 pts (+0.0 pts to +18.7 pts) |
| never bought this kind | 33 | 71.2% (54.2% to 83.8%) | -19.7 pts (-33.3 pts to -8.8 pts) | 67 | 83.6% (72.9% to 90.6%) | -7.5 pts (-15.7 pts to +1.3 pts) |
| unusual share | 33 | 90.9% (76.3% to 100.0%) | - | 67 | 91.0% (79.4% to 98.5%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.4% (91.4% to 100.0%), n=63 | 50.0%, n=4 | 54.5% (34.0% to 77.3%), n=22 |
| `full` | 98.4% (91.4% to 100.0%), n=63 | 100.0%, n=4 | 54.5% (31.8% to 77.3%), n=22 |
| never bought this kind | 84.1% (73.2% to 91.3%), n=63 | 75.0%, n=4 | 31.8% (16.1% to 53.1%), n=22 |
| unusual share | 90.5% (78.2% to 98.4%), n=63 | 100.0%, n=4 | 43.2% (25.0% to 63.6%), n=22 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (14), `raw_xml` (14).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.57 to 0.71). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 243 | 0.87 (0.82 to 0.91) | +0.11 (+0.05 to +0.17) | +0.23 (+0.14 to +0.31) |
| `full` | 243 | 0.87 (0.82 to 0.91) | +0.10 (+0.04 to +0.17) | +0.22 (+0.13 to +0.31) |
| never bought this kind | 243 | 0.70 (0.63 to 0.76) | -0.07 (-0.11 to -0.02) | +0.05 (-0.05 to +0.15) |
| unusual share | 243 | 0.76 (0.69 to 0.83) | - | +0.12 (+0.01 to +0.23) |
| the order alone | 243 | 0.64 (0.57 to 0.71) | -0.12 (-0.23 to -0.01) | - |

Overall, `full` does better than the rule: AUROC differs by +0.10 (95% CI +0.04 to +0.17). It is clearly better than the order alone (+0.22, 95% CI +0.13 to +0.31).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 79 / 81 | 0.82 (0.74 to 0.88) | +0.19 (+0.10 to +0.28) |
| new to the customer | `full` | 79 / 81 | 0.82 (0.74 to 0.89) | +0.19 (+0.09 to +0.29) |
| new to the customer | never bought this kind | 79 / 81 | 0.55 (0.48 to 0.63) | -0.08 (-0.17 to +0.02) |
| new to the customer | unusual share | 79 / 81 | 0.63 (0.55 to 0.72) | - |
| new to the customer | the order alone | 79 / 81 | 0.67 (0.57 to 0.77) | +0.05 (-0.09 to +0.19) |
| bought before | `raw` | 11 / 72 | 0.89 (0.80 to 0.96) | +0.08 (-0.08 to +0.28) |
| bought before | `full` | 11 / 72 | 0.87 (0.77 to 0.95) | +0.06 (-0.11 to +0.27) |
| bought before | never bought this kind | 11 / 72 | 0.50 | -0.31 (-0.46 to -0.12) |
| bought before | unusual share | 11 / 72 | 0.81 (0.62 to 0.96) | - |
| bought before | the order alone | 11 / 72 | 0.63 (0.48 to 0.76) | -0.18 (-0.39 to +0.03) |

- Subcategory new to the customer: `full` has AUROC 0.82 (95% CI 0.74 to 0.89, so the exact figure is uncertain). It does better than the rule (+0.19, 95% CI +0.09 to +0.29). It is clearly better than the order alone (+0.15, 95% CI +0.03 to +0.26).
- Subcategory bought before: `full` has AUROC 0.87 (95% CI 0.77 to 0.95, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.06, 95% CI -0.11 to +0.27). It is clearly better than the order alone (+0.24, 95% CI +0.09 to +0.42).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 19.0% (14.7% to 24.0%), n=136 | 12.3% (5.6% to 21.8%), n=17 | 27.7% (17.9% to 37.0%), n=15 | 17.4% (11.0% to 26.7%), n=13 | 54.8% (49.5% to 59.6%), n=90 |
| `full` | 18.0% (13.7% to 22.8%), n=136 | 10.4% (5.4% to 16.8%), n=17 | 26.8% (18.3% to 36.3%), n=15 | 13.2% (8.0% to 20.2%), n=13 | 51.5% (46.6% to 56.0%), n=90 |

Compared with typical orders in `full`, rated higher: atypical (+33.5 pts, 95% CI +27.3 pts to +39.1 pts); not clearly different: progression (-7.6 pts, 95% CI -15.0 pts to +1.5 pts), gift (+8.8 pts, 95% CI -0.8 pts to +18.2 pts), size_slip (-4.8 pts, 95% CI -12.2 pts to +4.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.86 (0.73 to 0.96) | 0.91 (0.83 to 0.96) | 0.87 (0.79 to 0.95) |
| `full` | 0.87 (0.74 to 0.96) | 0.89 (0.81 to 0.95) | 0.88 (0.81 to 0.95) |
| never bought this kind | 0.78 (0.65 to 0.89) | 0.70 (0.57 to 0.81) | 0.68 (0.58 to 0.78) |
| unusual share | 0.80 (0.68 to 0.91) | 0.71 (0.57 to 0.82) | 0.81 (0.70 to 0.91) |
| the order alone | 0.59 (0.45 to 0.72) | 0.66 (0.52 to 0.78) | 0.67 (0.57 to 0.76) |

`full`, established minus new customers: +0.01 (95% CI -0.11 to +0.16). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 93 | 73.1% (63.3% to 81.1%) | 50.5% (woman) | +22.6 pts (+9.7 pts to +33.3 pts) | 74.5% (50.0%) | n/a |
| age_band | 93 | 36.6% (27.5% to 46.7%) | 38.7% (60+) | -2.2 pts (-17.2 pts to +14.0 pts) | 39.6% (25.0%) | n/a |
| affluence | 93 | 25.8% (18.0% to 35.5%) | 43.0% (low) | -17.2 pts (-32.3 pts to -2.2 pts) | 31.7% (33.3%) | n/a |
| bargain_hunter | 93 | 62.4% (52.2% to 71.5%) | 59.1% (no) | +3.2 pts (-4.3 pts to +11.8 pts) | 56.4% (50.0%) | 0.77 (0.67 to 0.86) |
| child_under_5 | 93 | 95.7% (89.5% to 98.3%) | 91.4% (no) | +4.3 pts (-2.2 pts to +10.8 pts) | 92.0% (50.0%) | 0.98 (0.93 to 1.00) |
| child_5_to_12 | 93 | 92.5% (85.3% to 96.3%) | 87.1% (no) | +5.4 pts (-2.2 pts to +12.9 pts) | 85.0% (50.0%) | 0.94 (0.86 to 1.00) |
| teen | 93 | 90.3% (82.6% to 94.8%) | 86.0% (no) | +4.3 pts (+0.0 pts to +9.7 pts) | 68.6% (50.0%) | 0.76 (0.58 to 0.91) |
| has_dog | 93 | 83.9% (75.1% to 90.0%) | 64.5% (no) | +19.4 pts (+9.7 pts to +29.0 pts) | 79.3% (50.0%) | 0.82 (0.72 to 0.91) |
| has_cat | 93 | 86.0% (77.5% to 91.6%) | 75.3% (no) | +10.8 pts (+3.2 pts to +18.3 pts) | 74.7% (50.0%) | 0.78 (0.65 to 0.90) |
| recent_event | 93 | 32.3% (23.6% to 42.3%) | 77.4% (none) | -45.2 pts (-55.9 pts to -34.4 pts) | 27.1% (50.0%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 41.7%, n=24 | 68.6% vs 48.6%, n=35 | 82.4% vs 58.8%, n=34 |
| age_band | 41.7% vs 29.2%, n=24 | 37.1% vs 51.4%, n=35 | 32.4% vs 32.4%, n=34 |
| affluence | 37.5% vs 50.0%, n=24 | 22.9% vs 37.1%, n=35 | 20.6% vs 44.1%, n=34 |
| bargain_hunter | 45.8% vs 66.7%, n=24 | 71.4% vs 57.1%, n=35 | 64.7% vs 55.9%, n=34 |
| child_under_5 | 95.8% vs 91.7%, n=24 | 97.1% vs 97.1%, n=35 | 94.1% vs 85.3%, n=34 |
| child_5_to_12 | 91.7% vs 83.3%, n=24 | 94.3% vs 97.1%, n=35 | 91.2% vs 79.4%, n=34 |
| teen | 91.7% vs 91.7%, n=24 | 91.4% vs 88.6%, n=35 | 88.2% vs 79.4%, n=34 |
| has_dog | 79.2% vs 75.0%, n=24 | 88.6% vs 74.3%, n=35 | 82.4% vs 47.1%, n=34 |
| has_cat | 83.3% vs 83.3%, n=24 | 85.7% vs 80.0%, n=35 | 88.2% vs 64.7%, n=34 |
| recent_event | 25.0% vs 66.7%, n=24 | 37.1% vs 71.4%, n=35 | 32.4% vs 91.2%, n=34 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (86.7% to 100.0%), n=25 | 97.6% (87.7% to 100.0%), n=42 | +2.4 pts (-11.1 pts to +12.3 pts) |
| unusual share | 88.0% (60.4% to 100.0%), n=25 | 92.9% (81.0% to 100.0%), n=42 | -4.9 pts (-32.8 pts to +13.8 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 45.0% (25.8% to 65.8%), n=20 | 80.8% (70.3% to 88.2%), n=73 | -35.8 pts (-60.7 pts to -10.3 pts) |
| age_band | 35.0% (18.1% to 56.7%), n=20 | 37.0% (26.8% to 48.5%), n=73 | -2.0 pts (-24.6 pts to +24.0 pts) |
| affluence | 10.0% (2.8% to 30.1%), n=20 | 30.1% (20.8% to 41.4%), n=73 | -20.1 pts (-36.5 pts to +2.0 pts) |
| bargain_hunter | 60.0% (38.7% to 78.1%), n=20 | 63.0% (51.5% to 73.2%), n=73 | -3.0 pts (-28.7 pts to +22.2 pts) |
| child_under_5 | 100.0% (83.9% to 100.0%), n=20 | 94.5% (86.7% to 97.8%), n=73 | +5.5 pts (-11.0 pts to +13.3 pts) |
| child_5_to_12 | 90.0% (69.9% to 97.2%), n=20 | 93.2% (84.9% to 97.0%), n=73 | -3.2 pts (-23.6 pts to +9.0 pts) |
| teen | 90.0% (69.9% to 97.2%), n=20 | 90.4% (81.5% to 95.3%), n=73 | -0.4 pts (-21.1 pts to +13.8 pts) |
| has_dog | 85.0% (64.0% to 94.8%), n=20 | 83.6% (73.4% to 90.3%), n=73 | +1.4 pts (-20.7 pts to +17.3 pts) |
| has_cat | 85.0% (64.0% to 94.8%), n=20 | 86.3% (76.6% to 92.4%), n=73 | -1.3 pts (-23.2 pts to +16.2 pts) |
| recent_event | 55.0% (34.2% to 74.2%), n=20 | 26.0% (17.3% to 37.1%), n=73 | +29.0 pts (+2.4 pts to +53.8 pts) |

- Pairs: too few to tell.
- Gender: worse where the stereotype is broken, as leaning on it would look (-35.8 pts, 95% CI -60.7 pts to -10.3 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 63 / 80 | 18.6% / 20.6% | 18.2% / 20.5% | 19.8% / 25.9% | -1.8 pts (-4.7 pts to +1.2 pts) | +0.2 pts (-4.3 pts to +3.9 pts) |
| Bargain hunter / not | 68 / 133 | 20.6% / 17.6% | 21.4% / 16.4% | 21.2% / 20.3% | +0.6 pts (-1.9 pts to +3.4 pts) | -2.1 pts (-6.0 pts to +1.7 pts) |
| Low affluence / high affluence | 94 / 51 | 19.0% / 14.8% | 19.0% / 14.6% | 21.7% / 18.7% | +1.0 pts (-1.6 pts to +3.6 pts) | -0.3 pts (-3.8 pts to +3.5 pts) |
| Middle affluence / high affluence | 56 / 51 | 21.2% / 14.8% | 19.5% / 14.6% | 20.2% / 18.7% | +2.6 pts (-0.7 pts to +6.0 pts) | +1.5 pts (-3.8 pts to +6.5 pts) |

No clear difference, which is not evidence that there is none. With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 256 | 0.12 (0.02 to 0.24) | 0.53 (0.44 to 0.62) | +2.1 pts (-0.3 pts to +4.7 pts) | +22.8 pts (+18.3 pts to +27.4 pts) |
| `full` | 256 | 0.15 (0.04 to 0.26) | 0.53 (0.44 to 0.62) | +1.5 pts (-1.5 pts to +4.8 pts) | +22.8 pts (+18.3 pts to +27.4 pts) |
| `raw_stats` | 91 | 0.17 (-0.04 to 0.40) | 0.41 (0.22 to 0.57) | +0.6 pts (-4.2 pts to +5.8 pts) | +18.8 pts (+9.0 pts to +29.5 pts) |
| `raw_xml` | 89 | 0.04 (-0.15 to 0.25) | 0.41 (0.22 to 0.59) | -0.6 pts (-4.9 pts to +3.6 pts) | +19.2 pts (+9.0 pts to +30.2 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.15), and for truly atypical orders it changes by +1.5 pts, less than the +22.8 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 271 | 0.67 (0.60 to 0.74) | 0.162 (0.110 to 0.222) | 3.1% (-2.8% to 7.9%) | 0.10 (0.09 to 0.12) | 0.56 (0.45 to 0.65) |
| `product_only` | 271 | 0.72 (0.64 to 0.78) | 0.147 (0.099 to 0.204) | 12.1% (-1.1% to 23.8%) | 0.07 (0.06 to 0.09) | 0.69 (0.61 to 0.76) |
| `raw` | 271 | 0.65 (0.57 to 0.72) | 0.158 (0.106 to 0.214) | 5.7% (-2.5% to 14.3%) | 0.09 (0.08 to 0.12) | 0.64 (0.54 to 0.72) |
| `full` | 271 | 0.73 (0.65 to 0.79) | 0.142 (0.100 to 0.193) | 15.3% (2.5% to 26.0%) | 0.07 (0.06 to 0.08) | 0.75 (0.68 to 0.80) |
| `raw_stats` | 96 | 0.71 (0.58 to 0.82) | 0.125 (0.065 to 0.202) | 3.1% (-17.4% to 18.1%) | 0.09 (0.06 to 0.12) | 0.72 (0.61 to 0.80) |
| `raw_xml` | 94 | 0.71 (0.58 to 0.82) | 0.125 (0.063 to 0.204) | 3.6% (-9.5% to 15.6%) | 0.09 (0.06 to 0.12) | 0.71 (0.58 to 0.80) |
| store-wide rate | 271 | 0.50 | 0.167 (0.109 to 0.231) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 271 | 0.66 (0.59 to 0.73) | 0.150 (0.104 to 0.205) | 10.4% (-5.2% to 21.4%) | 0.09 (0.08 to 0.11) | 0.52 (0.36 to 0.63) |
| product's own rate | 271 | 0.68 (0.60 to 0.76) | 0.149 (0.101 to 0.206) | 10.9% (-2.9% to 22.5%) | 0.08 (0.06 to 0.09) | 0.55 (0.40 to 0.67) |
| product's rate, steadied | 271 | 0.72 (0.64 to 0.78) | 0.148 (0.099 to 0.205) | 11.7% (-1.7% to 23.5%) | 0.07 (0.06 to 0.09) | 0.68 (0.60 to 0.75) |
| customer's own rate | 271 | 0.59 (0.50 to 0.67) | 0.164 (0.110 to 0.224) | 2.0% (-6.7% to 10.9%) | 0.12 (0.09 to 0.14) | 0.30 (0.18 to 0.41) |
| regression, ledger only | 271 | 0.70 (0.62 to 0.76) | 0.153 (0.106 to 0.206) | 8.9% (-7.3% to 20.5%) | 0.09 (0.07 to 0.11) | 0.70 (0.61 to 0.76) |
| regression, ledger and track record | 271 | 0.71 (0.63 to 0.78) | 0.148 (0.103 to 0.203) | 11.7% (-4.6% to 24.4%) | 0.07 (0.06 to 0.09) | 0.74 (0.68 to 0.80) |
| true odds (ceiling) | 271 | 0.81 (0.75 to 0.87) | 0.127 (0.086 to 0.177) | 24.0% (9.5% to 36.6%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 271 | 0.67 | 0.66 | +0.02 (-0.01 to +0.05) | +0.03 (+0.00 to +0.08) | 0.10 | 0.13 |
| `product_only` | 271 | 0.72 | 0.71 | +0.01 (-0.01 to +0.03) | +0.02 (+0.00 to +0.04) | 0.07 | 0.09 |
| `raw` | 271 | 0.65 | 0.64 | +0.00 (-0.03 to +0.04) | +0.03 (+0.00 to +0.08) | 0.09 | 0.14 |
| `full` | 271 | 0.73 | 0.71 | +0.02 (-0.01 to +0.04) | +0.02 (+0.00 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 271 | 0 | 629 | 169 / 246 ms (n=266) | 424 |
| `product_only` | 900 | 271 | 0 | 629 | 171 / 257 ms (n=266) | 869 |
| `raw` | 900 | 271 | 0 | 629 | 194 / 478 ms (n=270) | 2,981 |
| `full` | 900 | 271 | 0 | 629 | 215 / 499 ms (n=270) | 3,589 |
| `raw_stats` | 300 | 96 | 0 | 204 | 195 / 549 ms (n=95) | 3,173 |
| `raw_xml` | 300 | 94 | 0 | 206 | 208 / 495 ms (n=93) | 4,035 |
| `persona` | 300 | 93 | 0 | 207 | 214 / 556 ms (n=92) | 3,897 |

- Requests sent, retries included: 1352. Input tokens in all: 3,161,881.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
