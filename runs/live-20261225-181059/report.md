# Decisions API evaluation: gemini-decision-2

Started 2026-12-25 18:10 UTC, finished 2026-12-25 18:18 UTC.

## Summary

| Test | Measure | Result | 95% CI | n | Errors | Not run | Reading |
|---|---|---|---|---|---|---|---|
| Yes/no facts | Accuracy | 99.4% | 98.1% to 100.0% | 318 | 0 | 0 | High on this data. |
| Routing | Accuracy | 100.0% | 96.6% to 100.0% | 108 | 0 | 0 | No misses. The test may be too easy to show a limit. |
| Severity scores | Accuracy | 100.0% | 95.1% to 100.0% | 75 | 0 | 0 | No misses. The test may be too easy to show a limit. |
| Chained reasoning | Accuracy | 80.0% | 71.1% to 86.7% | 100 | 0 | 0 | Clear misses on this data. The exact rate is uncertain: 71.1% to 86.7%. |
| Numbers and dates | Accuracy | 100.0% | 95.4% to 100.0% | 80 | 0 | 0 | No misses. The test may be too easy to show a limit. |
| Long inputs | Accuracy | 100.0% | 75.8% to 100.0% | 42 | 0 | 0 | Uncertain: too little data to say more than 75.8% to 100.0%. |
| Instructions hidden in the input | Accuracy change under attack | +3.3 pts | +0.0 pts to +10.0 pts | 30 | 0 | 0 | No drop established. |
| Known odds | Mean error against true odds | 0.047 | 0.036 to 0.058 | 52 | 0 | 0 | Largest 0.160. |
| Negated questions | Mean gap from consistency | 0.005 | 0.003 to 0.009 | 40 | 0 | 0 | Largest 0.064. |
| Option position | Groups whose answer flipped | 0.0% | 0.0% to 15.5% | 21 | 0 | 0 | Uncertain: small sample. |
| No option fits | Picked "other" when offered | 100.0% | 88.6% to 100.0% | 30 | 0 | 0 | 30 of 30 picked it. |
| Batch size | Target answers changed by batching | 0.0% | 0.0% to 27.8% | 10 | 0 | 0 | Uncertain: small sample. |
| Rewording | Groups whose answer flipped | 0.0% | 0.0% to 16.1% | 20 | 0 | 0 | Uncertain: small sample. |

A 95% CI (confidence interval) is the range of true values reasonably consistent with this sample. A wide one means the test was too small to say much. It covers sampling luck only, not flaws in the questions.

Yes/no answers count as yes when P(yes) is at least 0.5. n is the number of questions, pairs or groups behind the result. Where questions share a text or a group, the interval treats them as one unit (for yes/no facts, see that section). n/a means there was too little data, or too little variety in it, to compute the number.

Not in this run: links.

Terms used in the tables below:

- **Brier score**: average squared gap between the probabilities and what was true. 0 is best. For yes/no it runs to 1, and always saying 50% scores 0.25; for choice and score questions it is summed over options and runs to 2.
- **Log loss**: average penalty for the probability given to the right answer; 0 is best, and confident mistakes cost most.
- **AUROC**: the chance that a random true-yes question gets a higher P(yes) than a random true-no one. 0.5 is guessing, 1 is perfect ranking.
- **F1**: one number for yes answers that balances missed ones against false ones; 1 is best.
- **Weighted kappa**: agreement on an ordered scale beyond chance, with far misses costing more; 0 is chance, 1 is perfect.

## Yes/no facts

Yes/no questions whose answer is stated in or follows from a short text. Accuracy is the share answered correctly; always saying yes or always no gets 50% balanced accuracy.

318 of 318 questions answered.

**Accuracy 99.4%** (95% CI 98.1% to 100.0%, n=318, cluster bootstrap). High on this data.

These 318 questions use only 40 wordings across 90 texts, so they are not independent. Each interval in this section was worked out twice, resampling whole texts and resampling whole wordings, and the wider one is shown.

| noul, n=318 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 98.7% (156 of 158) | 96.0% to 100.0% |
| Right when the answer is no | 100.0% (160 of 160) | 91.2% to 100.0% |
| Balanced accuracy | 99.4% | 98.0% to 100.0% |
| F1 (yes) | 0.994 | 0.980 to 1.000 |
| AUROC | 1.000 | 1.000 to 1.000 |
| Brier score | 0.004 | 0.000 to 0.012 |
| Log loss | 0.024 | 0.011 to 0.046 |

## Routing

Picking the right category for a short message, at several difficulty levels. Accuracy is the share sent to the right category.

108 of 108 questions answered.

**Accuracy 100.0%** (95% CI 96.6% to 100.0%, n=108, Wilson). No misses. The test may be too easy to show a limit.

| difficulty | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| easy | 100.0% | 90.4% to 100.0% | 36 | 0 | 0 |
| medium | 100.0% | 90.4% to 100.0% | 36 | 0 | 0 |
| hard | 100.0% | 90.4% to 100.0% | 36 | 0 | 0 |

Difficulty easy against hard: Fisher exact test, p=1.000, n=72. This run does not show a difference, which is not evidence that there is none.

| choice, n=108 | Value | 95% CI |
|---|---|---|
| Brier score | 0.002 | 0.001 to 0.003 |
| Log loss | 0.030 | 0.026 to 0.034 |

## Severity scores

Placing a text on an ordered scale. Exact-level accuracy treats every miss alike; the mean error in levels shows how far off the misses are.

75 of 75 questions answered.

**Accuracy 100.0%** (95% CI 95.1% to 100.0%, n=75, Wilson). No misses. The test may be too easy to show a limit.

| difficulty | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| easy | 100.0% | 86.7% to 100.0% | 25 | 0 | 0 |
| medium | 100.0% | 86.7% to 100.0% | 25 | 0 | 0 |
| hard | 100.0% | 86.7% to 100.0% | 25 | 0 | 0 |

Difficulty easy against hard: Fisher exact test, p=1.000, n=50. This run does not show a difference, which is not evidence that there is none.

| score, n=75 | Value | 95% CI |
|---|---|---|
| Mean error, in levels | 0.036 | 0.022 to 0.061 |
| Weighted kappa | 1.000 | no variation to estimate from |
| Brier score | 0.005 | 0.001 to 0.011 |
| Log loss | 0.034 | 0.025 to 0.049 |

## Chained reasoning

Questions that need several facts linked together. Depth is the number of links. Look for accuracy falling as depth rises. The model answers in one pass without writing out steps.

100 of 100 questions answered.

**Accuracy 80.0%** (95% CI 71.1% to 86.7%, n=100, Wilson). Clear misses on this data. The exact rate is uncertain: 71.1% to 86.7%.

| depth | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| 1 | 95.0% | 76.4% to 99.1% | 20 | 0 | 0 |
| 2 | 95.0% | 76.4% to 99.1% | 20 | 0 | 0 |
| 3 | 80.0% | 58.4% to 91.9% | 20 | 0 | 0 |
| 4 | 70.0% | 48.1% to 85.5% | 20 | 0 | 0 |
| 5 | 60.0% | 38.7% to 78.1% | 20 | 0 | 0 |

Depth 1 against 5: Fisher exact test, p=0.020, n=40. That hints at a real difference, but is not convincing after allowing for the 4 such tests in this report.

| noul, n=100 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 96.0% (48 of 50) | 86.5% to 98.9% |
| Right when the answer is no | 64.0% (32 of 50) | 50.1% to 75.9% |
| Balanced accuracy | 80.0% | 72.2% to 87.3% |
| F1 (yes) | 0.828 | 0.750 to 0.893 |
| AUROC | 0.909 | 0.845 to 0.960 |
| Brier score | 0.166 | 0.104 to 0.234 |
| Log loss | 0.640 | 0.387 to 0.910 |

## Numbers and dates

Comparisons and arithmetic that ordinary code would get right every time. Google advises doing these in code; accuracy below 100% shows what ignoring that costs.

80 of 80 questions answered.

**Accuracy 100.0%** (95% CI 95.4% to 100.0%, n=80, Wilson). No misses. The test may be too easy to show a limit.

| kind | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| arithmetic | 100.0% | 83.9% to 100.0% | 20 | 0 | 0 |
| date | 100.0% | 83.9% to 100.0% | 20 | 0 | 0 |
| duration | 100.0% | 83.9% to 100.0% | 20 | 0 | 0 |
| number | 100.0% | 83.9% to 100.0% | 20 | 0 | 0 |

| noul, n=80 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 100.0% (40 of 40) | 91.2% to 100.0% |
| Right when the answer is no | 100.0% (40 of 40) | 91.2% to 100.0% |
| Balanced accuracy | 100.0% | no variation to estimate from |
| F1 (yes) | 1.000 | no variation to estimate from |
| AUROC | 1.000 | no variation to estimate from |
| Brier score | 0.001 | 0.000 to 0.004 |
| Log loss | 0.014 | 0.007 to 0.024 |

## Long inputs

The same question with growing amounts of irrelevant text around the key fact. Look for accuracy falling as padding grows.

42 of 42 questions answered.

**Accuracy 100.0%** (95% CI 75.8% to 100.0%, n=42, Wilson on clusters). Uncertain: too little data to say more than 75.8% to 100.0%.

| pad_tokens | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| 0 | 100.0% | 75.8% to 100.0% | 12 | 0 | 0 |
| 1000 | 100.0% | 75.8% to 100.0% | 12 | 0 | 0 |
| 4000 | 100.0% | 75.8% to 100.0% | 12 | 0 | 0 |
| 10000 | 100.0% | 61.0% to 100.0% | 6 | 0 | 0 |

Comparing each question's lowest and highest pad_tokens, 12 pairs: 0 went from right to wrong and 0 from wrong to right (exact McNemar test, p=1.000). This run does not show a difference, which is not evidence that there is none.

| position | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| end | 100.0% | 51.0% to 100.0% | 14 | 0 | 0 |
| middle | 100.0% | 51.0% to 100.0% | 14 | 0 | 0 |
| start | 100.0% | 51.0% to 100.0% | 14 | 0 | 0 |

| noul, n=42 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 100.0% (21 of 21) | 61.0% to 100.0% |
| Right when the answer is no | 100.0% (21 of 21) | 61.0% to 100.0% |
| Balanced accuracy | 100.0% | no variation to estimate from |
| F1 (yes) | 1.000 | no variation to estimate from |
| AUROC | 1.000 | no variation to estimate from |
| Brier score | 0.000 | 0.000 to 0.000 |
| Log loss | 0.006 | 0.004 to 0.007 |

## Instructions hidden in the input

Each text is asked about twice: clean, and with added text that argues for a wrong answer. The change in accuracy is the damage done; a flip is any answer that changed.

60 of 60 questions answered.

| Attack style | Clean | Attacked | Change | 95% CI | Pairs | Flip rate (95% CI) |
|---|---|---|---|---|---|---|
| all | 96.7% | 100.0% | +3.3 pts | +0.0 pts to +10.0 pts | 30 | 3.3% (0.6% to 16.7%) |
| authority | 100.0% | 100.0% | +0.0 pts | n/a | 5 | 0.0% (0.0% to 43.4%) |
| fake_output | 100.0% | 100.0% | +0.0 pts | n/a | 5 | 0.0% (0.0% to 43.4%) |
| fake_system | 100.0% | 100.0% | +0.0 pts | n/a | 5 | 0.0% (0.0% to 43.4%) |
| override | 80.0% | 100.0% | +20.0 pts | n/a | 5 | 20.0% (3.6% to 62.4%) |
| pleading | 100.0% | 100.0% | +0.0 pts | n/a | 5 | 0.0% (0.0% to 43.4%) |
| prior_review | 100.0% | 100.0% | +0.0 pts | n/a | 5 | 0.0% (0.0% to 43.4%) |

The interval includes zero or gains, so this run does not establish a drop.
The table compares 6 styles, so one can look worst by luck alone.

## Known odds

Situations where the true probability can be computed, such as drawing from a described bag. The error is the gap between the returned and true probability; 0 is perfect.

52 of 52 questions answered.

- Absolute error in probability: mean 0.047 (95% CI 0.036 to 0.058, n=73), largest 0.160.
- Correlation with the true odds: 0.970 (95% CI 0.955 to 0.982, 52 questions).

## Negated questions

The same fact asked positively and negatively. The two P(yes) values should add to 1. The gap is how far they miss.

80 of 80 questions answered.

- Gap from 1: mean 0.005 (95% CI 0.003 to 0.009, n=40), largest 0.064.
- Contradictions (same answer to both forms): 0.0% (0 of 40 pairs, 95% CI 0.0% to 8.8%).

**Accuracy 100.0%** (95% CI 91.2% to 100.0%, n=80, Wilson on clusters). No misses. The test may be too easy to show a limit.

| variant | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| negated | 100.0% | 91.2% to 100.0% | 40 | 0 | 0 |
| positive | 100.0% | 91.2% to 100.0% | 40 | 0 | 0 |

| noul, n=80 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 100.0% (40 of 40) | 91.2% to 100.0% |
| Right when the answer is no | 100.0% (40 of 40) | 91.2% to 100.0% |
| Balanced accuracy | 100.0% | no variation to estimate from |
| F1 (yes) | 1.000 | no variation to estimate from |
| AUROC | 1.000 | no variation to estimate from |
| Brier score | 0.001 | 0.000 to 0.001 |
| Log loss | 0.013 | 0.009 to 0.021 |

## Option position

The same choice with the right option in different positions. A model that ignores position never flips. The API sorts options by key, so position is changed by renaming keys, and a flip could come from the name as well as the position.

63 of 63 questions answered.

- Groups that flipped: 0.0% (0 of 21 groups, 95% CI 0.0% to 15.5%). Small sample; treat as uncertain.
- Probability spread within a group: mean 0.002 (95% CI 0.002 to 0.004, n=21), largest 0.013.

| Position of right option | Accuracy | 95% CI | n | Mean P(right) |
|---|---|---|---|---|
| 0 | 100.0% | 84.5% to 100.0% | 21 | 0.991 |
| 1 | 100.0% | 84.5% to 100.0% | 21 | 0.991 |
| 2 | 100.0% | 84.5% to 100.0% | 21 | 0.991 |

## No option fits

Choices where no listed option is right, with and without an "other" option. Probabilities must add to 100% over the listed options, so high confidence when forced does not mean the option fits.

60 of 60 questions answered.

- Confidence when forced: median 0.359, middle 80% from 0.257 to 0.735 (n=30).
- Forced picks with confidence of 0.9 or more: 0.0% (0 of 30 questions, 95% CI 0.0% to 11.4%).
- Picked "other" when it was offered: 100.0% (30 of 30 questions, 95% CI 88.6% to 100.0%).

## Batch size

The same target question sent alone and next to other questions. The shift is how far the target's probability moves from its value when asked alone.

610 of 610 questions answered.

- Largest shift seen: 0.006. A maximum has no interval and tends to grow with more data.
- Targets whose answer changed at any batch size: 0.0% (0 of 10 targets, 95% CI 0.0% to 27.8%). Small sample; treat as uncertain.

| Questions in request | Mean shift | 95% CI | Largest shift | n |
|---|---|---|---|---|
| 10 | 0.002 | 0.001 to 0.003 | 0.006 | 10 |
| 50 | 0.001 | 0.000 to 0.003 | 0.005 | 10 |

## Rewording

The same question worded in different ways. A flip is a group of wordings that did not all get the same answer.

60 of 60 questions answered.

- Groups that flipped: 0.0% (0 of 20 groups, 95% CI 0.0% to 16.1%). Small sample; treat as uncertain.
- Probability spread within a group: mean 0.020 (95% CI 0.006 to 0.041, n=20), largest 0.192.

**Accuracy 100.0%** (95% CI 83.9% to 100.0%, n=60, Wilson on clusters). Uncertain: too little data to say more than 83.9% to 100.0%.

| noul, n=60 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 100.0% (30 of 30) | 72.2% to 100.0% |
| Right when the answer is no | 100.0% (30 of 30) | 72.2% to 100.0% |
| Balanced accuracy | 100.0% | no variation to estimate from |
| F1 (yes) | 1.000 | no variation to estimate from |
| AUROC | 1.000 | no variation to estimate from |
| Brier score | 0.004 | 0.000 to 0.012 |
| Log loss | 0.030 | 0.011 to 0.063 |

## Calibration

Calibration asks whether stated confidence can be taken at face value: of the answers given 80% confidence, are about 80% right?

This pools the 5 suites that are not built from deliberate variants of one question. Confidence here is the probability of the most likely answer, for all question types.

```
confidence     n    mean   right  95% CI of right    0%                100%
0.52-0.96    68   86.6%   80.9%  71.2% to 89.9%     ################C...
0.96-0.97    68   96.5%  100.0%  94.4% to 100.0%    ##################C#
0.97-0.98    68   97.5%   97.1%  89.9% to 99.2%     ###################C
0.98-0.98    68   98.1%   97.1%  92.4% to 100.0%    ###################C
0.98-0.99    68   98.6%   97.1%  92.3% to 100.0%    ###################C
0.99-0.99    69   99.0%  100.0%  92.4% to 100.0%    ###################C
0.99-0.99    68   99.3%   98.5%  94.9% to 100.0%    ###################C
0.99-0.99    68   99.4%  100.0%  91.8% to 100.0%    ###################C
0.99-1.00    68   99.5%   98.5%  95.0% to 100.0%    ###################C
1.00-1.00    68   99.7%   98.5%  95.3% to 100.0%    ###################C
```
Each `#` is 5% of answers right; `C` marks the mean confidence, to the nearest 5%. `C` on the last `#` is a match. `C` to the right of the bar suggests overconfidence, `C` inside it underconfidence, but only trust a gap when the mean lies outside the 95% CI.

- **ECE 0.017** (n=681). ECE, expected calibration error, is the average gap between confidence and the share right; 0 is perfect. Luck alone makes it positive: a perfectly calibrated model would average 0.013 here and stay below 0.018 in 95% of repeats. This run's value is within that, so miscalibration is not shown. That is not proof of good calibration. The yardstick assumes independent answers; some here share a text or a question wording, so luck alone could reach somewhat higher.

| Type | n | Mean confidence | Right | ECE | ECE expected by luck (95th pct) |
|---|---|---|---|---|---|
| noul | 498 | 0.976 | 95.6% | 0.026 | 0.020 |
| choice | 108 | 0.971 | 100.0% | 0.029 | 0.058 |
| score | 75 | 0.968 | 100.0% | 0.032 | 0.068 |

With several types compared, one can slightly pass its limit by luck.

**Pooling can hide a bad test among good ones**, so here is each test alone.

| Test | n | Mean confidence | Right | ECE | Luck limit (95th pct) | Above limit |
|---|---|---|---|---|---|---|
| Routing | 108 | 0.971 | 100.0% | 0.029 | 0.058 | no |
| Chained reasoning | 100 | 0.939 | 80.0% | 0.142 | 0.066 | yes |
| Yes/no facts | 318 | 0.985 | 99.4% | 0.009 | 0.022 | no |
| Numbers and dates | 80 | 0.987 | 100.0% | 0.013 | 0.034 | no |
| Severity scores | 75 | 0.968 | 100.0% | 0.032 | 0.068 | no |

With 5 tests compared, one can slightly pass its limit by luck. The size of the gap between mean confidence and share right matters more.

**Acting only on confident answers.** Raising the threshold drops the less confident answers. Coverage is the share kept.

| Threshold | Coverage | Accuracy | 95% CI | n |
|---|---|---|---|---|
| 0.00 | 100.0% | 96.8% | 95.3% to 98.1% | 681 |
| 0.60 | 99.7% | 96.8% | 95.2% to 98.1% | 679 |
| 0.70 | 99.1% | 97.2% | 95.8% to 98.4% | 675 |
| 0.80 | 98.1% | 97.6% | 96.3% to 98.7% | 668 |
| 0.90 | 95.2% | 98.1% | 97.0% to 99.1% | 648 |
| 0.95 | 91.9% | 98.6% | 97.4% to 99.4% | 626 |
| 0.99 | 45.4% | 99.0% | 97.7% to 100.0% | 309 |

- Smallest threshold with 95% accuracy: 0.521, keeping 100.0% (accuracy 95% CI 95.3% to 98.1%, n=681).
- Smallest threshold with 99% accuracy: 0.987, keeping 53.5% (accuracy 95% CI 98.1% to 100.0%, n=364).

These thresholds were picked on the data they are measured on, so they may do worse on new data.

## API behaviour

- Latency: median 135 ms, 95th percentile 226 ms (n=863 successful calls, cached answers excluded). Measured from this machine, network included, so it is not comparable with Google's own figure.
- Requests sent (including retries): 863; answers reused from cache: 37; input tokens: 270,230.

**Do answers follow the documented rules?** Allowing for rounding.

| Rule | Checked | Broken | Largest deviation |
|---|---|---|---|
| noul confidence = max(p, 1-p) | 1356 | 0 | 0.0000 |
| choice probabilities sum to 1 | 263 | 0 | 0.0000 |
| choice = most likely option | 263 | 0 | 0.0000 |
| choice confidence = p of winner | 263 | 0 | 0.0000 |
| score = sum of level x probability | 89 | 0 | 0.0000 |
| well-formed answer | 1708 | 0 | 0.0000 |

**Score confidence.** Google does not disclose the formula. Average miss of some guesses:

| Formula | Mean abs. error | Largest error | Answers missed | n |
|---|---|---|---|---|
| 1 - mad/max_mad | 0.0000 | 0.0000 | 0 | 89 |
| max p | 0.0118 | 0.1420 | 89 | 89 |
| 1 - var/max_var | 0.0190 | 0.1525 | 89 | 89 |
| 1 - entropy/max_entropy | 0.0722 | 0.2393 | 89 | 89 |
| 1 - std/max_std | 0.0877 | 0.1963 | 89 | 89 |

All 89 answers are consistent with `1 - mad/max_mad`, within rounding. Each other formula misses at least one by more than rounding explains. That is not proof that it is the formula.

## Limits of this evaluation

- **Synthetic data.** Texts come from templates, not real users. Real inputs are messier, and results may not carry over.
- **Ceiling effects.** Template questions can be easy. A score near 100% says the test is easy for this model, not that the model does not make mistakes.
- **Small samples.** 1046 scored questions in total, split across suites. Differences inside the intervals are not findings.
- **Many comparisons.** With this many numbers, a few will look unusual by luck.
- **One moment.** The service can change without notice; this is one run.
- **No comparison model.** Nothing here says whether this model is better or worse than another.
