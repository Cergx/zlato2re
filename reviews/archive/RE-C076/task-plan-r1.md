<!-- re-plan {"cycle_id":"RE-C076","revision":1,"status":"active","type":"Explicit in-process Zemfira checkpoint load with atomic live-session replacement","global_milestone":"G5","baseline_iteration":1309,"review_baseline":1309,"N":4,"latest_review":"reviews/review-RE-C075-r3.md"} -->

# RE-C076 — Load a reached checkpoint without leaving the live terminal

## Coherent outcome and accounting

In the EXISTING foreground-free Zemfira terminal, add explicit ordinary `load`
from the configured `--checkpoint-path`. At a closed, settled supported live
boundary, the player can replace progressed state with an earlier reached
checkpoint, then continue movement/current-camera talk and source-authored
party progression in the SAME stdin/stdout process. Failed preparation leaves
the old live session completely intact and usable; exact restoration permits
the SAME command to retry in that SAME process.

C076r1/G5/N4; baseline/review1309; zero starts/reports,0/10 cycle,0/4 interval.
First1310; review by1313 or earlier on achieved outcome. Hard maximum10 unique
starts including failed/interrupted work; N is a maximum,not a quota. Required
producer/caller design, implementation and intended-consumer proof are ONE
outcome,not a cycle/start per query,fixture,harness arm or boundary.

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

- `replay/zemfira_terminal.py`: `run()` currently has save but no load; constructor
  startup resume supplies a fresh configured session. `_restore_checkpoint`
  validates strict decoded data/admitted roster/source boundary, then mutates
  movement before publishing other fields. Do NOT call that startup mutator on
  the old live session and describe partial rollback as atomicity.
- Reuse the existing configured-source construction, exact D143/person/party
  admission, `_checkpoint_reentry_kind`, `_checkpoint_session`, fresh
  `GroundMovement`/`restore_position`, presentation/delivery and named policy
  producers. Prepare a COMPLETE replacement independently of the live owner;
  verify all represented fields before one coherent publication. Use the
  configured admitted roster,not the old session's potentially empty membership,
  to validate the incoming checkpoint.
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

Latest review:`reviews/review-RE-C075-r3.md` (`close_completed`).
Final C075 plan/ALL seven start-report bodies/closure:
`reviews/archive/RE-C075/task-plan-r3.md`,
`reviews/archive/RE-C075/iteration-reports.md`,
`reviews/archive/RE-C075/closure.json`.
Offline verification:`reviews/archive/RE-C075/review-verification-r3.json`.
Recovery:`reviews/transitions/RE-C075-to-RE-C076.pre-transition.json`.
Ready genuine-cycle receipt LAST:`reviews/transitions/RE-C075-to-RE-C076.json`.
ONE closed-C075 reporter input:`reviews/archive/RE-C075/reporter-inputs.json`.

Default verifies actual @slow bridge and `verify-transition`,aligns factual1309/
ONE Current NEXT to C076r1/G5/N4,baseline/review1309,0/10 and0/4,first1310/by1313,
then activates. ONE verified closed-C075 @task report with fresh parent-clock
recorded_utc must complete/acknowledge BEFORE begin1310. No duplicate strategic
review,C074 reporter,or new begin during pending gates. Reviewer does not edit
STATE/status/RESULTS_RU/code/evidence,apply,dispatch,start RE,run tests/builds/
game or stage/commit. Whole autonomous project remains incomplete.
