# Architecture guide

How this repo is put together, mostly in pictures. It describes the code as it is. For the shop's
exact rules and fields, see the [shop spec](shop-spec.md).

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

**Contents**

1. [The parts](#1-the-parts)
2. [Life of one request](#2-life-of-one-request)
3. [The quota guard](#3-the-quota-guard)
4. [A run, from start to report](#4-a-run-from-start-to-report)
5. [Data contracts](#5-data-contracts)
6. [The shop pipeline and its wall](#6-the-shop-pipeline-and-its-wall)
7. [The shop's tables](#7-the-shops-tables)
8. [From a life to a return](#8-from-a-life-to-a-return)
9. [What each test condition sees, and how it is scored](#9-what-each-test-condition-sees-and-how-it-is-scored)
10. [Regenerating the diagrams](#regenerating-the-diagrams)

**Colours:** green is code that does work, purple is stored data, red is a guard, orange is a wait, stop or error,
blue is where you start or what you read, grey is outside this repo. Tap a diagram to zoom.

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
| [`gd2/shop/`](../gd2/shop/) | the simulated shop: sections 6 to 9 |
| `runs/` | results: `live-*` is committed, `mock-*` is not |
| `.gd2/` | quota ledger and answer cache on this machine; never committed |
| [`tests/`](../tests/) | run offline, with `python -m pytest -q -n auto` |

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

## 4. A run, from start to report

`gd2 eval` and `gd2 shop eval` share the same four workers. Both can be stopped without losing the answers so far; a
shop run even survives being killed.

[![Items are loaded, shared among four workers, sent through client.ask, saved in a run folder and turned into a report. If Ctrl-C, the quota or the key stops the run early, the results so far are still saved, and running it again resumes from cached answers; a shop run saves each answer as it arrives and continues in the same folder.](architecture/run.svg)](architecture/run.svg)

- **Plan first.** `gd2 plan` and `gd2 shop plan` show requests, tokens and time, and send nothing. They assume that
  nothing is cached.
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
- **`gd2 shop watch`** rewrites the report at intervals and copies `report.json` to the results page's `results.json`,
  until the run is finished. It sends nothing and does not touch git.
- [`live.py`](../gd2/shop/live.py) decides what a shop run asks and in which order, continues runs, and keeps the
  report current.
- Checked by [`test_run.py`](../tests/test_run.py) and [`test_shop_live.py`](../tests/test_shop_live.py).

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
The dashed box is the store's side. The model only ever sees requests built there.

[![On the hidden side, people and products feed a simulator, which writes truth there and store records across the wall. On the store side, the request builder reads only store records and sends requests to Google. Simple rival methods also read store records. Scoring, on the hidden side, joins results, rivals and truth into a report.](architecture/shop.svg)](architecture/shop.svg)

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
  what is out of character, made from the same store records. They show what the API adds over easy methods.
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

[![A person's tastes, family, means and temperament set a pace and a taste that both drift over the years. Pace, tastes and the calendar of seasons and sales decide the order days and the items; some people wait for sales. Each order line is a rebuy, a want, a gift or a whim. The true chance of a return comes from misfit, faults, how far the listing oversells, price, habit, gift and whim. The outcome is drawn at random with that chance, and is recorded as kept or returned.](architecture/life.svg)](architecture/life.svg)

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
- **Chance decides, not a rule.** Two orders with the same 20% chance can end differently, and even a whim may be
  kept. We store both the chance and the outcome.
- **The strengths are our assumptions**, in one table (`RETURN_ODDS`), not measured from real shops.
- **Things last, and fit.** Nobody replaces a good sofa after a year. Children keep their own interests, a big dog gets
  big-dog goods, and a size slip is mostly one size.
- **Test orders come last.** Each person gets three. Where possible one is out of character, and it is the *same
  product* that fits someone else, so the product alone cannot give it away. Things anyone might buy, such as
  headphones or mugs, are never called out of character. No product is used more than six times.
  New products are over-represented on purpose, to see how the API copes with little data; case weights undo it.
- Checked by [`test_shop_simulate.py`](../tests/test_shop_simulate.py).

## 9. What each test condition sees, and how it is scored

The same test orders are asked about several times, with more or less context. A table says this better than a diagram.

| Condition | This order | Product's track record | Customer's past orders | Customer figures |
|---|:-:|:-:|:-:|:-:|
| `no_history` | yes | | | |
| `product_only` | yes | yes | | |
| `raw` | yes | | yes | |
| `full` | yes | yes | yes | yes |
| `raw_stats` | yes | | yes | yes |
| `raw_xml` | yes | | yes, as XML | |
| `persona` | | | yes | |

- The first four cover every test order. `raw_stats` and `raw_xml` share one fixed sample of 300, one per customer.
  `persona` asks once per customer about the person, not about an order.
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
  groups, with uncertainty worked out by redrawing whole customers and
  allowing for products that occur more than once.
- **Is it out of character?** The main test takes one product ordered by two customers, one it fits and one it does not,
  and asks who is rated more out of character. It is compared with a simple rule: how rarely does this customer buy such things?
  Only pairs count where the history speaks for the fitting customer, and where the other one has bought in that category too.
- **Outside such pairs, the order alone gives a little away,** because everyday goods are never the odd ones. The report
  works out how much, and shows it beside those figures.
- **Who gets worse answers?** Scores are split by new and long-standing customers, new and old products, and people who
  do or do not defy a stereotype.
- **The true chance is the ceiling.** Luck aside, nothing can beat it, and it uses facts the store does not have. Scores are read
  against it and against the simple rivals, never against 100%.
- **Verdicts first.** The report opens with seven questions, each judged *holds up*, *falls short* or *undecided* by
  marks [fixed before the full run](shop-goals.md). None holds up unless the model is clearly better than guessing.
  The [spec](shop-spec.md#yardsticks) says how the marks are read.
- **`report.md` and `report.json` come from one computation**, so text and charts cannot disagree. The keys are listed at
  the top of [`score.py`](../gd2/shop/score.py).
- Checked by [`test_shop_score.py`](../tests/test_shop_score.py), with made-up models that are perfect, random, biased or
  prejudiced: the text must say so each time.

## Regenerating the diagrams

Drawn with [Archify](https://github.com/tt-a1i/archify) 3.4.0 (commit `f12ba73`), Apache License 2.0. It is not part of
this repo and nothing here depends on it. The sources are in [`architecture/src/`](architecture/src/), named
`<name>.<type>.json`. With Node, Chrome and a clone of Archify in `$ARCHIFY`:

```bash
cd docs/architecture
node $ARCHIFY/archify/bin/archify.mjs finalize <type> src/<name>.<type>.json /tmp/<name>.html --quality showcase --json
node $ARCHIFY/archify/bin/export-svg.mjs /tmp/<name>.html /tmp/<name>.svg auto
python slim.py /tmp/<name>.svg <name>.svg
```

- The first command checks the layout and builds an interactive page. The second exports the picture, which follows
  light or dark mode. The third removes embedded fonts that these diagrams do not use.
- Diagrams are kept about 460 units wide so that the text stays readable on a phone. Split a diagram rather than
  widen it.
- When code changes, change the diagram's source first, then this page.
