# Independent reviews of the shop data

A fresh subagent reads the data without our conclusions and tries to break it. Reviewer and authors are
the same kind of AI, so shared blind spots are possible. Label errors are estimates from small samples.

| | Build | Verdict | Leaks | Headline label error |
|---|---|---|---|---|
| 1 | 150 people, 750 checkouts | fit to run; we chose to improve it | none found | atypical about 10%; typical about 19%, 49% for new customers |
| 2 | 300 people, 900 checkouts (`5954e01`) | **fix first** | none found | about 15-20% of pairs |
| 2, second pass | rebuilt with seasons (`8f45e15`) | fit to run | none found | 3% of pairs clearly wrong, 16% with debatable |
| 3, final build | more new products (`49a4cd6`) | **fit to run** | none found | 0 of 50 pairs clearly wrong (0-7%), 12% with debatable |

## Review 1: what changed

Test orders that nothing in the history supports are flagged (`hinted`) and scored apart; odd orders no longer
carry gift options; hints must concern the product; clothes for a partner come in the partner's size.

## Review 2: what it found

1. "Fitting" was too loose: any product for a child of the right age counted, such as soccer cleats
   because there is a teenager.
2. Some "odd" orders were odd for nobody: printers, headphones, water bottles.
3. Twenty products made up 40% of the test orders, and the uncertainty ranges ignored this.
4. With deep sale discounts, date and discount together would have given odd orders away.
5. Small absurdities: small-breed food for a police shepherd, sizes far off, three phones in 16 months.

It also put the best possible score at about 90-95% of headline pairs. The simple "never bought this
category" rule already gets about 85%, so there is little room between a simple rule and a perfect reader.

## Review 2, second pass (`8f45e15`): fit to run

- **Labels:** in 2 of 70 fresh pairs (3%, interval 1-10%) one side was clearly wrong; counting debatable ones, 11
  of 70 (16%).
- **Leaks:** none. Date, discount and sale status give nothing away.
- **Pairs aside,** the order alone hints a little at whether it is odd (0.60 where 0.50 is chance), because everyday
  goods are never odd. Scores outside pairs must be read against 0.60.
- **Question 5 was nearly impossible to pass,** because a simple rule had become too good. Its main test was changed
  before the run; see [the goals](shop-goals.md).
- **Small errors in the calendar:** snow shovels sold in spring, sunscreen in December.
- **Too few new products** among the test orders (17%). The next build raised this to 25%; the affected checks were
  repeated in review 3.

## Review 3: the build for the live run (`49a4cd6`)

- **Mechanical checks:** the rebuild is identical, every recomputed figure matches, and nothing leaks.
- **Labels:** 50 fresh pairs, 30 of them on new products. None clearly wrong, about 6 debatable.
- **Price levels** differ within a demographic group as much as in earlier builds, although one test limit had been
  loosened. One group is narrow: 18-29 with a partner, 10 people.
- **Scoring:** the marks of questions 6 and 7 needed repair; see [the goals](shop-goals.md).

### What this data can decide

Estimated by simulation, before the full run:

| Question | Can it be decided? |
|---|---|
| 1, 2 | yes, unless the result lies close to the mark |
| 3, 4 | yes, if the gain in rank correlation is above about 0.03 |
| 5 | only for a near-perfect model: one that gets 97% of pairs right clearly beats the rule 77% of the time, 95% right only 47% |
| 6 | yes for a model about 94% right; at 85% it is undecided about half the time |
| 7 | reviewed under its old mark, which nobody could meet; the mark has been replaced since |
