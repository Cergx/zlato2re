<!-- re-plan {"cycle_id":"RE-C263","revision":1,"status":"active","type":"current-scene actor selection and interaction","global_milestone":"G2","baseline_iteration":2072,"review_baseline":2072,"N":4,"latest_review":"reviews/review-RE-C262-r2-close.md"} -->

# RE-C263 — Current-scene actor selection and interaction

## Coherent outcome and accounting

NEW playable behavior: select a named packaged actor from a visible current-scene
control and approach/open that EXACT actor on the existing journey session/Player,
without copying a technical person ID into an Entry or guessing the first row.
Selection ends in movement/dialogue/current offered reply, not a read-only list.

Baseline/review_baseline2072; first2073; N4 maximum, not quota. Review by2076
before2077; hard max10 unique substantive starts, including failed/interrupted.
C262 CLOSED PARTIAL finalr2, TWO COMPLETED2071–2072 starts, late2071 disclosed;
criterion1 parent camera/dialogue captures are Store-only and XY baseline is late.
Freeze missing C262 proof, not a new keyboard-isolation/finalizer cycle.
C217/C254/C258/C259/C261 and all earlier partial verdicts remain unpromoted.

## Required producers and reuse

- `PlacedTerminalSession.speaker_rows()` supplies structured current-level
  display_name/person_id/position/dialogue_member rows used by print_speakers.
  Inspect concrete producer and duplicate/unsupported behavior before binding.
  Reuse it directly; do not parse translated display text or build a second index.
- `journey_list_speakers` currently displays text; `journey_speaker` currently
  reads speaker_var, checks emitted membership, otherwise guesses first row,
  then calls walk_go and walk_open. Replace that manual-selection path with
  a current structured selection; remove obsolete Entry/fallback/callers.
- `walk_plan` rejects absent/duplicate person IDs; `walk_go` may stop early.
  `walk_nearest`/`walk_open` supplies actual arrival/open authority: verify exact
  selected identity before opening; never open a different nearest actor after
  a stopped route. Do not add a second planner or assume printed Arrived proves it.
- `prepare_journey_panel`, current journey atomic snapshot/presentation patterns
  and List/Go/Restart/Load/exit callbacks supply the consumer lifecycle. Prepare
  current rows/presentation before publishing; source failure is not an empty list.
- `tests/test_tk_journey_panel.py` already earns farewell progress, reaches priest
  and guardian and continues real replies. Adapt the actual visible selection
  surface, not a new test-only dispatch hook. Existing control/input/foreground
  gates and `_primary_key_event_allowed` remain authoritative.
- Current canonical acquisition:
  runs/c255-acq-20261116T165415Z-9640-67800/save-shots/.
  Legacy stays read-only/non-native; this UI uses existing supported producers,
  no archaeology sweep or new content/actor simulation is required.

## Dependent work and checkpoints

1. Bind the concrete current speaker-row producer to a fitted noneditable actor
   selector. Show human label plus enough identity/position to distinguish rows.
   Bind row identity, not label substring/order/old ordinal. Explicitly show no
   supported actor/duplicate-ID limits; no implicit first-row selection/action.
2. User-selected current row drives the same journey's existing approach and
   exact-speaker opening. Current scene/identity validation precedes action.
   Travel, successful Load and Restart retire old selections and publish current
   rows; failed preparation preserves model/photo/choices/selection. Open-page
   interaction refuses without changing the active dialogue. Retain current keys,
   map, carried Inventory/Journal and finite checkpoint behavior.
3. In the ordinary fitted journey, use actual selectable widget interaction to
   choose priest from current L1_2 rows, approach/open its page5224 and execute
   its current offered reply; then selected onward travel, current L1_1 guardian
   selection/open/reply2238 -> CryindgGuard_povtor3.0. No test-written Entry IDs.
   Compare owner/scalars/ordered requests/installed diary/rows before/after,
   permitting only the actual offered effect. Inspect visible label/selection/
   status/reply pixels and unchanged parent state at actual selection boundaries.
4. Retain a stale prior-level selection attempt and open-page refusal with exact
   state/presentation preservation, one reached row/route preparation fault with
   exact pre-raise callable restoration and immediate identical UI retry, then
   Restart empty3354,643/current Kotar selection/fresh offered play. No full
   cross-product matrix, generic verifier, broad suite or old-cycle proof repair.

## Observable intended-consumer acceptance

1. Visible current-scene actor selection, not a typed technical ID/default row,
   causes existing SAME walker to approach and open the exact selected supported
   actor, with current display/identity/status and actual offered reply. Show
   priest then guardian after travel; selection isn't a read-only decoration.
2. Selection rebases on travel/Load/Restart; stale/ambiguous/absent/open-page
   attempts cannot open a different actor or mutate progress/presentation.
   Current offered continuation works with exact earned progress preservation
   except declared guardian effect; Inventory/Journal and keyboard/map remain.
3. Reached preparation fault restores exact callable before raise and preserves
   session/walker/photo/choices/current selection; immediate same-selection UI
   retry succeeds once. Restart uses current fresh rows/new walker, no stale
   guardian/owner/diary, and fresh selected Kotar offered continuation is usable.
   Retain actual surface pixels and finite before/after observations.

## Application, review and boundaries

Prepared only: parent verifies specialist bridge, verify-transition, factual
STATE correction/NEXT alignment, activate, then ONE verified C262 reporter before
first C263 begin. Receipt: reviews/transitions/RE-C262-r2-to-RE-C263.receipt.json.
No substantive start while review/transition/reporting pending.

Early review only achieved outcome/material invalidation/necessary protected
file change/repeated equivalent failure without useful alternative/safety;
otherwise by2076 before2077. Local producer/binding/harness fixes are in-plan.
PORT_ONLY actor-selection usability, not native pointer/hit-test, actor AI,
collision/occupancy/navigation/animation or whole-world parity. No new level,
quest chain, equipment/combat/trade, checkpoint schema, renderer heuristic,
camera/marker transform, pathfinder, continuous mover or input controller.
No renamed C262/C259/C258/C261 finalizer or promotion.

STOP/owner/foreground/operator-away checks BEFORE EACH desktop/input/focus/
capture effect; abort on operator activity. Background checks skip before effects.
Writes only resolved project_root; authoritative/legacy immutable; executable
runtime only runtime/disposable/work. No new copy/primary/driver/loop/framework.
LOOP/STOP/mode/owner/roles unchanged; only operator clears STOP.
No user prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.
Full suite not requested; optimization UNMEASURED; project_complete:false.
