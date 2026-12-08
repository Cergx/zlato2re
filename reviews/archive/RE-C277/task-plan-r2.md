<!-- re-plan {"cycle_id":"RE-C277","revision":2,"status":"active","type":"incremental selected-actor approach and offered dialogue","global_milestone":"G2","baseline_iteration":2099,"review_baseline":2100,"N":3,"latest_review":"reviews/review-RE-C277-r1.md"} -->

# RE-C277 r2 — Cancellable selected-actor approach into dialogue

## Outcome and accounting

Make an ordinary actor-marker click or selected-actor Go visibly approach the
actual selected current-scene actor in bounded callbacks on the same journey
Player, then open its actual offered dialogue only after validated arrival.
Stop, retarget and refusal must not accidentally open the old actor. PORT_ONLY.
Iteration2100 introduced this playable interaction, replacing synchronous
`walk_go` followed immediately by `walk_open`.

Baseline2099; completed2100 preserved, cycle1/10. Review baseline2100;
next2101, review by2103 before2104; N3 is a maximum, hard cycle ceiling10.
C276 remains CLOSED PARTIAL; its reports and verdict are not promoted.
R1 review found criterion4 incomplete, so this is an in-cycle revision, not a
new outcome or cycle close. Original acceptance below remains in force.

## Required producers and implementation

Inspect the existing selected-actor `walk_go` planning, nearest/identity and
`walk_open` consumer, and the existing journey motion callback. Reuse the same
supported planner, footprint, Player, current-scene actor row and Tk-owned
callback; preserve exact actor/position identity and current dialogue semantics.
Do not invent a goal, proximity rule, native admission or alternate navigation.
If a selected actor has no supported route, refuse without auto-opening.

The shared scheduler now stages publication and binds scene/Player, but the
actor-retarget and failed-scheduling recovery boundaries still need coherent
handling. No generic framework or half-plan save. Use local repairs and retain
honest errors if recovery itself fails.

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

## R2 focus — coherent publication and reached boundaries

Initial ground compose refusal, scene-id equality and later one-shot
walk/presentation recovery are useful but do not establish all criterion4.
Inspect the actual actor-retarget path: it retires the active token and
publishes actor choice before fallible initial preparation; recovery currently
reinstalls that already-retired token and suppresses a second preparation
exception. Scheduling failure leaves a STOPPED staged token. These are
source-inspected risks, not observed corruption.

Repair the actual shared publication and recovery boundary, or explicitly
refuse where safe rollback cannot be supported. Exercise applicable immediate
receiver preservation including actor/selector, marker/view/photo, goal,
scene/Player/XY, motion/callback and earned progress. Reach a real
actor-retarget initial failure and same-action retry; also exercise scheduling
failure and actual scene replacement while pending where reachable. Restore
the exact callable before raising and retain honest recovery errors. No fake
arrival, injected state as a substitute for ordinary consumer acceptance, or
general atomicity claim from an early compose fault. Preserve held actor
approach, Stop/retarget, actual offered reply and Restart/fresh play.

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
