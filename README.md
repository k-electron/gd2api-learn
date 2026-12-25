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

Add `--mock` to `learn`, `eval` or `repeat` to try them offline. Mock numbers are made up.

## Staying free

| | Google's free limit | Our cap (80%) |
|---|---|---|
| Requests/minute | 200 | 160 |
| Input tokens/minute | 50,000 | 40,000 |
| Requests/day (Pacific) | 10,000 | 8,000 |

- Every attempt counts, including failures and retries, in a ledger shared by all processes (`.gd2/`).
- Answers are cached, so an interrupted run resumes without resending.
- **Blind spot:** Google counts per project. Usage from another machine, app, or a new cloud
  container is invisible to the ledger. Without billing, going over should mean a 429, not a bill.

## Where things are

- [`docs/architecture.md`](docs/architecture.md): how the parts fit together, in diagrams
- [`docs/shop-spec.md`](docs/shop-spec.md) and [`docs/shop-goals.md`](docs/shop-goals.md): the simulated shop, and its pass marks
- [`docs/api-facts.md`](docs/api-facts.md): the API on one page, with sources
- `gd2/suites/` → `data/`: synthetic datasets, labels true by construction
- [`docs/findings.md`](docs/findings.md): what we measured, on one page
- `runs/`: saved results and reports
- [`CLAUDE.md`](CLAUDE.md): rules and ownership for coding agents
