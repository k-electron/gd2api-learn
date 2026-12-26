# The site

The website: a guide to how the test works, and the results of the shop test. GitHub Pages serves the `docs`
folder of `main`; `docs/index.html` leads here, and whatever is pushed appears within a few minutes. Plain files with
relative links, so any other static host will do too.

- `index.html`: the guide, for software engineers, with the exact details in collapsed parts. Each diagram
  starts as a picture from `../architecture/`. When it comes near the screen, or its collapsed part is opened, the interactive
  `<name>.html` takes its place in a frame of the same size. Without JavaScript, or if a file is missing, the picture stays.
  *Regenerating the diagrams* in the [technical guide](../architecture.md) makes both. The page holds
  numbers from the shop data, pass marks and the one order in `example.json`, but no other results; when data or marks change, it must change too. Links such as
  `#shop` or `#quota` lead to a diagram.
- `<name>.html`: one interactive diagram each, which also works when opened alone. `archify/head.js` and
  `archify/viewer.js` hold the part that all of them share, about 300 KB compressed and loaded once.
  `archify/inline.js` fits a diagram into the guide: a tap marks a box and its connections and names them below, a finger or
  wheel scrolls the page (on a phone, a strip of 48 px beside each diagram also stays free for that), and Archify's own button enlarges the diagram. That uses the browser's full screen, or covers the
  page where a frame cannot have one, as expected on an iPhone.
- `results.html`: the results, in plain words and with charts. Reads `results.json` beside it, a copy of a run's
  `report.json`, and says so when there is none. Every sentence that states a result is computed from that file. Data
  from a mock run gets a large MOCK banner. The page can be replaced at any time, also while a run rewrites the data.
  It opens with a scoreboard of the seven questions, then lists the good news, the bad news and what is mixed or too early to tell.
  The section *Google against a GBM* shows the extra test, from the key `gbm` of the file (see below).
- `example.json` (optional, written once): one order of the live run with its request and answer, and the rule by which
  it was chosen. Its list of past orders is shortened, and says so. The page shows it only beside the run it names;
  otherwise it takes an order from `results.json`.
- `findings.html`: the written discussion of the finished run `live-shop-20261225-230122`: the short version, good news, bad
  news and what is mixed or undecided, the extra test against a GBM, advice, and what the test cannot show. It is static and written by hand, in the look of
  `results.html`. Its numbers are frozen to that run, and for the extra test also to `live-shop-past-20261226-054349`. They do not follow `results.json`, so a new run needs a new text. Most come
  from the run's `report.json`. Those that are not in there are named under *The numbers behind this page*.
- `findings.json` (optional): `{"href": "findings.html", "summary": "One sentence."}` adds a link to the written
  discussion near the top of the results. A key `findings` in `results.json` with the same content does too. The page shows
  it beside any run, so remove or rewrite it when `results.json` changes to another run.

How `results.html` words and colours the results, all by fixed rules in the page and again at each refresh:

- **Three colours for news**, always with an icon and a word: green with a check is good, red with a cross is bad, violet
  with a dash is mixed or too early to tell. The verdicts holds up, falls short and undecided use the same three. They are
  told apart from the colours of the charts (blue is the API, green-blue the true odds, orange came back, grey the regression, the GBM or
  kept). Yellow is for mock, live and provisional only.
- **The colour goes by the numbers, not by the verdict alone**, so a question that holds up can hold bad news. A distance from
  the true odds is good up to 5 points and bad above 10, the marks of question 1, also where no verdict depends on it. For an
  average distance, answers that are clearly too high or too low make good news mixed and mixed news bad. A
  difference is good or bad only when its 95% interval excludes zero, except that no measured gain is bad, as in the marks.
  Being level with the regression is mixed. In question 6, no clear drop is good only if a drop of 10 points or more is
  ruled out and the model clearly beats a coin flip where a stereotype is broken. The chart of the riskiest orders has no
  interval, so it is never good.
- **"What it shows now"** above every chart is built from the numbers that the chart draws, in the same step (`shows` in the
  script, and `now` and `view` for the two charts that the reader can change). Groups under 30 orders or pairs are named as too
  small, and no sentence draws a conclusion from them. "Clearly" needs an interval that excludes no difference.
- **Distances of single orders** are weighted to the shop's usual mix with the column `weight` of `checkouts`. Without that
  column every order counts alike, and the page says so.
- **Orders out of character** get a caveat in question 1, and an entry in the news, when their average likelihood is more than 5
  points from their average true odds; above 10 it is bad news. The verdict covers the shop's usual mix, where such orders
  are rare. This too needs the column `weight`, and 30 such orders.
- **The extra test, Google against a GBM**, was added after the first results were known. So G1 and G2 stand in a box with a broken
  border, in their own section and behind a link under the scoreboard; the count of the seven verdicts leaves them out. Their news
  starts with "Extra test". G1 is good news only when Google is clearly ahead of the GBM, mixed when it is level, and bad when clearly behind.
  G2 is good when the gain over the control is clear, mixed when luck could explain it, and bad when no gain is measured. A
  measured gain of at most 0.005 is called practically none, and is mixed. This limit (`TINY` in the
  script) was chosen after the result was known, and the page says so. It changes wording and colour, no verdict. The interval of the gain
  leaves out the luck of which past purchases the combination learned from, so the page never uses it to rule a gain out, and says so. When
  nothing speaks for Google, a box under the two verdicts says so outright. Scores there have three digits, because the differences are small. On actual
  returns, only a clear difference gets a colour other than mixed. For the same product and two customers, the colour goes by
  the distance from the true difference in points, with the marks above. When Google is clearly worse than the GBM on orders out of
  character, it is one step harsher; when clearly better, bad becomes mixed. Such a clear difference also gets an entry in the news, with the
  number of side comparisons and the warning that some look clear by luck. In the charts of that section, blue uses Google's answers and grey does not.
  The published results hold the finished comparison (`gbm.status` is `ready`). For a run whose past purchases are not all
  answered, it is `waiting`: the section then shows the number of answers so far and no score. Without the key it is hidden.
- **Two rivals, two names:** "the regression" is the logistic regression of the seven questions, "the GBM" is the one of the extra test.
- **What it guesses about the customer** (`persona`) had no pass mark, so it has no verdict and no row on the scoreboard. It
  is good or bad news per fact, against always giving the commonest answer.
- **Advice** names this invented shop, and covers only the likelihoods with 30 or more orders.
- **Bad news is never folded away.** Long lists of good or mixed news are, after four items.
- **"Small sample"** means fewer than 100 orders or pairs.

The charts use [Apache ECharts](https://echarts.apache.org/) 6.1.0 (Apache License 2.0), the only third-party script. It
comes from cdn.jsdelivr.net, and the browser refuses a copy that does not match the checksum in the page, so a new version
needs a new checksum. Without it the charts are missing, but every sentence and table is still there. The font comes from
Google Fonts.

While a run is unfinished, the page shows how many requests are answered, calls every verdict provisional, and looks for
a new `results.json` every 2 minutes without moving the reader. After that it looks every 15 minutes, but only while a
comparison with a GBM is waiting. **Only a finished run counts.** This keeps the
file current, and stops when the run is finished; publishing it is a separate step:

```bash
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site
```
