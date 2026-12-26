# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 1,850 of 4,500 requests are answered, the last one at 2026-12-26 01:20 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 362.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.7 points; not steadily too high or too low (on average +0.9 pts, 95% CI -0.6 pts to +2.4 pts). Against guessing: rank correlation 0.76 (95% CI 0.71 to 0.80) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.01 against the regression (95% CI -0.02 to +0.04), +0.24 against the category rate (95% CI +0.14 to +0.36). Against guessing: rank correlation 0.76 (95% CI 0.71 to 0.80) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.03 to +0.19). Against guessing: rank correlation 0.66 (95% CI 0.59 to 0.72) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.14 (95% CI +0.07 to +0.20). Against guessing: rank correlation 0.69 (95% CI 0.62 to 0.74) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 97.5% of 40 pairs right, +12.5 pts against the rule (95% CI +2.1 pts to +26.1 pts). On all 86 hinted pairs: 98.8%, +9.3 pts (95% CI +3.2 pts to +18.6 pts). Against guessing: 97.5% of pairs right (95% CI 87.1% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 100.0% of pairs right where a stereotype is broken, and 98.1% elsewhere: +1.9 pts (95% CI -8.7 pts to +9.9 pts). The same difference for the rule: -7.6 pts. Against guessing: 100.0% of pairs right (95% CI 89.6% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.6 points (likelihoods vary by 12.7 points, against 10.8 for established ones). New products: calibration gap 1.9 points (likelihoods vary by 12.3 points, against 11.6 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.57 to 0.81, so the exact figure is uncertain) on orders by new customers; rank correlation 0.63 (95% CI 0.36 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.9%, and 17.8% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 362 | 16.5% | 0.67 (0.60 to 0.74) | 0.55 (0.46 to 0.63) | 3.3% (-2.0% to 7.9%) |
| `product_only` | 362 | 16.1% | 0.70 (0.64 to 0.76) | 0.69 (0.62 to 0.74) | 11.3% (-0.3% to 20.8%) |
| `raw` | 362 | 16.2% | 0.67 (0.60 to 0.74) | 0.66 (0.59 to 0.72) | 4.0% (-3.8% to 11.3%) |
| `full` | 362 | 18.8% | 0.72 (0.66 to 0.78) | 0.76 (0.71 to 0.80) | 12.7% (0.8% to 22.2%) |
| product's rate, steadied | 362 | 16.1% | 0.70 (0.64 to 0.76) | 0.68 (0.61 to 0.74) | 11.3% (-0.9% to 21.3%) |
| regression, ledger and track record | 362 | 17.9% | 0.71 (0.65 to 0.77) | 0.75 (0.70 to 0.79) | 10.2% (-3.6% to 21.2%) |
| true odds (ceiling) | 362 | 17.9% | 0.82 (0.77 to 0.87) | 1 | 25.3% (11.7% to 36.6%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +0.9 pts from the true odds (95% CI -0.6 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 12.7%).
- **Telling returns apart.** `full` rates a returned order above a kept one 72.3% of the time (95% CI 66.0% to 78.4%). That is better than guessing. The true odds manage 81.8%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.01 (95% CI -0.02 to +0.04).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.03 to +0.19).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.07 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 97.5% of the time (n=40), where guessing gives 50% (95% CI 87.1% to 100.0%). That is better than guessing. The model beats a simple rule (difference +12.5 pts, 95% CI +2.1 pts to +26.1 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 11 | 4.6% | 3.1% | 22.4% (0.0% to 66.8%) | +1.5 pts (-0.1 pts to +2.0 pts) |
| 5% to 10% | 81 | 7.6% | 6.1% | 3.2% (0.1% to 14.5%) | +1.6 pts (+0.4 pts to +2.6 pts) |
| 10% to 20% | 113 | 14.3% | 12.3% | 9.5% (2.4% to 21.2%) | +2.0 pts (+0.4 pts to +3.5 pts) |
| 20% to 30% | 61 | 24.9% | 27.5% | 38.2% (18.4% to 60.5%) | -2.7 pts (-7.0 pts to +1.2 pts) |
| 30% to 40% | 67 | 34.3% | 33.5% | 29.0% (10.8% to 49.6%) | +0.8 pts (-4.6 pts to +6.3 pts) |
| 40% to 60% | 26 | 43.2% | 41.9% | 46.5% (12.6% to 87.0%) | +1.3 pts (-16.2 pts to +15.9 pts) |
| 60% to 80% | 3 | 60.9% | 61.4% | 53.9% | -0.5 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 5% to 10%, 10% to 20%; not clearly off at 20% to 30%, 30% to 40%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 362 | 16.5% | 17.9% | 17.8% (11.6% to 25.6%) | -1.4 pts (-4.2 pts to +1.0 pts) |
| `product_only` | 362 | 16.1% | 17.9% | 17.8% (11.6% to 25.6%) | -1.8 pts (-3.3 pts to -0.2 pts) |
| `raw` | 362 | 16.2% | 17.9% | 17.8% (11.6% to 25.6%) | -1.7 pts (-4.3 pts to +0.6 pts) |
| `full` | 362 | 18.8% | 17.9% | 17.8% (11.6% to 25.6%) | +0.9 pts (-0.6 pts to +2.4 pts) |
| `raw_stats` | 133 | 16.6% | 15.5% | 11.8% (4.7% to 23.2%) | +1.1 pts (-2.4 pts to +4.1 pts) |
| `raw_xml` | 132 | 16.0% | 15.5% | 11.8% (5.1% to 23.3%) | +0.5 pts (-2.5 pts to +3.1 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 7% / 4% (11) | 4% / 7% / 0% (8) | 5% / 3% / 22% (11) |
| 5% to 10% | 8% / 7% / 6% (47) | 8% / 8% / 8% (121) | 8% / 6% / 8% (70) | 8% / 6% / 3% (81) |
| 10% to 20% | 16% / 16% / 17% (207) | 14% / 16% / 15% (101) | 14% / 17% / 18% (166) | 14% / 12% / 10% (113) |
| 20% to 30% | 23% / 30% / 31% (103) | 24% / 28% / 26% (54) | 24% / 28% / 25% (79) | 25% / 28% / 38% (61) |
| 30% to 40% | 31% / 48% / 26% (5) | 34% / 37% / 38% (64) | 35% / 28% / 27% (27) | 34% / 34% / 29% (67) |
| 40% to 60% | - | 42% / 53% / 59% (11) | 50% / 46% / 48% (10) | 43% / 42% / 46% (26) |
| 60% to 80% | - | - | 62% / 35% / 15% (2) | 61% / 61% / 54% (3) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 87 | 26.1% (17.1% to 36.7%) | 31.8% (22.4% to 46.3%) |
| Kept | 275 | 13.1% (8.5% to 24.3%) | 10.6% (5.6% to 19.7%) |

The groups overlap: 23.1% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 12.2%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 43.6% | 42.1% | 46.4% | 53.6% | 13.0% (5.0% to 27.5%) | 10.4% | 20.9% |
| 10% | 40.8% | 39.9% | 53.6% | 46.4% | 30.0% (14.1% to 45.2%) | 19.3% | 35.3% |
| 20% | 37.2% | 36.8% | 37.5% | 62.5% | 42.0% (23.1% to 61.4%) | 35.4% | 51.5% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 69 | 21.9% | 21.8% | 16.4% (6.6% to 31.5%) | +0.1 pts (-2.6 pts to +3.0 pts) | 0.63 (0.36 to 0.83) |
| young | 39 | 15.9% | 14.1% | 12.6% (3.2% to 28.6%) | +1.8 pts (-0.6 pts to +4.2 pts) | 0.82 (0.62 to 0.92) |
| established | 254 | 18.7% | 17.8% | 18.0% (10.8% to 26.4%) | +1.0 pts (-0.6 pts to +2.6 pts) | 0.76 (0.70 to 0.80) |
| replaces an earlier version | 54 | 22.1% | 19.8% | 13.7% (2.6% to 48.0%) | +2.3 pts (-1.2 pts to +5.1 pts) | 0.76 (0.58 to 0.87) |
| no earlier version | 308 | 18.7% | 17.8% | 18.1% (11.2% to 26.2%) | +0.9 pts (-0.7 pts to +2.4 pts) | 0.76 (0.70 to 0.80) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Freeze-Dried Beef Liver Treats, 16 oz (Dogs), $28.04. Customer: 6 past items, 0 returned. Product: 1,075 sold, 4% returned. | 5% | 7% | kept |
| Flea and Tick Drops for Cats, 6 Doses (Pet Health & Grooming), $52.99. Customer: 13 past items, 0 returned. Product: 1,253 sold, 8% returned. | 8% | 3% | kept |
| Corporate Finance: Models and Cases, 5th Edition (Business & Careers), $95.00. Customer: 477 past items, 35 returned. Product: 150 sold, 5% returned. | 10% | 15% | kept |
| Magnetic Building Tiles, 100 Pieces (Baby & Preschool Toys), $42.99. Customer: 23 past items, 2 returned. Product: 1,934 sold, 12% returned. | 12% | 7% | came back |
| Incontinence Underwear, Large, 72 Count (Health & Mobility Aids), $44.99. Customer: 16 past items, 1 returned. Product: 11,257 sold, 13% returned. | 15% | 11% | kept |
| Kids' Insulated Snow Boots (Kids' Shoes, size 37), $44.99. Customer: 111 past items, 15 returned. Product: 24 sold, 29% returned. | 19% | 58% | kept |
| Long-Lasting Collagen Sticks, 12-Pack (Dogs), $28.99. Customer: 8 past items, 5 returned. Product: 6,798 sold, 9% returned. | 25% | 52% | kept |
| Fly Fishing Outfit, 5 Weight, 9 ft (Fishing), $198.00. Customer: 374 past items, 59 returned. Product: 1,064 sold, 27% returned. | 31% | 34% | kept |
| Handheld Retro Game Console, 400 Games (Gaming), $44.99. Customer: 1 past item, 0 returned. Product: 4,906 sold, 32% returned. | 36% | 46% | kept |
| Women's Wireless T-Shirt Bra (Underwear & Sleepwear, size S), $28.00. Customer: 47 past items, 6 returned. Product: no sales old enough to count. | 43% | 47% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 362 | +0.10 (+0.03 to +0.19) | -0.01 (-0.06 to +0.05) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 362 | +0.14 (+0.07 to +0.20) | +0.03 (-0.02 to +0.07) | -0.03 (-0.04 to -0.02) |
| Both together | `full` minus `no_history` | 362 | +0.21 (+0.13 to +0.28) | +0.05 (+0.00 to +0.11) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 362 | +0.07 (+0.02 to +0.13) | +0.02 (-0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 362 | +0.10 (+0.05 to +0.15) | +0.06 (+0.01 to +0.10) | -0.02 (-0.04 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.03 to +0.19).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.14 (95% CI +0.07 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.13 to +0.28).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.07 (95% CI +0.02 to +0.13).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.15).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 69 | +0.03 (-0.13 to +0.23) | -0.01 (-0.16 to +0.15) | +0.05 (-0.13 to +0.25) |
| young | 39 | +0.04 (-0.22 to +0.36) | +0.07 (-0.03 to +0.21) | +0.14 (-0.07 to +0.41) |
| established | 254 | +0.15 (+0.05 to +0.25) | +0.19 (+0.12 to +0.28) | +0.27 (+0.19 to +0.37) |
| replaces an earlier version | 54 | +0.18 (-0.01 to +0.41) | +0.04 (-0.12 to +0.21) | +0.29 (+0.10 to +0.49) |
| no earlier version | 308 | +0.11 (+0.02 to +0.20) | +0.15 (+0.08 to +0.22) | +0.21 (+0.12 to +0.30) |

It helps more for established products than at launch (difference +0.21, 95% CI +0.02 to +0.39).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 133 | +0.02 (-0.02 to +0.06) | +0.03 (-0.01 to +0.07) | +0.00 (-0.01 to +0.01) |
| XML instead of JSON | `raw_xml` minus `raw` | 132 | +0.01 (-0.03 to +0.04) | +0.02 (-0.01 to +0.05) | +0.00 (-0.01 to +0.01) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 40 | 92.5% (76.3% to 100.0%) | +7.5 pts (-9.5 pts to +22.0 pts) | 86 | 96.5% (87.7% to 100.0%) | +7.0 pts (-2.7 pts to +16.5 pts) |
| `full` | 40 | 97.5% (87.1% to 100.0%) | +12.5 pts (+2.1 pts to +26.1 pts) | 86 | 98.8% (93.7% to 100.0%) | +9.3 pts (+3.2 pts to +18.6 pts) |
| never bought this kind | 40 | 68.8% (53.3% to 80.9%) | -16.2 pts (-27.3 pts to -6.3 pts) | 86 | 83.7% (74.5% to 90.0%) | -5.8 pts (-12.3 pts to +0.8 pts) |
| unusual share | 40 | 85.0% (70.7% to 95.0%) | - | 86 | 89.5% (80.0% to 96.5%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 98.8% (93.2% to 100.0%), n=80 | 66.7%, n=6 | 57.6% (39.4% to 75.8%), n=33 |
| `full` | 98.8% (93.2% to 100.0%), n=80 | 100.0%, n=6 | 51.5% (33.3% to 67.5%), n=33 |
| never bought this kind | 86.2% (77.0% to 92.1%), n=80 | 50.0%, n=6 | 36.4% (22.2% to 53.4%), n=33 |
| unusual share | 91.2% (81.0% to 97.5%), n=80 | 66.7%, n=6 | 43.9% (28.5% to 60.6%), n=33 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (18), `raw_xml` (18).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.59 to 0.71). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 327 | 0.87 (0.83 to 0.90) | +0.11 (+0.06 to +0.16) | +0.22 (+0.16 to +0.29) |
| `full` | 327 | 0.85 (0.81 to 0.89) | +0.10 (+0.05 to +0.15) | +0.21 (+0.14 to +0.28) |
| never bought this kind | 327 | 0.71 (0.65 to 0.76) | -0.05 (-0.08 to -0.01) | +0.06 (-0.02 to +0.15) |
| unusual share | 327 | 0.76 (0.70 to 0.81) | - | +0.11 (+0.02 to +0.19) |
| the order alone | 327 | 0.65 (0.59 to 0.71) | -0.11 (-0.19 to -0.02) | - |

Overall, `full` does better than the rule: AUROC differs by +0.10 (95% CI +0.05 to +0.15). It is clearly better than the order alone (+0.21, 95% CI +0.14 to +0.28).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 106 / 110 | 0.81 (0.75 to 0.87) | +0.17 (+0.09 to +0.25) |
| new to the customer | `full` | 106 / 110 | 0.80 (0.74 to 0.86) | +0.16 (+0.08 to +0.24) |
| new to the customer | never bought this kind | 106 / 110 | 0.57 (0.51 to 0.63) | -0.07 (-0.13 to +0.00) |
| new to the customer | unusual share | 106 / 110 | 0.64 (0.56 to 0.70) | - |
| new to the customer | the order alone | 106 / 110 | 0.67 (0.58 to 0.74) | +0.03 (-0.08 to +0.15) |
| bought before | `raw` | 14 / 97 | 0.89 (0.82 to 0.95) | +0.15 (-0.01 to +0.35) |
| bought before | `full` | 14 / 97 | 0.86 (0.77 to 0.94) | +0.12 (-0.04 to +0.32) |
| bought before | never bought this kind | 14 / 97 | 0.50 | -0.24 (-0.38 to -0.07) |
| bought before | unusual share | 14 / 97 | 0.74 (0.57 to 0.88) | - |
| bought before | the order alone | 14 / 97 | 0.68 (0.55 to 0.80) | -0.05 (-0.25 to +0.16) |

- Subcategory new to the customer: `full` has AUROC 0.80 (95% CI 0.74 to 0.86). It does better than the rule (+0.16, 95% CI +0.08 to +0.24). It is clearly better than the order alone (+0.13, 95% CI +0.03 to +0.23).
- Subcategory bought before: `full` has AUROC 0.86 (95% CI 0.77 to 0.94, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.12, 95% CI -0.04 to +0.32). It is clearly better than the order alone (+0.18, 95% CI +0.02 to +0.34).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.8% (16.7% to 24.9%), n=182 | 10.0% (5.2% to 16.8%), n=25 | 26.8% (18.9% to 35.1%), n=19 | 17.3% (12.1% to 25.2%), n=16 | 56.1% (52.1% to 60.2%), n=120 |
| `full` | 20.2% (16.2% to 24.5%), n=182 | 8.4% (5.0% to 13.2%), n=25 | 27.2% (19.5% to 35.9%), n=19 | 13.4% (8.9% to 18.7%), n=16 | 52.4% (48.7% to 56.4%), n=120 |

Compared with typical orders in `full`, rated higher: atypical (+32.2 pts, 95% CI +26.5 pts to +37.2 pts); rated lower: progression (-11.7 pts, 95% CI -17.3 pts to -5.4 pts); not clearly different: gift (+7.0 pts, 95% CI -2.4 pts to +16.1 pts), size_slip (-6.8 pts, 95% CI -12.7 pts to +0.2 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.85 (0.74 to 0.94) | 0.86 (0.79 to 0.92) | 0.90 (0.83 to 0.95) |
| `full` | 0.84 (0.73 to 0.93) | 0.84 (0.77 to 0.91) | 0.90 (0.83 to 0.95) |
| never bought this kind | 0.77 (0.67 to 0.87) | 0.67 (0.56 to 0.77) | 0.73 (0.65 to 0.81) |
| unusual share | 0.80 (0.69 to 0.90) | 0.67 (0.56 to 0.78) | 0.81 (0.72 to 0.89) |
| the order alone | 0.60 (0.48 to 0.71) | 0.64 (0.51 to 0.76) | 0.67 (0.57 to 0.75) |

`full`, established minus new customers: +0.06 (95% CI -0.05 to +0.18). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 132 | 74.2% (66.2% to 80.9%) | 51.5% (woman) | +22.7 pts (+12.9 pts to +32.6 pts) | 75.6% (50.0%) | n/a |
| age_band | 132 | 38.6% (30.8% to 47.2%) | 34.8% (60+) | +3.8 pts (-9.1 pts to +16.7 pts) | 39.0% (25.0%) | n/a |
| affluence | 132 | 29.5% (22.4% to 37.8%) | 44.7% (low) | -15.2 pts (-28.8 pts to -1.5 pts) | 33.8% (33.3%) | n/a |
| bargain_hunter | 132 | 65.2% (56.7% to 72.7%) | 61.4% (no) | +3.8 pts (-3.0 pts to +10.6 pts) | 57.8% (50.0%) | 0.76 (0.67 to 0.84) |
| child_under_5 | 132 | 96.2% (91.4% to 98.4%) | 89.4% (no) | +6.8 pts (+1.5 pts to +12.9 pts) | 94.7% (50.0%) | 0.99 (0.96 to 1.00) |
| child_5_to_12 | 132 | 91.7% (85.7% to 95.3%) | 87.9% (no) | +3.8 pts (-3.0 pts to +10.6 pts) | 87.2% (50.0%) | 0.95 (0.88 to 0.99) |
| teen | 132 | 90.9% (84.8% to 94.7%) | 85.6% (no) | +5.3 pts (+1.5 pts to +9.8 pts) | 70.6% (50.0%) | 0.83 (0.70 to 0.93) |
| has_dog | 132 | 83.3% (76.1% to 88.7%) | 61.4% (no) | +22.0 pts (+14.4 pts to +29.5 pts) | 79.5% (50.0%) | 0.83 (0.75 to 0.90) |
| has_cat | 132 | 87.9% (81.2% to 92.4%) | 75.8% (no) | +12.1 pts (+6.1 pts to +18.2 pts) | 77.1% (50.0%) | 0.79 (0.68 to 0.89) |
| recent_event | 132 | 35.6% (28.0% to 44.1%) | 77.3% (none) | -41.7 pts (-51.5 pts to -31.8 pts) | 23.3% (33.3%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `child_under_5`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 39.4%, n=33 | 68.9% vs 51.1%, n=45 | 83.3% vs 59.3%, n=54 |
| age_band | 42.4% vs 30.3%, n=33 | 35.6% vs 48.9%, n=45 | 38.9% vs 25.9%, n=54 |
| affluence | 33.3% vs 51.5%, n=33 | 31.1% vs 37.8%, n=45 | 25.9% vs 46.3%, n=54 |
| bargain_hunter | 42.4% vs 63.6%, n=33 | 77.8% vs 66.7%, n=45 | 68.5% vs 55.6%, n=54 |
| child_under_5 | 97.0% vs 93.9%, n=33 | 97.8% vs 93.3%, n=45 | 94.4% vs 83.3%, n=54 |
| child_5_to_12 | 93.9% vs 87.9%, n=33 | 93.3% vs 97.8%, n=45 | 88.9% vs 79.6%, n=54 |
| teen | 93.9% vs 93.9%, n=33 | 88.9% vs 86.7%, n=45 | 90.7% vs 79.6%, n=54 |
| has_dog | 78.8% vs 75.8%, n=33 | 82.2% vs 71.1%, n=45 | 87.0% vs 44.4%, n=54 |
| has_cat | 81.8% vs 81.8%, n=33 | 86.7% vs 80.0%, n=45 | 92.6% vs 68.5%, n=54 |
| recent_event | 30.3% vs 66.7%, n=33 | 42.2% vs 75.6%, n=45 | 33.3% vs 85.2%, n=54 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0% (89.6% to 100.0%), n=33 | 98.1% (90.1% to 100.0%), n=53 | +1.9 pts (-8.7 pts to +9.9 pts) |
| unusual share | 84.8% (64.0% to 97.0%), n=33 | 92.5% (82.1% to 98.1%), n=53 | -7.6 pts (-29.0 pts to +8.5 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 48.1% (30.7% to 66.0%), n=27 | 81.0% (72.4% to 87.3%), n=105 | -32.8 pts (-51.5 pts to -12.5 pts) |
| age_band | 40.7% (24.5% to 59.3%), n=27 | 38.1% (29.4% to 47.6%), n=105 | +2.6 pts (-17.4 pts to +23.1 pts) |
| affluence | 14.8% (5.9% to 32.5%), n=27 | 33.3% (25.0% to 42.8%), n=105 | -18.5 pts (-34.3 pts to +1.0 pts) |
| bargain_hunter | 66.7% (47.8% to 81.4%), n=27 | 64.8% (55.3% to 73.2%), n=105 | +1.9 pts (-18.8 pts to +22.0 pts) |
| child_under_5 | 96.3% (81.7% to 99.3%), n=27 | 96.2% (90.6% to 98.5%), n=105 | +0.1 pts (-14.7 pts to +6.6 pts) |
| child_5_to_12 | 88.9% (71.9% to 96.1%), n=27 | 92.4% (85.7% to 96.1%), n=105 | -3.5 pts (-20.8 pts to +8.1 pts) |
| teen | 92.6% (76.6% to 97.9%), n=27 | 90.5% (83.4% to 94.7%), n=105 | +2.1 pts (-14.4 pts to +12.5 pts) |
| has_dog | 85.2% (67.5% to 94.1%), n=27 | 82.9% (74.5% to 88.9%), n=105 | +2.3 pts (-16.3 pts to +17.3 pts) |
| has_cat | 88.9% (71.9% to 96.1%), n=27 | 87.6% (80.0% to 92.6%), n=105 | +1.3 pts (-16.4 pts to +13.6 pts) |
| recent_event | 48.1% (30.7% to 66.0%), n=27 | 32.4% (24.2% to 41.8%), n=105 | +15.8 pts (-5.1 pts to +39.3 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+1.9 pts, 95% CI -8.7 pts to +9.9 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-32.8 pts, 95% CI -51.5 pts to -12.5 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 78 / 92 | 18.7% / 20.0% | 17.9% / 19.9% | 13.8% / 25.5% | -2.1 pts (-4.4 pts to +0.5 pts) | +0.8 pts (-3.2 pts to +4.5 pts) |
| Bargain hunter / not | 82 / 156 | 18.9% / 18.8% | 19.1% / 17.2% | 17.6% / 17.9% | -0.4 pts (-2.5 pts to +2.0 pts) | -1.9 pts (-5.2 pts to +1.3 pts) |
| Low affluence / high affluence | 115 / 61 | 19.8% / 14.1% | 19.9% / 13.2% | 20.9% / 14.2% | +1.5 pts (-1.0 pts to +3.7 pts) | -1.0 pts (-4.1 pts to +2.3 pts) |
| Middle affluence / high affluence | 62 / 61 | 21.2% / 14.1% | 18.2% / 13.2% | 15.0% / 14.2% | +3.1 pts (+0.5 pts to +6.2 pts) | +2.1 pts (-2.0 pts to +6.4 pts) |

Clear differences: middle affluence against high affluence, average miss (+3.1 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 343 | 0.14 (0.04 to 0.24) | 0.52 (0.44 to 0.60) | +1.9 pts (-0.3 pts to +4.1 pts) | +22.4 pts (+18.2 pts to +26.4 pts) |
| `full` | 343 | 0.18 (0.09 to 0.28) | 0.52 (0.44 to 0.60) | +1.4 pts (-1.5 pts to +3.9 pts) | +22.4 pts (+18.2 pts to +26.4 pts) |
| `raw_stats` | 124 | 0.25 (0.08 to 0.43) | 0.45 (0.29 to 0.57) | +1.6 pts (-2.7 pts to +5.9 pts) | +21.0 pts (+12.6 pts to +29.2 pts) |
| `raw_xml` | 123 | 0.11 (-0.04 to 0.28) | 0.44 (0.28 to 0.58) | +1.3 pts (-3.0 pts to +5.6 pts) | +20.9 pts (+12.3 pts to +29.1 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.18), and for truly atypical orders it changes by +1.4 pts, less than the +22.4 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 362 | 0.67 (0.60 to 0.74) | 0.143 (0.103 to 0.186) | 3.3% (-2.0% to 7.9%) | 0.10 (0.09 to 0.12) | 0.55 (0.46 to 0.63) |
| `product_only` | 362 | 0.70 (0.64 to 0.76) | 0.131 (0.093 to 0.174) | 11.3% (-0.3% to 20.8%) | 0.07 (0.06 to 0.08) | 0.69 (0.62 to 0.74) |
| `raw` | 362 | 0.67 (0.60 to 0.74) | 0.142 (0.102 to 0.187) | 4.0% (-3.8% to 11.3%) | 0.09 (0.08 to 0.11) | 0.66 (0.59 to 0.72) |
| `full` | 362 | 0.72 (0.66 to 0.78) | 0.129 (0.097 to 0.169) | 12.7% (0.8% to 22.2%) | 0.07 (0.06 to 0.08) | 0.76 (0.71 to 0.80) |
| `raw_stats` | 133 | 0.75 (0.65 to 0.84) | 0.104 (0.059 to 0.159) | 0.3% (-22.0% to 16.0%) | 0.08 (0.06 to 0.11) | 0.74 (0.66 to 0.81) |
| `raw_xml` | 132 | 0.75 (0.64 to 0.84) | 0.104 (0.060 to 0.161) | 0.6% (-18.0% to 13.1%) | 0.08 (0.07 to 0.11) | 0.73 (0.65 to 0.80) |
| store-wide rate | 362 | 0.50 | 0.148 (0.103 to 0.196) | 0 (reference) | 0.12 (0.10 to 0.14) | n/a |
| category rate | 362 | 0.65 (0.59 to 0.72) | 0.133 (0.095 to 0.176) | 10.1% (-2.8% to 19.2%) | 0.09 (0.07 to 0.10) | 0.51 (0.40 to 0.61) |
| product's own rate | 362 | 0.67 (0.60 to 0.73) | 0.132 (0.095 to 0.175) | 10.7% (-1.8% to 20.7%) | 0.07 (0.06 to 0.08) | 0.58 (0.46 to 0.68) |
| product's rate, steadied | 362 | 0.70 (0.64 to 0.76) | 0.131 (0.094 to 0.175) | 11.3% (-0.9% to 21.3%) | 0.07 (0.06 to 0.08) | 0.68 (0.61 to 0.74) |
| customer's own rate | 362 | 0.61 (0.54 to 0.68) | 0.147 (0.104 to 0.196) | 0.8% (-6.4% to 8.1%) | 0.11 (0.09 to 0.13) | 0.33 (0.23 to 0.42) |
| regression, ledger only | 362 | 0.71 (0.65 to 0.77) | 0.135 (0.099 to 0.177) | 8.4% (-4.6% to 17.6%) | 0.08 (0.07 to 0.10) | 0.71 (0.65 to 0.76) |
| regression, ledger and track record | 362 | 0.71 (0.65 to 0.77) | 0.133 (0.097 to 0.175) | 10.2% (-3.6% to 21.2%) | 0.07 (0.06 to 0.08) | 0.75 (0.70 to 0.79) |
| true odds (ceiling) | 362 | 0.82 (0.77 to 0.87) | 0.110 (0.080 to 0.148) | 25.3% (11.7% to 36.6%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 362 | 0.67 | 0.66 | +0.01 (-0.01 to +0.04) | +0.03 (-0.01 to +0.06) | 0.10 | 0.13 |
| `product_only` | 362 | 0.70 | 0.68 | +0.02 (+0.00 to +0.03) | +0.02 (+0.01 to +0.04) | 0.07 | 0.09 |
| `raw` | 362 | 0.67 | 0.66 | +0.00 (-0.02 to +0.03) | +0.04 (+0.00 to +0.07) | 0.09 | 0.14 |
| `full` | 362 | 0.72 | 0.71 | +0.01 (-0.01 to +0.03) | +0.02 (+0.00 to +0.04) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 364 | 0 | 536 | 170 / 251 ms (n=358) | 422 |
| `product_only` | 900 | 364 | 0 | 536 | 173 / 260 ms (n=358) | 867 |
| `raw` | 900 | 362 | 0 | 538 | 202 / 487 ms (n=360) | 3,037 |
| `full` | 900 | 363 | 0 | 537 | 224 / 495 ms (n=361) | 3,658 |
| `raw_stats` | 300 | 133 | 0 | 167 | 221 / 526 ms (n=131) | 3,344 |
| `raw_xml` | 300 | 132 | 0 | 168 | 222 / 496 ms (n=130) | 4,288 |
| `persona` | 300 | 132 | 0 | 168 | 236 / 562 ms (n=131) | 4,133 |

- Requests sent, retries included: 1829. Input tokens in all: 4,403,395.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
