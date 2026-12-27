# gd2api-learn

**Who predicts best which orders will be returned?** To find out, we had four contestants rate the same 900 orders. The shop is invented, so we know the true odds.

1. **Regression:** a logistic regression, the version of linear regression for yes/no outcomes. It learned from 16,019 past purchases.
2. **Google's API:** the Gemini Decisions API (`gemini-decision-2`). It takes an input and closed questions, and returns probabilities instead of text.
   It had no training on this shop, but its requests hold figures we computed from the shop's history.
3. **GBM:** gradient boosted trees, the usual first choice for tables. It learned from the same 16,019 purchases.
4. **GBM + Google:** a small formula that learned how far to trust each, from 3,000 past purchases that Google rated too.

Trained models are strong on tables with thousands of labelled past cases, so it's no surprise that Google doesn't come out ahead.
It does get close without training on this shop, doing about as well as a GBM that had learned from several thousand of the shop's purchases.
The comparisons we planned between them came out undecided. On ordinary orders, which are 97% of this shop's, the GBM caught up with Google after 2,000 to 4,000 purchases, and with all 16,019 both trained models are clearly ahead, though not by much. Adding Google to the GBM brought no gain that we could measure, but we can't exclude a modest one.

[How it works](https://k-electron.github.io/gd2api-learn/site/) · [Results](https://k-electron.github.io/gd2api-learn/site/results.html) · [Findings](https://k-electron.github.io/gd2api-learn/site/findings.html)

You can also learn the API here, with guided lessons and small test suites. Everything stays on the free tier.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
export GEMINI_API_KEY=...   # not needed in a Claude cloud session with a network secret
```

**Create the key in an [AI Studio](https://aistudio.google.com) project with no billing linked.**
Without billing you can't be charged. The limiter in this repo is there as a backup.

Google uses free-tier input to improve its products, so send synthetic data only.

## Use

```bash
gd2 learn          # list the lessons
gd2 learn 1        # take one
gd2 plan           # cost of the full eval, sends nothing
gd2 eval --limit 3 # small first run
gd2 eval           # everything
gd2 repeat noul_facts --limit 20   # is it deterministic?
gd2 quota          # usage so far
```

You can add `--mock` to `learn`, `eval`, `repeat` or `shop eval` to try them offline with made-up numbers.

### The simulated shop

The shop is a made-up general store with 300 invented customers. The contestants see only what the store would know, and
rate how likely each new order is to come back. Google is asked in two runs, one about the test orders and one about past purchases.

```bash
gd2 shop build           # rebuild the shop from the hidden source
gd2 shop plan            # run 1, the test orders: cost of all requests, sends nothing
gd2 shop eval --limit 5  # first 5 requests of each condition
gd2 shop eval            # everything: hours, within the free limits
gd2 shop eval --run-dir runs/<folder>    # continue a stopped run in its folder
gd2 shop report --run-dir runs/<folder>  # at any time, also while the run is going
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site  # keep the results page's data current
gd2 shop plan --past     # run 2, 3,000 past purchases, from which GBM + Google learns how to use the answers
gd2 shop eval --past     # ask them, into runs/live-shop-past-<stamp>; continue with --run-dir as above; no report of its own
gd2 shop report --run-dir runs/<folder> --past-run runs/<past folder>  # all four contestants, once both runs are finished
python -m gd2.shop.gbm   # train the GBM (LightGBM) again: 2-3 minutes, needed only when the store changes
python -m gd2.shop.curve --run-dir runs/<folder>   # how much history a trained model needs: 2 minutes, no requests, needs .[ml]
```

Only the last two commands need machine-learning libraries. `.[dev]` includes them, or you can install them with `pip install -e '.[ml]'`.
Their results are saved in `data/shop/gbm.json` and in the run's folder, so reports work without the libraries. The regression needs none and is fitted for each report.

Use `--condition full` to choose what the model gets to see. You can repeat it to pick several.

## Staying free

| | Google's free limit | Our cap (80%) |
|---|---|---|
| Requests/minute | 200 | 160 |
| Input tokens/minute | 50,000 | 40,000 |
| Requests/day (Pacific) | 10,000 | 8,000 |

Every attempt counts, including failures and retries, in a ledger shared by all processes (`.gd2/`). Answers are kept, so
an interrupted run picks up again without resending: suites from the cache on this machine, shop runs from their own folder.

The ledger can't see everything. Google counts per project, so usage from another machine, another app or a new cloud
container doesn't show up in it. Without billing, going over should get you a 429 and no bill.

## Where things are

- [`docs/architecture.md`](docs/architecture.md): the four contestants, the shop, the runs and the scoring, in diagrams
- [`docs/shop-spec.md`](docs/shop-spec.md) and [`docs/shop-goals.md`](docs/shop-goals.md): the simulated shop, and its pass marks
- [`docs/shop-reviews.md`](docs/shop-reviews.md): what independent AI reviews of the shop data found
- [`docs/api-facts.md`](docs/api-facts.md): the API on one page, with sources
- `gd2/suites/` → `data/`: synthetic datasets, labels true by construction
- [Findings from the shop test](https://k-electron.github.io/gd2api-learn/site/findings.html) (`docs/site/findings.html`): nine questions, and 7,500 requests answered in two live runs (7,435 sent, 65 from the cache)
- [Outcome of the two later questions](docs/shop-goals.md#outcome-2026-12-26) about the GBM, and of the [test with less history](docs/shop-goals.md#outcome-of-the-second-extra-test-2026-12-26)
- [`docs/findings.md`](docs/findings.md): findings from the 14 small test suites that came first
- [`docs/site/`](docs/site/): the [website](https://k-electron.github.io/gd2api-learn/) with diagrams and charts
- `runs/`: saved results and reports
- [`CLAUDE.md`](CLAUDE.md): rules and ownership for coding agents
