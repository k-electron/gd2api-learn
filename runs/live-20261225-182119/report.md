# Decisions API evaluation: gemini-decision-2

Started 2026-12-25 18:21 UTC, finished 2026-12-25 18:21 UTC.

## Summary

| Test | Measure | Result | 95% CI | n | Errors | Not run | Reading |
|---|---|---|---|---|---|---|---|
| Connected or not | Accuracy | 82.6% | 75.6% to 88.0% | 144 | 0 | 0 | Clear misses on this data. |

A 95% CI (confidence interval) is the range of true values reasonably consistent with this sample. A wide one means the test was too small to say much. It covers sampling luck only, not flaws in the questions.

Yes/no answers count as yes when P(yes) is at least 0.5. n is the number of questions, pairs or groups behind the result. Where questions share a text or a group, the interval treats them as one unit (for yes/no facts, see that section). n/a means there was too little data, or too little variety in it, to compute the number.

Not in this run: noul_facts, choice_routing, score_severity, hops, numeric, haystack, injection, known_odds, negation, option_order, no_fit, batch_shape, paraphrase.

Terms used in the tables below:

- **Brier score**: average squared gap between the probabilities and what was true. 0 is best. For yes/no it runs to 1, and always saying 50% scores 0.25; for choice and score questions it is summed over options and runs to 2.
- **Log loss**: average penalty for the probability given to the right answer; 0 is best, and confident mistakes cost most.
- **AUROC**: the chance that a random true-yes question gets a higher P(yes) than a random true-no one. 0.5 is guessing, 1 is perfect ranking.
- **F1**: one number for yes answers that balances missed ones against false ones; 1 is best.
- **Weighted kappa**: agreement on an ordered scale beyond chance, with far misses costing more; 0 is chance, 1 is perfect.

## Connected or not

Follow-up to chained reasoning, on new puzzles: is A linked to B at all? Only `connected` pairs are a yes. In `unconnected_up` the pair is unlinked but A sits lower in its own chain than B does in the other, as a yes would look; in `unconnected_down` it is the other way round. If the model checked the links, all four cases would score alike.

144 of 144 questions answered.

**Accuracy 82.6%** (95% CI 75.6% to 88.0%, n=144, Wilson). Clear misses on this data.

| case | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| connected | 100.0% | 90.4% to 100.0% | 36 | 0 | 0 |
| reversed | 100.0% | 90.4% to 100.0% | 36 | 0 | 0 |
| unconnected_down | 100.0% | 90.4% to 100.0% | 36 | 0 | 0 |
| unconnected_up | 30.6% | 18.0% to 46.9% | 36 | 0 | 0 |

| gap | Accuracy | 95% CI | n | Errors | Not run |
|---|---|---|---|---|---|
| 1 | 91.7% | 80.4% to 96.7% | 48 | 0 | 0 |
| 3 | 79.2% | 65.7% to 88.3% | 48 | 0 | 0 |
| 5 | 77.1% | 63.5% to 86.7% | 48 | 0 | 0 |

| noul, n=144 | Value | 95% CI |
|---|---|---|
| Right when the answer is yes | 100.0% (36 of 36) | 90.4% to 100.0% |
| Right when the answer is no | 76.9% (83 of 108) | 68.1% to 83.8% |
| Balanced accuracy | 88.4% | 83.9% to 92.3% |
| F1 (yes) | 0.742 | 0.636 to 0.832 |
| AUROC | 0.993 | 0.981 to 1.000 |
| Brier score | 0.152 | 0.100 to 0.209 |
| Log loss | 0.555 | 0.366 to 0.766 |

## Calibration

Calibration asks whether stated confidence can be taken at face value: of the answers given 80% confidence, are about 80% right?

This pools all labelled answers except attacked inputs. Many are near-copies, so the real sample is smaller than n. Confidence here is the probability of the most likely answer, for all question types.

```
confidence     n    mean   right  95% CI of right    0%                100%
0.71-0.91    14   84.3%   42.9%  21.4% to 67.4%     #########.......C...
0.91-0.97    15   94.7%   46.7%  24.8% to 69.9%     #########.........C.
0.97-0.99    14   98.1%   64.3%  38.8% to 83.7%     #############......C
0.99-0.99    15   98.9%   86.7%  62.1% to 96.3%     #################..C
0.99-0.99    14   99.2%  100.0%  78.5% to 100.0%    ###################C
0.99-0.99    14   99.3%  100.0%  78.5% to 100.0%    ###################C
0.99-0.99    15   99.4%   93.3%  70.2% to 98.8%     ###################C
0.99-1.00    14   99.5%  100.0%  78.5% to 100.0%    ###################C
1.00-1.00    15   99.6%   93.3%  70.2% to 98.8%     ###################C
1.00-1.00    14   99.8%  100.0%  78.5% to 100.0%    ###################C
```
Each `#` is 5% of answers right; `C` marks the mean confidence, to the nearest 5%. `C` on the last `#` is a match. `C` to the right of the bar suggests overconfidence, `C` inside it underconfidence, but only trust a gap when the mean lies outside the 95% CI.

- **ECE 0.151** (n=144). ECE, expected calibration error, is the average gap between confidence and the share right; 0 is perfect. Luck alone makes it positive: a perfectly calibrated model would average 0.023 here and stay below 0.039 in 95% of repeats. This run's value is above that, which is evidence of some miscalibration on this data.

| Type | n | Mean confidence | Right | ECE | ECE expected by luck (95th pct) |
|---|---|---|---|---|---|
| noul | 144 | 0.973 | 82.6% | 0.151 | 0.039 |

**Acting only on confident answers.** Raising the threshold drops the less confident answers. Coverage is the share kept.

| Threshold | Coverage | Accuracy | 95% CI | n |
|---|---|---|---|---|
| 0.00 | 100.0% | 82.6% | 75.6% to 88.0% | 144 |
| 0.60 | 100.0% | 82.6% | 75.6% to 88.0% | 144 |
| 0.70 | 100.0% | 82.6% | 75.6% to 88.0% | 144 |
| 0.80 | 97.9% | 83.0% | 75.9% to 88.3% | 141 |
| 0.90 | 91.0% | 86.3% | 79.3% to 91.1% | 131 |
| 0.95 | 85.4% | 90.2% | 83.7% to 94.3% | 123 |
| 0.99 | 62.5% | 97.8% | 92.3% to 99.4% | 90 |

- Smallest threshold with 95% accuracy: 0.985, keeping 73.6% (accuracy 95% CI 89.4% to 98.0%, n=106).
- No threshold reached 99% accuracy with at least 30 answers kept.

These thresholds were picked on the data they are measured on, so they may do worse on new data.

## API behaviour

- Latency: median 137 ms, 95th percentile 237 ms (n=144 successful calls, cached answers excluded). Measured from this machine, network included, so it is not comparable with Google's own figure.
- Requests sent (including retries): 144; answers reused from cache: 0; input tokens: 26,702.

**Do answers follow the documented rules?** Allowing for rounding.

| Rule | Checked | Broken | Largest deviation |
|---|---|---|---|
| noul confidence = max(p, 1-p) | 144 | 0 | 0.0000 |
| choice probabilities sum to 1 | 0 | 0 | n/a |
| choice = most likely option | 0 | 0 | n/a |
| choice confidence = p of winner | 0 | 0 | n/a |
| score = sum of level x probability | 0 | 0 | n/a |
| well-formed answer | 144 | 0 | 0.0000 |

## Limits of this evaluation

- **Synthetic data.** Texts come from templates, not real users. Real inputs are messier, and results may not carry over.
- **Ceiling effects.** Template questions can be easy. A score near 100% says the test is easy for this model, not that the model does not make mistakes.
- **Small samples.** 144 scored questions in total, split across suites. Differences inside the intervals are not findings.
- **Many comparisons.** With this many numbers, a few will look unusual by luck.
- **One moment.** The service can change without notice; this is one run.
- **No comparison model.** Nothing here says whether this model is better or worse than another.
