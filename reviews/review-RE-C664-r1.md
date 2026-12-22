# RE-C664 r1 review — superseded-before-iteration, revise_approach to r2

Zero starts consumed (REPORTS empty under header revision 1, baseline/review_baseline 2980, N=6;
`reviews/archive/RE-C664/iteration-reports-before-revision.md` byte-identical). The r1 asset36
census plan never began.

## Verdict

**REVISE_APPROACH r1 -> r2 in-cycle** (same cycle ID RE-C664, baseline 2980 preserved,
review_baseline 2980, N=6, hard max 10 intact, 0 preserved starts). Not an empty close plus
successor: the corrective pass serves the same G2 outcome (ordinary pedestrian exit walk
actually executable end-to-end), no start is consumed so there is no budget to escape, and a
close would only add reporter/activation churn; zero-start in-cycle precedent C017/C043.
The asset36 census is an explicit r2 non-goal, owed as the successor outcome after the
mechanism lands — deferred, not dropped.

## Evidence check (strategist, against code + parent repro)

- Planning impurity confirmed in code: `replay/placed_terminal.py:5370-5382` calls
  `_doors.set_state(_feet_door, 1)` on `walker.scene.door_layer` inside `walk_exit_plan`
  for door_durazky/door_market/door_kuzna, before entry computation; the only other
  `set_state` sites are checkpoint-restore (5879) and explicit door toggle (5931).
  `tests/test_farewell_walk_checkpoint.py:frozen()` carries no door keys, so the existing
  purity assertions in `tests/test_exit_goal.py` cannot see it; `_walker_doors_field()`
  (5860) then leaks `{"doors":{door:1}}` into checkpoint payloads after planning alone.
  Parent repro (`runs/re-2981/repro_walk.py`, in-process) matches: door 0->1 after mere
  planning and after forced refusal.
- Admissibility split confirmed: plan geometry exists for all eight fixed routes, but
  `WALK_EDGE_DESTINATIONS` (placed_terminal.py:103-) lacks the five exact tuples
  (l25_2/tg_exit_L25_1->l25_1 asset23; l25_1/tg_exit_L25_2->l25_2 asset1;
  l1_2/tg_exit_L1_2_8 asset42; l1_2/tg_exit_L1_2_4 asset39; l1_2/tg_exit_L1_2_5 asset49),
  and `walk_exit_go` (5564) plans and walks before `walk_travel` (6066) refuses at the
  `walk_target_supported` gate — walk-then-refuse. The three supported routes
  (asset11/57/51) pass only via `WALK_DESTINATIONS` membership of the target level.
- Fallback exists but is entangled with the mutation: when feet entry is empty the code
  falls through to `_exit_approach_candidates` (5375-5420) *after* the door was already
  opened, so an approach plan computed that way silently depends on the leaked open state.
- Native driver duplication confirmed by listing: runs/re-2973..2980 carry drive6..drive14
  (2973 drive6, 2974 drive7, 2975 drive8/8b, 2976 drive9, 2977 drive10, 2978 drive11/12,
  2979 drive13, 2980 drive14), each re-deriving window/pointer/sampler/camera-pan/stand
  scaffolding (e.g. drive14.py:21-54 select_window/NativePointer/snap_now/screen_of/pan_toward).
- No discriminating native route for the combat-entry player-knowledge variant is named in
  the retained drivers (they import `game_reader` for position only); that sub-check is
  therefore conditional in r2, not assumed reachable.

## Corrections to parent intent A-E

1. **A scope:** snapshot/restore must cover the whole blocked branch (feet-entry *and* the
   approach fallback below it), not only the feet computation — otherwise the fallback plan
   is computed under the leaked open door and either leaks or differs from what execution
   (closed door) would walk. Restore exact prior per-door states including `None`:
   `DoorLayer.set_state` coerces to 0/1 and would materialise an absent door; restore the
   recorded value directly. The plan must carry the door binding on *both* the feet plan
   and any fallback plan computed under the opened state; `walk_exit_go` applies it after
   the admissibility pre-check, before walking (idempotent on replan).
2. **A frozen():** do not silently widen the shared `frozen()` key set — `FROZEN_KEYS`
   assertions exist in `test_exit_goal.py` and elsewhere. Either extend `frozen()` +
   `FROZEN_KEYS` together with every consumer updated, or (preferred) assert real door
   states + `_walker_doors_field()` with a local snapshot helper in the exit tests and
   leave `frozen()` untouched.
3. **B placement:** fail-fast pre-check belongs in `walk_exit_go` only (via
   `_walk_exit_edge` target), *not* in `walk_exit_plan` — planning for an unsupported edge
   must stay available for census/geometry consumers, and purity makes it side-effect free.
   Keep the `walk_travel` gate as backstop. A tuple is admitted only if the in-process
   consumer actually handoffs (`destination_entry_point` resolvable + scene loads);
   a tuple whose destination cannot load stays out, recorded — no blind tuple addition.
4. **B/C labelling:** asset42/39/49 door opening stays PORT_ONLY (opener unseparated at
   C659/C660/C662); admitting the tuple executes the existing PORT_ONLY opened-door model,
   it does not upgrade it to native parity. No generic widening of `WALK_DESTINATIONS`.
5. **D combat variant:** pre-register the audit outcome — if no proven combat-entry route
   exists in the retained drivers, record the wait-hero-turn + re-click rule as
   NOT OBSERVED (mechanism branch implemented but unexercised), do not spend the start
   hunting for a route. Double-click-run needs a speed discriminator (displacement rate
   vs single click from the same start), not arrival alone.

## r2 shape (detail in the r2 task plan)

- 2981 (no native): purity snapshot/restore + plan door binding + execution-only apply;
  five exact tuples gated by real handoff; `walk_exit_go` fail-fast pre-check; fallback
  pins (mask-blocked approach plan, fully-blocked refusal with door purity); eight-route
  consumer acceptance (handoff or zero-movement refusal) + controls
  (`test_exit_goal`, `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint`, walk-edge tuple tests).
- 2982 (native): audit drive6-drive14, extract one reusable delivery mechanism
  (foreground/window gate, camera pan to final target, single long order, observable-state
  progress with stall bound, combat wait+re-click branch, double-click probe,
  isolation/restore preserved); player-knowledge checks PK1 Kotar-exit direct click,
  PK2 town-exit direct click, PK3 combat re-click (conditional), PK4 double-click run;
  old-vs-new A/B on one bound route (orders, time, final position, game state).
- 2983: before/after table + remaining limitations; confirmed rules into LOOP standing
  instructions and staged exact AGENTS.md wording for the parent (AGENTS.md itself is
  parent-applied later, per assignment boundary — not edited here).
- 2984/2985 only if needed: split consumer pass / one materially-changed delivery retry.
  2986 reserve. Review due on acceptance or after 2986.

Kill criteria are frozen in the r2 plan per start. Non-goals: no new exit-edge binds, no
asset36 census until the mechanism lands, no driver rewrite of historical evidence,
no unconditional admissibility widening.

## Owner artifacts and default STATE/NEXT alignment

- Iteration: 2980 (unchanged; equals review_baseline 2980 that verify-revision requires).
- Current NEXT (recommended exact text for default, STATE is default-owned):
  "Verify reviews/transitions/RE-C664-r1-to-r2.json with verify-revision (never activate),
  align STATE, apply revise + status, then begin 2981 under RE-C664 r2/G2 (corrective pass:
  planning purity + eight-route admissibility in code first; asset36 census deferred as
  non-goal). Cycle remains open, baseline/review_baseline 2980, N=6, 0/6 interval, 0/10
  cycle, first start 2981. No reporter for r1 (superseded-before-iteration)."
- No user help required; USER_ACTIONS carries the r2 entry. Unresolved blocker: none for
  the revision itself. Open r2 risks are priced in the plan (tuple destination load,
  combat-route existence, double-click discriminator).
