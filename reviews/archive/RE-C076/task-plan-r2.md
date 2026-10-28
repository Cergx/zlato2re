<!-- re-plan {"cycle_id":"RE-C076","revision":2,"status":"active","type":"Explicit in-process Zemfira checkpoint load with atomic live-session replacement","global_milestone":"G5","baseline_iteration":1309,"review_baseline":1313,"N":3,"latest_review":"reviews/review-RE-C076-r1.md"} -->

# RE-C076 — Load a reached checkpoint without leaving the live terminal

## Coherent outcome and accounting

In the EXISTING foreground-free Zemfira terminal, add explicit ordinary `load`
from the configured `--checkpoint-path`. At a closed, settled supported live
boundary, the player can replace progressed state with an earlier reached
checkpoint, then continue movement/current-camera talk and source-authored
party progression in the SAME stdin/stdout process. Failed preparation leaves
the old live session completely intact and usable; exact restoration permits
the SAME command to retry in that SAME process.

C076r2/G5/N3; ORIGINAL baseline1309, review baseline1313. Preserve ALL four
canonical COMPLETED starts/reports1310–1313; none unfinished/partial/failed/
interrupted/research-only. Cycle4/10, new interval0/3; first1314, review by1316
or earlier on ORIGINAL achieved outcome. Hard maximum10 unique starts; six
ceiling starts remain. Same outcome, no cycle close/reset/reporter. N is a
maximum, not a quota; consolidate required repairs and consumer proof.

C075 CLOSED COMPLETED finalr3/G5: all seven starts/reports1303–1309 preserved,
1307 PARTIAL and six COMPLETED; none unfinished. Original baseline1302, final
review1308/N3, final interval1/3,cycle7/10; two interval/three ceiling starts
unused. Final1309 attempt5 joins37 recorded checks and20 children; runner and
actual supervised finalizer exit0. Offline66 stream checks,14 observer records,
13 guarded hashes and52/53 current file comparisons passed; README-only
post-result exception. Parent suite604 recorded,not reviewer rerun/speedup.
Earlier1306/1308 completeness qualifications stand;1309 independently closes
the original matrix. All prior PARTIAL verdicts unchanged;project incomplete.

## Necessary existing producers and publication contract

- `replay/zemfira_terminal.py`: `run()` now dispatches `load`; startup and live
  replacement share `_checkpoint_candidate`/`_apply_checkpoint`. Private fresh
  movement preparation exists, but full acceptance is NOT established.
- Candidate at179–189 still validates against mutable `self.hero_party_members`,
  not independently resolved configured admission. Current absence therefore
  fails its length1 check [INFERENCE], including repeated absent load. Use the
  existing configured `admitted_hero_party` producer with verified binding/rows,
  independently of live membership. Keep strict foreign/contradictory refusals.
- `_apply_checkpoint` at214–227 leaves `zemfira_policy_result`,
  `zemfira_decisions` and `_movement_now_ms` untouched. Include the complete
  replacement boundary: no old policy-result/decision/clock residue; verify
  all represented fields before coherent publication. Startup/live loads must
  agree. Do not call startup mutation on the live session or rely on rollback.
- Reuse `replay/rl5_checkpoint.py` strict schema2/profile, exact-resource provider
  and project-path guard. Preserve empty/singleton roster,retained code0/flag1,
  code1/no-flag or code1/flag1 and source-reached override semantics. Foreign
  persons,contradictory close boundaries and resource mismatch remain refused.
  No new format,sidecar,decode bypass,cache-reset workaround or arbitrary seed.
- Startup `--resume-checkpoint` and in-process `load` must share the validated
  candidate/application contract. Migrate affected callers/tests; remove obsolete
  restore logic rather than maintain two subtly different decoders. Keep startup
  CLI refusal behavior and existing explicit `save`/fresh-process resume working.
- `load` uses the terminal's configured checkpoint path; no new path grammar,
  file picker,consumer or implicit autosave. Keep the configured save destination
  unchanged. Refuse malformed load arguments and unsupported active-dialogue/
  unsettled live boundaries without mutation. Quit,EOF and inspection never save.
- Successful load intentionally restores represented values at a fresh CLOSED
  delivery/entry/movement-clock/route boundary,just as startup resume does;
  this is an explicit calculated reload,not continuity of process-local counters.
  Nothing from the old page,pending delivery,diagnostics or policy-result cache
  may leak into the replacement. The SAME ordinary command loop continues;
  nested `main()` calls or process relaunch do not satisfy in-process acceptance.

## Dependent work and observable intended-consumer acceptance

1. Define the replacement boundary and shared candidate/publication seam using
   the existing source-backed restore contract. Implement `load` in the existing
   consumer/help/README with meaningful refusal. Keep the old complete live
   snapshot and object identities intact until ALL reads,admission and movement
   application/verification succeed. No production behavior change merely to
   expose a run-local observer counter.
2. In an ACTUAL configured stdin/stdout process, reach/save a one-member source
   boundary,then materially progress movement/camera/order or party state. Ordinary
   `load` must visibly return all represented values to that earlier file without
   changing its bytes or terminal destination; compare writer↔file↔loaded live
   values,not printed banners. Continue ordinary movement,current-marker talk,
   authored choice/close and explicit save; a distinct fresh reader consumes the
   resulting save. Show fresh local counters at publication and subsequent use.
3. In the same accepted product/observer revision, reach/save an absent companion
   with retained code0/flag1 or code1/flag1,then reunite/dismiss/progress. Ordinary
   in-process load must restore absence and the retained named state,not keep the
   current singleton roster. Current-camera talk reunites exactly once; ordinary
   dismissal/re-entry and continued movement retain order without duplicate.
   Exercise repeated load after further progress so stale session residue is
   observable. Cover the other retained policy boundary where its application
   differs; do not repeat the entire C075 matrix absent a changed contract.
4. Independently prove two recoveries AT THIS live-replacement action:
   - With a progressed live session and valid earlier file, disconnect ONLY the
     exact candidate movement/application connection after strict decode but
     before publication. Observe reached call,FULL immediate live snapshot AND
     live owner/mover/policy/presentation/delivery identities unchanged,checkpoint
     bytes unchanged. Restore the EXACT callable; retry the identical ordinary
     `load` in the SAME process,then continue real source/movement commands.
   - In a guarded project configuration,remove an actually required source at its
     configured path AFTER establishing the live session. Ordinary `load` must
     refuse via real candidate resource loading,without old private caches or a
     whole-resolver replacement masking the missing input. FULL old snapshot/
     identities/good checkpoint bytes survive; restore exact SAME-path bytes and
     retry ordinary load in that SAME process,then continue/reunite. Verify all
     copied inputs. Do not mutate authoritative inputs.
   Also show missing/corrupt/truncated/wrong-resource or contradictory-boundary
   checkpoint refusal while live,plus active-page/malformed-load refusal.
   Preserve old state and every unaffected good file; restore deliberately
   changed candidate bytes exactly before retry. Invalid input must not silently
   start a new session,clear the old one or close the process.
5. Join the new action's positive/absent/continuation and independent recovery
   arms in ONE finite final execution envelope. Keep coverage-to-child/command
   mapping,real argv/PIDs/stdin/stdout/stderr/exits and immediate observer records;
   independently observe runner/finalizer exits,not only a PASS artifact. Pin
   actual product,executing observers,host/name/save/PAKs,movement/terrain/
   occupancy and each checkpoint before FIRST and after LAST consumer; account
   explicitly for intentional checkpoint writes/guarded interventions. Same-PID
   loaded continuation is essential; fresh readers are additional persistence
   checks,not substitutes. Unique failed attempts remain retained.

These are dependent checkpoints,not five compulsory iterations. Consolidate where
useful; no fixed child/check count or another general observer framework. Add only
uncertain consumer-visible boundary/transaction regressions under existing test
conventions;no wiring/source-text tests. Parent runs focused/full checks after
owners finish. Update current README support and distinguish historical records.
Optimization UNMEASURED;no benchmark/census mandate or speedup claim.

## r1 review corrections — same outcome, not extra scope

Review `reviews/review-RE-C076-r1.md` finds acceptance UNMET despite four
COMPLETED milestones. Preserve reports1310–1313/evidence verbatim; qualify
their overall-completeness claim prospectively. Recorded55/55 checks and26/26
finalizer verdicts,17 equal pins and parent608 suite stand as narrower records.
Offline17/17 current pins and six arm checkpoint hashes match. Do not rerun the
old helper envelope as a substitute for the original intended-consumer proof.

1. Repair configured-versus-live admission and complete candidate/application
   publication in the EXISTING source/caller path. Add consumer-visible
   regressions for valid load while currently absent, immediate repeated absent
   load, one-member load over absence, and post-walk load clearing old local
   caches/driver clock. Continue walking/talking after repeated load. Do not
   expose production counters only for a harness or seed arbitrary actor state.
2. Replace the final envelope's private-method driving with actual ordinary
   stdin/stdout command-loop children. Observers may wrap the reached exact
   edge and capture immediate state/identities without replacing the whole
   consumer. Successful commands and both refusal/restoration gates must pass
   through the SAME live loop; no nested `main()` or private `_load_checkpoint`
   invocation in place of ordinary load. Retain complete records, not booleans.
3. Correct the false fresh-reader route:1313 `child_fresh_reader` at302–339
   supplies only `--checkpoint-path` and starts fresh, never consuming the
   writer file. A successful reader MUST actually use `--resume-checkpoint`;
   compare writer↔file↔reader values/fresh counters before continuation and
   before any intentional save. No selected-field/banner/exit-only proof.
4. Join original acceptance steps2–5 on one final product/observer revision:
   one-member plus BOTH absence policy boundaries, meaningful movement/camera/
   order progress, repeated load, re-reunion/dismiss/re-entry/continued movement,
   full refusal and independent recovery records, fresh-reader persistence.
   Keep executing observer/host-config/name/save/PAK/movement/occupancy/terrain
   pins BEFORE FIRST/AFTER LAST consumer; bracket each checkpoint lifecycle and
   account for intentional writes. Retain actual argv/PIDs/stdin/stdout/stderr/
   exits and full immediate snapshots/identities; independently bind actual
   runner/finalizer exits. No fixed check/child count or general framework.

These are dependent repairs/verification, not four compulsory starts. Default
may combine them and fix local harness/query issues without review-per-obstacle.
No native research or entire subsystem dependency is added. Expected test/smoke
and README/evidence updates belong to default, not this strategic review.

## Boundaries, review and handoff

Calculated CAPTURED/ADMITTED/PORT_ONLY only. Selected HERO projection1 is NOT
fixed target2 or native speaker/actor identity. No desktop/Tk/native game/debugger/
input,new native save/Load Game/world semantics,AI/combat/formation,travel/trade,
VM/audio or natural admission. This new explicit action does not reopen C042,
C058,C063 or any other parked original acceptance;their verdicts stand.

Default may repair local observers,follow dependencies and change methods within
this target without review-per-obstacle. Review early only on achieved outcome,
material route/scope invalidation,necessary protected-file change or repeated
equivalent failures without useful in-plan alternative;mandatory at N/ceiling.
No user-only prerequisite,new approval or free-desktop requirement.

Resolve paths through `automation.host_paths`;guard every intentional destination
inside project_root/outside immutable roots. Interventions ONLY project copies;
no runtime changes. STOP/pause/mode/single-primary/ownership/selected native driver,
specialist routing/accounting/reporting stand;only operator clears STOP.
UA-C023-ATTACH optional/dormant;UA-OMO-VERSION fulfilled;LOOP unchanged.

Latest review:`reviews/review-RE-C076-r1.md` (`revise_approach`,acceptance_met:false).
Verbatim r1 plan/ALL four canonical start-report bodies:
`reviews/archive/RE-C076/task-plan-r1.md`,
`reviews/archive/RE-C076/iteration-reports-through-r1.md`.
Revision-only disposition:`reviews/archive/RE-C076/revision1-closure.json`
(`cycle_closed:false`); offline verification:
`reviews/archive/RE-C076/review-verification-r1.json`.
Pre-revision recovery:`reviews/transitions/RE-C076-r1-to-r2.pre-revision.json`.
Ready REVISION receipt LAST:`reviews/transitions/RE-C076-r1-to-r2.json`.

Default verifies actual @slow bridge and `verify-revision`,aligns factual1313/
ONE Current NEXT to C076r2/G5/N3,original baseline1309/review1313,4/10 cycle,
0/3 interval,first1314/by1316;qualifies prior completeness claims prospectively.
Then `revise` before begin1314. NO activate,REPORTS reset,closed-cycle reporter
or RESULTS_RU block;no duplicate review for this completed decision. Reviewer
does not edit STATE/status/RESULTS_RU/code/evidence,apply,dispatch,start RE,
run tests/builds/game or stage/commit. Whole autonomous project incomplete.
