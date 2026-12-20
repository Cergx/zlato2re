# RE-C599 · 2026-12-20 · extend_budget, r1 → r2

**Keep G2 open.** A player can select Kotar before moving and talk to the
priest after travelling. The checks do not yet show that the player kept
the reward or that another click cannot replace the selection mid-walk.
The withdrawn launcher now works; finish the same outcome there. N=3,
review baseline 2726, review by 2729 or earlier on acceptance. No reporter.

## What the evidence supports

[All three starts](archive/RE-C599/iteration-reports-r1-to-r2.md) count.
[2724](../evidence/rl5-journey-actor-marker-boundary-20261220.json) was
research-only; the draft was reverted. Its claim that only the attended
harness could verify the change was overtaken by 2725. That start was
recorded **after** the work, as disclosed; do not infer duration from its
marker. 2725 and 2726 completed, none unfinished. STATE is at 2726;
`status` now returns `review_pending`, not permission to start.

- [2725](../evidence/rl5-journey-actor-marker-select-20261220.json): the
  registered Button-3 command selects Kotar at (284,68), index 7 observed,
  with repeat and unchanged image. The reported old-module refusal is a
  control for selection, not for safety. `replay/input_play.py:10084–10111`
  matches ID and position against one read and passes the rows to refresh.
  The first [test](../tests/test_journey_actor_marker.py) compares the
  combo to its own list and checks the coordinates, not the full expected
  row. An unchanged image name does not exclude planning or a pending tick.
- [2726](../evidence/rl5-journey-travel-priest-20261220.json): the second
  test reaches 16546 → 12711 → 15151, Take to L1_2 (3714,463), Go to
  `L0.P741_priest1` page 5224 and leave. Both exit and priest use **combo
  selection**, not their map hits. The test takes first buttons and reads
  status strings, not keys, closed views or conserved owner/quest state.
  Fourteen steps are reported, not asserted. This is PORT_ONLY withdrawn
  Tcl/widget interaction, not desktop input, native parity or proof of
  walking through the exit.

## Corrections that matter to play

`_walker_action_refused` (7596) only filters nonwalking panels. The
right-click path (10039–10111) checks the page, not MOVING, before setting
an actor choice. **Static risk:** a different speaker may be selected while
an earlier walk continues. Reproduce on a real in-flight token, then guard
selection and prove the same walk finishes. Do not change left-click
retargeting. The persistent hint (10975) still advertises exits only;
feedback after a successful click is too late for discovery.

The gated C327 test (`tests/test_tk_journey_panel.py:24172–24176`) still
expects the priest caption to refuse and records that as success. Reconcile
that assertion and artifact with the positive selection contract using a
withdrawn counterpart. Do not run the desktop probe or count its skip as
coverage. C310 (16371–16509) already shows how to join offered keys,
exposed pixels and progress to the live session. Use those observations,
not its focus/input machinery.

The 2725 report lists 62/64 panel and 15/16 schema tests skipped. Repeating
those broad files cannot substitute for this check. No measured speedup.
Reuse one launcher and capture the model at each action, not separate
starts for each field or a final sweep. No user dependency. Keep the fixed
09:24:17Z closeout. Parent: align the single NEXT to r2 and qualify 2726
as route reachability, not verified reward carry. Preserve the reports.
