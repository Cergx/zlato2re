# Autonomous RE global plan — 2026-12-20 · Iteration 2739

**RE-C599 closed partial at ten starts.** [Final review](reviews/review-RE-C599.md).
Right-click selects a Journey speaker without moving. Go reaches Kotar;
the player can earn the bracelet, travel to L1_2 and reach the priest.
Another selection during motion is refused. A second Go replaced the sampled
walk. The original walk after refusal, exactly-once execution and full
reward and Diary continuity across travel remain unverified together.

## Current strategy

**RE-C600 r3/G4 — [RL_5 Training turn feedback](AUTONOMOUS_RE_TASK_PLAN.md).**
Baseline 2733; [r1](reviews/review-RE-C600-r1.md) and [r2](reviews/review-RE-C600-r2.md)
cover six starts through 2739. Review baseline 2739, N=4. Review after
2743 at the latest, before 2744. The shot result survives refusal and the
hero can move in round 3 after an AP-exhausting retreat. Verify a surviving
return after explicit End turn with AP left. Show when to wait and execute
the displayed next order. Check actual frame installations and both responses
for Attack with preview on and body clicks with preview off at both sizes
in the withdrawn viewer. This is PORT_ONLY.

Keep the accepted action, refusal, recovery and uninterrupted comparison
together. Do not spend a start per control. Leave last-AP killing shots
unclaimed and C8 parked without a sourced draw. Review and reporting gates apply.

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
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, stepped RL_5 Training handover, bounded combat calculations and separate native observations | Turn feedback through refusal, connected progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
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
