<!-- re-plan {"cycle_id":"RE-C602","revision":3,"status":"active","type":"offline PORT_ONLY RL_5 Training spellbook entry selection","global_milestone":"G4","baseline_iteration":2753,"review_baseline":2758,"N":5,"decision":"revise_approach","review_budget":5,"preserved_iterations":[2754,2755,2756,2757,2758],"latest_review":"reviews/review-RE-C602-r2.md","cycle_hard_max":10,"next_iteration":2759,"review_by_iteration":2763,"review_by_exclusive":true,"review_due_after_iteration":2762,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C602 r3/G4 — Choose a spellbook entry and cast it as itself

[Interval review](reviews/review-RE-C602-r2.md) · [Archived r2 plan](reviews/archive/RE-C602/task-plan-r2.md) · [Archived reports](reviews/archive/RE-C602/iteration-reports-r2.md)

**Decision: `revise_approach`.** r2's observations are accepted: entry 1
executes its own projection, entry 2 is an explicit unaffordable refusal with
unchanged state, and the busy cast on the admitted entry at callback entry
changes nothing while the NPC turn equals a quiet branch. But only one of
three entries was ever cast, and the Demo Cast button always consumes the
*next* entry, so an unaffordable entry blocks every later one and no selector
exists. The remaining work changes from "walk the chain in order" to
"choose an entry and cast it": a real player action, in the same withdrawn
viewer and the same cycle.

**What is established.**
[2756](evidence/rl5-per-entry-cast-chain-20261220.json): ordered entries
`[dark_boiling_blood, dark_control_last, elem_brick_wall]`, no selector rows,
entry 1 executed per projection (13 EP/20 AP, LIFE 80->60, index 0->1, mirror,
line), entry 2 refused `unaffordable` (53 EP/30 AP) unchanged, entry 3
unreachable though executable (5 EP/10 AP).
[2757](evidence/rl5-entry-cast-isolation-20261220.json): idle ticks inert; the
executed cast changes only pools/LIFE/mirror/index; the busy sample unchanged;
the NPC turn equals the quiet run - but its busy attempt ran at index 1 (the
refused entry), corrected by
[2758](evidence/rl5-admitted-entry-busy-isolation-20261220.json): at index 0
with the projection admitted, the callback-entry refusal keeps the choice and
the full sample is equal, the NPC turn completes (5 events, round 2 hero) and
matches quiet; a later tick can repaint the stage over the refusal (1280
observed, 1440 not). All value-level hidden-Tk, PORT_ONLY.

## One consumer route

Use the [withdrawn production viewer](tests/test_skirmish_viewer_path.py#L606-L622)
with `--play rl_5 --training-mode full` at **1280×720 and 1440×1040**. Keep
separate traces by run, size, save and selected entry under `runs/`.

1. **Selector as a player control.** The cast control gets a registered
   selector widget (listbox or combobox) listing the loaded save's known
   entries by their cast names, with the pending entry marked. Selecting a row
   changes which entry the next Cast uses. It is driven in the test through
   its own registered event (`selection_set` plus the bound virtual event, or
   `set` plus the combobox event), never by writing internal state directly.
   A refused cast does not move the selection; a fresh Training session starts
   at the first entry.
2. **Each entry as itself.** In a fresh session, cast the selected entry and
   compare with [`spell_cast_projection`](replay/scenario_demo.py#L66-L94)
   computed from the frozen inputs for **that** entry. Entry 1 executes as
   before. Entry 2 remains an explicit `unaffordable` refusal with unchanged
   pools, LIFE, mirror, index, `rng`, `arm_rng` and the selection still on
   entry 2. Entry 3, selected directly, executes exactly its projection
   (5 EP/10 AP from the initial pools): pools, LIFE, alive, mirror, exactly one
   index advance and an installed line naming it. A refusal is a boundary,
   never a passed cast.
3. **Busy refusal per selected entry.** During an NPC turn, select an entry
   whose projection is admitted (entry 3) and attempt Cast: the refusal keeps
   that selection and changes no sampled field, and the NPC turn still
   completes normally (5 ordered events, not cancelled, hero round 2) equal to
   a quiet branch.
4. **Executed selected cast isolation.** Idle ticks change nothing; the
   executed selected cast changes only pools, LIFE, mirror and index, with
   owner, round, positions, cell, pending, alive, `rng` and `arm_rng` equal.
   There is no valid no-cast control (a run without the cast diverges in
   AP/turn structure); record that limit instead of forcing one.
5. **Update the existing test honestly.** `test_training_per_entry_cast_chain`
   currently asserts `run['selector'] == []`; it must assert the actual
   selector values equal the ordered entry names and attempt every entry by
   selecting it. This is new behavior, not a weakened check.

## Verification and limits

Keep failures, skips, callback errors and actual observations. For a
demonstrated product or harness defect, retain a failing consumer case, fix
the cause and show it green at both sizes with focused viewer, skirmish UI,
cast and Training movement checks as affected. A fixture or model test cannot
replace the registered controls and their settled results.

No seeding, forced turns, invented targets, pool edits to make entry 2
affordable, changes to spell rules, costs or RNG. The projection shares
`resolve_entry_cast` with the product and draw 0 is deterministic: this is not
a native draw, general spellbook support or save persistence. Entry 2 stays an
explicit refusal unless its own projection admits it. Value-level sampling, no
pixel capture. Keep C8 parked without a sourced Client idle draw. No Journey,
inventory, wear or unrelated feedback expansion.

Withdraw root and children before updates. No game, DXWnd, runtime changes,
visible windows, focus, dialogs, audio, desktop probes, input or capture,
gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.

## Accounting

Cycle baseline **2753** preserved. Keep all five completed reports
**2754-2758** (2755 recorded late once; none failed, interrupted or
unfinished). Review baseline **2758**, **N=min(5, 10−5)=5**. First possible
start **2759**; review early on acceptance, material invalidation, necessary
protected change or repeated equivalent failures without a useful
alternative, otherwise at the interval boundary after five starts. Five
starts remain in the cycle's hard maximum of 10. Count failed and
interrupted starts. These are dependencies, not a quota. Repair local
problems and pivot within scope. Stop immediately for safety, STOP or pause.

Record `begin` before substantive work, retain evidence, clean up, update
STATE/NEXT, finish and commit locally.
