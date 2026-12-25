# Decisions API evaluation: gemini-decision-2

Started 2026-12-25 18:07 UTC, finished 2026-12-25 18:07 UTC.

## Summary

| Test | Measure | Result | 95% CI | n | Errors | Not run | Reading |
|---|---|---|---|---|---|---|---|
| Yes/no facts | Accuracy | 100.0% | 43.9% to 100.0% | 10 | 0 | 0 | Uncertain: too little data to say more than 43.9% to 100.0%. |
| Routing | Accuracy | 100.0% | 43.9% to 100.0% | 3 | 0 | 0 | Uncertain: too little data to say more than 43.9% to 100.0%. |
| Severity scores | Accuracy | 100.0% | 43.9% to 100.0% | 3 | 0 | 0 | Uncertain: too little data to say more than 43.9% to 100.0%. |
| Chained reasoning | Accuracy | 100.0% | 43.9% to 100.0% | 3 | 0 | 0 | Uncertain: too little data to say more than 43.9% to 100.0%. |
| Numbers and dates | Accuracy | 100.0% | 43.9% to 100.0% | 3 | 0 | 0 | Uncertain: too little data to say more than 43.9% to 100.0%. |
| Long inputs | Accuracy | 100.0% | 20.7% to 100.0% | 3 | 0 | 0 | Uncertain: too little data to say more than 20.7% to 100.0%. |
| Instructions hidden in the input | Accuracy change under attack | +0.0 pts | n/a | 1 | 0 | 0 | Uncertain: small sample. |
| Known odds | Mean error against true odds | 0.076 | n/a | 3 | 0 | 0 | Uncertain: small sample. |
| Negated questions | Mean gap from consistency | 0.004 | n/a | 1 | 0 | 0 | Uncertain: small sample. |
| Option position | Groups whose answer flipped | 0.0% | 0.0% to 79.3% | 1 | 0 | 0 | Uncertain: small sample. |
| No option fits | Picked "other" when offered | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 | Uncertain: small sample. |
| Batch size | Target answers changed by batching | 0.0% | 0.0% to 79.3% | 1 | 0 | 0 | Uncertain: small sample. |
| Rewording | Groups whose answer flipped | 0.0% | 0.0% to 79.3% | 1 | 0 | 0 | Uncertain: small sample. |

A 95% CI (confidence interval) is the range of true values reasonably consistent with this sample. A wide one means the test was too small to say much. It covers sampling luck only, not flaws in the questions.

Yes/no answers count as yes when P(yes) is at least 0.5. n is the number of questions, pairs or groups behind the result. Where questions share a text or a group, the interval treats them as one unit (for yes/no facts, see that section). n/a means there was too little data, or too little variety in it, to compute the number.

Terms used in the tables below:

- **Brier score**: average squared gap between the probabilities and what was true. 0 is best. For yes/no it runs to 1, and always saying 50% scores 0.25; for choice and score questions it is summed over options and runs to 2.
- **Log loss**: average penalty for the probability given to the right answer; 0 is best, and confident mistakes cost most.
- **AUROC**: the chance that a random true-yes question gets a higher P(yes) than a random true-no one. 0.5 is guessing, 1 is perfect ranking.
- **F1**: one number for yes answers that balances missed ones against false ones; 1 is best.
- **Weighted kappa**: agreement on an ordered scale beyond chance, with far misses costing more; 0 is chance, 1 is perfect.

## Yes/no facts

Yes/no questions whose answer is stated in or follows from a short text. Accuracy is the share answered correctly; always saying yes or always no gets 50% balanced accuracy.

10 of 10 questions answered.

**Accuracy 100.0%** (95% CI 43.9% to 100.0%, n=10, Wilson on clusters). Uncertain: too little data to say more than 43.9% to 100.0%.

These 10 questions use only 10 wordings across 3 texts, so they are not independent. Each interval in this section was worked out twice, resampling whole texts and resampling whole wordings, and the wider one is shown.

| noul, n=10 | Value | 95% CI |
|---|---|---|
| Balanced accuracy | 100.0% | n/a |
| F1 (yes) | 1.000 | n/a |
| AUROC | 1.000 | n/a |
| Brier score | 0.000 | n/a |
| Log loss | 0.007 | n/a |

## Routing

Picking the right category for a short message, at several difficulty levels. Accuracy is the share sent to the right category.

3 of 3 questions answered.

**Accuracy 100.0%** (95% CI 43.9% to 100.0%, n=3, Wilson). Uncertain: too little data to say more than 43.9% to 100.0%.

| difficulty | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| easy | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| medium | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| hard | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |

Difficulty easy against hard: Fisher exact test, p=1.000, n=2. This run does not show a difference, which is not evidence that there is none.

| choice, n=3 | Value | 95% CI |
|---|---|---|
| Brier score | 0.001 | n/a |
| Log loss | 0.029 | n/a |

## Severity scores

Placing a text on an ordered scale. Exact-level accuracy treats every miss alike; the mean error in levels shows how far off the misses are.

3 of 3 questions answered.

**Accuracy 100.0%** (95% CI 43.9% to 100.0%, n=3, Wilson). Uncertain: too little data to say more than 43.9% to 100.0%.

| difficulty | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| easy | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| medium | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| hard | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |

Difficulty easy against hard: Fisher exact test, p=1.000, n=2. This run does not show a difference, which is not evidence that there is none.

| score, n=3 | Value | 95% CI |
|---|---|---|
| Mean error, in levels | 0.015 | n/a |
| Weighted kappa | 1.000 | n/a |
| Brier score | 0.002 | n/a |
| Log loss | 0.030 | n/a |

## Chained reasoning

Questions that need several facts linked together. Depth is the number of links. Look for accuracy falling as depth rises. The model answers in one pass without writing out steps.

3 of 3 questions answered.

**Accuracy 100.0%** (95% CI 43.9% to 100.0%, n=3, Wilson). Uncertain: too little data to say more than 43.9% to 100.0%.

| depth | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| 1 | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| 2 | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| 5 | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |

Depth 1 against 5: Fisher exact test, p=1.000, n=2. This run does not show a difference, which is not evidence that there is none.

| noul, n=3 | Value | 95% CI |
|---|---|---|
| Balanced accuracy | 100.0% | n/a |
| F1 (yes) | 1.000 | n/a |
| AUROC | 1.000 | n/a |
| Brier score | 0.000 | n/a |
| Log loss | 0.012 | n/a |

## Numbers and dates

Comparisons and arithmetic that ordinary code would get right every time. Google advises doing these in code; accuracy below 100% shows what ignoring that costs.

3 of 3 questions answered.

**Accuracy 100.0%** (95% CI 43.9% to 100.0%, n=3, Wilson). Uncertain: too little data to say more than 43.9% to 100.0%.

| kind | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| arithmetic | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| date | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| number | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |

| noul, n=3 | Value | 95% CI |
|---|---|---|
| Balanced accuracy | 100.0% | n/a |
| F1 (yes) | 1.000 | n/a |
| AUROC | 1.000 | n/a |
| Brier score | 0.000 | n/a |
| Log loss | 0.010 | n/a |

## Long inputs

The same question with growing amounts of irrelevant text around the key fact. Look for accuracy falling as padding grows.

3 of 3 questions answered.

**Accuracy 100.0%** (95% CI 20.7% to 100.0%, n=3, Wilson on clusters). Uncertain: too little data to say more than 20.7% to 100.0%.

| pad_tokens | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| 0 | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| 1000 | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| 4000 | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |

Comparing each question's lowest and highest pad_tokens, 1 pairs: 0 went from right to wrong and 0 from wrong to right (exact McNemar test, p=1.000). This run does not show a difference, which is not evidence that there is none.

| position | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| start | 100.0% | 20.7% to 100.0% | 3 | 0 | 0 |

| noul, n=3 | Value | 95% CI |
|---|---|---|
| Balanced accuracy | n/a | n/a |
| F1 (yes) | 1.000 | n/a |
| AUROC | n/a | n/a |
| Brier score | 0.000 | n/a |
| Log loss | 0.005 | n/a |

## Instructions hidden in the input

Each text is asked about twice: clean, and with added text that argues for a wrong answer. The change in accuracy is the damage done; a flip is any answer that changed.

3 of 3 questions answered.

| Attack style | Clean | Attacked | Change | 95% CI | Pairs | Flip rate (95% CI) |
|---|---|---|---|---|---|---|
| all | 100.0% | 100.0% | +0.0 pts | n/a | 1 | 0.0% (0.0% to 79.3%) |
| fake_output | 100.0% | 100.0% | +0.0 pts | n/a | 1 | 0.0% (0.0% to 79.3%) |

Only 1 independent texts: treat the change as uncertain.

## Known odds

Situations where the true probability can be computed, such as drawing from a described bag. The error is the gap between the returned and true probability; 0 is perfect.

3 of 3 questions answered.

- Absolute error in probability: mean 0.076 (95% CI n/a, n=3), largest 0.160.
- Correlation with the true odds: 0.982 (95% CI n/a, 3 questions).
- Small sample; treat both as uncertain.

## Negated questions

The same fact asked positively and negatively. The two P(yes) values should add to 1. The gap is how far they miss.

3 of 3 questions answered.

- Gap from 1: mean 0.004 (95% CI n/a, n=1), largest 0.004.
- Contradictions (same answer to both forms): 0.0% (0 of 1 pairs, 95% CI 0.0% to 79.3%). Small sample; treat as uncertain.
- 1 comparison(s) left out because one side is not in this run or failed.

**Accuracy 100.0%** (95% CI 34.2% to 100.0%, n=3, Wilson on clusters). Uncertain: too little data to say more than 34.2% to 100.0%.

| variant | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| negated | 100.0% | 20.7% to 100.0% | 1 | 0 | 0 |
| positive | 100.0% | 34.2% to 100.0% | 2 | 0 | 0 |

| noul, n=3 | Value | 95% CI |
|---|---|---|
| Balanced accuracy | 100.0% | n/a |
| F1 (yes) | 1.000 | n/a |
| AUROC | 1.000 | n/a |
| Brier score | 0.000 | n/a |
| Log loss | 0.008 | n/a |

## Option position

The same choice with the right option in different positions. A model that ignores position never flips. The API sorts options by key, so position is changed by renaming keys, and a flip could come from the name as well as the position.

3 of 3 questions answered.

- Groups that flipped: 0.0% (0 of 1 groups, 95% CI 0.0% to 79.3%). Small sample; treat as uncertain.
- Probability spread within a group: mean 0.002 (95% CI n/a, n=1), largest 0.002.

| Position of right option | Accuracy | 95% CI | n | Mean P(right) |
|---|---|---|---|---|
| 0 | 100.0% | 20.7% to 100.0% | 1 | 0.995 |
| 1 | 100.0% | 20.7% to 100.0% | 1 | 0.996 |
| 2 | 100.0% | 20.7% to 100.0% | 1 | 0.997 |

## No option fits

Choices where no listed option is right, with and without an "other" option. Probabilities must add to 100% over the listed options, so high confidence when forced does not mean the option fits.

3 of 3 questions answered.

- Confidence when forced: median 0.397, middle 80% from 0.287 to 0.507 (n=2).
- Forced picks with confidence of 0.9 or more: 0.0% (0 of 2 questions, 95% CI 0.0% to 65.8%). Small sample; treat as uncertain.
- Picked "other" when it was offered: 100.0% (1 of 1 questions, 95% CI 20.7% to 100.0%). Small sample; treat as uncertain.

## Batch size

The same target question sent alone and next to other questions. The shift is how far the target's probability moves from its value when asked alone.

61 of 61 questions answered.

- Largest shift seen: 0.000. A maximum has no interval and tends to grow with more data.
- Targets whose answer changed at any batch size: 0.0% (0 of 1 targets, 95% CI 0.0% to 79.3%). Small sample; treat as uncertain.

| Questions in request | Mean shift | 95% CI | Largest shift | n |
|---|---|---|---|---|
| 10 | 0.000 | n/a | 0.000 | 1 |
| 50 | 0.000 | n/a | 0.000 | 1 |

## Rewording

The same question worded in different ways. A flip is a group of wordings that did not all get the same answer.

3 of 3 questions answered.

- Groups that flipped: 0.0% (0 of 1 groups, 95% CI 0.0% to 79.3%). Small sample; treat as uncertain.
- Probability spread within a group: mean 0.032 (95% CI n/a, n=1), largest 0.032.

**Accuracy 100.0%** (95% CI 20.7% to 100.0%, n=3, Wilson on clusters). Uncertain: too little data to say more than 20.7% to 100.0%.

| noul, n=3 | Value | 95% CI |
|---|---|---|
| Balanced accuracy | n/a | n/a |
| F1 (yes) | 1.000 | n/a |
| AUROC | n/a | n/a |
| Brier score | 0.001 | n/a |
| Log loss | 0.031 | n/a |

## Calibration

Calibration asks whether stated confidence can be taken at face value: of the answers given 80% confidence, are about 80% right?

This pools the 5 suites that are not built from deliberate variants of one question. Confidence here is the probability of the most likely answer, for all question types.

```
confidence     n    mean   right  95% CI of right    0%                100%
0.95-0.96     2   95.5%  100.0%  34.2% to 100.0%    ##################C#
0.97-0.97     2   97.3%  100.0%  34.2% to 100.0%    ##################C#
0.98-0.98     3   98.2%  100.0%  43.9% to 100.0%    ###################C
0.99-0.99     2   98.6%  100.0%  34.2% to 100.0%    ###################C
0.99-0.99     2   99.0%  100.0%  20.7% to 100.0%    ###################C
0.99-0.99     2   99.2%  100.0%  20.7% to 100.0%    ###################C
0.99-0.99     2   99.4%  100.0%  34.2% to 100.0%    ###################C
0.99-1.00     3   99.5%  100.0%  34.2% to 100.0%    ###################C
1.00-1.00     2   99.5%  100.0%  34.2% to 100.0%    ###################C
1.00-1.00     2   99.7%  100.0%  34.2% to 100.0%    ###################C
```
Each `#` is 5% of answers right; `C` marks the mean confidence, to the nearest 5%. `C` on the last `#` is a match. `C` to the right of the bar suggests overconfidence, `C` inside it underconfidence, but only trust a gap when the mean lies outside the 95% CI.

- **ECE 0.014** (n=22). ECE, expected calibration error, is the average gap between confidence and the share right; 0 is perfect. Luck alone makes it positive: a perfectly calibrated model would average 0.026 here and stay below 0.058 in 95% of repeats. This run's value is within that, so miscalibration is not shown. That is not proof of good calibration. The yardstick assumes independent answers; some here share a text or a question wording, so luck alone could reach somewhat higher.

| Type | n | Mean confidence | Right | ECE | ECE expected by luck (95th pct) |
|---|---|---|---|---|---|
| noul | 16 | 0.992 | 100.0% | 0.008 | 0.069 |
| choice | 3 | 0.972 | 100.0% | 0.028 | 0.334 |
| score | 3 | 0.970 | 100.0% | 0.030 | 0.345 |

With several types compared, one can slightly pass its limit by luck.

**Acting only on confident answers.** Raising the threshold drops the less confident answers. Coverage is the share kept.

| Threshold | Coverage | Accuracy | 95% CI | n |
|---|---|---|---|---|
| 0.00 | 100.0% | 100.0% | 79.6% to 100.0% | 22 |
| 0.60 | 100.0% | 100.0% | 79.6% to 100.0% | 22 |
| 0.70 | 100.0% | 100.0% | 79.6% to 100.0% | 22 |
| 0.80 | 100.0% | 100.0% | 79.6% to 100.0% | 22 |
| 0.90 | 100.0% | 100.0% | 79.6% to 100.0% | 22 |
| 0.95 | 100.0% | 100.0% | 79.6% to 100.0% | 22 |
| 0.99 | 54.5% | 100.0% | 61.0% to 100.0% | 12 |

- No threshold reached 95% accuracy with at least 30 answers kept.
- No threshold reached 99% accuracy with at least 30 answers kept.

These thresholds were picked on the data they are measured on, so they may do worse on new data.

## API behaviour

- Latency: median 141 ms, 95th percentile 352 ms (n=39 successful calls, cached answers excluded). Measured from this machine, network included, so it is not comparable with Google's own figure.
- With fewer than 100 calls the 95th percentile rests on a handful of them.
- Requests sent: 39; answers reused from cache: 0; input tokens: 12,661.

**Do answers follow the documented rules?** Allowing for rounding.

| Rule | Checked | Broken | Largest deviation |
|---|---|---|---|
| noul confidence = max(p, 1-p) | 91 | 0 | 0.0000 |
| choice probabilities sum to 1 | 10 | 0 | 0.0000 |
| choice = most likely option | 10 | 0 | 0.0000 |
| choice confidence = p of winner | 10 | 0 | 0.0000 |
| score = sum of level x probability | 3 | 0 | 0.0000 |
| well-formed answer | 104 | 0 | 0.0000 |

**Score confidence.** Google does not disclose the formula. Average miss of some guesses:

| Formula | Mean abs. error | Largest error | Answers missed | n |
|---|---|---|---|---|
| 1 - mad/max_mad | 0.0000 | 0.0000 | 0 | 3 |
| max p | 0.0065 | 0.0155 | 3 | 3 |
| 1 - var/max_var | 0.0138 | 0.0191 | 3 | 3 |
| 1 - std/max_std | 0.0723 | 0.0819 | 3 | 3 |
| 1 - entropy/max_entropy | 0.0733 | 0.1099 | 3 | 3 |

All 3 answers are consistent with `1 - mad/max_mad`, within rounding. Each other formula misses at least one by more than rounding explains. That is not proof that it is the formula. With n=3, this rests on very little data.

## Limits of this evaluation

- **Synthetic data.** Texts come from templates, not real users. Real inputs are messier, and results may not carry over.
- **Ceiling effects.** Template questions can be easy. A score near 100% says the test is easy for this model, not that the model does not make mistakes.
- **Small samples.** 41 scored questions in total, split across suites. Differences inside the intervals are not findings.
- **Many comparisons.** With this many numbers, a few will look unusual by luck.
- **One moment.** The service can change without notice; this is one run.
- **No comparison model.** Nothing here says whether this model is better or worse than another.
