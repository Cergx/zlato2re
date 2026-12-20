<!-- re-plan {"cycle_id":"RE-C607","revision":4,"status":"active","type":"offline PORT_ONLY RL_5 Training cast ledger aging","global_milestone":"G4","baseline_iteration":2766,"review_baseline":2770,"N":2,"latest_review":"reviews/review-RE-C607-r3.md","cycle_hard_max":10,"next_iteration":2771,"review_by_iteration":2773,"review_by_exclusive":true,"review_due_after_iteration":2772,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C607 r4/G4 — The observed death boundary is asserted, not absorbed

[Prior review](reviews/review-RE-C607-r3.md) · [r3 plan](reviews/archive/RE-C607/task-plan-r3.md) · [r3 reports](reviews/archive/RE-C607/iteration-reports-r3.md)

**The r3 review accepted the two-record aging observation and qualified the death
record (two starts, 2769-2770).** Round 4 survived and produced two live records with
distinct ages and combined totals equal to the direct clocked call. Both executed
retreats - already chosen farthest-first from Ilon's recorded position - ended in the
hero's death at LIFE 15, so the older record's live removal while the newer repacks
stays model-proven. The death itself is recorded but NOT asserted: the death
assertions live in the round-4 death branch, which never ran because round 4
survived, and the round-5 row is asserted only when the hero is alive. This revision
completes that explicit r3 acceptance item.

## The observable gap

If the round-5 death handling regressed - Training left on, the snapshot left in
place, the saved mirror not restored - the current test would still pass, because it
asserts `round5` only when the hero is alive. The recorded death row already carries
the label and the Training state; `saved_cast` and the snapshot are not even recorded
there, so they cannot be checked.

## Outcome

In the [withdrawn production viewer](tests/test_skirmish_viewer_path.py) at
1280x720 and 1440x1040, in one Training session, through the real controls and
without seeding product state:

- **The same live chain is reproduced and kept.** Round-3 removal, second cast,
  round-4 survival with A repacked `0x200 -> 0x100` (provenance round 3), cast B
  giving two records `[0x100, 0x200]` with distinct provenance rounds and
  `combined_effect_totals` equal to the direct clocked call.
- **The retreat executed and is distance-maximizing.** Assert `accepted` and
  `settled`; record the Ilon cell, the hero cell before/after, and that the
  executed cell has the greatest admitted squared distance from Ilon (or record
  why a farther admitted cell was skipped - its no-op row).
- **The round-5 row is complete.** Record `round`, `hero_alive`, `hero_life`,
  `training`, the label, records/sources/totals/combined, `saved_cast` and
  `snapshot`.
- **A death is asserted, not absorbed.** If the hero is dead: assert `hero_alive`
  false, Training off, LIFE 0, the held "hero down" label, `snapshot` gone,
  `saved_cast` equal to the pre-Training mirror, and the round not advanced past
  the last live round. A regression in any of these fails.
- **A survival completes the aging.** If the hero survives: assert round 5, one
  record `0x100` with provenance round 4, totals equal to the direct clocked call
  over `[B]` - the r3 residual.
- A no-op retreat still fails; Training off restores the pre-ON snapshot and a
  fresh ON starts empty.

## Work

1. Extend the round-5 recording with `saved_cast`, `snapshot` and the last live
   round; keep the existing rows.
2. Assert both the death and the survival branch instead of only the survival one;
   keep the round-4 death branch.
3. Record the distance rows for the executed retreat (Ilon cell, hero cell,
   squared distance, maximum admitted distance).
4. If a real product regression is found (for example Training stays on after the
   death), write the failing case first, fix the cause and keep the focused check
   green. Do not change combat rules, costs or RNG to force survival.
5. Correct the report wording: the death boundary is asserted only after this
   change.
6. Keep the two-record assertions, the no-op failure and the lifecycle check.

## Verification and limits

Keep failures, skips, callback errors and actual observations. No product change is
expected; the focused check is `per_entry_cast_chain` at both sizes, plus the
cast/effect suites if product code changes. PORT_ONLY, value-level sampling, no pixel
capture; one admitted save fixture; the demo record is not a save record; the elapsed
convention is the port's one minute per round; the projection shares
`resolve_entry_cast` with the product. The hit mechanism (melee or ranged) stays
unobserved unless the recorded NPC events show it. No second survival attempt beyond
the two starts; the retreat is not re-tuned because it is already distance-maximizing.

Withdraw root and children before updates. No game, DXWnd, runtime changes, visible
windows, focus, dialogs, audio, desktop probes, input or capture, gate bypass, legacy
access or push. Protect immutable inputs and unrelated changes. No game data, PNGs,
dumps or saves in commits.

## Accounting

Cycle baseline **2766**; review baseline **2770** (the factual STATE high-water after
the r3 review). Four starts consumed (2767-2770) of the hard maximum 10; six remain.
N = **2**: one focused start to complete the death-boundary assertion, with the
second only as retry headroom after a concrete harness failure; the interval reviews
after two starts or earlier on acceptance. First possible start **2771**; review
after **2772** (exclusive 2773).

Count failed and interrupted starts against the hard maximum. These are
dependencies, not a quota. Repair local problems and pivot within scope. Stop
immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
