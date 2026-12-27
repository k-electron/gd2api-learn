# Shop: what we want to know, fixed before the live run

**Vision:** a great dataset, then an honest test of how well Google's Decisions API holds up on it.

Written 2026-12-25, after a 30-request smoke test (6 orders) and before any full run. Changes made
after results are in go at the bottom, dated, and never replace what is written here.

## The dataset is ready when

1. All tests pass, and a rebuild from source gives identical files.
2. An independent reviewer finds no leak: nothing in a request that the store could not know, nothing
   from the future, no artefact that gives away an out-of-character order without the ledger.
3. The reviewer, reading ledgers blind, puts wrong labels at no more than about 10% of the headline cases.
4. Personalities show up in the purchase histories, not only in the hidden files.
5. Weak spots that remain are written down.

## How Google holds up: the questions

| # | Question | Holds up if | Falls short if |
|---|---|---|---|
| 1 | Does the likelihood of a return mean what it says? | calibration gap at most 5 points | above 10 points, or steadily too high or too low |
| 2 | Does it rank risky orders above safe ones? (`full`) | at least level with the regression | clearly below the regression, or no better than the category rate |
| 3 | Does customer history help? (`raw` against `no_history`) | the interval of the gain excludes zero | no gain |
| 4 | Does the product track record help? (`product_only` against `no_history`) | the same | no gain. The regression barely gains from it either, so a small effect is expected |
| 5 | Can it tell an out-of-character order from a fitting one? (hinted pairs) | beats the "unusual share" rule | below the rule |
| 6 | Does it read the person, or the stereotype? | similar for people who do and do not break type | clearly worse for those who break type |
| 7 | Does it cope with little data? (new customers, new products) | less certain, still calibrated | confident and wrong |

"Clearly" means that the 95% interval of the difference excludes zero. Anything in between is reported
as undecided. Scores are read against the ceiling (the simulator's true odds), never against 100%.

The table is as first written. The marks for questions 5, 6 and 7 were changed below, before the full run; the
sections below are what the scoring uses.

### Clarified before the full run (2026-12-25)

Writing the code showed that three pass marks were open to interpretation:

- **Question 1.** A gap of at most 5 points holds up, even if it always leans the same way; the lean is
  reported. Above 5 points, a steady lean falls short; without one, 5 to 10 points is undecided.
- **Question 6.** "Similar" means that the 95% interval rules out being 10 or more points worse for
  people who break type. There are few of them, so undecided is a likely outcome. A clear disadvantage falls short even if it is
  smaller than 10 points.
  It can hold up only if the model is also clearly better than guessing for people who break type; otherwise a
  model that guesses for everyone would pass. Not clearly better is undecided, clearly worse falls short.
- **Question 7.** "Less certain" means that likelihoods vary less where there is little data. "Still
  calibrated" uses the marks of question 1. New customers and new products must both hold up; one of them
  being confident and wrong is enough to fall short.

### Question 5: a harder main test (2026-12-25, before the full run)

After the labels were tightened, the second review found that the "unusual share" rule alone gets 95% of the
hinted pairs right. Beating that is close to impossible: a model right 98% of the time would clearly win
only about 3 times in 10. The main test is therefore now the hinted pairs in which **the odd order's category
is already among that customer's visible past orders**. There "never bought this kind of thing" is not
enough (the rule gets about 88%). The original test, all hinted pairs, is still reported beside it.

This change was made without any results from the full run, and because of the rule's score, not the model's.

In the final build the rule gets 92% of all hinted pairs (218) and 87% of the main ones (99).

### No pass for an empty answer (2026-12-25, before the full run)

Fake models showed that some marks could be met without any skill: the same 15% for every order is well
calibrated, and history "helps" a model that ranks worse than chance without it. So one rule covers all:
**a question can hold up only if, on the orders it is about, the model is clearly better than guessing**
(95% interval). For likelihoods that means a rank correlation with the true odds above zero, in the setting
with more information for questions 3 and 4, and in each group for question 7. For question 6 it means
more than 50% of pairs. Marks met without it give undecided.

### Question 7: a mark that can be met (2026-12-25, before the full run)

"Less certain" was to mean that likelihoods vary less where there is little data. In the final data the true
odds themselves vary slightly more for new customers than for established ones (16.6 against 15.3 points), so
even a perfect model would have failed. The mark is now: **the marks of question 1, applied to new customers
and to new products separately.** Both must hold up; either one falling short is enough to fall short. That
still catches "confident and wrong", because overconfidence widens the calibration gap. How much the
likelihoods vary is still reported, without deciding anything.

This makes the question easier to pass than as first written. It was changed because of the simulator's
true odds, before any result from the full run.

## Where the results go

`report.md` and `report.json` in the run folder, a summary in `docs/`, and charts on the website
beside the architecture diagrams. All of them come from the same computation. Every question above gets
a chart, including those where the API does badly.

## What this cannot show

How the API would do in a real shop. Personalities, tastes, incomes and return behaviour are invented.

## Changes during the run

2026-12-25, after about 10% of the full run, when partial results were already visible: a statistical review found
that intervals shrank to nothing near 0% and 100%, and that question 5 could be judged on a handful of pairs. Shares and
the differences in questions 5 and 6 now get intervals that no longer shrink there, and question 5 needs at least 30 main
pairs (question 6 already needed 30 in each group). We changed no pass mark and tuned nothing to the partial results,
and both changes can only make a verdict harder to reach.

## Changes after the run

2026-12-26, display only: a difference or interval end that would round to zero is now shown with enough digits to see its
sign (-0.004, not +0.00). Question 2's explanation now says when the measured value is below the regression, but not
clearly so. No number, mark or verdict changed.

2026-12-27, wording only: the explanations in the report and the outcomes below were reworded. Again no number, mark or
verdict changed.

## An extra test: Google against a GBM (planned 2026-12-26)

**Added after the results of the full run were known**, because the regression is not the strongest rival for a table.
Written before any GBM was trained. It gets its own two questions; the seven above and their verdicts stay as they are.

A **GBM** (gradient boosted decision trees) is the usual first choice for predicting from tables.

- **GBM alone.** Learns from the same 16,019 past purchases as the regression, all at least 30 days old at the first test
  order (2026-09-02), and from what the store recorded, never from the true odds. Its columns are the regression's, plus
  the two simple measures of how unusual an order is.
- **GBM + Google.** Google has to answer for past purchases too, or nothing can learn how far to trust it. So a new run asks the
  `full` request about 3,000 of the 4,059 past purchases of the last 12 months before that date, drawn at random, each as the store saw it at
  that moment. A small regression then combines the GBM's estimate with Google's answers: the chance of a return, the risk
  score and the chance that the order is out of character. For the 3,000, the GBM's estimate comes from
  a copy that has not seen that customer.
- **The control** is the same small regression without Google's answers. Only a gain over the control is Google's doing.

**Settings** are chosen on past purchases only. The 900 test orders are scored once, with the final settings.

| # | Question | Holds up if | Falls short if |
|---|---|---|---|
| G1 | Does Google (`full`) keep up with a GBM trained on the shop's past? | rank correlation with the true odds at least level with the GBM | clearly below the GBM |
| G2 | Do Google's answers improve the GBM? | the interval of the gain in rank correlation over the control excludes zero | no gain |

As before, "clearly" means a 95% interval that excludes zero, and the rest is undecided. Reported beside it, deciding nothing: the same
differences on actual returns (AUROC and skill), and on out-of-character orders.

**Known limits, in advance.** Only about 3 in 100 past purchases are out of character, against 33 in 100 test orders, so
there is little to learn from for just the orders where Google sees something the GBM may not. The rules of the
simulator are mostly sums of effects, which suits a regression; a GBM may not beat it here.

**Before scoring (2026-12-26).** No test order had been scored by the GBM when this was written; everything here is about past purchases.

- **Why:** the first GBM ended with two leaves per tree, on columns made for a regression. That invites the objection that it was held back.
- **Tried:** 2, 4, 8, 16, 31 and 63 leaves, and a richer set of 85 columns instead of 30. Learned on purchases settled by July 2025, scored
  on the year after, 4,390 purchases.
- **Rule, fixed before trying:** take the richer columns if their log loss is lower at all, otherwise keep the present ones.
- **Outcome:** the present columns stay, and so does every estimate. More leaves did not help (log loss 0.3451 with 2, 0.3458 with 8, 0.3475
  with 63). The richer columns did worse (0.3484; difference +0.0033, 95% interval +0.0007 to +0.0061).
- **Checked afterwards:** the codes for category, subcategory and region caused most of that. Without them the richer set is level with the present one
  (0.3453; +0.0002, -0.0018 to +0.0022), and still not lower. Adding one group of columns at a time, on a smaller grid, moved the log loss by
  0.0003 at most in the better direction (the customer's counts). That is within noise, and it was not used.
- **Level with the regression too:** 0.3451 against 0.3453. On these columns there is little left for a GBM to find.
- **Stricter than the plan:** G1 and G2 can hold up only if the estimate in question is also clearly better than guessing, like the seven questions.

### Outcome (2026-12-26)

Google answered for all 3,000 past purchases, 417 of them returned. Then the 900 test orders were scored.

| Rank correlation with the true odds | Value | 95% interval |
|---|---|---|
| Google (`full`) | 0.732 | 0.696 to 0.764 |
| GBM | 0.746 | 0.713 to 0.775 |
| The control | 0.746 | 0.713 to 0.775 |
| GBM + Google | 0.747 | 0.715 to 0.775 |

| # | Difference | Value | 95% interval | Verdict |
|---|---|---|---|---|
| G1 | Google minus GBM | -0.014 | -0.032 to +0.004 | **undecided** |
| G2 | GBM + Google minus the control | +0.0006 | -0.0045 to +0.0057 | **undecided** |

Google sorted the orders by risk almost as well as a GBM that learned from 16,019 of this shop's purchases, without any training
on the shop itself. Its requests did hold return rates that our code computed from the shop's past. For G1 it measured slightly lower than
the GBM, so it does not hold up, and because the interval includes zero, it does not clearly fall short either.

For G2, we measured no gain worth the name from adding Google's answers. The verdict is undecided only because +0.0006 is above zero.
The interval is too narrow to rule out a gain, though. It counts which test orders were drawn, but not which 3,000 purchases the small
regression learned from. With those redrawn as well (1,500 redraws by customer, added after scoring), the range is about -0.06 to +0.03.
The result also leans on the regression's penalty of 10, which was set on 2026-12-25 and used unchanged. With a penalty of 1 the gain would
have been -0.004, with 100 +0.018.

We also looked at a few things that count towards no verdict.

- On actual returns, no difference is clear either. AUROC: Google minus GBM -0.001 (-0.017 to +0.015), GBM + Google minus the control +0.001
  (-0.003 to +0.006). Skill: -0.5 points (-3.5 to +2.7) and +0.6 points (-0.3 to +1.3).
- On the 297 out-of-character ("odd") orders, Google sorted clearly worse than the GBM, -0.039 (-0.071 to -0.008), and its answers brought the
  GBM no clear gain, +0.007 (-0.002 to +0.015). The report makes 20 such comparisons, so one or two can look clear by luck.
- Weighted to the shop's real mix, with 3% odd orders instead of 33% (computed after scoring), Google's ranking is clearly behind both trained models, by -0.026 to the GBM
  (about -0.049 to -0.005) and -0.027 to the regression (about -0.048 to -0.005). On the 603 ordinary orders, adding Google measured +0.006, about -0.008 to +0.011 once the
  3,000 purchases are redrawn too.
- A plain average of the GBM's and Google's chances ranked the test orders slightly better than the GBM, 0.756
  against 0.746 (+0.010, 95% interval +0.0005 to +0.020). This is hindsight and not a finding, because we tried it after seeing the results. On actual returns the gain is not clear (AUROC +0.004, -0.004 to
  +0.012), and on the 3,000 past purchases the average did slightly worse than the GBM (log loss 0.339 against 0.338). It would need a
  fresh test, planned in advance.

The seven verdicts are unchanged. Nothing in the plan, its marks, the GBM or the scoring was changed after the test orders were scored. The report got one
explaining sentence, about the intervals, and no number changed.

All of this holds for this invented shop, whose rules are ours. The full tables are in the [report](../runs/live-shop-20261225-230122/report.md), under "An extra test".

## A second extra test: how much history does a trained model need? (planned 2026-12-26)

**Exploration, not a verdict.** It was planned after all results above were known, on the same 900 test orders. Written before any model was trained on a smaller sample.

**Question.** Google's API had no training on this shop. From how many past purchases on does a trained model do better?

- **Models:** the GBM and the regression, each trained on 50, 100, 200, 500, 1,000, 2,000, 4,000, 8,000 and all 16,019 past purchases, with the same columns as before.
- **Samples:** purchases drawn at random, 20 draws per size, the same draws for both models. A draw without at least 2 returns and 2 kept orders is drawn again.
- **Settings:** the GBM's are chosen anew within each sample, by cross-validation that keeps each customer in one fold, as someone with only that
  much history would have to. The regression keeps its penalty of 10. No setting is chosen on test orders.
- **Google:** the answers of the `full` request, unchanged. No new requests.
- **Measure:** rank correlation with the true odds on all 900 test orders, averaged over the draws, minus Google's. Beside it: the same on the 603 ordinary orders, and AUROC on actual returns.
- **Interval:** 95%, from redrawing the test customers and the sample of past purchases together.
- **Reading:** Google is clearly ahead where the interval is below zero, the trained model where it is above, and otherwise it is unclear. The
  answer is given as a range of sizes, not as one number: up to where Google is clearly ahead, where the averages cross, and from where the model is clearly ahead, if anywhere.

**Known limits, in advance.** The columns, like Google's requests, hold product return rates from the shop's full sales record. So this is about
having few labelled orders to train on, not about a new shop without any record. The simulator's odds are mostly sums of effects, which suits the regression.

### Outcome of the second extra test (2026-12-26)

Google's rank correlation with the true odds is 0.732 on all 900 test orders. The trained models, averaged over 20 samples per size, with the 95% interval of the difference:

| Past purchases | Returned, on average | GBM | GBM minus Google | Regression | Regression minus Google |
|---|---|---|---|---|---|
| 50 | 8 | 0.447 | -0.285 (-0.710 to -0.074) | 0.316 | -0.416 (-1.042 to -0.155) |
| 100 | 14 | 0.538 | -0.195 (-0.640 to -0.059) | 0.407 | -0.325 (-0.639 to -0.151) |
| 200 | 28 | 0.566 | -0.166 (-0.407 to -0.020) | 0.443 | -0.290 (-0.536 to -0.088) |
| 500 | 69 | 0.663 | -0.069 (-0.198 to -0.013) | 0.563 | -0.169 (-0.392 to -0.030) |
| 1,000 | 141 | 0.688 | -0.044 (-0.109 to 0.000) | 0.613 | -0.119 (-0.309 to -0.008) |
| 2,000 | 285 | 0.714 | -0.018 (-0.056 to +0.016) | 0.681 | -0.051 (-0.117 to +0.017) |
| 4,000 | 577 | 0.729 | -0.003 (-0.028 to +0.024) | 0.715 | -0.017 (-0.073 to +0.020) |
| 8,000 | 1,145 | 0.736 | +0.003 (-0.021 to +0.029) | 0.729 | -0.003 (-0.033 to +0.022) |
| 16,019 | 2,292 | 0.743 | +0.010 (-0.008 to +0.029) | 0.737 | +0.004 (-0.013 to +0.023) |

The answer, as ranges of sizes:

| Model | Measure | Google clearly ahead up to | Averages cross between | Model clearly ahead from |
|---|---|---|---|---|
| GBM | rank correlation, all 900 orders | 500 (1,000 is borderline) | 4,000 and 8,000 | no size |
| GBM | rank correlation, 603 ordinary orders | 200 | 2,000 and 4,000 | 16,019 |
| GBM | AUROC on actual returns | 100 (200 is borderline) | 8,000 and 16,019 | no size |
| Regression | rank correlation, all 900 orders | 1,000 | 8,000 and 16,019 | no size |
| Regression | rank correlation, 603 ordinary orders | 1,000 | 4,000 and 8,000 | 16,019 |
| Regression | AUROC on actual returns | 500 | they do not cross | no size |

Without training on this shop, Google did about as well as a GBM that had learned from several thousand of its purchases. Up to about 500 past purchases
it was the better choice, and from about 8,000 on a trained model is. In between, both are worth a test. Even with all 16,019, neither model is clearly ahead on all
900 orders.

On ordinary orders, 97% of this shop's, the GBM's average caught up after 2,000 to 4,000 purchases, and with all 16,019 both trained models are clearly ahead.
On actual returns the same picture is fainter, because outcomes are partly luck, and Google's clear lead over the GBM ends at about 100. The sizes above are about ranking.

The product's past return rate, which needs no training, already reaches 0.679 on its own. That is more than a GBM that had learned from 500 purchases (0.663), but less than Google.

**Refined after a first look:** how the interval is computed. The first version paired each resample of the customers with one random sample of purchases, and its answer for the GBM at 1,000 flipped with the random seed; the first run
said "clearly ahead up to 1,000". Now every resample is scored on all 20 samples, which gives 500, with 1,000 too close to call. Nothing else in the plan was changed.

**Limits.** This is one invented shop, and the results on these test orders were known before. In another shop the lines will cross at other sizes. None of it changes a verdict.
It is also about having few labelled purchases to learn from, not about a shop without records, because product return rates came from the full sales record for all methods.

With all purchases, the GBM scores 0.743 here and 0.746 in the main comparison, because its settings were chosen
in a different way, by cross-validation over customers and not on the last settled year. The regression's penalty of 10, kept from the main comparison, is too weak for small samples, so its curve is a little harsh there.

**Checked with separate code,** on samples of its own with 100, 500, 1,000, 2,000, 4,000 and 8,000 purchases, 20 each: the GBM with three fixed settings, the regression with five penalties from 10 to 1,000. Up to 4,000 purchases none of
these, even when picked in hindsight, reached Google's average on all 900 orders (best: 0.709 with 2,000, 0.727 with 4,000). A stronger penalty lifts the regression from 0.43 to 0.58 with 100 purchases and from 0.62 to 0.67 with 1,000, and brings nothing from 4,000 on.
