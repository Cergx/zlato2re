# Autonomous RE global plan — 2026-12-20 · Iteration 2720

**RE-C597 closed partial at nine starts.** [Final review](reviews/review-RE-C597-r6.md).
The RL_5 Viewer stages the last-AP shot before the NPC reply. Victory and
defeat each restore once in the tested routes and allow a fresh walk. The
held defeat now names the result on refusal. Ordinary busy text can still
replace the result; a killing shot at exactly the remaining AP is unverified.
This is PORT_ONLY training, not persistent combat or native parity.

## Current strategy

**RE-C598 r3/G3 — [Inspect a saved RL_5 item](AUTONOMOUS_RE_TASK_PLAN.md).**
Baseline 2713, seven starts retained, review baseline 2720, N=3. Close by
2723. [Interval review](reviews/review-RE-C598-r3.md): both opening paths
guard Training, the list includes backpack labels and the HUD reopens
after victory and defeat. Browser replacement changed the secondary view's
headings at one size. Finish selected detail and verify exact HUD records
through replacement and return to play at both sizes. Keep L1_3 live
ownership separate. No equip, live ammunition or save-write claim.

Default replenishes the offline playability queue from observed gaps.
Prefer the next useful interaction in the same Viewer over a disconnected
fixture. Revisit compact combat feedback when working on turn controls;
do not infer a live owner from a saved snapshot. Review and reporting
gates apply across cycles.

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
