<!-- re-plan {"cycle_id":"RE-C338","revision":1,"status":"active","type":"Connected Journey checkpoint switching","global_milestone":"G5","baseline_iteration":2218,"review_baseline":2218,"N":4,"latest_review":"reviews/review-RE-C337.md"} -->

# RE-C338 r1 — Switch saved cave and Commander chapters in one Journey

## Outcome and accounting

Load the two earned cave-circuit checkpoints interchangeably in the
same running Journey. The player can return to the saved walked cave
position and its earlier Commander progress, then return to the saved
post-decision Commander state without Restart, relaunch, or replaying
travel and rewards. Preserve both checkpoint formats and their original
Commander Restart origin. Baseline/review baseline 2218; N4, first 2219,
review by 2222 before any 2223 start; hard maximum 10 unique starts.
Begin durably; count failures and interruption.

## Dependent work

1. Pin and reuse the ordinary writer documents; do not regenerate their
   progression or construct a positive document in the harness:
   - C335 cave, schema21, `L21_2_e_L10_5` at `(1182,3046)`, Colonel1/P551=1:
     `runs/c255-acq-20261120T221954Z-22096-782300/c335-shots/c335-cave.journey`
     (`99b4282bf22de690aad73ea2a39ab75c76d7b4c4616ad3076a75dbe906e60a84`).
   - C337 Commander, schema22, `L10_1_e_L10_5` at `(2454,1186)`, Colonel2/P551=1:
     `runs/c255-acq-20261120T225607Z-11136-324700/c337-shots/c337-commander.journey`
     (`54fb63f8ff7415904f27e02e74df52808a64c4d912bd83b8ebba382d206577d9`).
   Both carry `532×1` and `812×1000`, and origin l10_1/RL_5 target `(210,125)`,
   start `(2400,1125)`. Read source and retained evidence first. The two held
   readers exclude the other saved receiver; a fresh launcher is not a positive
   for either new pair. Bind the live origin and exact source entry attributes
   against packaged edges, not a label, fixture flag, or level name alone.
2. Extend only these reciprocal held-reader contexts in
   `walk_load_l21_2_position` and `walk_load_cave_returned_commander_position`.
   Use existing loaders, single selected payload, resource and origin checks,
   scene/Player staging and `journey_load`/`prepare_journey_panel` publication.
   The receiver's scene is reusable only when it matches the scene being
   installed. Stage the destination markers, choices and photo before
   publishing; do not rebind the Restart scene to the departed map.
   Do not edit either schema, extend admission to arbitrary stages, normalize
   wrong entries, change the l10_2 return guard, or add a second loader/front end.
3. Start with background-safe source and model checks. Before any live Tk
   action, require the existing operator-away/idle and STOP gates before
   creating a root or child, and bind effects to the owned HWND/PID, foreground
   and focus before dispatch. Recheck before actions and every pump and abort
   on user activity; do not lift/focus/pump to satisfy a failed gate. Use
   target-window capture if available; never the C337 desktop rectangle.
   Use the existing input-gate primitives where applicable. If pre-effect
   gating cannot be established or is denied, record the explicit non-pass and
   continue only with background-safe work; a loader pass is not UI acceptance.

## Intended consumer acceptance

- In one Journey opened from the pinned schema22, ordinary Load of schema21
  installs the closed cave scene, `(1182,3046)`, cave entry, Colonel1 and
  current cave exit controls. Then ordinary Load of schema22 in the
  **same** panel/session installs the closed Commander scene, `(2454,1186)`,
  return entry, Colonel2 and the live Commander controls. P551=1, exact owner
  multiplicity, closed boundary and original Restart intent stay intact.
  No intermediate Restart, travel, handoff, or programmatic state seeding;
  do not infer a reciprocal switch from two unrelated startup runs. Both
  stored documents remain byte-identical.
- On one of the new cross-area Loads, fault a real late destination
  preparation (photo or current-marker preparation) before publication.
  The same source scene/XY/progress, installed photo, selections and both
  documents survive; retry the same Load immediately and observe destination
  publication, not just a decoder return. Keep one distinguishing wrong
  receiver entry/origin negative; it must reach the new receiver guard with
  a valid document, not be masked by a malformed payload.
- From the restored Commander, use ordinary Open and consume a source-bound
  offered nonreward reply on actual page 7649 (7650 is a l10_2-side positive
  control, not cave-side proof). Verify its actual result, no replay/reward
  duplication, and that Restart after the dialogue reaches the original
  l10_1 start rather than one of the two adopted points. No independent
  graphical-startup proof campaign or C337 compatibility replay is required.

## Limits and review

- PORT_ONLY two exact checkpoint/receiver pairs. No native/captured admission,
  new travel edge, generalized world save, debt quest, or story-ending claim.
- Review at N or early only on achieved outcome, material invalidation,
  necessary protected-file change or repeated equivalent failure without a
  useful in-plan alternative. Repair local methods within the cycle; do not split
  reciprocal switching into two cycles or reopen C335/C337's verification gaps.
- No user prerequisite; `UA-C023-ATTACH` optional/deferred,
  `UA-OMO-VERSION` fulfilled. STOP, mode, owner and routing unchanged.

Latest review: `reviews/review-RE-C337.md`. Verify specialist execution
and `reviews/transitions/RE-C337-to-RE-C338.json`, align factual STATE
and activate; await one verified C337 closed-cycle reporter before 2219.
