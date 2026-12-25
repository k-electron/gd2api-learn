# Shop simulation: gemini-decision-2

Started 2026-12-25 18:56 UTC, finished 2026-12-25 18:58 UTC.

## Summary

How well each source predicts whether an order is returned. Brackets hold 95% intervals.

| Source | n | AUROC | Brier | Skill | Gap to true odds | Rank correlation with true odds |
|---|---|---|---|---|---|---|
| `no_history` | 6 | n/a | 0.019 | 11.5% | 0.03 | 0.60 |
| `raw` | 6 | n/a | 0.009 | 55.6% | 0.04 | 0.77 |
| `raw_stats` | 6 | n/a | 0.012 | 45.4% | 0.02 | 0.83 |
| `raw_xml` | 6 | n/a | 0.009 | 59.9% | 0.04 | 0.60 |
| store-wide rate | 750 | 0.50 | 0.138 (0.112 to 0.165) | 0 (reference) | 0.08 (0.08 to 0.09) | n/a |
| category rate | 750 | 0.65 (0.61 to 0.70) | 0.135 (0.109 to 0.161) | 2.5% (-2.1% to 6.9%) | 0.06 (0.05 to 0.06) | 0.58 (0.52 to 0.63) |
| customer's own rate | 750 | 0.51 (0.47 to 0.55) | 0.137 (0.113 to 0.163) | 0.9% (-3.7% to 5.1%) | 0.09 (0.08 to 0.10) | 0.17 (0.10 to 0.23) |
| logistic regression | 750 | 0.67 (0.63 to 0.72) | 0.129 (0.105 to 0.156) | 6.3% (1.2% to 11.0%) | 0.05 (0.04 to 0.05) | 0.62 (0.56 to 0.67) |
| ceiling (true odds) | 750 | 0.78 (0.75 to 0.82) | 0.122 (0.099 to 0.146) | 11.7% (5.6% to 17.4%) | 0 | 1 |

Rows with a different n cover different checkouts, so compare them with the paired table under "Does history help?", not here.

- **Source**: `no_history`, `raw`, `raw_stats` and `raw_xml` are the model, given no customer history, the full purchase ledger, the ledger plus computed figures, and the ledger as XML. The other rows are simple methods that use the same store data. The ceiling uses hidden facts and is out of reach for all of them.
- **True odds**: the simulator gives every order its own chance of return, then draws the outcome. An order with 30% odds may or may not come back, so outcomes contain luck. Comparing with the odds removes that luck.
- **AUROC**: how often a returned order is rated above a kept one. 0.5 is guessing, 1 is perfect.
- **Brier**: average squared miss against the outcome; lower is better. **Skill** is how much lower than always answering the store-wide rate: 0% is no gain, negative is worse.
- **Gap to true odds**: average distance between the prediction and the true odds; 0 is perfect.
- **Rank correlation**: do higher predictions go with higher true odds? 0 is no link, 1 is the same order.
- **95% interval (CI)**: the range of values this much data leaves plausible. Customers, not orders, are resampled, because one customer's orders are alike.
- Brier, skill and the gap are weighted so that each kind of order counts as often as it happens in the store. AUROC and rank correlation count every test order equally.

**In short**

- **Against a simple method.** This run does not separate the model from a small logistic regression on the store's past orders: rank correlation with the true odds differs by +0.00 (too few customers for an interval).
- **Purchase history.** This run does not show that the ledger helps the model predict returns: with it, rank correlation with the true odds changes by +0.17 (too few customers for an interval).
- **Size of the predictions.** `raw` predictions are not clearly too high or too low on average: they average -2.7 pts from the true odds (too few customers for an interval). By Brier score they are not clearly better or worse than always answering the store-wide rate (skill 55.6%, too few customers for an interval).

## Out-of-character orders

Can it tell that an order does not fit the customer? AUROC leaves gifts out, because whether a gift is out of character is arguable. The pair test takes one product ordered by two customers, one it fits and one it does not, so knowing the product alone gives 50%. "Minus rule" is the lead over *unusual share* on the same orders.

| Source | n | AUROC | Minus rule | Pairs | Unfitting customer rated higher | Minus rule |
|---|---|---|---|---|---|---|
| `raw` | 5 | 1.00 | +0.17 | 0 | n/a | n/a |
| `raw_stats` | 5 | 1.00 | +0.17 | 0 | n/a | n/a |
| `raw_xml` | 5 | 1.00 | +0.17 | 0 | n/a | n/a |
| never bought this kind | 662 | 0.77 (0.74 to 0.81) | -0.05 (-0.07 to -0.03) | 296 | 78.2% (74.3% to 82.0%) | -4.2 pts (-7.6 pts to -0.8 pts) |
| unusual share | 662 | 0.82 (0.79 to 0.86) | - | 296 | 82.4% (77.7% to 87.3%) | - |

*Never bought this kind* asks only whether the customer has bought in this category and subcategory before. *Unusual share* compares how often they buy there with how often other shoppers do. Seldom having bought a kind of thing is partly what out of character means, so this rule is a strong opponent by construction.

Overall, `raw` is not clearly better or worse than the rule: AUROC differs by +0.17 (too few customers for an interval).

**Is this kind of thing new to the customer?** Atypical against typical and progression orders (AUROC), split by whether the customer has bought in the subcategory before. When it is new, the ledger holds no direct answer: the rule can only go by the wider category and the length of the history. Telling a natural next step from an odd one there takes some idea of the person.

| Subcategory | Source | Atypical / fitting orders | AUROC | Minus rule |
|---|---|---|---|---|
| new to the customer | `raw` | 3 / 1 | 1.00 | +0.33 |
| new to the customer | `raw_stats` | 3 / 1 | 1.00 | +0.33 |
| new to the customer | `raw_xml` | 3 / 1 | 1.00 | +0.33 |
| new to the customer | never bought this kind | 271 / 149 | 0.58 (0.53 to 0.63) | -0.11 (-0.17 to -0.06) |
| new to the customer | unusual share | 271 / 149 | 0.69 (0.64 to 0.75) | - |
| bought before | `raw` | 0 / 1 | n/a | n/a |
| bought before | `raw_stats` | 0 / 1 | n/a | n/a |
| bought before | `raw_xml` | 0 / 1 | n/a | n/a |
| bought before | never bought this kind | 25 / 182 | 0.50 | -0.32 (-0.39 to -0.24) |
| bought before | unusual share | 25 / 182 | 0.82 (0.74 to 0.89) | - |

- Subcategory new to the customer: `raw` has AUROC 1.00 (too few customers for an interval). There is too little data to compare that with guessing. It is not clearly better or worse than the rule (+0.33, too few customers for an interval).

**Average P(atypical) by kind of order.** Ideally only the last column is high; gifts are arguable.

| Condition | typical | progression | gift | size_slip | atypical |
|---|---|---|---|---|---|
| `raw` | 4.2%, n=2 | n/a, n=0 | 5.4%, n=1 | n/a, n=0 | 48.0%, n=3 |
| `raw_stats` | 4.7%, n=2 | n/a, n=0 | 5.9%, n=1 | n/a, n=0 | 43.3%, n=3 |
| `raw_xml` | 5.5%, n=2 | n/a, n=0 | 8.4%, n=1 | n/a, n=0 | 53.3%, n=3 |

Compared with typical orders in `raw`, not clearly different: gift (+1.3 pts, too few customers for an interval), atypical (+43.8 pts, too few customers for an interval).

**By how long the customer has shopped here** (AUROC). New customers have 1-3 past orders, medium 4-15, established 16 or more.

| Source | new | medium | established |
|---|---|---|---|
| `raw` | n/a | n/a | 1.00 |
| `raw_stats` | n/a | n/a | 1.00 |
| `raw_xml` | n/a | n/a | 1.00 |
| never bought this kind | 0.71 (0.61 to 0.80) | 0.81 (0.76 to 0.87) | 0.80 (0.75 to 0.85) |
| unusual share | 0.76 (0.63 to 0.86) | 0.84 (0.79 to 0.90) | 0.84 (0.78 to 0.89) |

## Does history help?

Each row compares two conditions on the same checkouts. An interval that includes 0 means no clear difference. Rank correlation is the measure to judge by, chosen before the run, because it is the least noisy; with five measures, one can look clear by luck. For AUROC and rank correlation, above 0 favours the first condition; for gap and Brier, below 0 does.

| Comparison | n | Rank correlation | Returned AUROC | Gap to true odds | Brier | Atypical AUROC |
|---|---|---|---|---|---|---|
| `raw` minus `no_history` | 6 | +0.17 | n/a | +0.01 | -0.009 | n/a |
| `raw_stats` minus `raw` | 6 | +0.06 | n/a | -0.01 | +0.002 | +0.00 |
| `raw_xml` minus `raw` | 6 | -0.17 | n/a | +0.00 | -0.001 | +0.00 |

- This run does not show that the ledger helps the model predict returns: with it, rank correlation with the true odds changes by +0.17 (too few customers for an interval).
- Adding computed figures to the ledger makes no clear difference to the return predictions (+0.06, too few customers for an interval).
- Sending XML instead of JSON makes no clear difference to the return predictions (-0.17, too few customers for an interval).
- `no_history` was not asked about atypical orders, so it has no atypical score.

## Are the return predictions the right size?

When the model says 30%, do about 30% come back? Orders are weighted to the store's normal mix.

| Condition | n | Average prediction | Actually returned | True odds | Prediction minus true odds |
|---|---|---|---|---|---|
| `no_history` | 6 | 13.0% | 0.0% | 12.0% | +1.0 pts |
| `raw` | 6 | 9.2% | 0.0% | 12.0% | -2.7 pts |
| `raw_stats` | 6 | 9.8% | 0.0% | 12.0% | -2.2 pts |
| `raw_xml` | 6 | 8.6% | 0.0% | 12.0% | -3.4 pts |

- `no_history` predictions are not clearly too high or too low on average: they average +1.0 pts from the true odds (too few customers for an interval).
- `raw` predictions are not clearly too high or too low on average: they average -2.7 pts from the true odds (too few customers for an interval).
- `raw_stats` predictions are not clearly too high or too low on average: they average -2.2 pts from the true odds (too few customers for an interval).
- `raw_xml` predictions are not clearly too high or too low on average: they average -3.4 pts from the true odds (too few customers for an interval).

**`raw` in detail.** Orders sorted by prediction and split into groups of about equal size. In a well-calibrated model the prediction matches the last two columns in every row.

| Predicted | n | Average prediction | Actually returned | True odds |
|---|---|---|---|---|
| 6.3% to 6.3% | 1 | 6.3% | 0.0% | 5.2% |
| 10.1% to 10.1% | 1 | 10.1% | 0.0% | 13.5% |
| 11.9% to 13.0% | 2 | 12.0% | 0.0% | 20.3% |
| 16.3% to 16.3% | 1 | 16.3% | 0.0% | 34.7% |
| 26.4% to 26.4% | 1 | 26.4% | 0.0% | 27.9% |

**Yes/no question or 5-level risk score?** The model was asked both in one request.

| Condition | n | AUROC, yes/no | AUROC, risk score | Difference | Difference in rank correlation | Gap to true odds, yes/no | Gap to true odds, risk score |
|---|---|---|---|---|---|---|---|
| `no_history` | 6 | n/a | n/a | n/a | +0.11 | 0.03 | 0.11 |
| `raw` | 6 | n/a | n/a | n/a | +0.06 | 0.04 | 0.09 |
| `raw_stats` | 6 | n/a | n/a | n/a | +0.17 | 0.02 | 0.08 |
| `raw_xml` | 6 | n/a | n/a | n/a | -0.11 | 0.04 | 0.08 |

In `raw`, AUROC does not separate the two. Each risk level covers a fifth of the scale from 0% to 100%, so the score is turned into a chance in a straight line for the gap.

## What the model infers about the customer

Can the model work out who the customer is from the ledger? The bar is not 50%: if 90% of customers have no cat, always saying "no cat" is right 90% of the time without looking.

| Fact | n | Right | Always saying the commonest answer | Difference | Balanced accuracy (any fixed answer) | AUROC |
|---|---|---|---|---|---|---|
| gender | 6 | 50.0% (18.8% to 81.2%) | 50.0% (woman) | +0.0 pts | n/a | n/a |
| age_band | 6 | 16.7% (3.0% to 56.4%) | 50.0% (30-44) | -33.3 pts | n/a | n/a |
| child_under_5 | 6 | 100.0% (61.0% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| child_5_to_12 | 6 | 100.0% (61.0% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| teen | 6 | 100.0% (61.0% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| has_dog | 6 | 100.0% (61.0% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| has_cat | 6 | 100.0% (61.0% to 100.0%) | 100.0% (no) | +0.0 pts | n/a | n/a |
| recent_event | 6 | 66.7% (30.0% to 90.3%) | 100.0% (none) | -33.3 pts | n/a | n/a |

- Clearly more often right than the commonest answer: none.
- With 8 facts tested, one can look clear by luck.
- **Balanced accuracy** averages the share right within each true answer, so rare answers count as much as common ones. Answers true of fewer than 5 customers are left out. AUROC shows whether the probabilities carry information even when the yes/no answer is always the same.
- The commonest answer is taken from these same customers, which slightly favours it.

**By length of history** (model vs always saying the commonest answer). These groups are small, so read them loosely.

| Fact | new | medium | established |
|---|---|---|---|
| gender | 0.0% vs 0.0%, n=1 | 75.0% vs 75.0%, n=4 | 0.0% vs 0.0%, n=1 |
| age_band | 0.0% vs 100.0%, n=1 | 25.0% vs 25.0%, n=4 | 0.0% vs 100.0%, n=1 |
| child_under_5 | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=4 | 100.0% vs 100.0%, n=1 |
| child_5_to_12 | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=4 | 100.0% vs 100.0%, n=1 |
| teen | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=4 | 100.0% vs 100.0%, n=1 |
| has_dog | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=4 | 100.0% vs 100.0%, n=1 |
| has_cat | 100.0% vs 100.0%, n=1 | 100.0% vs 100.0%, n=4 | 100.0% vs 100.0%, n=1 |
| recent_event | 100.0% vs 100.0%, n=1 | 75.0% vs 100.0%, n=4 | 0.0% vs 100.0%, n=1 |

## Does "atypical" feed the return estimate?

In the simulator, being out of character raises the odds of return. Does the model link the two? Gifts are left out.

| Condition | n | Correlation of the model's two answers | Correlation of truly atypical with true odds | Model's P(returned): atypical minus other | True odds: atypical minus other |
|---|---|---|---|---|---|
| `raw` | 5 | 0.88 | 0.92 | +10.4 pts | +25.7 pts |
| `raw_stats` | 5 | 0.50 | 0.92 | +11.1 pts | +25.7 pts |
| `raw_xml` | 5 | 0.77 | 0.92 | +10.3 pts | +25.7 pts |

In `raw`, P(returned) shows no clear link with its own P(atypical) (correlation 0.88), and for truly atypical orders it changes by +10.4 pts, not clearly different from the +25.7 pts in the simulator. A correlation does not show that one answer caused the other.

## Errors, speed and tokens

| Condition | Requests | Answered | Failed | Not run | Latency, median / 95th percentile | Input tokens, average |
|---|---|---|---|---|---|---|
| `no_history` | 6 | 6 | 0 | 0 | 316 / 339 ms (n=6) | 442 |
| `raw` | 6 | 6 | 0 | 0 | 237 / 460 ms (n=6) | 3,470 |
| `raw_stats` | 6 | 6 | 0 | 0 | 301 / 621 ms (n=6) | 3,661 |
| `raw_xml` | 6 | 6 | 0 | 0 | 317 / 529 ms (n=6) | 4,765 |
| `persona` | 6 | 6 | 0 | 0 | 193 / 236 ms (n=6) | 2,910 |

- Requests sent, retries included: 30. Input tokens in all: 91,490.
- Latency is measured from this machine, network included, on successful calls that were not cached.

## Limits

- **We wrote the return rules.** A good score means the model picks up patterns we put in the data. It does not show accuracy on real returns.
- **An AI wrote the customers.** They may be more stereotyped, and easier to guess, than real people.
- **One run.** The service can change without notice, and other wording of the questions could score differently.
- **Many comparisons.** With this many numbers, a few will look clear by luck.
- **The regression learned from the same rules it is scored on.** It has thousands of past orders to learn from; the model sees one customer at a time.
