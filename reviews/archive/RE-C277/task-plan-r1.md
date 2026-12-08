<!-- re-plan {"cycle_id":"RE-C277","revision":1,"status":"active","type":"incremental selected-actor approach and offered dialogue","global_milestone":"G2","baseline_iteration":2099,"review_baseline":2099,"N":4,"latest_review":"reviews/review-RE-C276-r2-close.md"} -->

# RE-C277 — Cancellable selected-actor approach into dialogue

## Outcome and accounting

Make an ordinary actor-marker click or selected-actor Go visibly approach the
actual selected current-scene actor in bounded callbacks on the same journey
Player, then open its actual offered dialogue only after validated arrival.
Stop, retarget and refusal must not accidentally open the old actor. PORT_ONLY.
This adds a distinct playable interaction: current `journey_go_actor_choice`
executes `walk_go` synchronously then immediately calls `walk_open`.

Baseline/review_baseline2099; next2100, review by2103 before2104; N4 is a
maximum, hard cycle ceiling10 unique starts. C276 CLOSED PARTIAL with both
COMPLETED2098–2099 starts preserved. Activation and one verified C276 reporter
must precede C277 work; no retrospective promotion of C275 or C276.

## Required producers and implementation

Inspect the existing selected-actor `walk_go` planning, nearest/identity and
`walk_open` consumer, and the existing journey motion callback. Reuse the same
supported planner, footprint, Player, current-scene actor row and Tk-owned
callback; preserve exact actor/position identity and current dialogue semantics.
Do not invent a goal, proximity rule, native admission or alternate navigation.
If a selected actor has no supported route, refuse without auto-opening.

The shared ground scheduler currently publishes MOVING/goal before a fallible
initial prepare and before callback ownership; it binds level/Player, not actual
scene identity. Repair these concrete prerequisites before sharing it: no
published MOVING route without its owned callback, bind actual scene and Player,
and handle staging/presentation failure coherently without silently accepting
partial marker/selector publication. No generic framework or half-plan save.
Use local repairs and retain honest errors if recovery itself fails.

## Consumer acceptance

1. An actual marker or Go selection for a supported actor starts a multi-step
   approach, returns control, exposes two intermediate actual positions/frames
   on the same Player, and validates current actor identity and nearest position
   at arrival before opening that actor's actual offered dialogue. Retain real
   planned steps and source/endpoint/event/scene/Player identities; no fake
   arrival, teleport, direct state assignment or assumed actor radius.
2. During approach, ordinary Stop cancels at the last presented position, leaves
   no later movement or dialogue after the retired callback is due. Separately
   retarget to a supported current actor or valid ground target while still
   moving; old token cannot subsequently open its actor. Invalid/stale/ambiguous
   input preserves the active route or refuses per explicit current semantics.
3. In one held ordinary panel, earn and retain Kotar state, approach another
   supported actor, consume a genuinely offered reply, retain supported
   transitions/readouts and perform Restart/fresh offered play. Do not claim
   actor access on a disconnected route; record bounded refusal and pivot to
   an actually supported placed actor.
4. Observe one real fallible source/presentation boundary and retry from the
   unchanged or last presented receiver with the exact callable restored before
   raise. Observe initial scheduling/preparation failure and actual scene change
   where reachable; no MOVING-without-callback, phantom dialogue, stale token or
   partial marker/selector publication. Preserve earned owner/requests/diary,
   scene/Player/XY, view/photo/choice-frame, marker collection, selectors,
   token and callback at applicable immediate boundaries. If safe rollback
   cannot be supported, refuse and report the limitation rather than suppress it.

Local query/harness corrections and producer dependencies may proceed within
this target without per-obstacle review. Changed scenario and affected narrow
checks only; no full suite or exhaustive fault matrix. Tick/paint optimization
UNMEASURED unless measured against a fixed baseline.

## Boundaries and gates

No native navigation/occupancy/landing/admission/timing/animation/physical input
parity, source-exit approach, new combat/equipment/commerce or checkpoint profile.
Per-effect away/idle/foreground gates; background skips before desktop effects.
All writes resolved project_root; inputs immutable; runtime only disposable/work.
Review at N, achieved outcome, material invalidation, necessary protected change,
or repeated equivalent failures without useful in-plan pivot. STOP/mode/owner/
roles unchanged; only operator clears STOP. No user prerequisite; UA-C023-ATTACH
optional/deferred, UA-OMO-VERSION fulfilled. project_complete:false.
