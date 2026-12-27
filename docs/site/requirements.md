# Site checklist

Go through every item before publishing a change to a page, also after a rewrite. These are notes for whoever edits the site. They describe what the pages should
do, and their wording should never show up on a page.

## Story
1. **A four-way contest is the backbone** of every page: Regression, Google's API, GBM, GBM + Google. None of them is an appendix, neither is any later test.
2. **Upfront framing:** a table with labelled history is home ground for a GBM, so it is no surprise that Google does not beat it. Google's strength is getting close without
   training made for this shop. Both near the top, with honest limits.
3. **How much history a trained model needs** (learning curve) is woven into that story on all pages.
4. **The original questions stay answered:** how the model works, how the API works, and how good both are.
5. Google's likelihood is compared with the true odds **and** with what really happened: was the order returned?
6. Can it read the person from purchases alone, notice an out-of-character order, and rate it riskier? New against long-standing customers, new against established products, new versions, category figures.
7. **How the data came about:** people first, then their orders through life; not alike even within a demographic; buyers who change over the years; seasons and Black Friday; only what a store
   would have reaches the model; returns are drawn by odds, not decided by a rule.

## Reader
8. An average software engineer who may not know stats, ML or LLMs. Explain; never talk down to those who do know. Exact details in collapsed parts.
9. Succinct, clear, simple. Nothing said twice.
10. Honest, also when the result is harsh: no overclaiming, no softening, limits stated, what Google claims kept apart from what we measured.

24. Reads as if a person wrote it: connected sentences, plain headings, no slogans, no clipped one-liners, no bold lead-in on every bullet.
25. Nothing on the page is an instruction to the writer: not who it is for, how simple or honest it is, or how it was put together. Say the thing itself.

## Results page
11. **Visuals first.** Numbers that a reader has to compare stand in a chart with direct labels, not in text or chips.
12. Interactive charts from a CDN library: attractive, with useful details on hover or tap.
13. Colour, chips, tags and bold type call out what matters. It should have some flair.
14. **Good news and bad news are told apart by colour.**
15. **Every chart says what it shows now**, computed from the latest data, besides how to read it in general. It updates when the results do.
16. The page can be replaced while a run keeps updating the data.

## Architecture page
17. Explains everything: the problem, the data generator, the contestants, how the evals run, the scoring. As much as possible through Archify diagrams.
18. **Diagrams are embedded and interactive**, about the size of the picture. No separate "open full size" link: Archify has its own button.
19. **A strip beside each diagram stays free**, so that a finger can scroll the page there.
20. No diagram that need not exist.

## Around the pages
21. The links between results and architecture are **equally prominent**. The written discussion is linked where a reader looks for it.
22. Works on a phone first.
23. Documentation changes in the same commit as the code. All work goes to `main`.
