# The site

The website: a guide to how the test works, and the results of the shop test. GitHub Pages serves the `docs`
folder of `main`; `docs/index.html` leads here, and whatever is pushed appears within a few minutes. Plain files with
relative links, so any other static host will do too.

**Before publishing a change to a page, check it against [`requirements.md`](requirements.md)**, the owner's collected requests.

- `index.html`: the guide, for software engineers, with the exact details in collapsed parts. Each diagram
  starts as a picture from `../architecture/`. When it comes near the screen, or its collapsed part is opened, the interactive
  `<name>.html` takes its place in a frame of the same size. Without JavaScript, or if a file is missing, the picture stays.
  *Regenerating the diagrams* in the [technical guide](../architecture.md) makes both. The page holds
  numbers from the shop data, pass marks, the one order in `example.json`, and under *What came out* the main results of the finished runs; when data, marks or runs change, it must change too. Links such as
  `#shop` or `#quota` lead to a diagram.
- `<name>.html`: one interactive diagram each, which also works when opened alone. `archify/head.js` and
  `archify/viewer.js` hold the part that all of them share, about 300 KB compressed and loaded once.
  `archify/inline.js` fits a diagram into the guide: a tap marks a box and its connections and names them below, a finger or
  wheel scrolls the page (on a phone, a strip of 48 px beside each diagram also stays free for that), and Archify's own button enlarges the diagram. That uses the browser's full screen, or covers the
  page where a frame cannot have one, as expected on an iPhone.
- `results.html`: the results, as a contest of four: a regression, Google's API, a GBM, and GBM + Google. Charts carry the
  comparisons, text only names them. Reads `results.json` beside it, a copy of a run's `report.json`, and says so when there is
  none. Every sentence that states a result is computed from that file. Data from a mock run gets a large MOCK banner, and never
  the name of Google. The page can be replaced at any time, also while a run rewrites the data. From top to bottom:
  1. the headline, the main chart (four measures to choose from, for all test orders and for ordinary ones) beside what each contestant
     learned from and how many odd orders the test and the shop hold, and two points of equal weight: why no win is no surprise, and what is remarkable about a result without training;
  2. the learning curve: how much history a trained model needs to catch up with Google. Hidden without the key `learning_curve`;
  3. the difference to the GBM, magnified, for all, ordinary and odd orders;
  4. who the contestants are, one order with everybody's number, six rounds with all contestants, and what to do with it;
  5. what makes Google's answers good or bad, about Google alone;
  6. the board of all nine verdicts, the limits, and links to the written discussion and the guide.
- `example.json` (optional, written once): one order of the live run with its request and answer, and the rule by which
  it was chosen. Its list of past orders is shortened, and says so. The page shows it only beside the run it names.
- `findings.html`: the written discussion of the finished run `live-shop-20261225-230122`: the four contestants side by side, how much
  history a trained model needs, what makes Google's answers good or bad, advice, and what the test cannot show. It is static and written by hand, in the look of
  `results.html`. Its numbers are frozen to that run, and for GBM + Google also to `live-shop-past-20261226-054349`. They do not follow `results.json`, so a new run needs a new text. Most come
  from the run's `report.json`. Those that are not in there are named under *The numbers behind this page*.
- `findings.json` (optional): `{"href": "findings.html", "summary": "One sentence."}` adds a link to the written
  discussion at the top of the results, and one at the end. The results page does not show the summary, which would say the headline once more. A key `findings` in `results.json` with the same content does too. The page shows
  it beside any run, so remove or rewrite it when `results.json` changes to another run.

How `results.html` draws, words and colours the results, all by fixed rules in the page and again at each refresh:

- **One colour and one shape per contestant**, the same in every chart: regression purple with a triangle, Google blue with a
  circle, GBM orange with a square, GBM + Google both colours with a split circle. True odds are a green-blue diamond. Grey is
  for guessing, simple rules and averages. An order that came back is a black dot, a kept one an outline. Yellow is for mock, live,
  provisional and "added later" only.
- **Every chart has a coloured box that says what it shows now**, built from the numbers that the chart draws, and *How to
  read this* below it. Green with a check is good news, red with a cross bad, grey with a dash mixed, level or too early to tell.
  In the contest it is news *for Google*, unless all contestants fail or succeed alike. Verdicts use the same three colours.
- **Right is better** in the comparisons of the contest, so the scale of the distance from the true odds runs backwards.
- **The main chart is zoomed in**, so that the marks and their 95% intervals can be told apart. The scale spans them in round steps,
  and the text above says in bold where it starts and what guessing would get. A dotted line marks Google in each group. Ordinary orders stand beside all orders because the test holds far more odd
  orders than the shop does; the news goes by both.
- **One name each:** "order of risk" for the rank correlation with the true odds, "odd orders" for those out of character
  (`atypical` in the data). Both are explained once, at the main chart. Only the text of the question sent to the API says "out of character".
- **"Clearly"** needs a 95% interval that excludes no difference. An undecided verdict is called neither a win nor a loss.
- **The headline** opens with the learning curve, if there is one: how much history a trained model needs to do as well as Google, on all and on ordinary orders. Elsewhere on the page this is said in other words. Then it follows Google's difference to the GBM and to the regression in the order of risk (rank correlation with the true odds). If the
  difference over all orders is clear, it says that. If not, it looks at ordinary and odd orders apart, and the page says that this
  split came after the planned test and decides no verdict. If nothing is clear, there is no clear winner. "No surprise" stands there only when the trained models lead. "A little" and
  "close" mean at most 0.05 (`CLOSE` in the script), "by far" more than 0.15.
- **What Google adds to the GBM** goes by the difference of G2, against the control. A gain of at most 0.005 that is not clear is "no gain
  that we could measure" (`TINY`, chosen after the result was known). The interval leaves out which past purchases the combination learned
  from, so the page warns against reading a win into it.
- **The two points beside the main chart** change with the data: ahead, close, some way behind or far behind.
- **The learning curve** is an exploration without a verdict. Its sentences, the headline's sentence on training and the rule of
  thumb in the advice take their sizes from `learning_curve.reading`, and a `note` there is shown up to its colon. The bars
  below the curve follow the interval at each size. The advice also says where Google's
  clear lead ends sooner on what really came back. The dashed line is the product's past return rate (`scores.product_shrunk`).
- **Round 2** says "about level" when all average gaps are within 5 points. That is good news for all, never for one of them, because their
  intervals overlap. **Against what came back**, it subtracts the share that came back from the mean likelihood. Its interval counts only the luck of the returns.
- **Round 6** counts on how many orders Google or the GBM is closer. "More often" needs a 95% interval of that share without 50%,
  "about half" one that holds 50%, and a share from 45% to 55%. The interval treats orders as independent.
- **Verdicts:** the count covers the seven questions from before the first run. G1 and G2 are tagged "Added later" and not
  counted. Each row shows the value, its interval and the pass mark. "Small sample" means fewer than 100 orders or pairs.
- **Groups under 30** orders, pairs or customers are drawn pale, and no sentence draws a conclusion from them. The round on
  groups says how many comparisons it holds, and how many would look clear by luck.
- **Averages** are weighted to the shop's usual mix. In the rows by true odds, every order counts alike.
- **What it guesses about the customer** (`persona`) had no pass mark, so it has no verdict.

With fewer contestants the page still works. While past purchases are being answered (`gbm.status` is `waiting`), it compares
Google with the regression and says that the GBM is to come. A file without the keys `gbm`, `contest` or `learning_curve` loses only the parts that need them.

Keep the anchors that other pages link to: `#verdicts`, `#gbm`, `#means`, `#misfits`, `#person`, `#little`, `#guesses`,
`#history`, `#record`, `#orders`, `#ranks`, `#about` and `#reading`. The learning curve is `#curve`, the magnified difference `#difference`.

Most charts are plain HTML and need no library. Two use [Apache ECharts](https://echarts.apache.org/) 6.1.0 (Apache License
2.0), the only third-party script: the curves of the riskiest orders and the dots of the single orders. It comes from
cdn.jsdelivr.net, and the browser refuses a copy that does not match the checksum in the page, so a new version needs a new
checksum. Without it those two charts are missing, and the page says so; their numbers are in the tables. The font comes from Google Fonts.

While a run is unfinished, the page shows how many requests are answered, calls every verdict provisional, and looks for
a new `results.json` every 2 minutes without moving the reader. After that it looks every 15 minutes, but only while a
comparison with a GBM is waiting. **Only a finished run counts.** This keeps the
file current, and stops when the run is finished; publishing it is a separate step:

```bash
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site
```
