# Architecture guide

How this repo is put together, mostly in pictures. It describes the code as it is. For the shop's
exact rules and fields, see the [shop spec](shop-spec.md). For the story behind it, in plain words, see the
[guide on the website](site/index.html): why the shop is invented, how, and what the test can show.

**Read this in two minutes**

1. The repo asks Google's Gemini Decisions API questions whose answers we already know, then scores the replies.
2. Questions come from two places: small **test suites**, and a **simulated shop** with people who buy and
   return things.
3. Every request goes through one **client**, which looks in a cache first and asks a **quota guard** before
   it sends. That is how we stay on the free tier.
4. The shop has a **wall**. Requests are built only from what a real store would know. The true odds and
   outcomes sit on the other side and meet the answers only when we score.
5. Every run leaves a folder with its inputs, its raw results and a report. Reports can be rebuilt without sending
   anything.
6. The shop has two kinds of live run: one about the test orders, and one about past purchases. The second exists only to compare
   Google with a **GBM**, a model trained on the shop's past.

**Contents**

1. [The parts](#1-the-parts)
2. [Life of one request](#2-life-of-one-request)
3. [The quota guard](#3-the-quota-guard)
4. [A run, from start to report and website](#4-a-run-from-start-to-report-and-website)
5. [Data contracts](#5-data-contracts)
6. [The shop pipeline and its wall](#6-the-shop-pipeline-and-its-wall)
7. [The shop's tables](#7-the-shops-tables)
8. [From a life to a return](#8-from-a-life-to-a-return)
9. [What each test condition sees, and how it is scored](#9-what-each-test-condition-sees-and-how-it-is-scored)
10. [The comparison with a GBM](#10-the-comparison-with-a-gbm)
11. [Regenerating the diagrams](#regenerating-the-diagrams)

**Colours:** green is code that does work, purple is stored data, red is a guard, orange is a wait, stop or error,
blue is where you start or what you read, grey is outside this repo. Tap a diagram to zoom. The
[guide on the website](site/index.html) shows them as interactive versions, from one `<name>.html` each in [`site/`](site/).

---

## 1. The parts

You start everything with the `gd2` command. Lessons and runs share one way out to Google.

[![The gd2 CLI starts lessons or the runner. The runner takes items from test suites and the shop, and writes reports. Lessons and runner both call the client, which uses the quota guard and the answer cache and is the only part that contacts Google.](architecture/overview.svg)](architecture/overview.svg)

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
| [`gd2/shop/`](../gd2/shop/) | the simulated shop: sections 6 to 10 |
| [`data/shop/`](../data/shop/) | `source/`, `store/` and `hidden/`, and `gbm.json`, the GBM's saved estimates |
| `runs/` | results: `live-*` is committed, `mock-*` is not |
| `.gd2/` | quota ledger and answer cache on this machine; never committed |
| [`tests/`](../tests/) | run offline, with `python -m pytest -q -n auto` |

**Dependencies.** Everything needs only `httpx`, with one exception: training the GBM needs LightGBM, the optional extra `ml`
(`pip install -e '.[ml]'`, included in `.[dev]`). Reports read `gbm.json` and work without it.

## 2. Life of one request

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

## 3. The quota guard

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

## 4. A run, from start to report and website

`gd2 eval` and `gd2 shop eval` share the same four workers. Both can be stopped without losing the answers so far; a
shop run even survives being killed.

[![Items are loaded, shared among four workers, sent through client.ask, saved in a run folder and turned into a report. If the quota or a crash stops the run, continuing it asks only for the rest.](architecture/run.svg)](architecture/run.svg)

- **Plan first.** `gd2 plan` and `gd2 shop plan` show requests, tokens and time, and send nothing. They assume that
  nothing is cached.
- **Two kinds of shop run.** `gd2 shop eval` asks about the test orders. `gd2 shop eval --past` asks the `full` request about 3,000 past
  purchases, into `runs/live-shop-past-<stamp>`, for [the comparison with a GBM](#10-the-comparison-with-a-gbm). Both are planned, saved,
  stopped and continued alike. A run on past purchases stops at the run folder in the diagram: it has no report, and
  `gd2 shop report` and `watch` only say how far it is.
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
- **Reports can be rebuilt** from these files, for a shop run also while it is going. A shop report needs the shop data
  and request wording of that run; if they have changed, it says so and stops. Shop runs from before this change hold
  `items.jsonl` and use it.
- **The order is fixed and shuffled by product.** (Past purchases: at random, one by one.) Everything about one test order is asked together, so the first part of a
  run is a fair sample on average. A small part can still be lopsided: after 10%, gifts were 1% of the orders, against 9%
  overall.
- [`live.py`](../gd2/shop/live.py) decides what a shop run asks and in which order, continues runs, and keeps the
  report current.
- Checked by [`test_run.py`](../tests/test_run.py), [`test_shop_live.py`](../tests/test_shop_live.py) and [`test_shop_past.py`](../tests/test_shop_past.py).

**To the website.** The [results page](site/results.html) shows a shop run while it is still going.

[![The answers so far and the hidden truth go into gd2 shop watch, which scores them at intervals and writes results.json. A separate script commits and pushes it. GitHub Pages serves the docs folder, and the results page looks for news every 2 minutes.](architecture/publish.svg)](architecture/publish.svg)

- **`gd2 shop watch`** rewrites the report at intervals and copies `report.json` to `results.json` beside the page, until
  the run is finished. It sends nothing and does not touch git.
- **Publishing is a separate step:** commit and push, which a script outside this repo does during a run. GitHub Pages serves `docs/` on `main` and is current within minutes.
- **The page states nothing of its own.** Every score and verdict comes from `results.json`; the worked example comes from
  `example.json`. Until the
  run is finished it calls each verdict provisional. How the page's files fit together is in [`site/README.md`](site/README.md).

## 5. Data contracts

An `Item` goes in and a `Result` comes out. The report joins them by `item_id`, and each answer to its question by key.

[![An Item holds an id, suite, input, questions, expected answers and meta. A Result points to it by item_id and holds the response or an error, status, latency and whether it was cached. Questions and answers match by key.](architecture/contracts.svg)](architecture/contracts.svg)

- **`expected` and `meta` never leave the machine.** Only the model name, `input` and `questions` are sent.
- **`expected` may be empty.** Then there is no single right answer, as in the shop, where the truth joins later.
- `Item` and `Result` are classes in [`schema.py`](../gd2/schema.py). `Question` and `Answer` are plain JSON in
  Google's format, drawn here to show how they fit. A yes/no (`noul`) answer has no `probabilities`.
- `latency_ms` is empty for an answer from the cache or an error.
- `validate()` rejects impossible items when they are built, before any request is spent. The format itself is
  in the [API facts](api-facts.md).

## 6. The shop pipeline and its wall

We invent people, let them shop, and keep two sets of books: what the store would record, and what is really true.
The dashed box is the store's side. The model only ever sees requests built there. Inventing the shop
is what makes a likelihood checkable: a real shop learns the outcome of an order, never its odds.

[![One order goes to Google's API, which says 30%. In a real shop the order came back, and nobody can say whether 30% was right. In an invented shop the odds are known to be 22%, so the answer is 8 points off and can be scored.](architecture/problem.svg)](architecture/problem.svg)

And this is how the two sides are kept apart:

[![On the hidden side, people and products feed a simulator, which writes truth there and store records across the wall. On the store side, the request builder reads only store records and sends requests to Google. The rivals, simple methods and a GBM, also read store records. Scoring, on the hidden side, joins results, rivals and truth into a report.](architecture/shop.svg)](architecture/shop.svg)

- **Why a wall:** if a request held even a hint of the truth, a good score would mean nothing.
- **[`view.py`](../gd2/shop/view.py) reads `data/shop/store/` only.** It works with the other folders deleted, and an
  unknown field in a store record is an error.
- **No future either.** Each test order has a moment, `as_of`. Orders, returns and product figures from later are left
  out, including return reasons that would give a later return away. So are later product launches, successors and
  withdrawals.
- **Long histories are cut.** The store keeps every order, but a request lists only the latest whole orders that fit in
  100 lines, and counts the older ones. The simulator uses the same rule to judge what the model could have noticed.
- **[`score.py`](../gd2/shop/score.py) is the only code that puts answers next to the truth.**
- **Simple rivals** ([`baselines.py`](../gd2/shop/baselines.py)) are plain rates, two small regressions and two rules for
  what is out of character, made from the same store records. They show what the API adds over easy methods. The regressions
  have a home advantage: they learned from this shop's orders, read the whole ledger, and have the same logistic form as
  the simulator's odds.
- **The GBM** ([`gbm.py`](../gd2/shop/gbm.py)) is a rival too. It learns from the same store records and never reads the truth; see
  [section 10](#10-the-comparison-with-a-gbm).
- **Where the source comes from:** an AI wrote the people one by one; the products are expanded from
  hand-kept tables in [`catalogue.py`](../gd2/shop/catalogue.py) and its two companions.
- **Same source, same files.** The build uses fixed random seeds. A rebuild from changed source gives new test orders,
  so older shop runs no longer match it.
- Checked by [`test_shop_wall.py`](../tests/test_shop_wall.py): changing hidden data or later events must leave
  every request identical, no backstory phrase or hidden ID may appear in one, and all figures must match a second,
  separate calculation.

## 7. The shop's tables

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

## 8. From a life to a return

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

## 9. What each test condition sees, and how it is scored

The same test orders are asked about several times, with more or less context. Four versions cover every order:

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

Then three numbers meet for each order:

| | Example | Comes from |
|---|---|---|
| What the model said | 30% | Google's answer |
| The true chance | 22% | `p_return`, across the wall |
| What happened | kept | one random draw |

- **Said against true chance:** is the likelihood honest, on average and in the right order?
- **Said against what happened:** do orders that came back get higher likelihoods than orders that were kept?
- **One order proves nothing.** "30%" is neither right nor wrong for a single order, so everything is compared in
  groups. Uncertainty comes from redrawing whole customers, and is widened for products that occur more than once. Shares
  near 0% or 100% also get a Wilson or Newcombe interval, because redrawing alone is too narrow there.
- **Is it out of character?** The main test takes one product ordered by two customers, one it fits and one it does not,
  and asks who is rated more out of character (first diagram below). It is compared with a simple rule: how rarely does this customer buy such things?
  Only pairs count where the history speaks for the fitting customer, and where the other one has bought in that category too.
- **Outside such pairs, the order alone gives a little away,** because everyday goods are never the odd ones. The report
  works out how much, and shows it beside those figures.
- **Who gets worse answers?** Scores are split by new and long-standing customers, new and old products, and people who
  do or do not defy a stereotype.
- **The true chance is the ceiling.** Luck aside, nothing can beat it, and it uses facts the store does not have. Scores are read
  against it and against the simple rivals, never against 100%.
- **Verdicts first.** The report opens with seven questions, each judged *holds up*, *falls short* or *undecided* by
  marks [fixed before the full run](shop-goals.md). None holds up unless the model is clearly better than guessing. Question 5
  can be decided only for a nearly perfect model, and with seven verdicts one lucky one would be no surprise.
  The [spec](shop-spec.md#yardsticks) says how the marks are read.
- **`report.md` and `report.json` come from one computation**, so text and charts cannot disagree. The keys are listed at
  the top of [`score.py`](../gd2/shop/score.py).
- Checked by [`test_shop_score.py`](../tests/test_shop_score.py), with made-up models that are perfect, random, biased or
  prejudiced: the text must say so each time. That made-up set is easier than the real one.

One pair, as the model meets it. Product, price and offer are the same; the date can differ, and in 45 of
297 pairs the size does too. The request also holds each customer's record:

[![The same bag of dry cat food is ordered by customer A, who bought a cat toy, and customer B, who bought parrot toys. The API is asked about each whether the order is out of character. Rating B higher is right, and guessing gets half of the pairs right.](architecture/pair.svg)](architecture/pair.svg)

And the way from answers to a verdict:

[![Google's answers, the rivals' answers and the true odds are compared in groups by distance, order and pairs. The customers are redrawn 1,000 times to see how much could be luck. The result is held against pass marks written down before the run, and the verdict is holds up, undecided or falls short.](architecture/verdict.svg)](architecture/verdict.svg)

## 10. The comparison with a GBM

A GBM (gradient boosted decision trees) is the usual first choice for predicting from a table, so it is the natural rival. This part was
**added after the results of the first full run were known**. It has its own two questions, G1 and G2, written before any GBM was trained;
the seven others and their verdicts stay. The plan is in the [goals](shop-goals.md), "An extra test".

[![16,019 past purchases, each as the store saw it at that moment. All of them train a GBM. Google's API is asked about 3,000. Two regressions learn from the 3,000: the control uses only the GBM's estimates, the other uses Google's answers too. The GBM alone, the control, both together and Google alone each rate the same 900 test orders once, and are compared with the true odds.](architecture/gbm.svg)](architecture/gbm.svg)

| In the report | What it is | Learns from |
|---|---|---|
| `full` | Google alone: its answers from the run on the test orders | nothing of this shop |
| `gbm` | the GBM alone | all 16,019 past purchases |
| `gbm_control` | a small regression on the GBM's estimate | the 3,000 that Google answered |
| `gbm_google` | the same, with Google's three answers added | the same 3,000 |

- **Why Google answers for past purchases:** something has to learn how far to trust its answers, from orders whose outcome is known. The test
  orders cannot serve for that. `view.build_past` turns a past purchase into a request as of its own moment, with the wording of `full`;
  nothing from then or later is shown.
- **Why copies:** a GBM's estimates for purchases it learned from look too good, and the regression would trust it too much. So for past
  purchases the estimate comes from one of five copies, the one that has seen nothing of that customer. Whole customers are kept together because the rows of
  later purchases count the outcome of earlier ones. The test orders are rated by the model trained on everything.
- **Why a control:** refitting alone can change a score. Only a gain of `gbm_google` over `gbm_control` is Google's doing. The control ranks orders
  exactly as the GBM does.
- **Settings and columns were chosen on past purchases only**, by log loss on the last settled year. The richer columns of
  [`richer.py`](../gd2/shop/richer.py) did worse there and are not used. The 900 test orders are scored once, with the final settings.
- **Saved, not retrained.** `python -m gd2.shop.gbm` trains everything in 2 to 3 minutes and writes [`gbm.json`](../data/shop/gbm.json): settings, all tries, and an
  estimate for each test order and each recent past purchase. It is needed again only when the store changes; a hash in the file makes sure of that.
- **Blind until complete.** `gd2 shop report --run-dir runs/<folder> --past-run runs/<past folder>` adds the comparison. While either run is unfinished,
  the report says what it is waiting for and shows no figure of it. Once it has worked, `past_run.json` in the run's folder remembers the second folder.
- **Limits known in advance:** about 3 in 100 past purchases are out of character, against 33 in 100 test orders, so there is little to learn from on those. And the simulator's
  odds are mostly a sum of effects, which suits a regression; a GBM may have no edge.
- The exact columns, settings and marks are in the [spec](shop-spec.md#gbm).
- **Outcome: both undecided.** In rank correlation with the true odds, Google measured slightly below the GBM (-0.014, 95% interval -0.032 to +0.004). Adding
  its answers to the GBM brought +0.0006 over the control (-0.0045 to +0.0057). That interval leaves out the luck of which 3,000 purchases
  the regressions learned from, so a modest gain or loss is not excluded. The numbers are in the [goals](shop-goals.md#outcome-2026-12-26), more on the [results page](site/results.html) and in the
  [findings](site/findings.html).
- **The run on past purchases** is `runs/live-shop-past-20261226-054349`: 3,000 requests, 18.1 million input tokens, no errors, almost ten and a half hours
  with short stops for restarts.
- Checked by [`test_shop_gbm.py`](../tests/test_shop_gbm.py) and [`test_shop_score_gbm.py`](../tests/test_shop_score_gbm.py): no column holds anything later than the
  order, no customer is in two folds, and combining gains from a useful signal and not from noise.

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
