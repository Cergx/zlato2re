# Autonomous RE global plan — 2026-12-20 · Iteration 2726

**RE-C598 closed partial at ten starts.** [Final review](reviews/review-RE-C598-r7.md).
The RL_5 HUD opens a read-only saved inventory outside Training. Click a
record for basic fields. The view reopens after victory and defeat. Browser
replacement changed the secondary view's title and counts at both sizes.
Digest, ordinal and description are not displayed; exact selected contents
through replacement and combat remain unverified. This is not live gear.

## Current strategy

**RE-C599 r2/G2 — [Choose a speaker before walking](AUTONOMOUS_RE_TASK_PLAN.md).**
Baseline 2723, review baseline 2726, N=3, review by 2729.
[Interval review](reviews/review-RE-C599-r2.md): Kotar's map icon selects;
Go, replies, combo travel and priest dialogue work in withdrawn Tk. Protect
the active walk from a second selection. Use the exit and priest markers
and verify the earned owner, script, quest and Diary state through arrival
and close. Keep direct left-click. No RL_5 transfer or native input claim.

Prioritize connected actions in one production session. Verify actual
widget content, model effects and recovery together, not separate starts
for window counts or a final sweep. Keep C597's ordinary busy feedback and
last-AP killing shot open for combat work. Review and reporting gates apply.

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
| G2 Start, movement and interaction | Calculated Journey Kotar icon selection, approach, dialogue and explicit travel; native observations separate | Safe selection during motion, progress across map choices, integrated fresh start, occupancy and native comparison |
| G3 Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records and candidate wear directories | Saved detail continuity, equip/use/transfer and persistence; worn set → active wear profile unproved |
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, bounded combat calculations and retained native observations | Connected playable progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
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
