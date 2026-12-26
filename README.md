# gd2api-learn

Learn and evaluate Google's **Gemini Decisions API** (`gemini-decision-2`) without leaving the free tier.

The model takes an input and closed questions, and returns probabilities instead of text.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e '.[dev]'
export GEMINI_API_KEY=...   # not needed in a Claude cloud session with a network secret
```

**Create the key in an [AI Studio](https://aistudio.google.com) project with no billing linked.**
That is the real guarantee of paying nothing. The limiter here is the second line of defence.

Free-tier input is used by Google to improve its products. Send synthetic data only.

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

Add `--mock` to `learn`, `eval`, `repeat` or `shop eval` to try them offline. Mock numbers are made up.

### The simulated shop

300 invented people shop in a made-up general store. The API sees only what the store would know, and
must judge whether a new order fits the customer and how likely it is to come back.

```bash
gd2 shop build           # rebuild the shop from the hidden source
gd2 shop plan            # cost of all requests, sends nothing
gd2 shop eval --limit 5  # first 5 requests of each condition
gd2 shop eval            # everything: hours, within the free limits
gd2 shop eval --run-dir runs/<folder>    # continue a stopped run in its folder
gd2 shop report --run-dir runs/<folder>  # at any time, also while the run is going
gd2 shop watch --run-dir runs/<folder> --every 15m --to docs/site  # keep the results page's data current
gd2 shop plan --past     # the same for 3,000 past purchases, for a model that learns how to use the answers
gd2 shop eval --past     # ask them, into runs/live-shop-past-<stamp>; continue with --run-dir as above; no report of its own
gd2 shop report --run-dir runs/<folder> --past-run runs/<past folder>  # add the comparison with the GBM, once both runs are finished
python -m gd2.shop.gbm   # train the rival model (LightGBM) again: 2-3 minutes, needed only when the store changes
```

Only that last command needs machine-learning libraries: `pip install -e '.[ml]'`, which `.[dev]` includes. Its estimates are kept
in `data/shop/gbm.json`, so reports work without them.

Add `--condition full` (repeatable) to pick what the model gets to see.

## Staying free

| | Google's free limit | Our cap (80%) |
|---|---|---|
| Requests/minute | 200 | 160 |
| Input tokens/minute | 50,000 | 40,000 |
| Requests/day (Pacific) | 10,000 | 8,000 |

- Every attempt counts, including failures and retries, in a ledger shared by all processes (`.gd2/`).
- Answers are kept, so an interrupted run resumes without resending: suites from the cache on this machine,
  shop runs from their own folder.
- **Blind spot:** Google counts per project. Usage from another machine, app, or a new cloud
  container is invisible to the ledger. Without billing, going over should mean a 429, not a bill.

## Where things are

- [`docs/architecture.md`](docs/architecture.md): how the parts fit together, in diagrams
- [`docs/shop-spec.md`](docs/shop-spec.md) and [`docs/shop-goals.md`](docs/shop-goals.md): the simulated shop, and its pass marks
- [`docs/shop-reviews.md`](docs/shop-reviews.md): what independent reviews of the shop data found
- [`docs/api-facts.md`](docs/api-facts.md): the API on one page, with sources
- `gd2/suites/` → `data/`: synthetic datasets, labels true by construction
- [Findings from the shop test](https://k-electron.github.io/gd2api-learn/site/findings.html) (`docs/site/findings.html`): 4,500 live requests, seven questions, on one page
- [Google against a GBM](docs/shop-goals.md#outcome-2026-12-26): the outcome of the extra test, with 3,000 more live requests
- [`docs/findings.md`](docs/findings.md): findings from the 14 small test suites that came first
- [`docs/site/`](docs/site/): the [website](https://k-electron.github.io/gd2api-learn/) with diagrams and charts
- `runs/`: saved results and reports
- [`CLAUDE.md`](CLAUDE.md): rules and ownership for coding agents
