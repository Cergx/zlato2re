# Autonomous RE global plan - 2026-12-21 - Iteration 2777

**RE-C611 closed completed at one start (2777).** [Final review](reviews/review-RE-C611-r1.md) ·
[Closure](reviews/archive/RE-C611/closure.json).
The saved owner-item view reports the hero sheet the save would load from ONE
`hero_card(world)` read (maximum LIFE/ENERGY/AP, AC, capacity, immunities,
named bonuses, effect totals), excludes load-time-gated records from the worn
totals, marks a gated record and keeps the raw container order, with unchanged
working-copy bytes in both sizes. The review qualified: the synthetic unit
check asserts only the shared helper's return, the view's gated branch is
unobserved on the admitted fixture, and the priority path still aggregates the
raw worn set. PORT_ONLY limits stay: value-level hidden Tk, one admitted save
fixture, no native reload comparison, G3 PARTIAL.

## Current strategy

**RE-C612 r1/G3 - [the saved view's gated-record exclusion is observed end to end](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2777, review baseline 2777, N=6, first possible start 2778.
A crafted working copy under `runs/` (hero constitution lowered through
`NativeSave.set_sheet_dword`) will make a clothing record fail the load-time
gate, so the withdrawn viewer can OBSERVE the marked gated line, the exclusion
count, the gated worn totals equal to the card and different from the raw ones,
and a sheet summary equal to an independent `hero_card` call on the modified
world - with the priority totals drawn from the same gated set and the crafted
copy's bytes unchanged by viewing. The unit check will pin the helper
consequence RE-C611 promised. Read-only: no transfer or swap in this cycle.
Limits stay: PORT_ONLY, value-level hidden Tk, one admitted fixture plus one
crafted copy, no native reload comparison. Review and reporting gates apply; C8
stays parked.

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
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, and candidate wear directories | Gated-record observation on a crafted copy (planned), equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved |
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
