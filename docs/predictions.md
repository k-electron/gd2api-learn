# Predictions, written before the runs that test them

## `links` (2026-12-25)

**What prompted it.** In `runs/live-20261225-181059`, the `hops` suite got 48 of 50 "yes" puzzles
right but 32 of 50 "no" puzzles. "No" because the order was reversed: 19 of 20. "No" because the two
things were not connected: 13 of 30. Those two groups also differed in puzzle family, so the
comparison is confounded, and we noticed it only after looking.

**Guess.** The model picks up which item ranks higher, but does not reliably check that a chain
connects the two.

**Prediction for new puzzles** (36 per case, same three families in each):

1. `connected` and `reversed` are both at least 85% right.
2. `unconnected_up` (ranks look like a yes) is clearly worse than `unconnected_down` (ranks look like
   a no): Fisher p < 0.05.

If 2 fails, the "rank, not connection" guess is wrong or incomplete, and we say so.

### Outcome (`runs/live-20261225-182119`): both held

| Case | Right |
|---|---|
| connected | 36 of 36 |
| reversed | 36 of 36 |
| unconnected_down | 36 of 36 |
| unconnected_up | **11 of 36** |

`unconnected_up` vs `unconnected_down`: Fisher p < 0.000001. This shows how the model behaves on
these puzzles, but tells us nothing about what happens inside it, which Google does not disclose.
