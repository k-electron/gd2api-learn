# gd2api-learn

Teaches and evaluates Google's Gemini Decisions API (`gemini-decision-2`) without leaving the free tier.

Read first: `docs/api-facts.md` (verified API facts) and `gd2/schema.py` (data contract). Do not
rely on memory for API details; the API launched in November 2026.

## Hard rules

1. **Every live request goes through `gd2.client.Client`**, which enforces the quota. Never call the
   endpoint any other way, and never use the `google-genai` SDK here (it retries invisibly).
2. **Never present mock output as a finding.** Mock runs are named `mock-*` and reports say MOCK.
3. **Labels are true by construction** (generated from latent facts), never from a model's opinion.
4. Synthetic data only. Free-tier input is used by Google to improve its products.
5. Separate three things in all prose: what Google claims, what we measured, what is not disclosed.
6. Never commit a key.
7. **Docs change in the same commit as the code.** Whoever changes behaviour updates every text that
   describes it: `docs/shop-spec.md` (contract), `docs/architecture.md` and its diagram sources,
   `README.md` (commands), docstrings and `--help`. Docs describe the code as it is; plans are marked as plans.

## Layout and ownership (one subagent per row keeps contexts small)

| Path | Role |
|---|---|
| `gd2/schema.py` | `Item`, `Result`, validation, JSONL. Shared contract |
| `gd2/quota.py`, `gd2/client.py`, `gd2/mock.py` | free-tier guard, HTTP client, cache, fake backend |
| `gd2/suites/` → `data/*.jsonl` | deterministic synthetic datasets |
| `gd2/metrics.py`, `gd2/report.py` | pure scoring functions; markdown report |
| `gd2/lessons/` | guided lessons |
| `gd2/run.py`, `gd2/cli.py` | orchestration |

Style: Python 3.11+, stdlib + httpx only, small functions, comments only for the non-obvious.
Test: `python -m pytest -q -n auto` (parallel; tests never touch the network).

## Shop simulation (`gd2/shop/`)

Spec: `docs/shop-spec.md`. **Prompts are built from `data/shop/store/` only.** Never let persona or truth
data reach an API input, a store record, an ID or an `Item`. `tests/test_shop_wall.py` enforces this.
