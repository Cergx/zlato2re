<!-- re-plan {"cycle_id":"RE-C367","revision":1,"status":"active","type":"Walk the earned palace visit to a live cave-exit mask hit","global_milestone":"G4","baseline_iteration":2278,"review_baseline":2278,"N":3,"latest_review":"reviews/review-RE-C366.md"} -->
# RE-C367 r1 — Walk the palace cave exit from the earned P251 visit

## Outcome and accounting

On the ordinary walking terminal Journey, leave `l10_2_1` for the cave
by actually walking the Hero to a reachable active pixel of the authored
`tg_exit_L21_2.scr` trigger. `exit-select` already takes the exact edge
from a supplied mask point; it does not walk to that point. `exit-go`
currently uses a stored-cell gate on the forward edge; its live-mask
arrival contract exists only on the C353 cave-to-road edge.

Cycle/review baseline 2278, N3. First 2279, review by 2281 before
2282. Verify and apply the C366 close, acknowledge its reporter, align
factual STATE/NEXT, pass live STOP/owner/workflow gates, then record
`python tools/re_workflow.py begin --iteration 2279` before substantive work.

## Dependent route

1. Reuse C348 (`evidence/product-iteration-2234.json`,
   `tests/test_palace_walk.py::test_palace_cave_capital_return_cli`).
   Start with the pinned earned paid2 file, use ordinary palace entry
   and P251 replies to earn `L06=41` and the two requests. Pin the
   post-close walker XY/lattice, `exit-go` pre-change behavior, source
   row and actual trigger domain. Distinguish stored cell, representative
   point and reachable clear active anchor; only a real plan from that
   earned walker establishes the last. A bounded read/limit refusal is
   not proof that the whole map is unreachable.
2. If the real route supports it, apply the existing C353 active-mask
   planner, arrival re-read and staged handoff to just
   `(l10_2_1, tg_exit_L21_2.scr, L21_2)`. No new planner, admission
   allowlist or occupancy policy. Reach a post-walk mask-read refusal,
   observe the stopped receiver, and retry the same command; do not
   fake a new start position, plant a synthetic page, or substitute
   diagnostic `exit-select` for the new outbound gameplay.
3. In the ordinary walking line consumer, play the cave and use the
   maintained cave→road→capital→palace return. Consume P251's offered
   continuation through 13507 and reopen 13510. Verify the changed
   path and its narrow C348/C353 caller regressions; no full suite.
   Source diagnosis and a supported fix can land in the same start;
   N is a maximum, not a quota.

## Observable acceptance

- From the earned P251 close, the outbound command takes nonzero real
  steps to its chosen anchor and independently reads `hit` at that
  same walker XY at arrival; exactly one outbound handoff installs
  `L21_2_e_L10_2_1` `(325,322,0)` / clear Player `(3906,2902)`. An
  inactive point or nearby clear point is not a valid arrival.
- A reached one-shot arrival mask-read fault publishes no handoff and
  reports the retained stopped position, not `state unchanged` from
  before walking. Immediately sample level, entry, XY, page and carried
  progress; restoring the read and repeating `exit-go` on the same
  receiver takes zero additional steps and produces exactly one handoff.
- On the maintained return P251 closes 13507 with the authored `L11=2`
  and reopens 13510. Compare the earned and carried `532×1 + 812×995`,
  P543 MON5 ledger, `L06=41`, Colonel/P551 values and ordered
  StageEnable(`never`,`never_8`) / StageComplete(`never`,`never_7`);
  no second debit, duplicate request or write to the paid input.

## Boundaries and review

Calculated PORT_ONLY, no desktop/Tk input, native trigger/landing
claim, installed Journal, commerce, additional edge or schema. STOP,
owner, protected roots and normal safety rules unchanged. P55 stock,
C362 debt Journal and C366 graphical proof remain parked. Optimization
unmeasured.

Review at N or earlier under the workflow rules. If a bounded ordinary
source read cannot join an earned walker to an active reachable anchor,
record the exact first gap and keep `exit-select` as its distinct
existing action; do not broaden collision, radius or admission to force
the route. If already supported at the exact live-arrival contract,
review that observed result without redundant edits.

Latest review: `reviews/review-RE-C366.md`.
