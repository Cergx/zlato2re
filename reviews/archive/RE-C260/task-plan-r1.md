<!-- re-plan {"cycle_id":"RE-C260","revision":1,"status":"active","type":"shared journey local step movement","global_milestone":"G2","baseline_iteration":2066,"review_baseline":2066,"N":4,"latest_review":"reviews/review-RE-C259-r2-close.md"} -->

# RE-C260 r1 — Local movement in the shared journey

## Coherent outcome and accounting

NEW product outcome: four explicit cardinal one-step controls move the SAME
live journey session's Player and coherently update its fitted scene/status.
Current panel offers auto-go/open/exits, not local step controls. The competing
parent-viewer Player must remain retired as journey authority.

Baseline/review_baseline2066; next2067, review by2070 before2071; N4 maximum,
not quota; hard max10 unique starts including failures/interruption. No C260
start yet. C259 CLOSED PARTIAL finalr2 at2065–2066/two starts, final interval1/3;
late2065 begin and every canonical body retained. C259 missing acceptance is
frozen, not relabelled as this cycle. C258 remains PARTIAL/frozen.

## Actual required inputs and reuse

- `PlacedTerminalSession.walk_step(dx,dy)` already calls current walker.step,
  rejects open pages/invalid direction/blocked moves and returns walk_status.
  Player STEP/blocked and actual packaged walk_scene provide movement inputs.
- Current `prepare_journey_panel` composes session.walk_scene/session.walker,
  fits dialogue, stages PhotoImage/choices and publishes current status.
  Reuse this authority; no second session, Player, blocker model or renderer.
- Existing farewell -> L1_2/priest -> selected L1_1/guardian route supplies
  earned progress and intended interactions; no invented item/quest/edge.
- Inspect concrete read-only legacy movement leads before adopting reuse where
  relevant; their behavior is non-native. Prefer current supported mover, not
  a legacy port rewrite or archaeology sweep.
- Native occupancy/landing predicate remains unbound. Explicit PORT_ONLY
  controls may expose the existing footprint mover without that whole subsystem.

## Dependent work and checkpoints

1. Inspect current mover/renderer/control lifecycle and choose the smallest
   explicit four-cardinal one-step interface. Derive an accepted step and a
   genuine refused step from current scene geometry; no synthetic blockers.
2. Wire controls to the CURRENT session walker. One activation = one step;
   no timer/repeat driver, automatic pathfinding, keyboard hijack or old Player
   closure. Retain fitted readable scene/status/choices and Entry behavior.
3. Stage movement/render publication coherently. A reached compose failure must
   leave model XY/state and visible photo/choices consistent, publish a named
   refusal, restore the exact callable before raise, then allow identical retry.
   Use current local patterns, not a generalized transaction framework.
4. Observe the actual fitted panel moving and refusing as below, then existing
   interaction/earned Inventory/Journal and Restart/fresh controls. Focus checks
   on changed caller and intended consumer, not the persistence route matrix.

## Observable intended-consumer acceptance

1. Actual controls move the SAME live journey Player by existing mover semantics
   on a clear current-scene step; reported XY and rendered player/frame agree.
   Observe an opposite clear step where geometry permits. Owner/scalars/requests/
   installed diary are preserved. No mutation through competing parent Player.
2. A real footprint-blocked step and an open-dialogue step produce named
   refusals without changing model/presentation. Existing offered dialogue still
   plays. Local movement and subsequent supported speaker interaction preserve
   earned carried progress; Inventory/Journal remain usable.
3. A reached rendering failure preserves prior model XY/state/photo/choices and
   allows immediate identical step retry after pre-raise callable restoration.
   Restart returns empty original3354,643/fresh16546; after closing its page,
   step controls operate the NEW live walker, not a stale captured instance.
   Retain actual fitted pixels/status at meaningful move/refusal boundaries.

These are PORT_ONLY controls over existing footprint movement, not native input,
collision/occupancy/navigation/animation parity. No physical-input proof implied
by Tk callback invocation. UI coverage must name its actual input method.

## Review, application and boundaries

Early review only achieved outcome/material invalidation/necessary protected-file
change/repeated equivalent failures without useful alternative/safety; otherwise
by2070 before2071. Local caller/harness/producer fixes remain in-plan. Never
manufacture N steps or review after each query.

Parent first verifies C259 bridge/transition, aligns factual STATE, activates,
then waits for ONE verified C259 closed-cycle reporter before substantive2067.
Receipt `reviews/transitions/RE-C259-r2-to-RE-C260.receipt.json`; archives and
reporter inputs `reviews/archive/RE-C259/`. No begin while review/report pending.

C259 ordinal absence/detail/presentation/carried-continuation proof gaps stay
frozen, not this outcome. C258 checkpoint reader/refusal gaps also frozen.
C255/C256/C257 COMPLETED, C254 PARTIAL unchanged. No historical acceptance
promotion, equipment/use/combat/commerce, new quest/edge/landing hunt, new save
profile/world schema, full-suite proof campaign or native predicate guess.
Full suite unrun; optimization UNMEASURED; project_complete:false.

Use existing STOP/owner/idle/foreground gates BEFORE EVERY desktop effect,
control/Entry edit/focus/capture; abort on operator activity. Verify settled,
unobscured target bounds at capture; background tests skip BEFORE effects.
Writes only resolved project_root; authoritative/legacy immutable; executable
runtime only disposable/work. No new game copy/primary/driver/loop/framework.
LOOP/STOP/mode/owner/roles unchanged; only operator clears STOP.
No user prerequisite; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
