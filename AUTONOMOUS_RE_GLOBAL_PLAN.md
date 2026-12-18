# Autonomous RE global plan — 2026-12-18 · Iteration 2703

**RE-C596 r3/G6 — frame geometry, timing and overlap decisions.**
[Interval review](reviews/review-RE-C596-r2.md): nine starts retained,
partial consumer result. Overlap colours do not identify a winner.
Door masks do not establish which picture is drawn. NPC PAD coordinates
are not a demonstrated draw anchor. No gameplay, new composite or Viewer
save switch. Keep the existing hero and [r1 limits](reviews/review-RE-C596-r1.md).

## Current strategy

Finish the actual **N20** comparison: two persons.pak families against
their own animation grids and the port's ordinary vs pixel-space paths.
Iteration 2702 sampled wear layers, not two people. Do not infer native
placement from a palette or a procedural ellipse. No measured optimization
case. N12 requires the N01 reader; N15 needs N03 order and ties, N04 body
position and N08 registration. N16b follows N15; N17 remains blocked on
N15 and N16a. Negative predecessors never admit downstream work.

[Night queue](docs/NIGHT_QUEUE_2026-12-18.md), baseline 2694, review baseline
2703, N=1, review at 2704, hard maximum ten starts. Same offline window
04:58:01 to 13:58:01 UTC on 2026-12-18, ending sooner on STOP or exhaustion. No clock
reset across reviews or transitions. Zero game sessions and launches; no
live, desktop, external, legacy or off-queue work; no push.

## System and blocker ledger — all milestones PARTIAL

| ID | Supported scope | Remaining boundary |
| --- | --- | --- |
| G1 Dialogue and effects | Bounded Kotar and Commander closes, re-entry and reward conservation in the port | General authored effects, owner and Journal continuity across play |
| G2 Start, movement and interaction | Finite calculated movement, actor approaches and dialogue; native observations are separate | Integrated fresh start, occupancy, actor interaction and native comparison |
| G3 Inventory, equipment and trade | Journey ownership/detail, bounded transactions, saved worn records and candidate wear directory lookup | Full equip/use/transfer and persistence; worn set → active wear profile unproved |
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
