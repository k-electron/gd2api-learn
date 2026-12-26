# Architecture guide

How this repo is put together, mostly in pictures. It describes the code as it is. For the shop's
exact rules and fields, see the [shop spec](shop-spec.md). For the same story in plain words, see the
[guide on the website](site/index.html).

**Read this in two minutes**

1. The question: who predicts best which orders come back? Four contestants: a **regression**, **Google's** Gemini Decisions API, a **GBM**, and **GBM + Google**.
2. The shop is invented, so we know the true odds of every return and can say how far off each rating is.
3. The shop has a **wall**. What a contestant sees is built only from what a real store would know. The true odds and
   outcomes sit on the other side and meet the ratings only when we score.
4. The regression and the GBM learn from 16,019 past purchases. Google gets no training on this shop, but its requests hold figures we computed from the shop's history. GBM + Google learned
   from 3,000 past purchases that Google rated too.
5. So there are two live runs: 4,500 requests about test orders, 3,000 about past purchases. Every request goes through one **client**, which looks in a cache first and asks a
   **quota guard** before it sends. That is how we stay on the free tier.
6. One report scores all four on the same 900 test orders, against marks written down in advance. It can be rebuilt without sending anything.
7. The outcome: no clear winner over all test orders. Without training, Google did about as well as a GBM that had learned from several thousand of this shop's purchases. On ordinary orders, 97% of this shop's, the GBM caught up
   after 2,000 to 4,000, and with all 16,019 both trained models are clearly ahead.

Small **test suites** and lessons, about Google's API alone, came before the shop and share the client.

**Contents**

1. [The question and the four contestants](#1-the-question-and-the-four-contestants)
2. [The invented shop: from a life to a return](#2-the-invented-shop-from-a-life-to-a-return)
3. [The wall](#3-the-wall)
4. [How each contestant gets its answer](#4-how-each-contestant-gets-its-answer)
5. [How the two runs work](#5-how-the-two-runs-work)
6. [From answers to verdicts](#6-from-answers-to-verdicts)
7. [What came out](#7-what-came-out)
8. [Where to find each part](#8-where-to-find-each-part)
9. [Regenerating the diagrams](#regenerating-the-diagrams)

**Colours:** green is code that does work, purple is stored data, red is a guard, orange is a wait, stop or error,
blue is where you start or what you read, grey is outside this repo. Tap a diagram to zoom. The
[guide on the website](site/index.html) shows all sixteen as interactive versions, from one `<name>.html` each in [`site/`](site/).

---

## 1. The question and the four contestants

A shop wants to know which orders will be returned. It can train a model on its past orders, ask Google, or do both. Four contestants rate the same
900 test orders:

| Contestant | Name in the files | What it is | Learns from |
|---|---|---|---|
| Regression | `logistic_full` | a logistic regression, the version of linear regression for yes/no outcomes | 16,019 past purchases |
| Google's API | `full` | `gemini-decision-2`, asked with full information | nothing of this shop; each request holds figures our code computed from its history |
| GBM | `gbm` | gradient boosted decision trees, by LightGBM | the same 16,019 |
| GBM + Google | `gbm_google` | a small second regression that weighs the GBM's estimate and Google's answers | 3,000 past purchases that Google rated too |

[![One order goes to four contestants: the regression says 23%, Google's API 15%, the GBM 28%, and GBM + Google 23%. Each is compared with the truth, 7%.](architecture/contestants.svg)](architecture/contestants.svg)

This is a real test order, a set of painted lamps for $16.19. One order says nothing about who is better.

- **What to expect.** It is no surprise that Google does not come out ahead: predicting an outcome from a table, with thousands of labelled past cases, is home
  ground for trained models. That is general knowledge, not a finding of this test. Google's strength is getting close to them with no training on this shop, so the test also asks
  [how much the training buys](#how-much-history-the-trained-models-need).
- **A second part is about Google alone:** which information helps, odd orders, stereotypes, little data. The trained models learned only the chance of a return, so they were not made to spot odd orders or stereotypes, or to say anything about a customer.
- **Yardsticks, not contestants:** the true odds, guessing, simple return rates, and a control for the fourth contestant.
- **Why an invented shop.** A real shop learns the outcome of an order, never its odds, so it cannot say how far off a rating was:

[![A contestant says that one order is 30% likely to come back. In a real shop the order came back, and nobody can say whether 30% was right. In an invented shop the odds are known to be 22%, so the answer is 8 points off and can be scored.](architecture/problem.svg)](architecture/problem.svg)

## 2. The invented shop: from a life to a return

[`simulate.py`](../gd2/shop/simulate.py) lives each person's life in the shop, order by order, up to their `as_of`.

[![A person's tastes, family, money and temperament set a pace and a taste that both drift over the years. Pace, tastes and the calendar of seasons and sales decide the order days and the items; some people wait for sales. Each order line is a refill, a wish, a gift or an odd impulse. The true chance of a return comes from misfit, faults, how far the listing oversells, price, habit, gift and being out of character. The outcome is drawn at random with that chance, and is recorded as kept or returned.](architecture/life.svg)](architecture/life.svg)

- **People change.** A new baby, job, pet or home changes what they want from that month on, and how often they order:
  for a few months, or for a year or more after a baby, a first home or a lost job.
- **Years differ too.** Each person's pace drifts, so a busy year can follow a quiet one. Some stop for months and come
  back, some fade, some start with one small order and buy a lot later. Within their interests, the emphasis shifts.
- **The shop has seasons** ([`seasons.py`](../gd2/shop/seasons.py)). Electronics peak around Black Friday, toys before
  Christmas, garden goods in spring; groceries hardly move. There are two sales, a week in July
  and Black Friday week: some people wait for them, others ignore them. Presents come back after Christmas. Everybody
  else's purchases follow the same calendar.
- **Every order is kept**, so heavy buyers look heavy: a few have several hundred order lines.
- **People differ.** Traits such as thrift, brand loyalty, impulsiveness and indecision are set per person, not per
  age group.
- **Not in the diagram:** the undecided may order a second size or item to compare, and mostly send it back. The kind
  of product counts too: clothes come back more often than groceries.
- **Chance decides, not a rule.** Two orders with the same 20% chance can end differently, and even an odd impulse
  may be kept. We store both the chance and the outcome.
- **The strengths are our assumptions**, in one table (`RETURN_ODDS`), not measured from real shops.
- **Things last, and fit.** Nobody replaces a good sofa after a year. Children keep their own interests, a big dog gets
  big-dog goods, and a size slip is mostly one size.
- **Test orders come last.** Each person gets three. Where possible one is out of character, and it is the *same
  product* that fits someone else, so the product alone cannot give it away. Things anyone might buy, such as
  headphones or mugs, are never called out of character. No product is used more than six times.
  New products are over-represented on purpose, to see how the API copes with little data; case weights undo it.
- Checked by [`test_shop_simulate.py`](../tests/test_shop_simulate.py).

The rules above grew through builds that were measured, reviewed and replaced. What each review found is in the
[reviews](shop-reviews.md).

[![Four builds in turn. The first, 150 people, had customers too alike. The second, 300 people, had labels that were too loose, such as a printer counted as odd. The third had too few new products and snow shovels sold in spring. In the final build, none of 50 checked pairs was clearly wrong.](architecture/builds.svg)](architecture/builds.svg)

### The shop's tables

Six tables are the store's own. The seventh, `truth`, has one row per test order and lives across the wall.

[![Customers have orders, and orders have returns. Customers also have checkouts, the test orders. Products have monthly totals. Each checkout has exactly one row in the hidden truth table, with its kind, whether it is atypical, the return probability, the outcome and facts about the person.](architecture/tables.svg)](architecture/tables.svg)

- **A checkout is an order being placed.** It is not in `orders`, and the store does not yet know how it ends.
- **Product links are not drawn:** `orders.lines` and `checkouts.line` hold a SKU, with the size added for
  things that come in sizes, that leads to `products`. `predecessor_sku` points to the version a product replaced.
- **`product_months` is everybody else.** It holds monthly sales and returns for all customers we do not simulate
  one by one, so an old product has a long record and a new one almost none.
- **IDs say nothing.** They are scrambled, and file order is too, so neither hints at the person or the answer.
- `truth` has a few more columns than shown, such as the pair, the case weight and the product's age.
- Files are JSON lines in [`data/shop/`](../data/shop/). Fields are listed in the
  [spec](shop-spec.md#store-records-jsonl-in-store-exactly-these-fields).

## 3. The wall

We invent people, let them shop, and keep two sets of books: what the store would record, and what is really true.
The dashed box is the store's side. What a contestant sees is built there.

[![On the hidden side, people and goods feed a simulator. It writes the truth there, and shop records on the shop side. From the shop records alone come the text of a request, for Google, and the rows of a table, for the regression and the GBM. That gives four ratings, the fourth of which combines two. Scoring, on the hidden side, joins the ratings with the truth and makes the report.](architecture/shop.svg)](architecture/shop.svg)

- **Why a wall:** if a contestant saw even a hint of the truth, a good score would mean nothing.
- **Google's side:** **[`view.py`](../gd2/shop/view.py) reads `data/shop/store/` only.** It works with the other folders deleted, and an
  unknown field in a store record is an error.
- **The trained side:** [`baselines.py`](../gd2/shop/baselines.py) and [`gbm.py`](../gd2/shop/gbm.py) read the same store records. They learn from recorded returns, never from the true odds.
- **No future either.** Each test order has a moment, `as_of`. Orders, returns and product figures from later are left
  out, including return reasons that would give a later return away. So are later product launches, successors and
  withdrawals. The trained models' columns
  are computed as of the moment of each order too.
- **Long histories are cut.** The store keeps every order, but a request lists only the latest whole orders that fit in
  100 lines, and counts the older ones. The simulator uses the same rule to judge what Google could have noticed. The trained models use the whole ledger.
- **[`score.py`](../gd2/shop/score.py) is the only code that puts answers next to the truth.**
- **Where the source comes from:** an AI wrote the people one by one; the products are expanded from
  hand-kept tables in [`catalogue.py`](../gd2/shop/catalogue.py) and its two companions.
- **Same source, same files.** The build uses fixed random seeds. A rebuild from changed source gives new test orders,
  so older shop runs no longer match it.
- Checked by [`test_shop_wall.py`](../tests/test_shop_wall.py): changing hidden data or later events must leave
  every request identical, no backstory phrase or hidden ID may appear in one, and all figures must match a second,
  separate calculation. For the trained models: [`test_shop_gbm.py`](../tests/test_shop_gbm.py).

## 4. How each contestant gets its answer

[![16,019 past purchases, each as the store saw it at that moment. The regression and the GBM learn from all of them. Google is asked about 3,000. GBM + Google weighs the ratings of both. All four rate the same 900 test orders, and are compared with the true odds.](architecture/gbm.svg)](architecture/gbm.svg)

### Regression

[`baselines.py`](../gd2/shop/baselines.py) turns each past purchase into a row of 28 columns: price, category, the customer's and the product's return rates and so on, as of that moment.
Each column gets one weight. The penalty, 10, was set in advance.

- **It has a home advantage.** It learned from this shop's orders, reads the whole ledger, and has the same logistic form as the simulator's odds.
- **A second regression** without the product's record, plain return rates, and two rules for what is out of character come from the same file. They are yardsticks.

### Google's API

It gets no examples. The same test orders are asked about several times, with more or less context. The version with everything, `full`, is Google's entry in the contest.
Four versions cover every order:

[![Four versions of a request about the same order: the order alone, with the product record, with the customer's past orders and customer record, and with both plus figures on the customer. All four lead to answers, which are compared.](architecture/ask.svg)](architecture/ask.svg)

All seven, exactly:

| Condition | This order | Product's track record | Customer record and past orders | Customer figures |
|---|:-:|:-:|:-:|:-:|
| `no_history` | yes | | | |
| `product_only` | yes | yes | | |
| `raw` | yes | | yes | |
| `full` | yes | yes | yes | yes |
| `raw_stats` | yes | | yes | yes |
| `raw_xml` | yes | | yes, as XML | |
| `persona` | | | yes | |

- The first four cover every test order. `raw_stats` and `raw_xml` share one fixed sample of 300, one per customer.
  `persona` asks 10 questions once per customer, about the person and not about an order.
- **The customer record** holds region, loyalty tier, marketing choice and the date the account was opened.
- **Past orders** are the latest 100 lines at most, in whole orders. If there are older ones, the request adds only how
  many, and the date of the first.
- **Customer figures** cover *all* past orders, as a shop's own would: return rates, sizes kept and sent back, usual
  prices, and whether an earlier version of this product was bought.
- **Track record** covers all customers, for this product, the version it replaces, and its category. Sales too recent
  for returns to have arrived are kept out of the rates. A product with fewer than 30 rated sales gets counts, no rate.
- All but `persona` ask: *will it be returned?* (a likelihood) and *how risky is it?* (five levels). With past orders,
  they also ask *is it out of character?*

### GBM

- **The usual first choice for a table.** [`gbm.py`](../gd2/shop/gbm.py) trains it on the regression's rows, with two more columns that measure how unusual an order is for its customer.
- **Settings and columns were chosen on past purchases only**, by log loss on the last settled year. The richer columns of
  [`richer.py`](../gd2/shop/richer.py) did worse there and are not used. The 900 test orders are scored once, with the final settings.
- **Saved, not retrained.** `python -m gd2.shop.gbm` trains everything in 2 to 3 minutes and writes [`gbm.json`](../data/shop/gbm.json): settings, all tries, and an
  estimate for each test order and each recent past purchase. It is needed again only when the store changes; a hash in the file makes sure of that.

### GBM + Google

- **Why Google answers for past purchases:** something has to learn how far to trust its answers, from orders whose outcome is known. The test
  orders cannot serve for that. `view.build_past` turns a past purchase into a request as of its own moment, with the wording of `full`;
  nothing from then or later is shown. A small regression then weighs the GBM's estimate and Google's three answers.
- **Why copies:** a GBM's estimates for purchases it learned from look too good, and the small regression would trust it too much. So for past
  purchases the estimate comes from one of five copies, the one that has seen nothing of that customer. Whole customers are kept together because the rows of
  later purchases count the outcome of earlier ones. The test orders are rated by the model trained on everything.
- **Why a control** (`gbm_control`): refitting alone can change a score. So a second small regression gets the GBM's estimate only, and only a gain of `gbm_google` over it is Google's doing. The control ranks orders
  exactly as the GBM does.
- **Little to learn about odd orders:** about 3 in 100 past purchases are out of character, against 33 in 100 test orders.

The exact columns, settings and marks are in the [spec](shop-spec.md#gbm).

### How much history the trained models need

One more test, [`curve.py`](../gd2/shop/curve.py), retrains the regression and the GBM on random samples of 50 to 16,019 past purchases, 20 draws per size, to see when they catch up with Google, which had none.

- **Exploration, not one of the nine questions.** It was [planned](shop-goals.md#a-second-extra-test-how-much-history-does-a-trained-model-need-planned-2026-12-26) after the other results were known, and before any model was trained on a smaller sample.
- **As a shop with that little history would do it:** the GBM's settings are chosen anew within each sample, with each customer in one fold. The regression keeps its penalty. Google's answers are those of the first run.
- **Few labelled orders, not a new shop.** The columns, like Google's requests, still hold product return rates from the full sales record.
- **By hand.** `python -m gd2.shop.curve --run-dir runs/<folder>` needs LightGBM, sends nothing and writes `learning_curve.json` into the run's folder. The next `gd2 shop report` shows it. The outcome is in [section 7](#how-much-does-the-training-buy).
- Checked by [`test_shop_curve.py`](../tests/test_shop_curve.py).

## 5. How the two runs work

Only Google is asked over the network, in two runs of equal standing:

| | Test orders | Past purchases |
|---|---|---|
| Command | `gd2 shop eval` | `gd2 shop eval --past` |
| Asks | 900 orders, in up to six versions, and 10 questions about each customer | 3,000 purchases, with the wording of `full` |
| Requests, input tokens | 4,500, 10.7 million | 3,000, 18.1 million |
| Took | about 5½ hours | about 10½ hours |
| Folder | [`live-shop-20261225-230122`](../runs/live-shop-20261225-230122/) | [`live-shop-past-20261226-054349`](../runs/live-shop-past-20261226-054349/) |
| Gives | Google's entry, and which information helps it | what GBM + Google learns from |

[![Run 1 asks 4,500 requests about test orders, and run 2 asks 3,000 about past purchases. Both go through four workers and one client. If the quota or a crash stops a run, it continues with the rest. From the answers of run 2 and the GBM's estimates, a step learns to combine GBM and Google. One report scores all four contestants from run 1, the combination, and the regression and GBM.](architecture/run.svg)](architecture/run.svg)

Both use the same four workers, as does `gd2 eval` for the test suites. All can be stopped without losing the answers so far; a shop run even survives being killed.

- **Plan first.** `gd2 plan` and `gd2 shop plan` show requests, tokens and time, and send nothing. They assume that
  nothing is cached.
- **A run on past purchases has no report of its own.** `gd2 shop report` and `watch` only say how far it is.
- **Stopping** cancels everything that has not started. Up to four requests in flight finish and are kept.
- **Resuming a suite run** is just the same command again: the cache answers what is done. It writes a new folder.
- **A shop run is saved answer by answer.** Each result is added to `results.jsonl` as it arrives, and `meta.json` is
  kept current. `gd2 shop eval --run-dir runs/<folder>` continues in the same folder and needs nothing else, so it
  works on a new machine. It asks only for what is missing or failed, and refuses if the requests have changed (a hash
  in `meta.json`) or if another process is writing there.
- **An outage stops a shop run:** 20 failures in a row, not counting HTTP 400, which concerns a single request.
- **One bad item does not stop a run.** Its error is saved and counted in the report.
- **A run folder** holds `results.jsonl` (raw answers and errors), `meta.json` (model, times, requests, tokens, mock or
  not) and `report.md`. A suite run also holds `items.jsonl` (what was asked). A shop run holds `report.json` instead:
  the same numbers for charts. Its requests, 35 MB for a full run, are built again from the store when needed.
- **The comparison is blind until complete.** `gd2 shop report --run-dir runs/<folder> --past-run runs/<past folder>` adds the scores of the GBM and GBM + Google. While either run is unfinished,
  the report says what it is waiting for and shows no figure of them. Once it has worked, `past_run.json` in the first run's folder remembers the second.
- **Reports can be rebuilt** from these files, for a shop run also while it is going. A shop report needs the shop data
  and request wording of that run; if they have changed, it says so and stops. Shop runs from before this change hold
  `items.jsonl` and use it.
- **The order is fixed and shuffled by product.** (Past purchases: at random, one by one.) Everything about one test order is asked together, so the first part of a
  run is a fair sample on average. A small part can still be lopsided: after 10%, gifts were 1% of the orders, against 9%
  overall.
- [`live.py`](../gd2/shop/live.py) decides what a shop run asks and in which order, continues runs, and keeps the
  report current.
- Checked by [`test_run.py`](../tests/test_run.py), [`test_shop_live.py`](../tests/test_shop_live.py) and [`test_shop_past.py`](../tests/test_shop_past.py).

### Life of one request

The client looks for a saved answer first. Only a new question costs quota.

[![A request is looked up in the answer cache. If found, the cached result is returned and nothing is sent. If not, quota is reserved, the request is posted to Google, the real token count and the answer are saved, and the result is returned. An error may lead back to reserving quota for a retry.](architecture/request.svg)](architecture/request.svg)

What happens on an error:

| Google's reply | The client | You get |
|---|---|---|
| 429, too fast | waits as long as Google asks, else 15 to 60 s; up to 4 retries | an answer, or the run stops |
| 429, daily limit | blocks all sending until midnight Pacific | the run stops |
| 5xx, or no reply | waits 1 s, then 2 s; up to 2 retries | an answer, or an error for this item |
| 400 and others | no retry | an error for this item |
| bad key, or access refused | no retry | the run stops, with a hint on how to fix it |

- **Every attempt is counted**, retries and failures too, because Google may count them.
- **Errors are never cached**, so running again asks those items again.
- **What counts as "asked before"**: the same model, input and questions in the same order. Question order matters
  because Google says questions in one request can shift each other slightly.
- **Lessons** use `decide()` instead of `ask()`. It is the same path, but returns the raw reply and raises an error
  instead of recording it.
- **The key is never in the repo.** On your machine it comes from `GEMINI_API_KEY`. In a cloud session with a saved
  network secret, the client sends a placeholder and the network proxy swaps in the real key on the way out.
- Checked by [`test_client.py`](../tests/test_client.py), including that the key never reaches the disk or an error
  message.

### The quota guard

Before each send, `reserve()` asks four questions in this order. A failed check waits or stops; it never sends anyway.

[![Four checks in a row: is the request small enough, are we under the daily cap, is no block active, is there room right now. A no leads to refusing, stopping, waiting or napping. Four times yes writes the request to the ledger, and then it is sent.](architecture/quota.svg)](architecture/quota.svg)

- **Our caps are 80% of Google's published free limits**, per minute, per day and in tokens. The numbers are in the
  [README](../README.md#staying-free); [`quota.py`](../gd2/quota.py) refuses a higher setting than Google's.
- **Tokens are guessed high before sending** and corrected with Google's real count after a success. The request
  itself is never refunded.
- **The minute is 65 seconds long**, because we do not know how Google lines up its own window.
- **Safe with several programs at once.** Checking and writing happen under one database lock, so two programs cannot
  take the same room. A 429 seen by one makes all of them wait.
- **A single oversized request ends the run**, because the refusal is the same "quota exceeded" error.
- **Blind spot:** Google counts per project. Requests from another machine or a new container are invisible here.
- Checked by [`test_quota.py`](../tests/test_quota.py), with many threads, many processes and clock changes.

### Data contracts

An `Item` goes in and a `Result` comes out. The report joins them by `item_id`, and each answer to its question by key.

[![An Item holds an id, suite, input, questions, expected answers and meta. A Result points to it by item_id and holds the response or an error, status, latency and whether it was cached. Questions and answers match by key.](architecture/contracts.svg)](architecture/contracts.svg)

- **`expected` and `meta` never leave the machine.** Only the model name, `input` and `questions` are sent.
- **`expected` may be empty.** Then there is no single right answer, as in the shop, where the truth joins later.
- `Item` and `Result` are classes in [`schema.py`](../gd2/schema.py). `Question` and `Answer` are plain JSON in
  Google's format, drawn here to show how they fit. A yes/no (`noul`) answer has no `probabilities`.
- `latency_ms` is empty for an answer from the cache or an error.
- `validate()` rejects impossible items when they are built, before any request is spent. The format itself is
  in the [API facts](api-facts.md).

### To the website

The [results page](site/results.html) shows a shop run while it is still going.

[![The answers of both runs, the estimates of regression and GBM, and the true odds go into the command gd2 shop report, or watch. It writes results.json. A separate step commits and pushes it. GitHub Pages serves the docs folder, and the results page states nothing that is not in the file.](architecture/publish.svg)](architecture/publish.svg)

- **`gd2 shop report`** writes `report.json` once. **`gd2 shop watch`** rewrites it at intervals and copies `report.json` to `results.json` beside the page, until
  the run is finished. It sends nothing and does not touch git.
- **Publishing is a separate step:** commit and push, which a script outside this repo does during a run. GitHub Pages serves `docs/` on `main` and is current within minutes.
- **The page states nothing of its own.** Every score and verdict comes from `results.json`; the worked example comes from
  `example.json`. Until the
  run is finished it calls each verdict provisional. How the page's files fit together is in [`site/README.md`](site/README.md).

## 6. From answers to verdicts

[![The likelihoods of four contestants and the true odds are compared in groups, by distance and order. The customers are redrawn 1,000 times to see how much could be luck. The result is held against pass marks written down in advance, and the verdict is holds up, undecided or falls short.](architecture/verdict.svg)](architecture/verdict.svg)

Three numbers meet for each order and contestant. For the lamps and Google:

| | Example | Comes from |
|---|---|---|
| What the contestant said | 15% | Google's answer, or a trained model's estimate |
| The true chance | 7% | `p_return`, across the wall |
| What happened | kept | one random draw |

- **The same measures for all four.** Ranking: Spearman rank correlation with the true chance, the main measure. Distance: calibration. And both against what happened.
- **One order proves nothing.** "15%" is neither right nor wrong for a single order, so everything is compared in
  groups. Uncertainty comes from redrawing whole customers, and is widened for products that occur more than once. Shares
  near 0% or 100% also get a Wilson or Newcombe interval, because redrawing alone is too narrow there.
- **The true chance is the ceiling.** Luck aside, nothing can beat it, and it uses facts the store does not have. Scores are read against it, never against 100%.
- **Who gets worse answers?** Scores are split by new and long-standing customers, new and old products, and people who
  do or do not defy a stereotype.
- **Nine questions, and verdicts first.** Each is judged *holds up*, *falls short* or *undecided* by [marks fixed in advance](shop-goals.md). Three decide the contest: question 2 (Google against the regression),
  G1 (against the GBM) and G2 (does Google improve the GBM?). The other six are about Google alone. Questions 1 to 7 were set before the first full run. G1 and G2 were added after its results were known,
  before any GBM was trained, so the report counts them apart, under "An extra test".
- **None holds up unless the rating is clearly better than guessing.** Question 5
  can be decided only for a nearly perfect model, and with nine verdicts one lucky one would be no surprise.
  The [spec](shop-spec.md#yardsticks) says how the marks are read.
- **`report.md` and `report.json` come from one computation**, so text and charts cannot disagree. The keys are listed at
  the top of [`score.py`](../gd2/shop/score.py).
- Checked by [`test_shop_score.py`](../tests/test_shop_score.py), with made-up models that are perfect, random, biased or
  prejudiced: the text must say so each time. That made-up set is easier than the real one. The contest: [`test_shop_score_gbm.py`](../tests/test_shop_score_gbm.py).

**Is it out of character?** Only Google is asked this. The main test takes one product ordered by two customers, one it fits and one it does not, and asks who is rated more out of character:

[![The same bag of dry cat food is ordered by customer A, who bought a cat toy, and customer B, who bought parrot toys. The API is asked about each whether the order is out of character. Rating B higher is right, and guessing gets half of the pairs right.](architecture/pair.svg)](architecture/pair.svg)

- Product, price and offer are the same; the date can differ, and in 45 of 297 pairs the size does too. The request also holds each customer's record.
- It is compared with a simple rule: how rarely does this customer buy such things? Only pairs count where the history speaks for the fitting customer, and where the other one has bought in that category too.
- **Outside such pairs, the order alone gives a little away,** because everyday goods are never the odd ones. The report
  works out how much, and shows it beside those figures.
- **All four contestants** are also compared on such pairs by their likelihoods: how much likelier do they rate a return for the unfitting customer?

## 7. What came out

| | Ranking against the true odds | Against actual returns (AUROC) |
|---|---|---|
| Regression | 0.737 | 0.724 |
| Google's API | 0.732 | 0.729 |
| GBM | 0.746 | 0.730 |
| GBM + Google | 0.747 | 0.732 |

- **The three planned questions are undecided.** Google minus the regression: -0.004 (95% interval -0.023 to +0.015). Google minus the GBM: -0.014 (-0.032 to +0.004). GBM + Google minus the
  control: +0.0006 (-0.0045 to +0.0057), no gain that we could measure. That last interval leaves out the luck of which 3,000 purchases the weights were learned from, so a modest gain or loss is not excluded.
- **On ordinary orders alone** (603), Google ranks clearly behind both trained models, though not far: -0.020 to the regression (-0.038 to -0.003), -0.029 to the GBM (-0.049 to -0.011). On the 297
  out-of-character ones it is clearly behind too. On the ordinary ones, adding Google to the GBM measured a tiny +0.006; that interval leaves out which purchases the weights were learned from. These groups were looked at after the planned test, decide no verdict, and some can look clear by luck.
- **On actual returns** over all orders, no difference is clear.
- **By customer,** Google minus the GBM: +0.018 for new ones (-0.016 to +0.056, unclear), -0.029 for long-standing ones (-0.058 to -0.003, clearly behind). Looked at afterwards, like the groups above.
- **All four are well calibrated,** which is Google's main claim. Group by group, their ratings are on average 1.4 points from the true odds for Google, 1.1 for the regression, 1.3 for the GBM and 1.1 for GBM + Google. This holds for the shop's usual mix, where odd orders are rare.
- **What the requests held matters.** "No training" is not "no data work": Google ranks at 0.52 with the order alone, 0.62 with the customer's past orders (`raw`), 0.67 with the product's record (`product_only`), the biggest single step, and 0.73 with everything.
- **Limits:** the simulator's odds are mostly a sum of effects, which suits a regression, and the GBM is barely ahead of it. All of this holds for one invented shop. What Google's model was trained on in general is not disclosed. More limits are in the [guide](site/index.html#limits).

### How much does the training buy?

Rank correlation with the true odds. Google, with no past purchases, has 0.732; the product's past return rate alone has 0.679.

| Past purchases learned from | 100 | 500 | 1,000 | 2,000 | 4,000 | 8,000 | 16,019 |
|---|---|---|---|---|---|---|---|
| GBM | 0.54 | 0.66 | 0.69 | 0.71 | 0.73 | 0.74 | 0.74 |
| Regression | 0.41 | 0.56 | 0.61 | 0.68 | 0.72 | 0.73 | 0.74 |

- **Google is clearly ahead** of the GBM up to about 500 past purchases, borderline at 1,000, and of the regression up to 1,000.
- **On average** the GBM catches up between 4,000 and 8,000, the regression between 8,000 and 16,019. With all 16,019, neither is clearly ahead on all 900.
- **On ordinary orders the GBM catches up sooner:** Google is clearly ahead only up to 200, and the averages cross between 2,000 and 4,000. With all 16,019, both models are clearly ahead.
- **On actual returns** the picture is fainter: Google is clearly ahead of the GBM up to 100 only, and of the regression up to 500.
- **Rule of thumb for ranking, as measured here:** up to about 500 labelled past orders Google did better; from about 8,000 on, train a model; in between, test both. Elsewhere the lines will cross at other sizes.

All sizes, intervals and limits are in the [goals](shop-goals.md#outcome-of-the-second-extra-test-2026-12-26).

The numbers are in the [results](site/results.html), the plan and the dated outcome in the [goals](shop-goals.md#outcome-2026-12-26), the discussion in the [findings](site/findings.html).

## 8. Where to find each part

You start everything with the `gd2` command, except training the GBM (`python -m gd2.shop.gbm`) and the test with less history (`python -m gd2.shop.curve`). The shop feeds two paths: requests to Google, and rows for the trained models. Both end in the reports.

[![The gd2 command starts lessons or the runner. The runner takes requests from the test suites and the shop. The shop also trains the models. Runner and models both feed the reports on all four contestants. Lessons and runner call the client, which uses the quota guard and the answer cache and is the only part that contacts Google.](architecture/overview.svg)](architecture/overview.svg)

- **One way out, on purpose.** The official SDK retries without telling us, so our count would be wrong. This repo
  sends plain HTTPS from [`client.py`](../gd2/client.py) and nowhere else.
- **Offline mode uses the same path.** `--mock` swaps in a fake Google ([`mock.py`](../gd2/mock.py)) with its own
  throwaway ledger and cache. Its answers are made up, and reports from it say MOCK.
- **Building the data is separate.** `gd2 data` writes the suites and `gd2 shop build` writes the shop. A run only
  reads what they left.

| Where | What it does |
|---|---|
| [`gd2/cli.py`](../gd2/cli.py) | the commands: `learn`, `data`, `plan`, `eval`, `shop`, `repeat`, `report`, `quota` |
| [`gd2/client.py`](../gd2/client.py), [`gd2/quota.py`](../gd2/quota.py) | sending, caching, retrying, staying inside the limits |
| [`gd2/run.py`](../gd2/run.py) | runs many items and saves the folder |
| [`gd2/schema.py`](../gd2/schema.py) | `Item` and `Result`, the shapes everything else shares |
| [`gd2/suites/`](../gd2/suites/) | builds the test suites in `data/*.jsonl`; labels follow from how each text is made |
| [`gd2/metrics.py`](../gd2/metrics.py), [`gd2/report.py`](../gd2/report.py) | scoring, and the report for the suites |
| [`gd2/lessons/`](../gd2/lessons/) | ten guided lessons |
| [`gd2/shop/simulate.py`](../gd2/shop/simulate.py) | lives, orders and odds |
| [`gd2/shop/view.py`](../gd2/shop/view.py), [`gd2/shop/live.py`](../gd2/shop/live.py) | Google's requests; what a run asks, in which order |
| [`gd2/shop/baselines.py`](../gd2/shop/baselines.py) | the regression, and simple return rates |
| [`gd2/shop/gbm.py`](../gd2/shop/gbm.py) | the GBM, GBM + Google, and the control |
| [`gd2/shop/curve.py`](../gd2/shop/curve.py) | the regression and the GBM with less history: from how many past purchases on do they catch up with Google? |
| [`gd2/shop/score.py`](../gd2/shop/score.py) | scoring all four, verdicts, the shop report |
| [`data/shop/`](../data/shop/) | `source/`, `store/` and `hidden/`, and `gbm.json`, the GBM's saved estimates |
| `runs/` | results: `live-*` is committed, `mock-*` is not |
| `.gd2/` | quota ledger and answer cache on this machine; never committed |
| [`tests/`](../tests/) | run offline, with `python -m pytest -q -n auto` |

**Dependencies.** Everything needs only `httpx`, with one exception: training the GBM, in `gbm.py` and `curve.py`, needs LightGBM, the optional extra `ml`
(`pip install -e '.[ml]'`, included in `.[dev]`). Reports read the saved `gbm.json` and `learning_curve.json` and work without it.

## Regenerating the diagrams

Drawn with [Archify](https://github.com/tt-a1i/archify) 3.4.0 (commit `f12ba73`), Apache License 2.0. It is not part of
this repo and nothing here depends on it. The sources are in [`architecture/src/`](architecture/src/), named
`<name>.<type>.json`. With Node, Chrome and a clone of Archify in `$ARCHIFY`:

```bash
cd docs/architecture
node $ARCHIFY/archify/bin/archify.mjs finalize <type> src/<name>.<type>.json /tmp/<name>.html --quality showcase --json
node $ARCHIFY/archify/bin/export-svg.mjs /tmp/<name>.html /tmp/<name>.svg auto
python slim.py /tmp/<name>.svg <name>.svg
python share.py /tmp/<name>.html
```

- The first command checks the layout and builds an interactive page. The second exports the picture, which follows
  light or dark mode. The third removes embedded fonts that these diagrams do not use.
  The fourth updates the website's interactive version: [`share.py`](architecture/share.py) moves the fonts, styles and
  code that all diagrams share into `site/archify/`, so that a browser loads them once. After a change of Archify version, give it all diagrams at once;
  it refuses otherwise. `site/archify/inline.js` is ours and depends on that version's page structure.
- Diagrams are 320 units wide at most, so that all text is readable on a phone without zooming. Split a diagram rather
  than widen it.
- When code changes, change the diagram's source first, then this page and the [guide on the website](site/index.html).
