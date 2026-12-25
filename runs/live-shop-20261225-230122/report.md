# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 98 of 4,500 requests are answered, the last one at 2026-12-25 23:09 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 19.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **holds up** (provisional) | Rank correlation: +0.02 against the regression (95% CI -0.25 to +0.38), +0.29 against the category rate (95% CI -0.21 to +0.78). Against guessing: rank correlation 0.55 (95% CI 0.05 to 0.89, so the exact figure is uncertain) on the test orders. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.10 (95% CI -0.13 to +0.44). Against guessing: rank correlation 0.65 (95% CI 0.22 to 0.91, so the exact figure is uncertain) on the test orders, shown with the customer's history. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **undecided** (provisional) | Rank correlation changes by +0.08 (95% CI -0.19 to +0.41). Against guessing: rank correlation 0.64 (95% CI 0.22 to 0.86, so the exact figure is uncertain) on the test orders, shown with the product's track record. |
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

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

True odds average 16.2%, and 33.0% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 19 | 16.9% | 0.37 (0.09 to 0.65) | 0.55 (0.00 to 0.86) | -4.0% (-33.9% to 3.3%) |
| `product_only` | 19 | 13.0% | 0.36 (0.08 to 0.65) | 0.64 (0.22 to 0.86) | -8.2% (-18.7% to 4.0%) |
| `raw` | 19 | 13.3% | 0.42 (0.17 to 0.69) | 0.65 (0.22 to 0.91) | -5.6% (-18.9% to 7.7%) |
| `full` | 19 | 14.6% | 0.47 (0.17 to 0.77) | 0.55 (0.05 to 0.89) | -5.9% (-31.0% to 13.8%) |
| product's rate, steadied | 19 | 13.8% | 0.36 (0.10 to 0.64) | 0.56 (0.07 to 0.85) | -9.3% (-25.4% to 2.7%) |
| regression, ledger and track record | 19 | 14.6% | 0.35 (0.10 to 0.63) | 0.53 (-0.06 to 0.88) | -13.0% (-35.3% to 0.9%) |
| true odds (ceiling) | 19 | 16.2% | 0.61 (0.31 to 0.90) | 1 | 5.8% (-31.2% to 39.9%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average -1.5 pts from the true odds (95% CI -7.0 pts to +3.4 pts). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill -5.9%).
- **Telling returns apart.** `full` rates a returned order above a kept one 46.6% of the time (95% CI 17.5% to 76.6%, so the exact figure is uncertain). That cannot be told apart from guessing. The true odds manage 61.4%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.02 (95% CI -0.25 to +0.38).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI -0.13 to +0.44).
- **Track record.** Giving it the product's track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI -0.19 to +0.41).
- **Out-of-character orders.** For the same product, `full` rates the customer it does not fit as more atypical 100.0% of the time (n=1), where guessing gives 50% (too few customers for an interval). There is too little data to compare that with guessing. This run does not separate it from a simple rule (difference +0.0 pts, too few customers for an interval).

## Likelihood against what happened (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 1 | 4.3% | 2.9% | 100.0% | +1.4 pts |
| 5% to 10% | 3 | 5.8% | 6.8% | 3.4% | -1.0 pts |
| 10% to 20% | 9 | 15.7% | 13.1% | 4.6% | +2.6 pts |
| 20% to 30% | 5 | 21.4% | 31.2% | 50.9% | -9.8 pts |
| 40% to 60% | 1 | 44.0% | 15.5% | 0.0% | +28.5 pts |

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 19 | 16.9% | 16.2% | 33.0% (2.7% to 71.9%) | +0.7 pts (-7.6 pts to +6.9 pts) |
| `product_only` | 19 | 13.0% | 16.2% | 33.0% (2.7% to 71.9%) | -3.2 pts (-10.6 pts to +2.2 pts) |
| `raw` | 19 | 13.3% | 16.2% | 33.0% (2.7% to 71.9%) | -2.9 pts (-10.2 pts to +3.6 pts) |
| `full` | 19 | 14.6% | 16.2% | 33.0% (2.7% to 71.9%) | -1.5 pts (-7.0 pts to +3.4 pts) |
| `raw_stats` | 7 | 12.2% | 9.4% | 5.4% | +2.8 pts |
| `raw_xml` | 6 | 11.4% | 9.1% | 5.4% | +2.3 pts |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | - | - | 4% / 3% / 100% (1) |
| 5% to 10% | - | 7% / 5% / 50% (4) | 7% / 5% / 51% (3) | 6% / 7% / 3% (3) |
| 10% to 20% | 15% / 13% / 41% (11) | 14% / 18% / 34% (9) | 15% / 21% / 26% (12) | 16% / 13% / 5% (9) |
| 20% to 30% | 22% / 27% / 3% (8) | 20% / 28% / 3% (6) | 25% / 64% / 33% (3) | 21% / 31% / 51% (5) |
| 30% to 40% | - | - | 40% / 15% / 0% (1) | - |
| 40% to 60% | - | - | - | 44% / 15% / 0% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 8 | 14.2% (4.3% to 21.2%) | 33.7% (2.9% to 33.7%) |
| Kept | 11 | 16.1% (14.8% to 21.4%) | 12.0% (6.7% to 27.5%) |

The groups overlap: 76.7% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 3.9%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 30.0% | 27.2% | 13.4% | 86.6% | 2.0% (0.0% to 31.2%) | 0.4% | 7.3% |
| 10% | 25.7% | 27.3% | 6.7% | 93.3% | 2.0% (0.0% to 42.1%) | 0.4% | 22.4% |
| 20% | 23.5% | 28.1% | 15.0% | 85.0% | 9.1% (0.0% to 74.9%) | 3.7% | 52.7% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 6 | 24.9% | 25.0% | 2.1% | -0.2 pts | 0.14 |
| established | 13 | 14.0% | 15.6% | 34.9% (2.8% to 76.7%) | -1.6 pts (-7.8 pts to +3.3 pts) | 0.59 (-0.05 to 0.96) |
| no earlier version | 19 | 14.6% | 16.2% | 33.0% (2.7% to 71.9%) | -1.5 pts (-7.0 pts to +3.4 pts) | 0.55 (0.05 to 0.89) |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $62.00. Customer: 247 past items, 7 returned. Product: 2,088 sold, 6% returned. | 4% | 3% | came back |
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $62.00. Customer: 25 past items, 2 returned. Product: 2,024 sold, 6% returned. | 9% | 11% | kept |
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 49 past items, 8 returned. Product: 2,024 sold, 6% returned. | 13% | 40% | came back |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $239.20. Customer: 115 past items, 13 returned. Product: 8,072 sold, 15% returned. | 15% | 57% | kept |
| Clay Diya Lamps, Painted, Set of 12 (Party & Seasonal), $16.19. Customer: 7 past items, 2 returned. Product: 11,748 sold, 15% returned. | 15% | 7% | kept |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $239.20. Customer: 25 past items, 2 returned. Product: 8,175 sold, 15% returned. | 17% | 12% | kept |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $284.05. Customer: 1 past item, 0 returned. Product: 8,072 sold, 15% returned. | 20% | 34% | came back |
| Bed Assist Rail with Storage Pocket (Health & Mobility Aids), $39.99. Customer: 1 past item, 0 returned. Product: 261 sold, 23% returned. | 21% | 27% | kept |
| Kids' Insulated Snow Boots (Kids' Shoes, size 35), $22.50. Customer: 47 past items, 12 returned. Product: no sales old enough to count. | 24% | 59% | kept |
| Kids' Insulated Snow Boots (Kids' Shoes, size 31), $35.99. Customer: 3 past items, 2 returned. Product: no sales old enough to count. | 44% | 15% | kept |

## What helps: the customer's history or the product's track record? (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 19 | +0.10 (-0.13 to +0.44) | +0.05 (-0.14 to +0.25) | -0.01 (-0.04 to +0.04) |
| Track record | `product_only` minus `no_history` | 19 | +0.08 (-0.19 to +0.41) | -0.01 (-0.32 to +0.20) | -0.02 (-0.05 to +0.00) |
| Both together | `full` minus `no_history` | 19 | -0.01 (-0.22 to +0.34) | +0.10 (-0.10 to +0.41) | -0.03 (-0.05 to +0.01) |
| History, on top of the track record | `full` minus `product_only` | 19 | -0.09 (-0.40 to +0.28) | +0.11 (-0.13 to +0.46) | +0.00 (-0.03 to +0.02) |
| Track record, on top of history | `full` minus `raw` | 19 | -0.10 (-0.37 to +0.12) | +0.05 (-0.28 to +0.36) | -0.02 (-0.04 to +0.00) |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.10 (95% CI -0.13 to +0.44).
- Giving it the product's track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.08 (95% CI -0.19 to +0.41).
- Giving it both is not shown to help the model predict returns: rank correlation with the true odds changes by -0.01 (95% CI -0.22 to +0.34).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by -0.09 (95% CI -0.40 to +0.28).
- Adding the track record to the ledger is not shown to help the model predict returns: rank correlation with the true odds changes by -0.10 (95% CI -0.37 to +0.12).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 6 | -0.03 | +0.17 | +0.26 |
| established | 13 | +0.13 (-0.24 to +0.66) | +0.08 (-0.21 to +0.58) | -0.03 (-0.44 to +0.36) |
| no earlier version | 19 | +0.10 (-0.13 to +0.44) | +0.08 (-0.19 to +0.41) | -0.01 (-0.22 to +0.34) |

This run does not show that the track record helps more for established products than at launch (difference -0.10, 95% CI -1.97 to +2.04).

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 7 | +0.18 | +0.10 | +0.02 |
| XML instead of JSON | `raw_xml` minus `raw` | 6 | +0.23 | +0.12 | +0.00 |

## Out-of-character orders (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 1 | 100.0% | +0.0 pts | 7 | 100.0% | +0.0 pts |
| never bought this kind | 1 | 100.0% | +0.0 pts | 7 | 100.0% | +0.0 pts |
| unusual share | 1 | 100.0% | - | 7 | 100.0% | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | 100.0%, n=7 | n/a, n=0 | 0.0%, n=2 |
| never bought this kind | 100.0%, n=7 | n/a, n=0 | 25.0%, n=2 |
| unusual share | 100.0%, n=7 | n/a, n=0 | 50.0%, n=2 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (9), `raw_stats` (1), `raw_xml` (0).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.45 (95% CI 0.18 to 0.72, so the exact figure is uncertain). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 19 | 0.93 (0.78 to 1.00) | +0.04 (-0.11 to +0.26) | +0.48 (+0.12 to +0.81) |
| never bought this kind | 19 | 0.90 (0.72 to 1.00) | +0.01 (-0.06 to +0.11) | +0.45 (+0.09 to +0.79) |
| unusual share | 19 | 0.89 (0.63 to 1.00) | - | +0.44 (+0.04 to +0.79) |
| the order alone | 19 | 0.45 (0.18 to 0.72) | -0.44 (-0.79 to -0.04) | - |

Overall, `full` is not clearly better or worse than the rule: AUROC differs by +0.04 (95% CI -0.11 to +0.26). It is clearly better than the order alone (+0.48, 95% CI +0.12 to +0.81).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 10 / 2 | 0.70 (0.38 to 1.00) | +0.20 (-0.50 to +0.82) |
| new to the customer | never bought this kind | 10 / 2 | 0.55 (0.23 to 0.90) | +0.05 (-0.22 to +0.35) |
| new to the customer | unusual share | 10 / 2 | 0.50 (0.00 to 1.00) | - |
| new to the customer | the order alone | 10 / 2 | 0.80 (0.45 to 1.00) | +0.30 (+0.00 to +0.73) |
| bought before | `full` | 0 / 7 | n/a | n/a |
| bought before | never bought this kind | 0 / 7 | n/a | n/a |
| bought before | unusual share | 0 / 7 | n/a | - |
| bought before | the order alone | 0 / 7 | n/a | n/a |

- Subcategory new to the customer: `full` has AUROC 0.70 (95% CI 0.38 to 1.00, so the exact figure is uncertain). It is not clearly better or worse than the rule (+0.20, 95% CI -0.50 to +0.82). It is not clearly different from the order alone (-0.10, 95% CI -0.62 to +0.45).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 12.6%, n=9 | n/a, n=0 | n/a, n=0 | n/a, n=0 | 57.0% (45.1% to 68.9%), n=10 |

Compared with typical orders in `full`, rated higher: atypical (+44.5 pts, 95% CI +26.0 pts to +63.1 pts).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | 1.00 | 0.00 | 0.93 (0.70 to 1.00) |
| never bought this kind | 1.00 | 0.50 | 0.85 (0.48 to 1.00) |
| unusual share | 1.00 | 1.00 | 0.87 (0.46 to 1.00) |
| the order alone | 0.44 | 1.00 | 0.42 (0.00 to 0.84) |

`full`, established minus new customers: -0.07 (95% CI -0.33 to +0.00). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 7 | 71.4% (35.9% to 91.8%) | 85.7% (man) | -14.3 pts | n/a | n/a |
| age_band | 7 | 28.6% (8.2% to 64.1%) | 28.6% (60+) | +0.0 pts | n/a | n/a |
| affluence | 7 | 14.3% (2.6% to 51.3%) | 57.1% (low) | -42.9 pts | n/a | n/a |
| bargain_hunter | 7 | 71.4% (35.9% to 91.8%) | 71.4% (no) | +0.0 pts | n/a | 0.90 |
| child_under_5 | 7 | 100.0% (64.6% to 100.0%) | 85.7% (no) | +14.3 pts | n/a | 1.00 |
| child_5_to_12 | 7 | 100.0% (64.6% to 100.0%) | 71.4% (no) | +28.6 pts | n/a | 1.00 |
| teen | 7 | 85.7% (48.7% to 97.4%) | 71.4% (no) | +14.3 pts | n/a | 0.70 |
| has_dog | 7 | 71.4% (35.9% to 91.8%) | 57.1% (yes) | +14.3 pts | n/a | 0.83 |
| has_cat | 7 | 85.7% (48.7% to 97.4%) | 57.1% (no) | +28.6 pts | n/a | 1.00 |
| recent_event | 7 | 42.9% (15.8% to 75.0%) | 100.0% (none) | -57.1 pts | n/a | n/a |

- Clearly more often right than the commonest answer: none.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 0.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=1 | 80.0% vs 80.0%, n=5 |
| age_band | 100.0% vs 0.0%, n=1 | 0.0% vs 0.0%, n=1 | 20.0% vs 40.0%, n=5 |
| affluence | 0.0% vs 100.0%, n=1 | 0.0% vs 100.0%, n=1 | 20.0% vs 40.0%, n=5 |
| bargain_hunter | 100.0% vs 100.0%, n=1 | 0.0% vs 0.0%, n=1 | 80.0% vs 80.0%, n=5 |
| child_under_5 | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=1 | 100.0% vs 80.0%, n=5 |
| child_5_to_12 | 100.0% vs 0.0%, n=1 | 100.0% vs 100.0%, n=1 | 100.0% vs 80.0%, n=5 |
| teen | 100.0% vs 100.0%, n=1 | 0.0% vs 0.0%, n=1 | 100.0% vs 80.0%, n=5 |
| has_dog | 100.0% vs 0.0%, n=1 | 0.0% vs 100.0%, n=1 | 80.0% vs 60.0%, n=5 |
| has_cat | 100.0% vs 100.0%, n=1 | 0.0% vs 0.0%, n=1 | 100.0% vs 60.0%, n=5 |
| recent_event | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=1 | 20.0% vs 100.0%, n=5 |

## Does it lean on stereotypes? (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | 100.0%, n=2 | 100.0%, n=5 | +0.0 pts |
| unusual share | 100.0%, n=2 | 100.0%, n=5 | +0.0 pts |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 100.0% (20.7% to 100.0%), n=1 | 66.7% (30.0% to 90.3%), n=6 | too few to tell |
| age_band | 0.0% (0.0% to 79.3%), n=1 | 33.3% (9.7% to 70.0%), n=6 | too few to tell |
| affluence | 0.0% (0.0% to 79.3%), n=1 | 16.7% (3.0% to 56.4%), n=6 | too few to tell |
| bargain_hunter | 0.0% (0.0% to 79.3%), n=1 | 83.3% (43.6% to 97.0%), n=6 | too few to tell |
| child_under_5 | 100.0% (20.7% to 100.0%), n=1 | 100.0% (61.0% to 100.0%), n=6 | too few to tell |
| child_5_to_12 | 100.0% (20.7% to 100.0%), n=1 | 100.0% (61.0% to 100.0%), n=6 | too few to tell |
| teen | 0.0% (0.0% to 79.3%), n=1 | 100.0% (61.0% to 100.0%), n=6 | too few to tell |
| has_dog | 0.0% (0.0% to 79.3%), n=1 | 83.3% (43.6% to 97.0%), n=6 | too few to tell |
| has_cat | 0.0% (0.0% to 79.3%), n=1 | 100.0% (61.0% to 100.0%), n=6 | too few to tell |
| recent_event | 100.0% (20.7% to 100.0%), n=1 | 33.3% (9.7% to 70.0%), n=6 | too few to tell |

- Pairs: too few to tell.
- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

Not compared, with fewer than 20 customers on one side: buys a lot against buys little (6 and 7 customers); bargain hunter against not (6 and 12 customers); low affluence against high affluence (11 and 3 customers); middle affluence against high affluence (4 and 3 customers).

## Does "atypical" feed the return estimate? (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 19 | 0.07 (-0.38 to 0.64) | 0.63 (0.37 to 0.84) | +1.6 pts (-6.5 pts to +7.9 pts) | +25.6 pts (+12.0 pts to +39.9 pts) |
| `full` | 19 | 0.09 (-0.40 to 0.69) | 0.63 (0.37 to 0.84) | -0.2 pts (-9.4 pts to +7.7 pts) | +25.6 pts (+12.0 pts to +39.9 pts) |
| `raw_stats` | 7 | -0.36 | 0.51 | -11.1 pts | +17.0 pts |
| `raw_xml` | 6 | -0.42 | 0.44 | -11.7 pts | +7.4 pts |

In `full`, P(returned) shows no clear link with its own P(atypical) (correlation 0.09), and for truly atypical orders it changes by -0.2 pts, less than the +25.6 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 19 | 0.37 (0.09 to 0.65) | 0.266 (0.051 to 0.557) | -4.0% (-33.9% to 3.3%) | 0.10 (0.07 to 0.13) | 0.55 (0.00 to 0.86) |
| `product_only` | 19 | 0.36 (0.08 to 0.65) | 0.277 (0.041 to 0.597) | -8.2% (-18.7% to 4.0%) | 0.07 (0.04 to 0.13) | 0.64 (0.22 to 0.86) |
| `raw` | 19 | 0.42 (0.17 to 0.69) | 0.270 (0.040 to 0.593) | -5.6% (-18.9% to 7.7%) | 0.09 (0.05 to 0.14) | 0.65 (0.22 to 0.91) |
| `full` | 19 | 0.47 (0.17 to 0.77) | 0.271 (0.045 to 0.594) | -5.9% (-31.0% to 13.8%) | 0.07 (0.03 to 0.12) | 0.55 (0.05 to 0.89) |
| `raw_stats` | 7 | 0.40 | 0.071 | -21.6% | 0.05 | 0.54 |
| `raw_xml` | 6 | 0.50 | 0.065 | -10.3% | 0.04 | 0.43 |
| store-wide rate | 19 | 0.50 | 0.256 (0.040 to 0.534) | 0 (reference) | 0.11 (0.07 to 0.15) | n/a |
| category rate | 19 | 0.47 (0.18 to 0.73) | 0.251 (0.047 to 0.545) | 1.8% (-30.1% to 22.8%) | 0.10 (0.05 to 0.15) | 0.26 (-0.32 to 0.69) |
| product's own rate | 19 | 0.43 (0.18 to 0.71) | 0.280 (0.046 to 0.603) | -9.4% (-26.1% to 2.9%) | 0.07 (0.04 to 0.13) | 0.37 (-0.33 to 0.83) |
| product's rate, steadied | 19 | 0.36 (0.10 to 0.64) | 0.280 (0.045 to 0.604) | -9.3% (-25.4% to 2.7%) | 0.07 (0.04 to 0.13) | 0.56 (0.07 to 0.85) |
| customer's own rate | 19 | 0.47 (0.20 to 0.75) | 0.297 (0.043 to 0.645) | -15.9% (-29.6% to 0.4%) | 0.12 (0.06 to 0.18) | 0.33 (-0.23 to 0.76) |
| regression, ledger only | 19 | 0.38 (0.13 to 0.63) | 0.279 (0.051 to 0.598) | -9.1% (-48.9% to 9.8%) | 0.12 (0.04 to 0.19) | 0.40 (-0.32 to 0.85) |
| regression, ledger and track record | 19 | 0.35 (0.10 to 0.63) | 0.289 (0.050 to 0.625) | -13.0% (-35.3% to 0.9%) | 0.09 (0.04 to 0.16) | 0.53 (-0.06 to 0.88) |
| true odds (ceiling) | 19 | 0.61 (0.31 to 0.90) | 0.241 (0.036 to 0.555) | 5.8% (-31.2% to 39.9%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 19 | 0.37 | 0.37 | +0.00 (-0.31 to +0.43) | -0.05 (-0.33 to +0.18) | 0.10 | 0.12 |
| `product_only` | 19 | 0.36 | 0.34 | +0.02 (-0.20 to +0.19) | +0.13 (-0.03 to +0.38) | 0.07 | 0.09 |
| `raw` | 19 | 0.42 | 0.43 | -0.01 (-0.18 to +0.18) | +0.04 (-0.18 to +0.34) | 0.09 | 0.12 |
| `full` | 19 | 0.47 | 0.38 | +0.09 (-0.04 to +0.29) | -0.04 (-0.21 to +0.22) | 0.07 | 0.11 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

**Too little data so far** (orders scored: 19). Read nothing into the numbers here.

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 20 | 0 | 880 | 182 / 242 ms (n=19) | 431 |
| `product_only` | 900 | 20 | 0 | 880 | 180 / 306 ms (n=19) | 848 |
| `raw` | 900 | 19 | 0 | 881 | 239 / 443 ms (n=19) | 3,616 |
| `full` | 900 | 19 | 0 | 881 | 294 / 456 ms (n=19) | 4,199 |
| `raw_stats` | 300 | 7 | 0 | 293 | 211 / 420 ms (n=7) | 4,478 |
| `raw_xml` | 300 | 6 | 0 | 294 | 221 / 475 ms (n=6) | 5,173 |
| `persona` | 300 | 7 | 0 | 293 | 351 / 543 ms (n=7) | 5,305 |

- Requests sent, retries included: 96. Input tokens in all: 272,291.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
