# Independent reviews of the shop data

A fresh subagent reads the data without our conclusions and tries to break it. Reviewer and authors are
the same kind of AI, so shared blind spots are possible. Label errors are estimates from small samples.

| | Build | Verdict | Leaks | Headline label error |
|---|---|---|---|---|
| 1 | 150 people, 750 checkouts | fit to run; we chose to improve it | none found | atypical about 10%; typical about 19%, 49% for new customers |
| 2 | 300 people, 900 checkouts (`5954e01`) | **fix first** | none found | about 15-20% of pairs |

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

*The fixes are being built; a second pass will be recorded here.*
