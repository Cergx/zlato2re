<!-- re-plan {"cycle_id":"RE-C602","revision":2,"status":"active","type":"offline PORT_ONLY RL_5 Training per-entry cast chain","global_milestone":"G4","baseline_iteration":2753,"review_baseline":2755,"N":6,"decision":"extend_budget","review_budget":6,"preserved_iterations":[2754,2755],"latest_review":"reviews/review-RE-C602-r1.md","cycle_hard_max":10,"next_iteration":2756,"review_by_iteration":2761,"review_by_exclusive":true,"review_due_after_iteration":2760,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C602 r2/G4 — Every spellbook entry casts its own projection

[Interval review](reviews/review-RE-C602-r1.md) · [Archived r1 plan](reviews/archive/RE-C602/task-plan-r1.md) · [Archived reports](reviews/archive/RE-C602/iteration-reports.md)

**Decision: `extend_budget`.** r1 is accepted early: the shot result stays
readable through the NPC response and the busy label names the possible
battle end. Continue the same cycle with the remaining P0 magic item from
[the audit roadmap](docs/GLOBAL_AUDIT_2026-12-13.md): the cast chain per
spellbook entry. The Demo Cast button casts the next spellbook entry of
the loaded save through the same `spell_cast_projection`, but only one
entry has ever been executed; the second entry in the matched runs was an
unaffordable refusal. Each entry resolves a different magic entry (school,
specials), so a per-entry check can find a real defect that the first
entry's success hides.

**What is established.** [2754](evidence/rl5-shot-retained-through-npc-response-20261220.json):
the last hero shot line survives every NPC response stage as the details are
replaced (RED first). [2755](evidence/rl5-busy-label-conditional-20261220.json):
the busy label is conditional on the non-lethal and clocked lethal drives,
the held defeat result and one restore stay, and matched busy/quiet runs
keep equal final model, ordered events and counts. Both are value-level
hidden-Tk comparisons, PORT_ONLY.

## One consumer route

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L606-L622)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**.
Keep separate traces by run, size, save and entry under `runs/`.

1. **Enumerate before Training.** Record the loaded save identity, ordered
   known spellbook entries (their entry keys), stats, skills and pools, and
   freeze an independent field-by-field baseline. Read the cast control and
   any backing or displayed selector rows and the current selection; if
   there are none, record that absence explicitly instead of assuming a
   list exists.
2. **One entry per fresh session.** For each entry, in a fresh Training
   session (OFF, refresh, ON again or a separate run), invoke Cast once as
   the first cast and compare with [`spell_cast_projection`](replay/scenario_demo.py#L66-L94)
   computed from the frozen inputs for **that** entry. If executed: exactly
   the projected EP/AP debit and LIFE effect, alive invariant, battle pools
   and saved mirror equal to the result, exactly one index advance, and an
   installed result line naming the entry. If refused: record the exact
   reason and require unchanged pools, LIFE, mirror, index and RNG. A
   refusal is an explicit boundary, never a passed cast.
3. **Busy refusal per entry.** During an NPC turn, attempt each entry the
   projection admits: the refusal keeps the spellbook choice and changes no
   sampled state, and the NPC turn still completes normally.
4. **End to end.** For any executed entry, a matched no-cast run of the same
   route keeps equal final model (round, current, AP, LIFE, positions, both
   RNG states), ordered NPC events and transition counts, so the cast
   changes only its projected pools and index. Record every entry the
   projection refuses with its reason and the remaining gap.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For any
demonstrated product or harness defect, retain a failing consumer case, fix
the cause and show it green at both sizes with focused viewer, skirmish UI,
cast and Training movement checks as affected. A fixture or model test
cannot replace the registered controls and their settled results.

No seeding, forced turns, invented targets, changes to spell rules, costs or
RNG. The projection shares `resolve_entry_cast` with the product, and draw 0
is deterministic: this is not a native draw, general spellbook support or
save persistence. Keep C8 parked without a sourced Client idle draw. No
Journey, inventory, wear or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture,
gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2753** preserved. Keep both completed reports
**2754-2755** (2755 recorded late once; none failed, interrupted or
unfinished). Review baseline **2755**, **N=min(6, 10−2)=6**. First possible
start **2756**; review early on acceptance, material invalidation,
necessary protected change or repeated equivalent failures without a
useful alternative, otherwise at the interval boundary (review by 2761).
Eight starts remain in the cycle's hard maximum of 10. Count failed and
interrupted starts. These are dependencies, not a quota. Repair local
problems and pivot within scope. Stop immediately for safety, STOP or pause.

Record `begin` before substantive work (2755's late start is the repeated
process defect, not a product one), retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
