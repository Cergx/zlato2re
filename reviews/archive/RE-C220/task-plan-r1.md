<!-- re-plan {"cycle_id":"RE-C220","revision":1,"status":"active","type":"bounded read-only saved walker-owner checkpoint inspection","global_milestone":"G5","baseline_iteration":1965,"review_baseline":1965,"N":3,"latest_review":"reviews/review-RE-C219-r1.md"} -->

# RE-C220 r1 — Inspect the saved walker position without loading it

## Outcome and accounting

Existing ordinary checkpoint-info reads the CURRENT schema12 walker-owner document
and presents SAVED, NOT LIVE exact XY/origin/step/identity/owner/progression plus
path/bytes/SHA. It installs nothing and changes neither current path, resumed flag,
walker/scene/delivery nor source receivers. A differing live position must remain
different until an explicit ordinary Load consumes those exact bytes.
Concrete source gap: PlacedSession.checkpoint_info accepts OWNER_PROFILE but not
WALKER_OWNER_PROFILE; the inherited command rejects a normal --walk Save document.
This is a new read-only consumer, not a new checkpoint schema or C219 proof repair.

G5; baseline/review1965; N3 permits1966–1968; next1966, review by1968/before1969;
cycle0/10. Begin only after verified C219 close/activation and ONE verified
acknowledged C219 reporter. C219 closes PARTIAL at3/10; original criteria frozen.
No schema12 Save/Load/implicit-startup/retry/declaration/count/pin finalizer;
no C214/C215/C218 reacceptance.

## Reuse and necessary dependencies

- replay/placed_session.py checkpoint_info, _owner_paks_readonly and resource/session/
  evaluation helpers; replay/placed_terminal.py print_checkpoint_info, walk geometry,
  ordinary command dispatch, status, Load/open/Restart; placed_checkpoint.py strict
  schema12 owner and walker decoders. Do not route inspection through live Load.
- Preserve schema3 and P551 info consumers and saved-not-live distinction. Reuse the
  established single body preparation/output convention and strict path guards.
- Resolve roots with automation.host_paths. Inspect relevant concrete read-only
  legacy inspection/save leads if reusable; legacy behavior is not authoritative.
- tests/test_placed_terminal.py and replay/README.md conventions. Fix affected
  behavioral contracts; focused uncertain-edge regression only. No wiring/text tests.

## Dependent work and intended-consumer acceptance

1. **Strict prepared inspection.** At existing CLOSED l10_1 commander context,
   recognize the actual current schema12 profile and validate exact document/owner/
   session/resources/evaluation and walker level/target/origin/step/integer non-bool
   XY/lattice/frame/footprint using the same substantive rules as Load. Share a
   preparation helper if needed; never duplicate a weaker codec or silently coerce
   documents. Keep schema3 non-positional and original P551 behavior. Use read-only
   resource access: no lazy receiver/cache installation as an inspection side effect.
   No new profile/sidecar, Save context or native/world semantics.
2. **Ordinary body and real producer.** Add SAVED walker XY/origin/step to the complete
   info body, alongside existing saved owner/progression/path/schema/bytes/SHA. Distinct
   live coordinates must not leak into saved fields. Before launching declare the
   finite relevant state/objects/files and exact current pins independently: owner
   contents incl world/RNG, committed/delivery/path/resumed, walker+scene identities,
   read-only source receivers/buffers/indexes, current saved target (including absence
   where applicable). Earn owner by actual ordinary walk/open/offered choices, Save A
   legally, walk elsewhere WITHOUT replacing A, inspect A repeatedly; then explicitly
   Load A, observe exact position/owner/page-free restore and execute an offered reply.
   New run directory only; no harness XY/owner/scalar injection. Bind inspected payload
   SHA to A and later actual Load bytes. Include distinct resumed main readout before
   open; it may inspect the same immutable A, not manufacture a second owner fixture.
3. **Joined refusal/recovery.** Exercise no-current-path and open-page refusals plus
   one strict malformed/wrong-profile source at a project-local path. Keep good A
   immutable and separately watched. Reach a real payload read/strict decode followed
   by one bounded before-publication failure; restore the exact callable before the
   named refusal, then IMMEDIATELY repeat the identical checkpoint-info in the SAME
   child and succeed once. Whole declared state/identities/files unchanged on reads
   and refusals; no partial body leaks. Use a small edge wrapper, not copied dormant
   fault campaigns or launch/geometry mutations. Preserve physical streams and map
   raw UTF8 to decoded output, all current read/refusal pairs and adjacencies; guard
   declared types/keys/sequence/successors BEFORE indexing. Small retained controls:
   same-cardinality saved/live XY substitution fails saved-data predicate, one
   inspection-only state mutation fails preservation, and missing actual reader
   boundary fails its named structural guard without crash. These do not certify C219.

## Observable acceptance

1. Current schema12 saved-info succeeds under existing closed walk context, exposes
   validated SAVED XY/origin/step+owner+progress independently of differing live state,
   and preserves schema3/P551 consumers without silently ignoring positional data.
2. Actual connected ordinary producer/inspect/repeat/Load/offered continuation and
   distinct resumed consumer join exact immutable A bytes to saved output and Load.
   No hidden movement, install, adopted path or lazy source-cache mutation on inspect.
3. Named refusal/reached failure and immediate same-child identical successful retry
   preserve the finite declared state/files/objects, publish no partial body, and are
   supported by guarded physical/all-pair joins and small predicate-specific controls.

## Boundaries and review gates

BACKGROUND ONLY. Desktop terminally paused: no Tk/game/DXWnd/focus/input/capture/
native memory/debugger/audio or renewed attempt. Verify every mutation inside resolved
project_root/outside protected inputs; no resource copies/swaps/external cleanup.
No native/world save, new movement/admission/landing/P72 route, companions/journey/
P543 positional profiles, commerce/equipment/combat/quest engine or auto-walk.
Optimization UNMEASURED without like-for-like measured comparison. No new driver,
role remap or user approval gate. STOP/mode/pause/owner/roles unchanged; only operator
clears STOP. UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.

Review by1968/before1969 or early on achieved outcome/materially invalidated route/
necessary protected-file change/repeated equivalent failures with no useful in-plan
alternative. N maximum, not quota; local repairs/method changes stay in scope.
Count all failed/interrupted substantive starts; hard10. No budget reset/renaming.
No user-only prerequisite; project_complete:false. Parent verifies C219 transition,
aligns compact factual NEXT retaining Iteration1965/history/lessons/all starts,
activates NOT revises, and obtains ONE verified acknowledged C219 reporter with
fresh parent recorded_utc before1966. No C220 substantive start in this review.
