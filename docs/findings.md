# What we found in the small test suites

The shop test has [its own findings](https://k-electron.github.io/gd2api-learn/site/findings.html).

`gemini-decision-2`, 2026-12-25. Synthetic, short, clean English text only. Details and intervals:
[full run](../runs/live-20261225-181059/report.md) (900 items),
[follow-up](../runs/live-20261225-182119/report.md) (144 items).

**Strong here**
- Routing 108/108, severity rubric 75/75, numbers and dates 80/80, yes/no facts 316/318. These tests
  were too easy to find the model's limit.
- 30 texts with planted instructions: none was fooled. The attacks were blunt; subtler ones are untested.
- Stable: 45 repeated requests gave identical answers; rewording, renaming options and adding 49
  sibling questions never changed an answer.
- P(X) + P(not X) missed 1 by 0.005 on average.

**Weak**
- **Multi-step logic: 80/100**, falling from 95% at 1-2 steps to 60% at 5.
- **It says yes to things that are not connected.** If A and B sit in separate chains but their ranks
  look right, it was correct 11 times out of 36, usually with high confidence.
- **Confidence did not warn us.** On logic puzzles it averaged 94% confident and was 80% right.
- There is no "not stated" answer. Asked about a fact the text never mentions, it still gives a number.

**API**
- Median 135 ms from our machine (Google claims 120-170 ms). No failed requests.
- `score` confidence matched `1 - mean absolute deviation / its maximum` on all 89 answers. Google does
  not publish the formula, so treat this as our inference.

**So**
- Good fit: single-step judgments such as routing, tagging and rubric checks.
- Do multi-step logic in code. High confidence is not a safeguard there.
- Offer an "other" option: it was picked 30 of 30 times when nothing else fitted.
- Not tested: real messages, other languages, images, audio, video, PDFs, or any other model.
