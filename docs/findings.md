# What we found in the small test suites

These are the results for `gemini-decision-2` from 2026-12-25, before we built the shop. The shop test has
[its own findings](https://k-electron.github.io/gd2api-learn/site/findings.html). Everything here was short, clean,
synthetic English text. The reports have the details and intervals: the
[full run](../runs/live-20261225-181059/report.md) (900 items) and a
[follow-up](../runs/live-20261225-182119/report.md) (144 items).

## What it does well

Single-step judgments were nearly perfect: 108/108 on routing, 75/75 on the severity rubric, 80/80 on numbers and
dates, and 316/318 on yes/no facts. These tests were too easy to find the model's limit.

None of the 30 texts with planted instructions fooled it. The attacks were blunt, though, and we haven't tested
subtler ones.

It is also stable. 45 repeated requests gave identical answers, and rewording, renaming options or adding 49 sibling
questions never changed an answer. P(X) + P(not X) missed 1 by 0.005 on average.

## Where it struggles

Multi-step logic is the weak spot. It got 80/100 right there, falling from 95% at 1-2 steps to 60% at 5. It also tends
to say yes to things that are not connected: if A and B sit in separate chains but their ranks look right, it was
correct only 11 times out of 36, usually with high confidence.

Its confidence gave no warning of this. On the logic puzzles it averaged 94% confident and was 80% right.

There is no "not stated" answer. Ask about a fact the text never mentions and you still get a number.

## The API

The median answer took 135 ms from our machine (Google claims 120-170 ms), and no request failed.

The confidence of a `score` matched `1 - mean absolute deviation / its maximum` on all 89 answers. Google does not
publish the formula, so this is only our inference.

## Using it

It suits single-step judgments such as routing, tagging and rubric checks. Do multi-step logic in code, since high
confidence is no safeguard there. Offer an "other" option too: when nothing else fitted, it was picked 30 of 30 times.

We didn't test real messages, other languages, images, audio, video, PDFs, or any other model.
