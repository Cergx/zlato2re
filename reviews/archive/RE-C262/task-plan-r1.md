<!-- re-plan {"cycle_id":"RE-C262","revision":1,"status":"active","type":"keyboard playable shared journey","global_milestone":"G2","baseline_iteration":2070,"review_baseline":2070,"N":4,"latest_review":"reviews/review-RE-C261-r2-close.md"} -->

# RE-C262 — Keyboard-playable shared journey

## Coherent outcome and accounting

NEW input behavior: operate the existing fitted journey's movement, local map,
nearest-speaker opening and current offered dialogue from its own keyboard
focus, on the SAME session/Player and carried progress. Not C261 proof repair.

Baseline/review_baseline2070; first2071; N4 maximum, not quota.
Review by2074 before2075; hard max10 unique starts, including failed/interrupted.
Zero starts at preparation. C261 CLOSED PARTIAL finalr2/two starts2069–2070:
visible map/steps/play/recovery supported PORT_ONLY, criterion3 retained numeric
widget/client/work-area bounds incomplete. Freeze that gap and canonical bytes.
C217/C254/C258/C259 and other prior verdicts are not promoted or finalized.

## Required producers and reuse

- `replay/input_play.py`: KEYMAP arrows; `_primary_key_event_allowed` supplies
  unmodified/noneditable/same-toplevel policy, parameterized by actual journey
  window rather than root. Existing held-key/release/focus patterns are leads.
- `journey_step`, `journey_local_map`, `journey_open_or_choose`, and current
  `prepare_journey_panel` offered-choice authority supply actual action paths.
  Rendered selectable rows bind reply digits; never stale/static page keys.
- Existing journey only intercepts d/v; root `bind_all('<Key>', on_key)` still
  handles other input. Separate the actual journey target from parent dispatch;
  no second Player/session, copied geometry, synthetic held root or test hook.
- `tests/test_tk_journey_panel.py` has same-session earned/priest/guardian/
  Restart consumers. `automation.input_gate`, `automation.control_state` and
  `tools/viewer_input_consumer.py` supply retained real-input/gate patterns.
  Inspect their concrete policy before reuse; they do not prove this new target.
- Source baseline83d440922; current map acquisition:
  runs/c255-acq-20261116T154501Z-13148-603300/save-shots/.
  Legacy reference remains read-only/non-native; no archaeology sweep needed.

## Dependent work and checkpoints

1. Bind journey-local arrows to cardinal Step, M to Local map, Return to
   opening nearest speaker when no page, and digits1–9 to current displayed
   selectable reply ordinals. Reuse existing action authority and callbacks,
   including their refusal/atomic presentation paths. No native key-map claim.
2. Admit only unmodified keys from the journey's noneditable focus; ignore
   lock-state bits consistently with current policy. Entry editing/modified/
   other-window events must not dispatch journey or parent actions. Prevent
   root bind_all double delivery. One action per completed press/release;
   held repeats cannot walk multiple cells or consume successive reply pages.
   Reset held state safely on focus loss/destruction; no stuck input after return.
3. Exercise actual OS-delivered keys in the ordinary fitted journey under the
   existing safety envelope. Use visible map output to choose clear/blocked
   arrows, M for refresh and Return/current digit for actual speaker/reply.
   Retain pixel/status/XY observations and carried owner/quest/diary equality.
   Verify editable focus and parent isolation, not direct callback-only calls.
4. Keep reached presentation-failure restoration/immediate same-key retry,
   open-page step refusal, Inventory/Journal, Restart/new-walker keyboard Step
   and fresh offered continuation. Adapt meaningful existing consumer checks
   locally; deterministic focus/held-key edges may have narrow tests.

## Observable intended-consumer acceptance

1. Real admitted journey arrow key changes SAME walker exactly one Player.STEP
   in the map-shown clear cardinal direction, updates scene/status and M map
   center. A shown blocked arrow and open-page arrow refuse unchanged
   model/photo/choices. No parent Player/camera/dialogue mutation or double step.
2. Real Return opens supported nearest speaker, current visible digit consumes
   its actually offered row once; repeated keydown cannot skip another page.
   Map inspection then offered continuation works with earned owner/scalars/
   requests/installed diary/rows preserved; Inventory/Journal remain usable.
   Noneditable versus Entry focus and modified keys demonstrably distinguish
   admission; editing fields leaves progression and parent unchanged.
3. Reached existing preparation fault restores exact callable before raise,
   preserves model/photo/choices and permits immediate identical released/
   repressed key retry. Restart empties at3354,643; keys target NEW walker/map
   and fresh offered play. Real key evidence, not `.invoke()`, `on_key()` or
   `event_generate` alone. No full legacy proof matrix or old finalizer.

## Review, application and boundaries

Prepare only until parent verifies bridge, verify-transition, factual STATE
alignment and activate; ONE verified C261 reporter after activation and before
C262 substantive work. Receipt:
reviews/transitions/RE-C261-r2-to-RE-C262.receipt.json.

Early review only achieved outcome/material invalidation/necessary protected
file change/repeated equivalent failure without useful alternative/safety;
otherwise by2074 before2075. Local binding/focus/harness fixes remain in-plan.
No new authorization gate, proof campaign, full suite or measured speedup claim.

PORT_ONLY keyboard usability, not native input/scan-code/layout/collision/
occupancy/navigation/animation parity. No new area/quest/equipment/commerce/
combat/checkpoint schema, renderer heuristic, pathfinder or continuous mover.
STOP/owner/foreground/operator-away gates BEFORE EACH desktop/input/focus/
capture effect; abort on operator activity. Reuse accountable injected-input
handling; never disable activity checks to accommodate the probe's own keys.
Background checks skip before desktop effects. Writes only resolved project_root;
authoritative/legacy immutable; executable runtime only disposable/work.
No new game copy/primary/driver/loop/framework. LOOP/STOP/mode/owner/roles
unchanged; only operator clears STOP. No user prerequisite; UA-C023-ATTACH
optional/deferred, UA-OMO-VERSION fulfilled. UNMEASURED; project_complete:false.
