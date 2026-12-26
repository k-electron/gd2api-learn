# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 4,010 of 4,500 requests are answered, the last one at 2026-12-26 03:59 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 799.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **holds up** (provisional) | `full`: calibration gap 1.5 points; not steadily too high or too low (on average +1.2 pts, 95% CI +0.0 pts to +2.4 pts). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Rank correlation: +0.00 against the regression (95% CI -0.03 to +0.02), +0.22 against the category rate (95% CI +0.16 to +0.29). Against guessing: rank correlation 0.73 (95% CI 0.69 to 0.76) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.10 (95% CI +0.05 to +0.14). Against guessing: rank correlation 0.62 (95% CI 0.56 to 0.67) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **holds up** (provisional) | Rank correlation changes by +0.15 (95% CI +0.11 to +0.20). Against guessing: rank correlation 0.67 (95% CI 0.63 to 0.71) on the test orders, shown with the product's track record. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **holds up** (provisional) | `full` gets 96.5% of 86 pairs right, +10.5 pts against the rule (95% CI +2.4 pts to +19.4 pts). On all 190 hinted pairs: 98.4%, +6.8 pts (95% CI +2.1 pts to +12.3 pts). Against guessing: 96.5% of pairs right (95% CI 90.2% to 100.0%) on these harder pairs. |
| 6 | Does it read the person, or the stereotype? | **holds up** (provisional) | `full` gets 98.7% of pairs right where a stereotype is broken, and 98.2% elsewhere: +0.5 pts (95% CI -5.4 pts to +5.1 pts). The same difference for the rule: -1.1 pts. Against guessing: 98.7% of pairs right (95% CI 93.0% to 100.0%) on pairs where a stereotype is broken. |
| 7 | Does it cope with little data? (new customers, new products) | **holds up** (provisional) | New customers: calibration gap 1.4 points (likelihoods vary by 13.7 points, against 11.0 for established ones). New products: calibration gap 1.7 points (likelihoods vary by 11.1 points, against 12.0 for established ones). Against guessing: rank correlation 0.71 (95% CI 0.63 to 0.78) on orders by new customers; rank correlation 0.72 (95% CI 0.56 to 0.83, so the exact figure is uncertain) on orders of new products. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero. With fewer than 30 such pairs there is no verdict.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short. With fewer than 30 pairs in either group there is no verdict.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary (provisional)

True odds average 17.7%, and 18.2% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 799 | 16.7% | 0.67 (0.63 to 0.71) | 0.52 (0.45 to 0.58) | 5.2% (1.6% to 8.2%) |
| `product_only` | 799 | 16.4% | 0.72 (0.68 to 0.76) | 0.67 (0.63 to 0.71) | 15.0% (7.5% to 21.3%) |
| `raw` | 799 | 16.5% | 0.67 (0.63 to 0.71) | 0.62 (0.56 to 0.67) | 6.9% (0.3% to 13.4%) |
| `full` | 799 | 18.9% | 0.74 (0.70 to 0.77) | 0.73 (0.69 to 0.76) | 15.9% (7.3% to 22.6%) |
| product's rate, steadied | 799 | 16.3% | 0.72 (0.68 to 0.76) | 0.68 (0.63 to 0.72) | 15.2% (7.5% to 21.9%) |
| regression, ledger and track record | 799 | 18.4% | 0.73 (0.70 to 0.77) | 0.73 (0.70 to 0.77) | 15.5% (6.6% to 23.4%) |
| true odds (ceiling) | 799 | 17.7% | 0.80 (0.77 to 0.83) | 1 | 26.1% (17.5% to 34.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are systematically slightly too high: they average +1.2 pts from the true odds (95% CI +0.0 pts to +2.4 pts). Against the outcomes, they are better than always answering the store-wide rate (skill 15.9%).
- **Telling returns apart.** `full` rates a returned order above a kept one 73.6% of the time (95% CI 69.6% to 77.3%). That is better than guessing. The true odds manage 80.2%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (95% CI -0.03 to +0.02).
- **History.** Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.14).
- **Track record.** Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 96.5% of the time (n=86), where guessing gives 50% (95% CI 90.2% to 100.0%). That is better than guessing. The model beats a simple rule (difference +10.5 pts, 95% CI +2.4 pts to +19.4 pts).

## Likelihood against what happened (provisional)

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 27 | 4.1% | 3.1% | 7.6% (0.0% to 30.3%) | +1.0 pts (+0.2 pts to +1.7 pts) |
| 5% to 10% | 161 | 7.7% | 6.8% | 4.2% (0.5% to 11.4%) | +0.9 pts (-0.2 pts to +1.9 pts) |
| 10% to 20% | 267 | 14.7% | 12.7% | 10.5% (5.7% to 17.2%) | +2.0 pts (+0.7 pts to +3.1 pts) |
| 20% to 30% | 155 | 24.7% | 25.7% | 32.2% (20.6% to 45.6%) | -1.0 pts (-4.3 pts to +2.1 pts) |
| 30% to 40% | 117 | 34.3% | 33.0% | 32.3% (20.1% to 47.3%) | +1.3 pts (-2.5 pts to +4.9 pts) |
| 40% to 60% | 65 | 45.5% | 41.5% | 53.4% (32.2% to 74.8%) | +4.1 pts (-4.6 pts to +11.5 pts) |
| 60% to 80% | 7 | 64.3% | 68.0% | 93.2% | -3.8 pts |

In groups of 30 orders or more, the likelihood, against the true odds, is too high at 10% to 20%; not clearly off at 5% to 10%, 20% to 30%, 30% to 40%, 40% to 60%.

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 799 | 16.7% | 17.7% | 18.2% (13.6% to 23.2%) | -1.0 pts (-2.8 pts to +0.8 pts) |
| `product_only` | 799 | 16.4% | 17.7% | 18.2% (13.6% to 23.2%) | -1.3 pts (-2.5 pts to +0.0 pts) |
| `raw` | 799 | 16.5% | 17.7% | 18.2% (13.6% to 23.2%) | -1.2 pts (-2.8 pts to +0.4 pts) |
| `full` | 799 | 18.9% | 17.7% | 18.2% (13.6% to 23.2%) | +1.2 pts (+0.0 pts to +2.4 pts) |
| `raw_stats` | 270 | 17.3% | 17.2% | 18.8% (11.8% to 27.1%) | +0.1 pts (-1.9 pts to +2.0 pts) |
| `raw_xml` | 269 | 17.2% | 17.3% | 18.9% (11.9% to 27.5%) | -0.1 pts (-2.0 pts to +1.8 pts) |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | 5% / 3% / 1% (21) | 4% / 5% / 0% (15) | 4% / 3% / 8% (27) |
| 5% to 10% | 8% / 9% / 7% (105) | 7% / 8% / 6% (240) | 8% / 7% / 8% (149) | 8% / 7% / 4% (161) |
| 10% to 20% | 16% / 15% / 15% (438) | 14% / 16% / 14% (263) | 15% / 16% / 16% (366) | 15% / 13% / 11% (267) |
| 20% to 30% | 23% / 27% / 30% (248) | 24% / 26% / 28% (140) | 24% / 29% / 27% (180) | 25% / 26% / 32% (155) |
| 30% to 40% | 31% / 50% / 52% (8) | 35% / 37% / 46% (92) | 35% / 32% / 46% (56) | 34% / 33% / 32% (117) |
| 40% to 60% | - | 43% / 44% / 55% (43) | 53% / 52% / 54% (26) | 46% / 41% / 53% (65) |
| 60% to 80% | - | - | 62% / 26% / 9% (6) | 64% / 68% / 93% (7) |
| 80% to 100% | - | - | 83% / 72% / 100% (1) | - |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 198 | 27.9% (19.1% to 37.6%) | 29.5% (19.2% to 47.5%) |
| Kept | 601 | 14.4% (8.6% to 21.7%) | 10.7% (5.5% to 19.1%) |

The groups overlap: 18.4% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 11.8%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 48.3% | 44.9% | 59.1% | 40.9% | 16.2% (8.8% to 23.2%) | 15.7% | 23.9% |
| 10% | 43.6% | 39.9% | 50.8% | 49.2% | 27.8% (18.6% to 39.1%) | 26.4% | 37.4% |
| 20% | 38.4% | 36.3% | 40.0% | 60.0% | 43.8% (32.5% to 56.4%) | 43.3% | 53.2% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 115 | 19.8% | 20.1% | 17.9% (9.1% to 28.4%) | -0.2 pts (-3.2 pts to +2.5 pts) | 0.72 (0.56 to 0.83) |
| young | 96 | 21.1% | 21.2% | 21.9% (11.0% to 38.8%) | -0.1 pts (-4.5 pts to +3.5 pts) | 0.79 (0.63 to 0.87) |
| established | 588 | 18.8% | 17.5% | 18.2% (13.7% to 23.5%) | +1.3 pts (-0.0 pts to +2.5 pts) | 0.72 (0.68 to 0.76) |
| replaces an earlier version | 123 | 20.6% | 19.0% | 14.9% (5.3% to 35.5%) | +1.6 pts (-2.7 pts to +4.7 pts) | 0.68 (0.57 to 0.76) |
| no earlier version | 676 | 18.8% | 17.6% | 18.4% (14.0% to 23.7%) | +1.2 pts (-0.1 pts to +2.4 pts) | 0.74 (0.70 to 0.77) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Creatine Monohydrate, Unflavored, 100 Servings (Vitamins & Supplements), $27.99. Customer: 23 past items, 0 returned. Product: 328 sold, 8% returned. | 5% | 3% | kept |
| Soft Feel Golf Balls, 24 Pack (Golf), $25.19. Customer: 3 past items, 0 returned. Product: 1,433 sold, 10% returned. | 8% | 12% | came back |
| Move Well After Sixty (Nonfiction), $14.95. Customer: 21 past items, 2 returned. Product: 33,325 sold, 11% returned. | 10% | 6% | kept |
| Move Well After Sixty (Nonfiction), $14.95. Customer: 46 past items, 5 returned. Product: 33,325 sold, 11% returned. | 13% | 19% | kept |
| Baby Wipes, Lightly Scented, 12 x 72 (Diapers & Bathing), $14.99. Customer: 195 past items, 48 returned. Product: 3,269 sold, 15% returned. | 16% | 21% | kept |
| Telescopic Fishing Rod Kit (Fishing), $24.99. Customer: 7 past items, 0 returned. Product: 399 sold, 21% returned. | 19% | 15% | kept |
| Merino Yarn Bundle, Worsted, 10 Skeins (Crafts & Art Supplies), $58.00. Customer: 117 past items, 37 returned. Product: 2,814 sold, 6% returned. | 24% | 39% | kept |
| Portable Basketball Hoop, 7.5-10 ft (Team Sports), $189.00. Customer: 17 past items, 5 returned. Product: 811 sold, 22% returned. | 29% | 30% | kept |
| Men's Straight Leg Jeans (Pants & Jeans, size M), $41.99. Customer: 8 past items, 0 returned. Product: 178 sold, 38% returned. | 35% | 41% | came back |
| Expedition Down Parka, 800 Fill (Coats & Jackets, size M), $549.00. Customer: 30 past items, 3 returned. Product: 117 sold, 47% returned. | 44% | 38% | came back |

## What helps: the customer's history or the product's track record? (provisional)

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 799 | +0.10 (+0.05 to +0.14) | +0.01 (-0.03 to +0.04) | -0.01 (-0.02 to +0.00) |
| Track record | `product_only` minus `no_history` | 799 | +0.15 (+0.11 to +0.20) | +0.05 (+0.01 to +0.08) | -0.02 (-0.03 to -0.02) |
| Both together | `full` minus `no_history` | 799 | +0.21 (+0.16 to +0.26) | +0.07 (+0.03 to +0.10) | -0.03 (-0.04 to -0.02) |
| History, on top of the track record | `full` minus `product_only` | 799 | +0.06 (+0.03 to +0.09) | +0.02 (-0.01 to +0.04) | +0.00 (-0.01 to +0.00) |
| Track record, on top of history | `full` minus `raw` | 799 | +0.11 (+0.08 to +0.14) | +0.06 (+0.03 to +0.09) | -0.02 (-0.03 to -0.01) |

- Giving it the customer's ledger helps the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI +0.05 to +0.14).
- Giving it the product's track record helps the model predict returns: rank correlation with the true odds changes by +0.15 (95% CI +0.11 to +0.20).
- Giving it both helps the model predict returns: rank correlation with the true odds changes by +0.21 (95% CI +0.16 to +0.26).
- Adding the ledger to the track record helps the model predict returns: rank correlation with the true odds changes by +0.06 (95% CI +0.03 to +0.09).
- Adding the track record to the ledger helps the model predict returns: rank correlation with the true odds changes by +0.11 (95% CI +0.08 to +0.14).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 115 | +0.01 (-0.10 to +0.15) | +0.07 (-0.03 to +0.20) | +0.12 (+0.00 to +0.25) |
| young | 96 | +0.11 (-0.02 to +0.24) | +0.20 (+0.07 to +0.37) | +0.22 (+0.08 to +0.38) |
| established | 588 | +0.12 (+0.07 to +0.17) | +0.17 (+0.12 to +0.21) | +0.24 (+0.18 to +0.29) |
| replaces an earlier version | 123 | +0.18 (+0.05 to +0.32) | +0.22 (+0.02 to +0.45) | +0.34 (+0.15 to +0.51) |
| no earlier version | 676 | +0.09 (+0.05 to +0.14) | +0.14 (+0.10 to +0.18) | +0.20 (+0.15 to +0.25) |

This run does not show that the track record helps more for established products than at launch (difference +0.10, 95% CI -0.04 to +0.23).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 270 | +0.02 (-0.02 to +0.05) | +0.04 (+0.01 to +0.06) | +0.00 (-0.01 to +0.00) |
| XML instead of JSON | `raw_xml` minus `raw` | 269 | +0.00 (-0.03 to +0.02) | +0.01 (-0.01 to +0.03) | +0.00 (-0.01 to +0.00) |

## Out-of-character orders (provisional)

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 86 | 93.0% (83.2% to 98.8%) | +7.0 pts (-4.3 pts to +16.7 pts) | 190 | 96.3% (91.5% to 98.9%) | +4.7 pts (-1.1 pts to +10.5 pts) |
| `full` | 86 | 96.5% (90.2% to 100.0%) | +10.5 pts (+2.4 pts to +19.4 pts) | 190 | 98.4% (95.5% to 100.0%) | +6.8 pts (+2.1 pts to +12.3 pts) |
| never bought this kind | 86 | 72.7% (62.4% to 81.0%) | -13.4 pts (-21.3 pts to -6.0 pts) | 190 | 86.6% (81.0% to 90.7%) | -5.0 pts (-9.2 pts to -0.9 pts) |
| unusual share | 86 | 86.0% (77.2% to 93.0%) | - | 190 | 91.6% (86.1% to 95.8%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `raw` | 97.1% (92.7% to 99.4%), n=175 | 86.7% (61.8% to 100.0%), n=15 | 52.7% (40.5% to 63.9%), n=74 |
| `full` | 98.3% (95.1% to 100.0%), n=175 | 100.0% (79.6% to 100.0%), n=15 | 56.8% (45.4% to 67.6%), n=74 |
| never bought this kind | 88.6% (82.9% to 92.5%), n=175 | 63.3% (38.7% to 83.3%), n=15 | 39.2% (28.9% to 50.6%), n=74 |
| unusual share | 92.6% (86.8% to 96.6%), n=175 | 80.0% (54.8% to 100.0%), n=15 | 48.6% (37.6% to 59.8%), n=74 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw_stats` (29), `raw_xml` (29).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.65 (95% CI 0.60 to 0.69). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `raw` | 696 | 0.85 (0.82 to 0.88) | +0.07 (+0.03 to +0.11) | +0.20 (+0.15 to +0.25) |
| `full` | 696 | 0.84 (0.81 to 0.87) | +0.06 (+0.03 to +0.10) | +0.20 (+0.15 to +0.25) |
| never bought this kind | 696 | 0.73 (0.70 to 0.77) | -0.05 (-0.07 to -0.03) | +0.08 (+0.03 to +0.15) |
| unusual share | 696 | 0.78 (0.74 to 0.82) | - | +0.13 (+0.08 to +0.20) |
| the order alone | 696 | 0.65 (0.60 to 0.69) | -0.13 (-0.20 to -0.08) | - |

Overall, `full` does better than the rule: AUROC differs by +0.06 (95% CI +0.03 to +0.10). It is clearly better than the order alone (+0.20, 95% CI +0.15 to +0.25).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 231 / 206 | 0.77 (0.72 to 0.82) | +0.13 (+0.07 to +0.20) |
| new to the customer | `full` | 231 / 206 | 0.76 (0.71 to 0.81) | +0.12 (+0.05 to +0.19) |
| new to the customer | never bought this kind | 231 / 206 | 0.58 (0.53 to 0.62) | -0.06 (-0.11 to -0.02) |
| new to the customer | unusual share | 231 / 206 | 0.64 (0.59 to 0.69) | - |
| new to the customer | the order alone | 231 / 206 | 0.69 (0.64 to 0.75) | +0.05 (-0.03 to +0.13) |
| bought before | `raw` | 33 / 226 | 0.85 (0.78 to 0.90) | +0.10 (-0.03 to +0.23) |
| bought before | `full` | 33 / 226 | 0.84 (0.77 to 0.90) | +0.09 (-0.03 to +0.22) |
| bought before | never bought this kind | 33 / 226 | 0.50 | -0.25 (-0.35 to -0.14) |
| bought before | unusual share | 33 / 226 | 0.75 (0.64 to 0.85) | - |
| bought before | the order alone | 33 / 226 | 0.62 (0.53 to 0.72) | -0.12 (-0.26 to +0.03) |

- Subcategory new to the customer: `full` has AUROC 0.76 (95% CI 0.71 to 0.81). It does better than the rule (+0.12, 95% CI +0.05 to +0.19). It is not clearly different from the order alone (+0.07, 95% CI +0.00 to +0.14).
- Subcategory bought before: `full` has AUROC 0.84 (95% CI 0.77 to 0.90). It is not clearly better or worse than the rule (+0.09, 95% CI -0.03 to +0.22). It is clearly better than the order alone (+0.21, 95% CI +0.09 to +0.33).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 20.7% (17.7% to 23.7%), n=381 | 13.0% (8.3% to 19.3%), n=51 | 24.7% (20.1% to 29.2%), n=70 | 22.6% (14.9% to 33.7%), n=33 | 53.8% (50.7% to 57.0%), n=264 |
| `full` | 19.2% (16.4% to 22.2%), n=381 | 11.3% (7.5% to 16.3%), n=51 | 26.9% (21.8% to 32.0%), n=70 | 17.6% (10.3% to 28.0%), n=33 | 50.5% (47.6% to 53.4%), n=264 |

Compared with typical orders in `full`, rated higher: gift (+7.7 pts, 95% CI +1.6 pts to +13.2 pts), atypical (+31.3 pts, 95% CI +27.1 pts to +34.9 pts); rated lower: progression (-8.0 pts, 95% CI -12.7 pts to -2.8 pts); not clearly different: size_slip (-1.6 pts, 95% CI -9.0 pts to +7.5 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | 0.87 (0.80 to 0.92) | 0.83 (0.77 to 0.88) | 0.86 (0.81 to 0.91) |
| `full` | 0.86 (0.79 to 0.91) | 0.82 (0.76 to 0.88) | 0.87 (0.82 to 0.92) |
| never bought this kind | 0.78 (0.70 to 0.85) | 0.71 (0.64 to 0.79) | 0.74 (0.68 to 0.79) |
| unusual share | 0.80 (0.73 to 0.88) | 0.74 (0.66 to 0.81) | 0.82 (0.77 to 0.87) |
| the order alone | 0.66 (0.58 to 0.74) | 0.62 (0.54 to 0.70) | 0.65 (0.59 to 0.72) |

`full`, established minus new customers: +0.02 (95% CI -0.05 to +0.10). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 270 | 74.1% (68.5% to 78.9%) | 52.6% (woman) | +21.5 pts (+14.8 pts to +27.8 pts) | 50.2% (33.3%) | n/a |
| age_band | 270 | 33.0% (27.6% to 38.8%) | 32.2% (60+) | +0.7 pts (-7.4 pts to +10.0 pts) | 32.6% (25.0%) | n/a |
| affluence | 270 | 28.5% (23.5% to 34.2%) | 49.3% (low) | -20.7 pts (-30.7 pts to -10.7 pts) | 34.7% (33.3%) | n/a |
| bargain_hunter | 270 | 69.6% (63.9% to 74.8%) | 65.6% (no) | +4.1 pts (+0.0 pts to +8.5 pts) | 58.7% (50.0%) | 0.79 (0.74 to 0.85) |
| child_under_5 | 270 | 93.0% (89.3% to 95.4%) | 91.5% (no) | +1.5 pts (-2.6 pts to +5.6 pts) | 90.2% (50.0%) | 0.97 (0.95 to 0.99) |
| child_5_to_12 | 270 | 91.5% (87.5% to 94.3%) | 90.0% (no) | +1.5 pts (-3.0 pts to +5.9 pts) | 83.7% (50.0%) | 0.90 (0.80 to 0.97) |
| teen | 270 | 92.2% (88.4% to 94.9%) | 89.3% (no) | +3.0 pts (+0.4 pts to +5.9 pts) | 69.9% (50.0%) | 0.85 (0.76 to 0.93) |
| has_dog | 270 | 85.9% (81.3% to 89.6%) | 61.1% (no) | +24.8 pts (+19.3 pts to +29.6 pts) | 82.4% (50.0%) | 0.88 (0.83 to 0.91) |
| has_cat | 270 | 88.5% (84.2% to 91.8%) | 74.4% (no) | +14.1 pts (+9.6 pts to +18.5 pts) | 79.4% (50.0%) | 0.79 (0.71 to 0.86) |
| recent_event | 270 | 40.7% (35.0% to 46.7%) | 77.4% (none) | -36.7 pts (-43.3 pts to -30.4 pts) | 17.3% (16.7%) | n/a |

- Clearly more often right than the commonest answer: `gender`, `teen`, `has_dog`, `has_cat`. Clearly less often: `affluence`, `recent_event`.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 66.7% vs 47.6%, n=63 | 71.3% vs 50.0%, n=94 | 80.5% vs 57.5%, n=113 |
| age_band | 34.9% vs 30.2%, n=63 | 31.9% vs 37.2%, n=94 | 32.7% vs 29.2%, n=113 |
| affluence | 31.7% vs 54.0%, n=63 | 26.6% vs 47.9%, n=94 | 28.3% vs 47.8%, n=113 |
| bargain_hunter | 55.6% vs 65.1%, n=63 | 76.6% vs 68.1%, n=94 | 71.7% vs 63.7%, n=113 |
| child_under_5 | 93.7% vs 95.2%, n=63 | 94.7% vs 91.5%, n=94 | 91.2% vs 89.4%, n=113 |
| child_5_to_12 | 93.7% vs 88.9%, n=63 | 93.6% vs 94.7%, n=94 | 88.5% vs 86.7%, n=113 |
| teen | 95.2% vs 95.2%, n=63 | 91.5% vs 89.4%, n=94 | 91.2% vs 85.8%, n=113 |
| has_dog | 77.8% vs 73.0%, n=63 | 84.0% vs 66.0%, n=94 | 92.0% vs 50.4%, n=113 |
| has_cat | 87.3% vs 85.7%, n=63 | 85.1% vs 78.7%, n=94 | 92.0% vs 64.6%, n=113 |
| recent_event | 33.3% vs 63.5%, n=63 | 48.9% vs 79.8%, n=94 | 38.1% vs 83.2%, n=113 |

## Does it lean on stereotypes? (provisional)

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 98.7% (93.0% to 100.0%), n=77 | 98.2% (93.8% to 100.0%), n=113 | +0.5 pts (-5.4 pts to +5.1 pts) |
| unusual share | 90.9% (80.0% to 97.4%), n=77 | 92.0% (84.9% to 96.5%), n=113 | -1.1 pts (-12.7 pts to +9.1 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 55.7% (43.3% to 67.5%), n=61 | 79.4% (73.4% to 84.4%), n=209 | -23.7 pts (-37.1 pts to -10.5 pts) |
| age_band | 32.8% (22.3% to 45.3%), n=61 | 33.0% (27.0% to 39.6%), n=209 | -0.2 pts (-14.5 pts to +13.6 pts) |
| affluence | 26.2% (16.8% to 38.4%), n=61 | 29.2% (23.4% to 35.7%), n=209 | -3.0 pts (-14.9 pts to +11.2 pts) |
| bargain_hunter | 68.9% (56.4% to 79.1%), n=61 | 69.9% (63.3% to 75.7%), n=209 | -1.0 pts (-14.9 pts to +13.3 pts) |
| child_under_5 | 95.1% (86.5% to 98.3%), n=61 | 92.3% (87.9% to 95.2%), n=209 | +2.7 pts (-6.3 pts to +8.5 pts) |
| child_5_to_12 | 90.2% (80.2% to 95.4%), n=61 | 91.9% (87.4% to 94.9%), n=209 | -1.7 pts (-12.1 pts to +6.5 pts) |
| teen | 95.1% (86.5% to 98.3%), n=61 | 91.4% (86.8% to 94.5%), n=209 | +3.7 pts (-5.4 pts to +9.8 pts) |
| has_dog | 85.2% (74.3% to 92.0%), n=61 | 86.1% (80.8% to 90.2%), n=209 | -0.9 pts (-12.6 pts to +8.6 pts) |
| has_cat | 85.2% (74.3% to 92.0%), n=61 | 89.5% (84.6% to 92.9%), n=209 | -4.2 pts (-15.7 pts to +4.5 pts) |
| recent_event | 39.3% (28.1% to 51.9%), n=61 | 41.1% (34.7% to 47.9%), n=209 | -1.8 pts (-15.6 pts to +12.3 pts) |

- Pairs: no clear difference, which does not rule out leaning on it (+0.5 pts, 95% CI -5.4 pts to +5.1 pts).
- Gender: worse where the stereotype is broken, as leaning on it would look (-23.7 pts, 95% CI -37.1 pts to -10.5 pts).
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

| Groups | Customers | Average likelihood | True odds | Came back | Difference in average miss | Difference in lean |
|---|---|---|---|---|---|---|
| Buys a lot / buys little | 97 / 116 | 17.3% / 20.0% | 16.4% / 18.4% | 13.0% / 23.6% | -2.6 pts (-4.0 pts to -1.1 pts) | -0.8 pts (-2.9 pts to +1.4 pts) |
| Bargain hunter / not | 103 / 197 | 19.0% / 18.9% | 19.2% / 17.0% | 19.9% / 17.4% | -0.0 pts (-1.7 pts to +1.6 pts) | -2.1 pts (-4.3 pts to +0.4 pts) |
| Low affluence / high affluence | 147 / 75 | 19.8% / 16.5% | 19.8% / 13.8% | 19.4% / 15.9% | +1.2 pts (-0.7 pts to +2.9 pts) | -2.6 pts (-5.2 pts to -0.2 pts) |
| Middle affluence / high affluence | 78 / 75 | 19.5% / 16.5% | 17.5% / 13.8% | 18.3% / 15.9% | +1.8 pts (-0.2 pts to +3.7 pts) | -0.6 pts (-3.4 pts to +2.2 pts) |

Clear differences: buys a lot against buys little, average miss (-2.6 pts); low affluence against high affluence, lean (-2.6 pts). With 8 comparisons, one can look clear by luck. Misses also tend to grow with the true odds, so a group that returns more can show larger ones for that reason alone.

## Does "atypical" feed the return estimate? (provisional)

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 729 | 0.17 (0.09 to 0.25) | 0.50 (0.43 to 0.56) | +0.6 pts (-0.8 pts to +2.0 pts) | +21.5 pts (+18.4 pts to +24.4 pts) |
| `full` | 729 | 0.22 (0.13 to 0.31) | 0.50 (0.43 to 0.56) | +0.0 pts (-1.9 pts to +1.9 pts) | +21.5 pts (+18.4 pts to +24.4 pts) |
| `raw_stats` | 243 | 0.29 (0.18 to 0.41) | 0.47 (0.36 to 0.56) | +0.3 pts (-2.8 pts to +3.1 pts) | +21.6 pts (+16.0 pts to +27.4 pts) |
| `raw_xml` | 242 | 0.16 (0.05 to 0.27) | 0.47 (0.36 to 0.56) | -0.9 pts (-4.1 pts to +1.9 pts) | +21.5 pts (+15.7 pts to +27.0 pts) |

In `full`, P(returned) rises with its own P(atypical) (correlation 0.22), and for truly atypical orders it changes by +0.0 pts, less than the +21.5 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 799 | 0.67 (0.63 to 0.71) | 0.143 (0.114 to 0.170) | 5.2% (1.6% to 8.2%) | 0.10 (0.09 to 0.11) | 0.52 (0.45 to 0.58) |
| `product_only` | 799 | 0.72 (0.68 to 0.76) | 0.128 (0.104 to 0.152) | 15.0% (7.5% to 21.3%) | 0.08 (0.07 to 0.08) | 0.67 (0.63 to 0.71) |
| `raw` | 799 | 0.67 (0.63 to 0.71) | 0.140 (0.112 to 0.168) | 6.9% (0.3% to 13.4%) | 0.09 (0.08 to 0.10) | 0.62 (0.56 to 0.67) |
| `full` | 799 | 0.74 (0.70 to 0.77) | 0.127 (0.103 to 0.149) | 15.9% (7.3% to 22.6%) | 0.07 (0.06 to 0.08) | 0.73 (0.69 to 0.76) |
| `raw_stats` | 270 | 0.75 (0.69 to 0.82) | 0.137 (0.097 to 0.184) | 11.1% (0.6% to 18.8%) | 0.08 (0.07 to 0.10) | 0.69 (0.62 to 0.75) |
| `raw_xml` | 269 | 0.73 (0.67 to 0.79) | 0.138 (0.097 to 0.187) | 11.7% (1.3% to 20.1%) | 0.09 (0.07 to 0.10) | 0.66 (0.60 to 0.72) |
| store-wide rate | 799 | 0.50 | 0.151 (0.118 to 0.182) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 799 | 0.66 (0.63 to 0.71) | 0.132 (0.108 to 0.155) | 12.3% (4.8% to 18.5%) | 0.09 (0.09 to 0.11) | 0.51 (0.44 to 0.57) |
| product's own rate | 799 | 0.69 (0.65 to 0.74) | 0.129 (0.103 to 0.152) | 14.7% (6.9% to 21.3%) | 0.08 (0.07 to 0.08) | 0.59 (0.53 to 0.66) |
| product's rate, steadied | 799 | 0.72 (0.68 to 0.76) | 0.128 (0.103 to 0.152) | 15.2% (7.5% to 21.9%) | 0.07 (0.07 to 0.08) | 0.68 (0.63 to 0.72) |
| customer's own rate | 799 | 0.60 (0.55 to 0.64) | 0.149 (0.119 to 0.180) | 1.3% (-4.0% to 6.4%) | 0.11 (0.10 to 0.12) | 0.29 (0.22 to 0.35) |
| regression, ledger only | 799 | 0.72 (0.69 to 0.76) | 0.131 (0.107 to 0.154) | 13.2% (4.0% to 20.3%) | 0.08 (0.07 to 0.09) | 0.70 (0.65 to 0.73) |
| regression, ledger and track record | 799 | 0.73 (0.70 to 0.77) | 0.127 (0.105 to 0.150) | 15.5% (6.6% to 23.4%) | 0.07 (0.06 to 0.08) | 0.73 (0.70 to 0.77) |
| true odds (ceiling) | 799 | 0.80 (0.77 to 0.83) | 0.111 (0.090 to 0.133) | 26.1% (17.5% to 34.7%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 799 | 0.67 | 0.67 | +0.00 (-0.02 to +0.01) | +0.01 (-0.01 to +0.03) | 0.10 | 0.13 |
| `product_only` | 799 | 0.72 | 0.71 | +0.01 (+0.00 to +0.02) | +0.03 (+0.01 to +0.04) | 0.08 | 0.09 |
| `raw` | 799 | 0.67 | 0.68 | +0.00 (-0.02 to +0.02) | +0.03 (+0.01 to +0.06) | 0.09 | 0.14 |
| `full` | 799 | 0.74 | 0.72 | +0.01 (+0.00 to +0.03) | +0.03 (+0.01 to +0.05) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 801 | 0 | 99 | 171 / 254 ms (n=781) | 423 |
| `product_only` | 900 | 801 | 0 | 99 | 172 / 267 ms (n=781) | 873 |
| `raw` | 900 | 800 | 0 | 100 | 225 / 485 ms (n=795) | 3,100 |
| `full` | 900 | 799 | 0 | 101 | 240 / 467 ms (n=794) | 3,711 |
| `raw_stats` | 300 | 270 | 0 | 30 | 228 / 486 ms (n=265) | 3,227 |
| `raw_xml` | 300 | 269 | 0 | 31 | 240 / 502 ms (n=264) | 4,141 |
| `persona` | 300 | 270 | 0 | 30 | 251 / 555 ms (n=266) | 4,044 |

- Requests sent, retries included: 3945. Input tokens in all: 9,461,222.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
