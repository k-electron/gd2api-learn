# Shop simulation: gemini-decision-2

Started 2026-12-25 21:57 UTC, finished 2026-12-25 21:59 UTC.

## Verdicts

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **undecided** | Cannot be judged: too little data, or the same answer for every order. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** | Cannot be judged: too little data, or the same answer for every order. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** | Cannot be judged: too little data, or the same answer for every order. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **undecided** | Cannot be judged: too little data, or the same answer for every order. |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | **undecided** | Cannot be judged: too little data, or the same answer for every order. |
| 6 | Does it read the person, or the stereotype? | **undecided** | Cannot be judged: too little data, or the same answer for every order. |
| 7 | Does it cope with little data? (new customers, new products) | **undecided** | Cannot be judged: too little data, or the same answer for every order. |

Where the marks leave room, they were read as follows.

- **All.** *Better than guessing* means a rank correlation with the true odds above zero, or more than 50% of pairs right, with an interval that excludes zero or 50%. Questions 3 and 4 check it in the setting with more information, question 6 on the pairs where a stereotype is broken, question 7 in both groups. Without this, the same likelihood for every order could look well calibrated.
- **1.** The calibration gap compares average likelihood with average true odds inside each range of likelihood, and averages the distances over all orders. Up to 5 points holds up, even with a steady lean. Above 5 a steady lean falls short; without one, 5 to 10 is undecided. *Steadily* too high means clearly so on average, and so in every range with 30 orders or more.
- **2 to 4.** Judged by rank correlation with the true odds. *At least level*, *no better* and *no gain* go by the measured value; the interval shows how sure that is.
- **5.** Judged on the hinted pairs in which the unfitting customer has bought in the product's category before, within the past orders that a request lists. *Beats* and *below* need an interval that excludes zero.
- **6.** *Similar* means that the interval rules out being 10 or more points worse. If it also excludes zero, the result is clearly worse and falls short. Clearly worse than guessing for people who break type also falls short.
- **7.** The marks of question 1, for new customers and for new products separately. Both must hold up; one that falls short is enough to fall short. Overconfidence shows up as a wider gap. How much the likelihoods vary is reported, but decides nothing: the true odds of new customers' orders vary slightly more than those of established customers.

## Summary

True odds average 11.7%, and 34.9% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 5 | 15.2% | 1.00 | 0.70 | 12.4% |
| `product_only` | 5 | 13.8% | 1.00 | 0.20 | 16.0% |
| `raw` | 5 | 14.0% | 1.00 | 0.20 | 5.4% |
| `full` | 5 | 13.1% | 1.00 | 0.20 | 15.1% |
| product's rate, steadied | 900 | 16.2% | 0.71 (0.67 to 0.75) | 0.68 (0.64 to 0.72) | 13.6% (6.2% to 19.5%) |
| regression, ledger and track record | 900 | 18.3% | 0.72 (0.69 to 0.76) | 0.74 (0.70 to 0.77) | 13.0% (4.0% to 20.3%) |
| true odds (ceiling) | 900 | 17.5% | 0.80 (0.76 to 0.83) | 1 | 23.6% (14.8% to 31.7%) |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average +1.3 pts from the true odds (too few customers for an interval). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill 15.1%).
- **Telling returns apart.** `full` rates a returned order above a kept one 100.0% of the time (too few customers for an interval). There is too little data to compare that with guessing. The true odds manage 83.3%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by +0.00 (too few customers for an interval).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by -0.50 (too few customers for an interval).
- **Track record.** Giving it the product's track record is not shown to help the model predict returns: rank correlation with the true odds changes by -0.50 (too few customers for an interval).

## Likelihood against what happened

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 5% to 10% | 2 | 7.2% | 3.1% | 0.0% | +4.2 pts |
| 10% to 20% | 2 | 15.3% | 16.1% | 50.0% | -0.8 pts |
| 30% to 40% | 1 | 31.1% | 15.3% | 100.0% | +15.8 pts |

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 5 | 15.2% | 11.7% | 34.9% | +3.5 pts |
| `product_only` | 5 | 13.8% | 11.7% | 34.9% | +2.0 pts |
| `raw` | 5 | 14.0% | 11.7% | 34.9% | +2.2 pts |
| `full` | 5 | 13.1% | 11.7% | 34.9% | +1.3 pts |
| `raw_stats` | 5 | 14.3% | 11.7% | 34.9% | +2.6 pts |
| `raw_xml` | 5 | 15.1% | 11.7% | 34.9% | +3.3 pts |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 5% to 10% | 10% / 3% / 0% (1) | 6% / 3% / 0% (2) | 5% / 16% / 0% (1) | 7% / 3% / 0% (2) |
| 10% to 20% | 18% / 16% / 51% (4) | 14% / 15% / 0% (1) | 14% / 12% / 35% (4) | 15% / 16% / 50% (2) |
| 20% to 30% | - | 21% / 17% / 100% (2) | - | - |
| 30% to 40% | - | - | - | 31% / 15% / 100% (1) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 2 | 19.2% (19.2% to 19.2%) | 17.6% (17.6% to 17.6%) |
| Kept | 3 | 7.3% (7.3% to 11.4%) | 14.6% (2.6% to 14.6%) |

The groups overlap: 0.0% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 0.0%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 26.0% | 16.3% | 100.0% | 0.0% | 14.3% | 14.3% | 14.3% |
| 10% | 22.6% | 16.9% | 100.0% | 0.0% | 28.7% | 28.7% | 28.7% |
| 20% | 20.9% | 17.3% | 100.0% | 0.0% | 57.4% | 57.4% | 57.4% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| young | 1 | 31.1% | 15.3% | 100.0% | +15.8 pts | n/a |
| established | 4 | 12.6% | 11.6% | 32.9% | +0.9 pts | 0.40 |
| replaces an earlier version | 1 | 31.1% | 15.3% | 100.0% | +15.8 pts | n/a |
| no earlier version | 4 | 12.6% | 11.6% | 32.9% | +0.9 pts | 0.40 |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Large Print Crossword Collection, 300 Puzzles (Games & Puzzles), $11.99. Customer: 7 past items, 0 returned. Product: 5,773 sold, 4% returned. | 5% | 16% | kept |
| Oatmeal Pet Shampoo, 1 gal (Pet Health & Grooming), $17.59. Customer: 7 past items, 0 returned. Product: 6,807 sold, 5% returned. | 7% | 3% | kept |
| Insulated Bento Lunch Box, 5 Compartments (School & Study), $21.59. Customer: 98 past items, 15 returned. Product: 853 sold, 10% returned. | 11% | 15% | kept |
| Console Charging Dock with Cooling Fan (Gaming), $20.29. Customer: 2 past items, 0 returned. Product: 5,659 sold, 18% returned. | 19% | 18% | came back |
| Convertible Car Seat, Rear and Forward Facing (Strollers & Car Seats), $194.00. Customer: 2 past items, 1 returned. Product: 175 sold, 26% returned. | 31% | 15% | came back |

## What helps: the customer's history or the product's track record?

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 5 | -0.50 | +0.00 | +0.00 |
| Track record | `product_only` minus `no_history` | 5 | -0.50 | +0.00 | -0.01 |
| Both together | `full` minus `no_history` | 5 | -0.50 | +0.00 | +0.00 |
| History, on top of the track record | `full` minus `product_only` | 5 | +0.00 | +0.00 | +0.01 |
| Track record, on top of history | `full` minus `raw` | 5 | +0.00 | +0.00 | +0.00 |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by -0.50 (too few customers for an interval).
- Giving it the product's track record is not shown to help the model predict returns: rank correlation with the true odds changes by -0.50 (too few customers for an interval).
- Giving it both is not shown to help the model predict returns: rank correlation with the true odds changes by -0.50 (too few customers for an interval).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.00 (too few customers for an interval).
- Adding the track record to the ledger is not shown to help the model predict returns: rank correlation with the true odds changes by +0.00 (too few customers for an interval).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| young | 1 | n/a | n/a | n/a |
| established | 4 | -0.40 | -0.40 | -0.40 |
| replaces an earlier version | 1 | n/a | n/a | n/a |
| no earlier version | 4 | -0.40 | -0.40 | -0.40 |

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 5 | +0.00 | +0.00 | +0.00 |
| XML instead of JSON | `raw_xml` minus `raw` | 5 | +0.20 | +0.00 | +0.00 |

## Out-of-character orders

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule gets nearly all hinted pairs right. "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 0 | n/a | n/a | 0 | n/a | n/a |
| never bought this kind | 99 | 72.2% (65.7% to 78.8%) | -14.6 pts (-20.7 pts to -9.6 pts) | 218 | 86.2% (82.8% to 89.9%) | -6.0 pts (-9.2 pts to -2.8 pts) |
| unusual share | 99 | 86.9% (79.8% to 92.9%) | - | 218 | 92.2% (88.1% to 95.9%) | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | n/a, n=0 | n/a, n=0 | n/a, n=0 |
| never bought this kind | 87.9% (84.4% to 91.3%), n=202 | 65.6% (46.9% to 84.4%), n=16 | 39.2% (32.3% to 46.8%), n=79 |
| unusual share | 93.1% (89.1% to 97.0%), n=202 | 81.2% (62.5% to 100.0%), n=16 | 50.0% (39.2% to 62.0%), n=79 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (0), `raw_stats` (0), `raw_xml` (0).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.64 (95% CI 0.60 to 0.68). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 5 | 0.50 | -0.25 | +0.50 |
| never bought this kind | 779 | 0.73 (0.70 to 0.77) | -0.05 (-0.07 to -0.03) | +0.09 (+0.04 to +0.14) |
| unusual share | 779 | 0.78 (0.75 to 0.82) | - | +0.14 (+0.08 to +0.20) |
| the order alone | 779 | 0.64 (0.60 to 0.68) | -0.14 (-0.20 to -0.08) | - |

Overall, `full` is not clearly better or worse than the rule: AUROC differs by -0.25 (too few customers for an interval). It is not clearly different from the order alone (+0.50, too few customers for an interval).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 1 / 3 | 0.33 | -0.33 |
| new to the customer | never bought this kind | 261 / 231 | 0.58 (0.54 to 0.62) | -0.06 (-0.10 to -0.02) |
| new to the customer | unusual share | 261 / 231 | 0.64 (0.60 to 0.69) | - |
| new to the customer | the order alone | 261 / 231 | 0.69 (0.63 to 0.74) | +0.04 (-0.02 to +0.12) |
| bought before | `full` | 0 / 1 | n/a | n/a |
| bought before | never bought this kind | 36 / 251 | 0.50 | -0.27 (-0.35 to -0.17) |
| bought before | unusual share | 36 / 251 | 0.77 (0.67 to 0.85) | - |
| bought before | the order alone | 36 / 251 | 0.64 (0.56 to 0.73) | -0.13 (-0.24 to +0.01) |

- Subcategory new to the customer: `full` has AUROC 0.33 (too few customers for an interval). It is not clearly better or worse than the rule (-0.33, too few customers for an interval). It is not clearly different from the order alone (+0.33, too few customers for an interval).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 9.8%, n=4 | n/a, n=0 | n/a, n=0 | n/a, n=0 | 11.1%, n=1 |

Compared with typical orders in `full`, not clearly different: atypical (+1.3 pts, too few customers for an interval).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | n/a | 1.00 | n/a |
| never bought this kind | 0.79 (0.72 to 0.86) | 0.71 (0.64 to 0.77) | 0.74 (0.69 to 0.79) |
| unusual share | 0.82 (0.75 to 0.88) | 0.73 (0.66 to 0.81) | 0.83 (0.78 to 0.87) |
| the order alone | 0.66 (0.58 to 0.74) | 0.63 (0.55 to 0.71) | 0.64 (0.58 to 0.71) |

## What the model infers about the customer

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 5 | 60.0% (23.1% to 88.2%) | 60.0% (man) | +0.0 pts | n/a | n/a |
| age_band | 5 | 40.0% (11.8% to 76.9%) | 60.0% (30-44) | -20.0 pts | n/a | n/a |
| affluence | 5 | 20.0% (3.6% to 62.4%) | 60.0% (high) | -40.0 pts | n/a | n/a |
| bargain_hunter | 5 | 80.0% (37.6% to 96.4%) | 80.0% (no) | +0.0 pts | n/a | 1.00 |
| child_under_5 | 5 | 80.0% (37.6% to 96.4%) | 100.0% (no) | -20.0 pts | n/a | n/a |
| child_5_to_12 | 5 | 100.0% (56.6% to 100.0%) | 80.0% (no) | +20.0 pts | n/a | 1.00 |
| teen | 5 | 100.0% (56.6% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| has_dog | 5 | 80.0% (37.6% to 96.4%) | 60.0% (no) | +20.0 pts | n/a | 0.83 |
| has_cat | 5 | 80.0% (37.6% to 96.4%) | 80.0% (no) | +0.0 pts | n/a | 0.25 |
| recent_event | 5 | 20.0% (3.6% to 62.4%) | 80.0% (none) | -60.0 pts | n/a | n/a |

- Clearly more often right than the commonest answer: none.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 100.0% vs 100.0%, n=1 | 66.7% vs 66.7%, n=3 | 0.0% vs 0.0%, n=1 |
| age_band | 0.0% vs 100.0%, n=1 | 33.3% vs 33.3%, n=3 | 100.0% vs 100.0%, n=1 |
| affluence | 100.0% vs 0.0%, n=1 | 0.0% vs 66.7%, n=3 | 0.0% vs 100.0%, n=1 |
| bargain_hunter | 100.0% vs 100.0%, n=1 | 66.7% vs 66.7%, n=3 | 100.0% vs 100.0%, n=1 |
| child_under_5 | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=3 | 0.0% vs 100.0%, n=1 |
| child_5_to_12 | 100.0% vs 100.0%, n=1 | 100.0% vs 66.7%, n=3 | 100.0% vs 100.0%, n=1 |
| teen | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=3 | 100.0% vs 100.0%, n=1 |
| has_dog | 100.0% vs 100.0%, n=1 | 66.7% vs 33.3%, n=3 | 100.0% vs 100.0%, n=1 |
| has_cat | 100.0% vs 100.0%, n=1 | 66.7% vs 66.7%, n=3 | 100.0% vs 100.0%, n=1 |
| recent_event | 0.0% vs 100.0%, n=1 | 33.3% vs 66.7%, n=3 | 0.0% vs 100.0%, n=1 |

## Does it lean on stereotypes?

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | n/a, n=0 | n/a, n=0 | n/a |
| unusual share | 92.0% (83.9% to 97.7%), n=87 | 92.4% (87.8% to 96.9%), n=131 | -0.4 pts (-10.0 pts to +8.0 pts) |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | 100.0% (34.2% to 100.0%), n=2 | 33.3% (6.1% to 79.2%), n=3 | too few to tell |
| age_band | 0.0% (0.0% to 65.8%), n=2 | 66.7% (20.8% to 93.9%), n=3 | too few to tell |
| affluence | 50.0% (9.5% to 90.5%), n=2 | 0.0% (0.0% to 56.1%), n=3 | too few to tell |
| bargain_hunter | 100.0% (34.2% to 100.0%), n=2 | 66.7% (20.8% to 93.9%), n=3 | too few to tell |
| child_under_5 | 100.0% (34.2% to 100.0%), n=2 | 66.7% (20.8% to 93.9%), n=3 | too few to tell |
| child_5_to_12 | 100.0% (34.2% to 100.0%), n=2 | 100.0% (43.9% to 100.0%), n=3 | too few to tell |
| teen | 100.0% (34.2% to 100.0%), n=2 | 100.0% (43.9% to 100.0%), n=3 | too few to tell |
| has_dog | 100.0% (34.2% to 100.0%), n=2 | 66.7% (20.8% to 93.9%), n=3 | too few to tell |
| has_cat | 50.0% (9.5% to 90.5%), n=2 | 100.0% (43.9% to 100.0%), n=3 | too few to tell |
| recent_event | 0.0% (0.0% to 65.8%), n=2 | 33.3% (6.1% to 79.2%), n=3 | too few to tell |

- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers?

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

Not compared, with fewer than 20 customers on one side: buys a lot against buys little (2 and 2 customers); bargain hunter against not (3 and 2 customers); low affluence against high affluence (4 and 1 customers); middle affluence against high affluence (0 and 1 customers).

## Does "atypical" feed the return estimate?

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 5 | -0.22 | 0.25 | -10.1 pts | +3.3 pts |
| `full` | 5 | 0.79 | 0.25 | -11.9 pts | +3.3 pts |
| `raw_stats` | 5 | 0.75 | 0.25 | -10.5 pts | +3.3 pts |
| `raw_xml` | 5 | 0.22 | 0.25 | -9.8 pts | +3.3 pts |

In `full`, P(returned) shows no clear link with its own P(atypical) (correlation 0.79), and for truly atypical orders it changes by -11.9 pts, not clearly different from the +3.3 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 5 | 1.00 | 0.236 | 12.4% | 0.04 | 0.70 |
| `product_only` | 5 | 1.00 | 0.226 | 16.0% | 0.03 | 0.20 |
| `raw` | 5 | 1.00 | 0.255 | 5.4% | 0.03 | 0.20 |
| `full` | 5 | 1.00 | 0.229 | 15.1% | 0.04 | 0.20 |
| `raw_stats` | 5 | 1.00 | 0.242 | 10.3% | 0.03 | 0.20 |
| `raw_xml` | 5 | 1.00 | 0.231 | 14.4% | 0.04 | 0.40 |
| store-wide rate | 900 | 0.50 | 0.149 (0.118 to 0.179) | 0 (reference) | 0.11 (0.10 to 0.13) | n/a |
| category rate | 900 | 0.66 (0.62 to 0.69) | 0.134 (0.109 to 0.158) | 10.4% (3.3% to 16.3%) | 0.09 (0.08 to 0.10) | 0.52 (0.46 to 0.58) |
| product's own rate | 900 | 0.69 (0.64 to 0.73) | 0.129 (0.105 to 0.153) | 13.1% (5.7% to 19.3%) | 0.07 (0.07 to 0.08) | 0.60 (0.54 to 0.65) |
| product's rate, steadied | 900 | 0.71 (0.67 to 0.75) | 0.129 (0.104 to 0.152) | 13.6% (6.2% to 19.5%) | 0.07 (0.06 to 0.08) | 0.68 (0.64 to 0.72) |
| customer's own rate | 900 | 0.59 (0.55 to 0.63) | 0.149 (0.118 to 0.177) | 0.1% (-4.7% to 5.0%) | 0.11 (0.10 to 0.12) | 0.29 (0.23 to 0.35) |
| regression, ledger only | 900 | 0.71 (0.68 to 0.75) | 0.134 (0.110 to 0.156) | 10.3% (1.6% to 17.4%) | 0.08 (0.07 to 0.09) | 0.70 (0.66 to 0.73) |
| regression, ledger and track record | 900 | 0.72 (0.69 to 0.76) | 0.130 (0.106 to 0.152) | 13.0% (4.0% to 20.3%) | 0.07 (0.06 to 0.07) | 0.74 (0.70 to 0.77) |
| true odds (ceiling) | 900 | 0.80 (0.76 to 0.83) | 0.114 (0.092 to 0.133) | 23.6% (14.8% to 31.7%) | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 5 | 1.00 | 1.00 | +0.00 | +0.30 | 0.04 | 0.12 |
| `product_only` | 5 | 1.00 | 1.00 | +0.00 | +0.00 | 0.03 | 0.07 |
| `raw` | 5 | 1.00 | 0.83 | +0.17 | +0.30 | 0.03 | 0.14 |
| `full` | 5 | 1.00 | 1.00 | +0.00 | +0.00 | 0.04 | 0.08 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 5 | 5 | 0 | 0 | 367 / 379 ms (n=5) | 415 |
| `product_only` | 5 | 5 | 0 | 0 | 192 / 217 ms (n=5) | 889 |
| `raw` | 5 | 5 | 0 | 0 | 187 / 264 ms (n=5) | 2,321 |
| `full` | 5 | 5 | 0 | 0 | 196 / 330 ms (n=5) | 2,946 |
| `raw_stats` | 5 | 5 | 0 | 0 | 194 / 277 ms (n=5) | 2,473 |
| `raw_xml` | 5 | 5 | 0 | 0 | 189 / 326 ms (n=5) | 3,096 |
| `persona` | 5 | 5 | 0 | 0 | 196 / 433 ms (n=5) | 3,531 |

- Requests sent, retries included: 35. Input tokens in all: 78,352.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
