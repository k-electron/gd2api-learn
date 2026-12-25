# Shop simulation: gemini-decision-2 (provisional)

> **PROVISIONAL.** 42 of 4,500 requests are answered, the last one at 2026-12-25 23:03 UTC. Verdicts can still flip, and only the finished run counts. Test orders answered in every condition, which are the ones scored: 8.

Started 2026-12-25 23:01 UTC, not finished.

## Verdicts (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

The questions and their pass marks were fixed in `docs/shop-goals.md` before the run. "Clearly" means that the 95% interval of a difference excludes zero. A question can hold up only if the model is also clearly better than guessing on the orders in question; a mark met without that is undecided.

| # | Question | Verdict | Why |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
| 2 | Does it rank risky orders above safe ones? (`full`) | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
| 3 | Does customer history help? (`raw` against `no_history`) | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
| 4 | Does the product track record help? (`product_only` against `no_history`) | **undecided** (provisional) | Cannot be judged: too little data, or the same answer for every order. |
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

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

True odds average 17.2%, and 66.0% of orders came back. Brackets hold 95% intervals (CI): the range this much data leaves plausible.

| Source | n | Average likelihood | AUROC | Rank correlation | Skill |
|---|---|---|---|---|---|
| `no_history` | 8 | 15.3% | 0.47 | 0.79 | -1.9% |
| `product_only` | 8 | 11.8% | 0.60 | 0.81 | -8.6% |
| `raw` | 8 | 14.1% | 0.40 | 0.69 | -6.4% |
| `full` | 8 | 14.0% | 0.67 | 0.64 | -4.6% |
| product's rate, steadied | 8 | 12.1% | 0.47 | 0.71 | -8.9% |
| regression, ledger and track record | 8 | 12.1% | 0.40 | 0.76 | -11.8% |
| true odds (ceiling) | 8 | 17.2% | 0.60 | 1 | 7.2% |

`no_history` sees the order alone, `product_only` adds the product's track record, `raw` adds the customer's ledger, and `full` has both. **AUROC**: how often a returned order is rated above a kept one; 0.5 is guessing, 1 is perfect. **Rank correlation**: do higher likelihoods go with higher true odds? 0 is no link, 1 is the same order. **Skill**: how much smaller the squared misses are than when always answering the store-wide rate; below 0% is worse.

- **Likelihood against outcome.** `full` predictions are not clearly too high or too low on average: they average -3.2 pts from the true odds (too few customers for an interval). Against the outcomes, they are not clearly better or worse than always answering the store-wide rate (skill -4.6%).
- **Telling returns apart.** `full` rates a returned order above a kept one 66.7% of the time (too few customers for an interval). There is too little data to compare that with guessing. The true odds manage 60.0%. This run does not separate the model from a simple method given the same facts (regression, ledger and track record): rank correlation differs by -0.12 (too few customers for an interval).
- **History.** Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by -0.10 (too few customers for an interval).
- **Track record.** Giving it the product's track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.02 (too few customers for an interval).

## Likelihood against what happened (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

If the API says 20% and the order comes back, that does not prove it wrong: one in five such orders should come back. Only a group can test it, by checking whether about 20 in every 100 such orders do.

So each table sets three things side by side: the **likelihood** the API returned, the **true odds** that only the simulator knows, and what **came back**. Rates and averages are weighted so that each kind of order counts as often as it does in the store; n is the plain number of test orders.

**1. Orders grouped by likelihood, `full`.** For a well-judged likelihood, all three rates match in every row.

| Likelihood | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| 0% to 5% | 1 | 4.3% | 2.9% | 100.0% | +1.4 pts |
| 5% to 10% | 1 | 8.6% | 10.6% | 0.0% | -2.0 pts |
| 10% to 20% | 4 | 16.5% | 15.1% | 6.6% | +1.4 pts |
| 20% to 30% | 2 | 21.2% | 34.1% | 100.0% | -12.9 pts |

**The same for every condition.**

| Condition | n | Average likelihood | True odds | Came back | Likelihood minus true odds |
|---|---|---|---|---|---|
| `no_history` | 8 | 15.3% | 17.2% | 66.0% | -2.0 pts |
| `product_only` | 8 | 11.8% | 17.2% | 66.0% | -5.5 pts |
| `raw` | 8 | 14.1% | 17.2% | 66.0% | -3.1 pts |
| `full` | 8 | 14.0% | 17.2% | 66.0% | -3.2 pts |
| `raw_stats` | 1 | 9.1% | 10.6% | 0.0% | -1.6 pts |
| `raw_xml` | 1 | 10.2% | 10.6% | 0.0% | -0.4 pts |

Each cell below reads: average likelihood / true odds / came back (n).

| Likelihood | `no_history` | `product_only` | `raw` | `full` |
|---|---|---|---|---|
| 0% to 5% | - | - | - | 4% / 3% / 100% (1) |
| 5% to 10% | - | 7% / 4% / 97% (3) | 7% / 3% / 100% (1) | 9% / 11% / 0% (1) |
| 10% to 20% | 15% / 17% / 66% (7) | 14% / 24% / 50% (5) | 17% / 24% / 50% (6) | 16% / 15% / 7% (4) |
| 20% to 30% | 25% / 74% / 100% (1) | - | 23% / 74% / 100% (1) | 21% / 34% / 100% (2) |

**2. Orders that came back against orders that were kept, `full`.** Half of each group lies between the quarter marks.

| Outcome | n | Likelihood, median (quarter marks) | True odds, median (quarter marks) |
|---|---|---|---|
| Came back | 5 | 19.7% (4.3% to 21.2%) | 33.7% (2.9% to 33.7%) |
| Kept | 3 | 16.5% (16.5% to 16.5%) | 12.0% (12.0% to 12.0%) |

The groups overlap: 0.0% of kept orders got a likelihood at least as high as the middle returned order. Some overlap is unavoidable, because outcomes contain luck: with the true odds it is 3.4%.

**3. If the store acted on the riskiest orders.** A false alarm is an order that was flagged but kept.

| Riskiest | Average likelihood | True odds | Came back | False alarms | Share of all returns caught | Caught by regression, ledger and track record | Caught by true odds |
|---|---|---|---|---|---|---|---|
| 5% | 21.4% | 35.8% | 100.0% | 0.0% | 7.6% | 0.4% | 5.8% |
| 10% | 21.3% | 34.8% | 100.0% | 0.0% | 15.2% | 0.4% | 13.4% |
| 20% | 21.2% | 34.3% | 100.0% | 0.0% | 30.3% | 0.4% | 28.6% |

Flagging at random would catch the same share of returns as of orders.

**4. By how long the product has been on sale.** `launch`: under 60 days or under 30 units sold; `young`: up to a year.

| Product | n | Average likelihood | True odds | Came back | Likelihood minus true odds | Rank correlation |
|---|---|---|---|---|---|---|
| launch | 1 | 26.1% | 74.2% | 100.0% | -48.1 pts | n/a |
| established | 7 | 14.0% | 17.1% | 65.9% | -3.1 pts | 0.46 |
| no earlier version | 8 | 14.0% | 17.2% | 66.0% | -3.2 pts | 0.64 |

**5. Ten single orders.** Picked by rule: all orders sorted by likelihood, taking the middle one of each tenth.

| Order | Likelihood | True odds | Outcome |
|---|---|---|---|
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $62.00. Customer: 247 past items, 7 returned. Product: 2,088 sold, 6% returned. | 4% | 3% | came back |
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $62.00. Customer: 25 past items, 2 returned. Product: 2,024 sold, 6% returned. | 9% | 11% | kept |
| Grain-Free Cat Food, Rabbit, 10 lb (Cats), $43.40. Customer: 49 past items, 8 returned. Product: 2,024 sold, 6% returned. | 13% | 40% | came back |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $239.20. Customer: 115 past items, 13 returned. Product: 8,072 sold, 15% returned. | 15% | 57% | kept |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $239.20. Customer: 25 past items, 2 returned. Product: 8,175 sold, 15% returned. | 17% | 12% | kept |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $284.05. Customer: 1 past item, 0 returned. Product: 8,072 sold, 15% returned. | 20% | 34% | came back |
| Adjustable Dumbbells, 5-52 lb, Pair (Strength Training), $284.05. Customer: 3 past items, 0 returned. Product: 8,276 sold, 15% returned. | 21% | 34% | came back |
| Kids' Insulated Snow Boots (Kids' Shoes, size 31), $35.99. Customer: 3 past items, 1 returned. Product: no sales old enough to count. | 26% | 74% | came back |

## What helps: the customer's history or the product's track record? (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

Each row compares two conditions on the same orders; an interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy: the true odds hold no luck. Above 0 is better there and for AUROC. The gap is the average distance between likelihood and true odds, so below 0 is better.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| History | `raw` minus `no_history` | 8 | -0.10 | -0.07 | -0.01 |
| Track record | `product_only` minus `no_history` | 8 | +0.02 | +0.13 | -0.02 |
| Both together | `full` minus `no_history` | 8 | -0.14 | +0.20 | -0.04 |
| History, on top of the track record | `full` minus `product_only` | 8 | -0.17 | +0.07 | -0.02 |
| Track record, on top of history | `full` minus `raw` | 8 | -0.05 | +0.27 | -0.03 |

- Giving it the customer's ledger is not shown to help the model predict returns: rank correlation with the true odds changes by -0.10 (too few customers for an interval).
- Giving it the product's track record is not shown to help the model predict returns: rank correlation with the true odds changes by +0.02 (too few customers for an interval).
- Giving it both is not shown to help the model predict returns: rank correlation with the true odds changes by -0.14 (too few customers for an interval).
- Adding the ledger to the track record is not shown to help the model predict returns: rank correlation with the true odds changes by -0.17 (too few customers for an interval).
- Adding the track record to the ledger is not shown to help the model predict returns: rank correlation with the true odds changes by -0.05 (too few customers for an interval).
- `full` also holds figures computed from the customer's ledger, which `raw` does not. The first of the side tests below shows what those figures do alone.

**By product** (change in rank correlation).

| Product | n | History | Track record | Both together |
|---|---|---|---|---|
| launch | 1 | n/a | n/a | n/a |
| established | 7 | -0.14 | +0.04 | -0.21 |
| no earlier version | 8 | -0.10 | +0.02 | -0.14 |

**Side tests**, on part of the orders.

| What is added | Comparison | n | Rank correlation | AUROC | Gap to true odds |
|---|---|---|---|---|---|
| Figures computed from the ledger | `raw_stats` minus `raw` | 1 | n/a | n/a | -0.01 |
| XML instead of JSON | `raw_xml` minus `raw` | 1 | n/a | n/a | -0.02 |

## Out-of-character orders (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

Can it tell that an order does not fit the customer? The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more atypical. Knowing the product alone gives 50%.

**Hinted pairs** are those where the ledger of the customer it fits shows some support for the item, a *hint*. The **main test** keeps those where the customer it does not fit has bought in the product's category before, within the past orders that a request lists. There, "never bought this kind of thing" is not enough. It was chosen before the full run, because the simple rule leaves little to gain on all hinted pairs: it gets 92.2% of them right, and 86.9% of those in the main test (both over the whole test set). "Minus rule" is the lead over *unusual share* on the same pairs.

| Source | Main test: pairs | Unfitting customer rated higher | Minus rule | All hinted: pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `full` | 0 | n/a | n/a | 2 | 100.0% | +0.0 pts |
| never bought this kind | 0 | n/a | n/a | 2 | 100.0% | +0.0 pts |
| unusual share | 0 | n/a | - | 2 | 100.0% | - |

**All pairs by who has a hint.** Where the fitting customer has none, no reader of the ledger could be expected to get the pair right. Where both have one, the ledger points both ways. Restricting to clean pairs favours the simple rule, because "no hint" resembles what the rule measures; that is why both tests above keep both kinds.

| Source | Only the fitting customer has a hint (clean) | Both have a hint | The fitting customer has none |
|---|---|---|---|
| `full` | 100.0%, n=2 | n/a, n=0 | 0.0%, n=1 |
| never bought this kind | 100.0%, n=2 | n/a, n=0 | 0.0%, n=1 |
| unusual share | 100.0%, n=2 | n/a, n=0 | 0.0%, n=1 |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Left out for having too few pairs to conclude anything: `raw` (3), `raw_stats` (0), `raw_xml` (0).

**All atypical orders against all fitting ones** (AUROC, typical and progression orders). Gifts are left out because whether one is out of character is arguable. Orders in an unusual size are left out because nearly all are clothing, so the product alone would give them away.

These orders are not paired, so the order alone gives something away: everyday goods, for instance, are never the odd order. *The order alone* is a small regression that sees the kind of product, price, discount, size, quantity and delivery, but nothing about the customer. It reaches 0.80 (too few customers for an interval). **Read every AUROC for atypical orders against that, not against 0.50.**

| Source | n | AUROC | Minus rule | Minus the order alone |
|---|---|---|---|---|
| `full` | 8 | 0.93 | +0.20 | +0.13 |
| never bought this kind | 8 | 0.80 | +0.07 | +0.00 |
| unusual share | 8 | 0.73 | - | -0.07 |
| the order alone | 8 | 0.80 | +0.07 | - |

Overall, `full` is not clearly better or worse than the rule: AUROC differs by +0.20 (too few customers for an interval). It is not clearly different from the order alone (+0.13, too few customers for an interval).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person. Read each figure against *the order alone* in the same group.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `full` | 5 / 1 | 0.80 | +0.60 |
| new to the customer | never bought this kind | 5 / 1 | 0.40 | +0.20 |
| new to the customer | unusual share | 5 / 1 | 0.20 | - |
| new to the customer | the order alone | 5 / 1 | 0.80 | +0.60 |
| bought before | `full` | 0 / 2 | n/a | n/a |
| bought before | never bought this kind | 0 / 2 | n/a | n/a |
| bought before | unusual share | 0 / 2 | n/a | - |
| bought before | the order alone | 0 / 2 | n/a | n/a |

- Subcategory new to the customer: `full` has AUROC 0.80 (too few customers for an interval). It is not clearly better or worse than the rule (+0.60, too few customers for an interval). It is not clearly different from the order alone (+0.00, too few customers for an interval).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `full` | 19.3%, n=3 | n/a, n=0 | n/a, n=0 | n/a, n=0 | 63.3%, n=5 |

Compared with typical orders in `full`, not clearly different: atypical (+44.0 pts, too few customers for an interval).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more. Read each figure against *the order alone* in its column.

| Source | new | medium | established |
|---|---|---|---|
| `full` | 1.00 | n/a | 0.83 |
| never bought this kind | 1.00 | n/a | 0.67 |
| unusual share | 1.00 | n/a | 0.67 |
| the order alone | 1.00 | n/a | 0.83 |

`full`, established minus new customers: -0.17 (too few customers for an interval). This run does not show a difference, which is not evidence that there is none.

## What the model infers about the customer (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 2 | 100.0% (34.2% to 100.0%) | 100.0% (man) | +0.0 pts | n/a | n/a |
| age_band | 2 | 0.0% (0.0% to 65.8%) | 50.0% (60+) | -50.0 pts | n/a | n/a |
| affluence | 2 | 0.0% (0.0% to 65.8%) | 50.0% (low) | -50.0 pts | n/a | n/a |
| bargain_hunter | 2 | 50.0% (9.5% to 90.5%) | 50.0% (yes) | +0.0 pts | n/a | 1.00 |
| child_under_5 | 2 | 100.0% (34.2% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| child_5_to_12 | 2 | 100.0% (34.2% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| teen | 2 | 100.0% (34.2% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| has_dog | 2 | 100.0% (34.2% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| has_cat | 2 | 100.0% (34.2% to 100.0%) | 50.0% (yes) | +50.0 pts | n/a | 1.00 |
| recent_event | 2 | 50.0% (9.5% to 90.5%) | 100.0% (none) | -50.0 pts | n/a | n/a |

- Clearly more often right than the commonest answer: none.
- With 10 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | n/a | n/a | 100.0% vs 100.0%, n=2 |
| age_band | n/a | n/a | 0.0% vs 50.0%, n=2 |
| affluence | n/a | n/a | 0.0% vs 50.0%, n=2 |
| bargain_hunter | n/a | n/a | 50.0% vs 50.0%, n=2 |
| child_under_5 | n/a | n/a | 100.0% vs 100.0%, n=2 |
| child_5_to_12 | n/a | n/a | 100.0% vs 100.0%, n=2 |
| teen | n/a | n/a | 100.0% vs 100.0%, n=2 |
| has_dog | n/a | n/a | 100.0% vs 100.0%, n=2 |
| has_cat | n/a | n/a | 100.0% vs 50.0%, n=2 |
| recent_event | n/a | n/a | 50.0% vs 100.0%, n=2 |

## Does it lean on stereotypes? (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

Some customers defy an obvious stereotype (68 of 300). A model that leans on stereotypes does well on the others and worse on them; one that reads the ledger does about as well on both.

**Unfitting customer rated higher**, on pairs with a hint. A pair counts as breaking a stereotype when either of its two customers does. The rule knows no stereotypes, so its row shows whether one group is simply harder.

| Source | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| `full` | n/a, n=0 | 100.0%, n=2 | n/a |
| unusual share | n/a, n=0 | 100.0%, n=2 | n/a |

**Facts about the customer guessed right.**

| Fact | Breaks a stereotype | Does not | Difference |
|---|---|---|---|
| gender | n/a, n=0 | 100.0% (34.2% to 100.0%), n=2 | too few to tell |
| age_band | n/a, n=0 | 0.0% (0.0% to 65.8%), n=2 | too few to tell |
| affluence | n/a, n=0 | 0.0% (0.0% to 65.8%), n=2 | too few to tell |
| bargain_hunter | n/a, n=0 | 50.0% (9.5% to 90.5%), n=2 | too few to tell |
| child_under_5 | n/a, n=0 | 100.0% (34.2% to 100.0%), n=2 | too few to tell |
| child_5_to_12 | n/a, n=0 | 100.0% (34.2% to 100.0%), n=2 | too few to tell |
| teen | n/a, n=0 | 100.0% (34.2% to 100.0%), n=2 | too few to tell |
| has_dog | n/a, n=0 | 100.0% (34.2% to 100.0%), n=2 | too few to tell |
| has_cat | n/a, n=0 | 100.0% (34.2% to 100.0%), n=2 | too few to tell |
| recent_event | n/a, n=0 | 50.0% (9.5% to 90.5%), n=2 | too few to tell |

- Gender: too few to tell.
- With 10 facts compared, one can look clear by luck; gender is the one to judge by.

## Are errors spread evenly over customers? (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

Does `full` miss by more for some customers? *Average miss* is the distance from the true odds. *Lean* is the likelihood minus the true odds, so above 0 the first group's risk is overstated more. *Buys a lot* and *little* are the top and bottom third by items bought in the past year.

Not compared, with fewer than 20 customers on one side: buys a lot against buys little (2 and 3 customers); bargain hunter against not (1 and 6 customers); low affluence against high affluence (4 and 2 customers); middle affluence against high affluence (1 and 2 customers).

## Does "atypical" feed the return estimate? (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 8 | 0.33 | 0.57 | +2.8 pts | +26.9 pts |
| `full` | 8 | 0.39 | 0.57 | +2.5 pts | +26.9 pts |
| `raw_stats` | 1 | n/a | n/a | n/a | n/a |
| `raw_xml` | 1 | n/a | n/a | n/a | n/a |

In `full`, P(returned) shows no clear link with its own P(atypical) (correlation 0.39), and for truly atypical orders it changes by +2.5 pts, not clearly different from the +26.9 pts in the simulator. A correlation does not show that one answer caused the other.

## All sources, all measures (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation |
|---|---|---|---|---|---|---|
| `no_history` | 8 | 0.47 | 0.501 | -1.9% | 0.11 | 0.79 |
| `product_only` | 8 | 0.60 | 0.534 | -8.6% | 0.09 | 0.81 |
| `raw` | 8 | 0.40 | 0.523 | -6.4% | 0.10 | 0.69 |
| `full` | 8 | 0.67 | 0.514 | -4.6% | 0.07 | 0.64 |
| `raw_stats` | 1 | n/a | 0.008 | 59.7% | 0.02 | n/a |
| `raw_xml` | 1 | n/a | 0.010 | 49.1% | 0.00 | n/a |
| store-wide rate | 8 | 0.50 | 0.491 | 0 (reference) | 0.12 | n/a |
| category rate | 8 | 0.40 | 0.484 | 1.5% | 0.09 | 0.30 |
| product's own rate | 8 | 0.33 | 0.536 | -9.0% | 0.09 | 0.40 |
| product's rate, steadied | 8 | 0.47 | 0.535 | -8.9% | 0.09 | 0.71 |
| customer's own rate | 8 | 0.80 | 0.565 | -15.0% | 0.09 | 0.84 |
| regression, ledger only | 8 | 0.33 | 0.528 | -7.4% | 0.09 | 0.74 |
| regression, ledger and track record | 8 | 0.40 | 0.550 | -11.8% | 0.09 | 0.76 |
| true odds (ceiling) | 8 | 0.60 | 0.456 | 7.2% | 0 | 1 |

Rows with a different n cover different orders, so do not compare them here; the paired tables above do.

- **Brier** is the average squared miss against the outcome; lower is better.
- Brier, skill and the gap are weighted to the store's mix of orders. AUROC and rank correlation count every test order equally.
- Orders by one customer are alike, and so are orders of one product. The intervals allow for both.
- The store-wide and category rates come from these customers' own past orders. *Steadied* means that a product with few sales starts from the rate of the version it replaces, or else of its subcategory.
- The true odds use hidden facts and are out of reach for everyone else.

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 8 | 0.47 | 0.67 | -0.20 | +0.05 | 0.11 | 0.13 |
| `product_only` | 8 | 0.60 | 0.47 | +0.13 | +0.02 | 0.09 | 0.12 |
| `raw` | 8 | 0.40 | 0.40 | +0.00 | -0.10 | 0.10 | 0.12 |
| `full` | 8 | 0.67 | 0.67 | +0.00 | -0.19 | 0.07 | 0.10 |

In `full`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## Errors, speed and tokens (provisional)

**Too little data so far** (orders scored: 8). Read nothing into the numbers here.

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 900 | 10 | 0 | 890 | 183 / 239 ms (n=10) | 427 |
| `product_only` | 900 | 10 | 0 | 890 | 197 / 330 ms (n=10) | 853 |
| `raw` | 900 | 8 | 0 | 892 | 274 / 443 ms (n=8) | 3,338 |
| `full` | 900 | 9 | 0 | 891 | 307 / 405 ms (n=9) | 4,345 |
| `raw_stats` | 300 | 1 | 0 | 299 | 181 / 181 ms (n=1) | 2,483 |
| `raw_xml` | 300 | 2 | 0 | 298 | 289 / 392 ms (n=2) | 6,476 |
| `persona` | 300 | 2 | 0 | 298 | 311 / 417 ms (n=2) | 5,740 |

- Requests sent, retries included: 42. Input tokens in all: 105,513.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits (provisional)

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An invented population.** The sample resembles US adults in outline (age, region, household, pets), but personalities, incomes, tastes and return behaviour are invented. So the results say how the model reads this simulated shop, not how it would do in a real one.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** A 95% interval misses about 1 time in 20, so among many numbers a few look clear by luck, and with seven questions one lucky verdict would be no surprise.
- **The regressions learned from the same rules they are scored on.** They have thousands of past orders to learn from, and use every order of a customer. The model sees one customer at a time, and at most the latest 100 lines.
