# Gemini Decisions API: fact sheet

Checked against Google's docs on 2026-12-25, using these sources:
[API guide](https://aistudio.google.com/docs/decisions-api) ·
[model page](https://aistudio.google.com/docs/models/gemini-decision-2) ·
[rate limits](https://aistudio.google.com/docs/rate-limits#gemini-decision-2) ·
[launch post](https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-decision-2/) ·
the `google-genai` 3.12.0 SDK source (marked **SDK**).

## Free tier (`gemini-decision-2`)

| Limit | Value |
|---|---|
| Requests/minute | 200 |
| Input tokens/minute | 50,000 |
| Requests/day | 10,000, resets midnight **Pacific** |

- Limits are per **project**, not per key. "Not guaranteed and actual capacity may vary."
- Google **uses free-tier data to improve its products**, so send synthetic data only.
- Paid price is $0.10 per 1M input tokens, $0 output. No batch API, no caching.
- The official SDK silently retries 408/409/429/5XX up to 4 times (**SDK**). You can't see
  those retries in your own count, so this repo calls REST directly.

## Call

`POST https://generativelanguage.googleapis.com/v1beta/decisions`, header `x-goog-api-key`.

```json
{"model": "gemini-decision-2",
 "input": "The mug arrived cracked.",
 "questions": {
   "damaged": {"type": "noul", "instructions": "Did the item arrive damaged?",
               "criteria": {"true_description": "...", "false_description": "..."}},
   "queue":   {"type": "choice", "instructions": "Which queue?",
               "criteria": {"billing": "Payments.", "replacements": "Damaged items."}},
   "anger":   {"type": "score", "instructions": "How upset is the customer?",
               "criteria": ["Calm", "Annoyed", "Furious"]}}}
```

```json
{"answers": {
   "damaged": {"type": "noul", "noul": 0.99, "confidence": 0.99},
   "queue":   {"type": "choice", "choice": "replacements",
               "probabilities": {"billing": 0.01, "replacements": 0.99}, "confidence": 0.99},
   "anger":   {"type": "score", "score": 0.9, "legend": {"0": "Calm", "1": "Annoyed", "2": "Furious"},
               "probabilities": {"0": 0.2, "1": 0.7, "2": 0.1}, "confidence": 0.7}},
 "usage": {"total_input_tokens": 100, "total_output_tokens": 0, "total_tokens": 100}}
```

| | `noul` (yes/no) | `choice` | `score` |
|---|---|---|---|
| criteria | optional `true_description` / `false_description` | required, 2–255 `{key: description}`; `""` allowed | required, 2–255 levels, low→high, non-empty |
| value | `noul` = P(yes), 0–1 | `choice` = top key | `score` = Σ i·pᵢ (0-indexed, can be fractional) |
| confidence | max(p, 1−p) | p of winner | "spread-aware", **formula not published** |

Limits: 1–1,000 questions per request; question keys `[A-Za-z0-9_-]{1,64}`; 262,144 tokens
total context. `input` is a string or content blocks (text, image, audio, video, PDF).
Adjacent text blocks are joined with **no separator**. Instructions are text only.

Errors: 400 for validation, bad key, or a safety block (`error.code` in `safety`,
`prohibited_content`, `blocklist`, `image_safety`, `content_blocked`); 429 for rate limit.

## How the model behaves, according to Google

- It makes one forward ("prefill") pass and generates no text, so there is no chain of thought.
- Each question is scored against the shared input separately. Questions cannot see each
  other, and the model **never sees question keys**.
- `choice` option keys **are** used, and are sorted alphabetically (UTF-8 bytes) before
  evaluation. JSON order makes no difference, but renaming a key can move its position.
- `choice` always spreads 100% over your options even when none fit.
- Sibling questions can still cause "small numeric shifts" (batch packing).
- Google advises you to prefer positive phrasing over negation, compare numbers and dates in
  code, drop irrelevant input, and treat input as untrusted (it can argue for its own label).
- Thresholds must be re-tuned when moving from Decision 1.

## Google's claims

Google reports an Artificial Analysis Decision Index of 79 (tied first, +13 over Decision 1),
120–170 ms end-to-end latency, and "calibrated" probabilities. None of this is verified here.

## Not disclosed

Google has not published the architecture, parameter count, training data, calibration method,
or the formula for `score` confidence.
