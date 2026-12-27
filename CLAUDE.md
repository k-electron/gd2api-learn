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
8. **Before changing or publishing a site page, check it against every item of `docs/site/requirements.md`**, the owner's
   collected requests. Add new feedback from the owner there in the same commit. Those are instructions to you: never
   write them into the page.

## Use subagents aggressively

Context rot is the main risk in long sessions, so the main session coordinates and subagents do the work.

- **Delegate by default**: writing code, data or docs, reading several files, reviews, research, long test
  or log output. The main session keeps decisions, short checks, commits and talking to the user.
- **Run independent work in parallel**, one owner per file. Two agents never edit the same file at once.
- **Brief fully**: goal, files owned, files to read, what not to touch, how to verify, report length. A
  subagent knows only its brief and this file.
- **Ask for short reports**: findings, numbers, deviations, open problems. No file dumps.
- **Continue the agent that knows the part** instead of starting a new one. Use a fresh agent for
  independent review, and give it the work, not our conclusions.
- **Check before relying on a report**: rerun the tests, spot-check numbers, read the diff. Then commit.
- Subagents do not commit, and make live API calls only when their brief says so.

## Layout and ownership (one subagent per row keeps contexts small)

| Path | Role |
|---|---|
| `gd2/schema.py` | `Item`, `Result`, validation, JSONL. Shared contract |
| `gd2/quota.py`, `gd2/client.py`, `gd2/mock.py` | free-tier guard, HTTP client, cache, fake backend |
| `gd2/suites/` → `data/*.jsonl` | deterministic synthetic datasets |
| `gd2/metrics.py`, `gd2/report.py` | pure scoring functions; markdown report |
| `gd2/lessons/` | guided lessons |
| `gd2/run.py`, `gd2/cli.py` | orchestration |

Style: Python 3.11+, small functions, comments only for the non-obvious. Core: stdlib + httpx only. Training models may use
reputable open source ML libraries (optional extra `ml`); reports and the live client must work without them.
Test: `python -m pytest -q -n auto` (parallel; tests never touch the network).

## Shop simulation (`gd2/shop/`)

Spec: `docs/shop-spec.md`. **Prompts are built from `data/shop/store/` only.** Never let persona or truth
data reach an API input, a store record, an ID or an `Item`. `tests/test_shop_wall.py` enforces this.
