# RE-C330 r1 final review — CLOSED BLOCKED (PORT_ONLY)

**Decision: `close_blocked`.** One durable start and final report, 2209;
baseline/review baseline 2208, interval 1/4, cycle 1/10. Keep the canonical
iteration outcome `partial` (the CLI has no `blocked` iteration outcome).
The cycle's planned outing did not execute. Close early on material
invalidation of the destination, not on exhaustion of the budget.

## What the preflight establishes

- The current `l1_1` row is `unsupported-target` with no walk point. A
  process-local diagnostic allowlist change exposed `tg_exit_L1_1_3.scr`,
  trigger `trigger_17.csx` at `(2626,406)`, and named entry
  `L1_1_3_e_L1_1` at `(50,58)`, direction 1. Allowlist reverted; no product
  or test change retained.
- Reviewed `preflight.py`, `preflight.json` (both match the recorded SHA-256),
  the canonical report/evidence, and `replay/travel.py:175–196` and
  `replay/placed_terminal.py:2740–2772`. The retained run reached the exact
  `levels\lvl\l1_1_3.lvl` KeyError. The loader requires this member of the
  configured base `levels.pak` before composing a scene or reading its layer;
  `walk_travel` only installs the destination after scene and player preparation.
  The diagnostic compared level, entry and target, not a running player,
  published frame or carried progress. The script lists matching names from
  base `levels.pak` only, not a controlled all-PAK inventory; the reported
  wider absence is not needed for this bounded loader-blocker verdict.
- SEF/SDB and authored outward/return scripts are not scene assets. The
  separate P385 evaluator session identifies `L1_1.P385_Snake_Summoner`
  at `(37,46)` and offers 2125/2126 without an installed scene or earned
  Guardian state. It does not show reachable placement, an executed reply,
  a return, progress continuity or the required same-Take recovery.
  No criterion reached Tk acceptance. C329's earned Guardian route remains
  the prior PORT_ONLY result; no native/captured admission, quest or C045/C253
  promotion. Do not substitute the parent map or treat a fabricated fixture
  as the destination. No reviewer runtime/test/build run; optimization unmeasured.

## Successor — RE-C331 r1/G4/N4: playable arrival in l10_5

Use the existing l10_1 Commander Journey and its real reward, not a manual
start at the new destination. The `tg_exit_L10_5.scr` edge and
`L10_5_e_L10_1` entry `(90,126)`, direction 0, were emitted in C161; C250
records the current walk listing as unsupported while adjacent l10_2 is
executable. The exact `l10_5.lvl` is present in the retained 175-level corpus,
which recorded one baked layer per level. Those are positive input leads,
not proof of a live mask, safe footprint or graphical arrival. Bind those
same current inputs up front, then make this one authored edge usable in the
ordinary panel and continue walking on the real destination map with the
Commander progress intact. This delivers a new explorable scene; it does not
replay the l10_2 Take/return proof or assume a reverse edge or an NPC offer.

Default: retain `Iteration: 2209`, its start/report and all STATE history.
Record C330 CLOSED BLOCKED with the exact base-loader failure, P385 preflight
only, and no product change. Sole NEXT: **RE-C331 r1/G4/N4 — next 2210,
review by 2213: bind the l10_5 edge, scene and entry; integrate ordinary Take
and verify walkable arrival with earned Commander progress (PORT_ONLY).**
Verify specialist execution and `reviews/transitions/RE-C330-to-RE-C331.json`,
align STATE and activate; then dispatch and acknowledge one verified C330
reporter using `reviews/archive/RE-C330/reporter-inputs.json` and fresh
parent-clock `recorded_utc` before begin 2210. No user prerequisite.
STOP/mode/owner/roles and LOOP unchanged.
