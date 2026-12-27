# The site

These pages explain how the test works and show the results of the shop test. GitHub Pages serves the `docs` folder of
`main`, and `docs/index.html` leads here, so whatever you push appears within a few minutes. They are plain files with
relative links, so any other static host works too.

Before you publish a change to a page, go through the [site checklist](requirements.md).

## The files

- `index.html` is the guide to the test, with the exact details in collapsed parts. Each diagram starts as a picture from
  `../architecture/`. When it comes near the screen, or its collapsed part is opened, the interactive `<name>.html` takes its
  place in a frame of the same size. The picture stays if there is no JavaScript or a file is missing. *Regenerating the
  diagrams* in the [technical guide](../architecture.md) makes both. The page also holds numbers from the shop data, the pass
  marks, the one order in `example.json` and, under *What came out*, the main results of the finished runs, so it has to change
  when any of these do. Links such as `#shop` or `#quota` lead to a diagram.
- `<name>.html` is one interactive diagram, which also works when opened alone. `archify/head.js` and `archify/viewer.js` hold
  what all diagrams share, about 300 KB compressed and loaded once. `archify/inline.js` fits a diagram into the guide: a tap
  marks a box and its connections and names them below, and a finger or wheel scrolls the page. On a phone, a strip of 48 px
  beside each diagram also stays free for scrolling. Archify's own button enlarges a diagram to the browser's full screen, or
  makes it cover the page where a frame cannot have that, as we expect on an iPhone.
- `results.html` shows the results. It reads `results.json` beside it, a copy of a run's `report.json`, and says so when there
  is none. Data from a mock run gets a large MOCK banner and never the name of Google. You can replace the page at any time,
  also while a run rewrites the data.
- `example.json` (optional, written once) is one order of the live run with its request and answer, and the rule by which it was
  chosen. Its list of past orders is shortened, and the page says so. It is shown only beside the run it names.
- `findings.html` is the written discussion of the finished run `live-shop-20261225-230122`. It is written by hand, and its
  numbers are frozen to that run and, for GBM + Google, also to `live-shop-past-20261226-054349`. They do not follow
  `results.json`, so a new run needs a new text. Most of them come from the run's `report.json`, and the page names the others
  under *The numbers behind this page*.
- `findings.json` (optional) holds `{"href": "findings.html", "summary": "One sentence."}` and adds a link to the written
  discussion at the top and at the end of the results. A key `findings` in `results.json` with the same content does too. The
  summary is not shown. The link appears beside any run, so remove or rewrite the file when `results.json` changes to another run.

## What the results page shows

From top to bottom:

1. the headline and the main chart, with four measures to choose from, for all test orders and for ordinary ones. Beside it
   stand what each contestant learned from and how many odd orders the test and the shop hold. Below it, two boxes say how
   Google's place compares with what trained models can usually do, and how far Google gets without training;
2. the learning curve, which shows how much history a trained model needs to catch up with Google. It is hidden without the key
   `learning_curve`;
3. the difference to the GBM, magnified, for all, ordinary and odd orders;
4. the contestants, one order with everybody's number, six rounds with all contestants, and what to do with the results;
5. what makes Google's answers good or bad, about Google alone;
6. all nine verdicts, the limits, and links to the written discussion and the guide.

Keep the anchors that other pages link to: `#verdicts`, `#gbm`, `#means`, `#misfits`, `#person`, `#little`, `#guesses`,
`#history`, `#record`, `#orders`, `#ranks`, `#about` and `#reading`. The learning curve is `#curve`, and the magnified difference
is `#difference`.

A file without the keys `gbm`, `contest` or `learning_curve` loses only the parts that need them. While past purchases are
being answered (`gbm.status` is `waiting`), the page compares Google with the regression and says that the GBM is to come.

## How it chooses words and colours

Every sentence that states a result comes from fixed rules in the page, applied to the latest numbers at each refresh.

### Colours, shapes and scales

Each contestant has the same colour and shape in every chart: the regression is a purple triangle, Google a blue circle,
the GBM an orange square, and GBM + Google a circle split into both colours. True odds are a green-blue diamond, and grey is
for guessing, simple rules and averages. An order that came back is a black dot, a kept one an outline. Yellow is used only for
mock, live, provisional and "added later".

The box above a chart says what the chart shows now, and *How to read this* below it explains the marks. Its label names what
happened, such as "Google falls behind on ordinary orders" or "Within 5 points". Green with a check means it went well, red with
a cross that it went badly, and grey with a dash that it is mixed, level, unclear or too early to tell. Where contestants are
compared, the colour goes by how Google does, unless all of them fail or succeed alike. Verdicts use the same three colours.

Right is better wherever contestants are compared, so the scale of the distance from the true odds runs backwards. The
main chart is zoomed in, because otherwise the marks and their 95% intervals could not be told apart. Its scale spans them in
round steps, and the text above says in bold where it starts and what guessing would get. A dotted line marks Google in each
group. Ordinary orders stand beside all orders because the test holds far more odd orders than the shop does, and the label
takes both into account.

### Words

"Ranking score" is the rank correlation with the true odds, and "odd orders" are those out of character (`atypical` in
the data). Both are explained at the main chart. Only the text of the question sent to the API says "out of character".

"Clearly" needs a 95% interval that excludes no difference. An undecided verdict counts as neither a win nor a
loss.

The headline opens with the learning curve, if there is one: how much history a trained model needs to do as well as Google,
on all and on ordinary orders. Then it follows Google's difference to the GBM and to the regression in the ranking score. If the
difference over all orders is clear, it says that. If not, it looks at ordinary and odd orders apart, and the page says that
this split came after the planned test and doesn't count towards a verdict. If nothing is clear, there is no clear winner. "A
little" and "close" mean at most 0.05 (`CLOSE` in the script), and "by a wide margin" means more than 0.15.
Where the trained models are clearly ahead, it adds that this was to be expected on a table like this one.

What Google adds to the GBM goes by the difference of G2, against the control. A gain of at most 0.005 that is not clear is
"no gain that we could measure" (`TINY`, chosen after the result was known). The interval leaves out which past purchases the
combination learned from, so the page warns against reading a win into it.

The two boxes below the main chart change with the data. The first says why Google isn't ahead, or that it beats the trained
models. The second says ahead, close, some way behind or far behind.

The learning curve is an exploration without a verdict. Its sentences, the headline's sentence on training and the rule of
thumb in the advice take their sizes from `learning_curve.reading`, and a `note` there is shown up to its colon. The bars below
the curve follow the interval at each size. The advice also says where Google's clear lead ends sooner on actual returns. The
dashed line is the product's past return rate (`scores.product_shrunk`).

### Rounds, verdicts and small groups

Round 2 says "Within 5 points" when all average gaps are that small, which makes the box green for all of them.
It names no winner, because their intervals overlap. Against what came back, it subtracts the share that came back from the mean
likelihood, with an interval that counts only the luck of the returns. The round on groups says how many comparisons it holds
and how many would look clear by luck. Round 6 counts on how many orders Google or the GBM is closer. "More often" needs a 95%
interval of that share without 50%, and "about half" needs one that holds 50% and a share from 45% to 55%. The interval treats
orders as independent.

The count of verdicts covers the seven questions from before the first run. G1 and G2 are tagged "Added later" and not counted.
Each row shows the value, its interval and the pass mark. "Small sample" means fewer than 100 orders or pairs. What Google
guesses about the customer (`persona`) had no pass mark, so it has no verdict.

Groups under 30 orders, pairs or customers are drawn pale, and no sentence draws a conclusion from
them. Averages are weighted to the shop's usual mix, except in the rows by true odds, where every order counts alike.

## Libraries

Most charts are plain HTML. The curves of the riskiest orders and the dots of the single orders use
[Apache ECharts](https://echarts.apache.org/) 6.1.0 (Apache License 2.0), the only third-party script. It comes from
cdn.jsdelivr.net, and the browser refuses a copy that does not match the checksum in the page, so a new version needs a new
checksum. If it does not load, those two charts are missing and the page says so, but their numbers are still in the tables. The
font comes from Google Fonts.

## While a run is going on

The page shows how many requests are answered, calls every verdict provisional, and looks for a new `results.json` every 2
minutes without moving the reader. After the run it looks every 15 minutes, but only while a comparison with a GBM is waiting.
Only a finished run counts.

This command keeps the file current and stops when the run is finished. Publishing it is a separate step.

```bash
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site
```
