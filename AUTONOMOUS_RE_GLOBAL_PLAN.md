# Autonomous RE global plan - 2026-12-21 - Iteration 2773

**RE-C607 closed partial at five starts.** [Final review](reviews/review-RE-C607-r4.md) ·
[Closure](reviews/archive/RE-C607/closure.json).
The live cast ledger now ages on the Training round clock in the consumer:
round 2 keeps the repacked record, round 3 removes it after an executed
retreat, a second admitted cast gives two live records with distinct ages and
combined totals equal to the direct clocked call, and the fatal round-5
response is asserted (round stays 4, LIFE 0, Training off, the held 'hero down'
label, snapshot gone, mirror restored). The older record's removal while the
newer repacks stays unobserved: the hero cannot survive the extra round at
LIFE 15.

## Current strategy

**RE-C608 r2/G3 - [the saved owner-item transfer persists, refuses safely and round-trips in order](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2771, review baseline 2773, N=3, first possible start 2774.
The saved owner-item view now offers one measured transfer between the worn and
backpack groups on a working copy under `runs/`: the rebuilt save is reread and
validated before the atomic replace, a fresh process sees the same split, and
the round trip through the rebuilt view restores the original records (r1,
starts 2772-2773, accepted by [review r1](reviews/review-RE-C608-r1.md)). r2
asserts the refusal path - a rejected record or a stale selection leaves the
file bytes and the open view unchanged with the named reason - and the exact
per-group order after the round trip. Prior limits stay: PORT_ONLY, value-level
hidden Tk, one admitted save fixture, no native reload comparison. Review and
reporting gates apply; C8 stays parked.

[One session](runs/night-autonomy-20261220/session.json), 2026-12-20
00:24:17Z–09:24:17Z, never extended. No game, DXWnd, visible windows,
desktop input/capture, legacy access or push. No game data, PNGs, dumps
or saves in commits. The [18 December queue](docs/NIGHT_QUEUE_2026-12-18.md)
ended under R10 with zero game sessions. Its [unmet wear dependencies](reviews/archive/RE-C597/task-plan-r1.md)
remain parked, not prerequisites for this consumer.

## System and blocker ledger — all milestones PARTIAL

| ID | Supported scope | Remaining boundary |
| --- | --- | --- |
| G1 Dialogue and effects | Bounded Kotar and Commander closes, re-entry and reward conservation in the port | General authored effects, owner and Journal continuity across play |
| G2 Start, movement and interaction | Calculated Journey speaker selection, moving refusal, approach, Kotar dialogue and travel to the priest | Uninterrupted walk and earned state across choices, integrated fresh start, occupancy and native comparison |
| G3 Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records and candidate wear directories | Saved detail continuity, equip/use/transfer and persistence; worn set → active wear profile unproved |
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, stepped RL_5 Training handover, shot feedback through the NPC response, conditional busy label, known self-cast debit, forecast movement endpoint and net cost, single-order completion, matched busy/quiet continuation, structural Training rollback, live status-record reader join with observed expiry and two live records, single-call combined worn+status aggregation with hand-pinned multi-record aging, bounded calculations and separate native observations, save-clock combined aggregation | An older live record removed while a newer one repacks, product-level clock-gated rows, connected progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
| G5 Save and load | Finite PORT_ONLY checkpoints, held refusal/retry and fresh readers for specific states | General world, actor, owner, script, quest and date restoration without loss or duplicate effects |
| G6 Presentation and fidelity | Resource-backed movement frames, resolved participant bodies and diagnostic markers; bounded UI and audio | Wear draw order, anchor and save changes in the final frame; participant ordering, occlusion and native comparison |

## Whole-project completion criteria

`project_complete:false`. Deliver a reproducibly runnable build from packaged
fresh start to ending. Movement, input, interaction, dialogue, inventory,
equipment, travel, combat, loot, trade, quests and save/load must work together.
Verify camera, rendering, UI and sound on those routes. Require a proven native
contract, port and observing regressions with reproducible comparisons, protected
inputs and owned cleanup. Distinguish calculated behavior, captured/admitted
cases, PORT_ONLY behavior and unknowns. A viewer, parser or fixture alone is not
a finished slice.

STATE owns facts and the sole NEXT; `AUTONOMOUS_RE_TASK_PLAN.md` owns cycle
scope. See `AUTONOMOUS_RE_LOOP.md` and the cycle workflow for gates. Consult
[history](docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md) selectively. The detailed
pre-compaction ledger, limits and corrections remain verbatim in
[the C594 archive](reviews/archive/RE-C594/global-plan.md).
