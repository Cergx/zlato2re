# RE-C043 r2 — independent achieved-outcome review

## Verdict and executable decision

**revise_approach; acceptance_met:false; cycle_closed:false.** The bounded
native-backed SE implementation is real. Original full scoped acceptance is not
yet met. Keep RE-C043, original baseline1122, starts1123/1124 and both completed
canonical reports. Reviewed interval consumed2/4; cycle consumed2/10. Authorize
r3/G2 with N3 above review baseline1124: new interval0/3, first unused1125,
review by1127 or standing early criteria. N is a maximum, not three tasks to fill.
The whole project remains incomplete. No cycle-close activation or reporter.

## Supported behavior and exact limits

- Iteration1123 supplies one matched ordinary native command for Client entity1,
  party slot0, [73,81]→[76,84]. The scenario identifies the exact pre-down world
  frame, cursor and one mouse down/up, raw captured occupancy and route
  [[75,84],[76,84],[76,84]], intermediate traversal and settled native arrival.
  The terrain-only direct ray is clear; the terrain-plus-occupancy direct route
  is null. Do not describe this as a terrain obstacle specifically.
- Iteration1124 reuses NativeRouteWorld/GroundMovement and the ordinary viewer,
  adding the SE quadrant alongside NW/NE/SW monotonic compressed-route admission.
  Nonmonotonic routes remain explicitly refused. The code is a bounded quadrant
  rule, not a per-target route hardcode; evidence validates one matched SE case,
  not arbitrary SE navigation or general native planner parity.
- Both recorded actual Tk runs contain SE-connection-only refusal with equal
  before/after mover state, production-method restoration and same-click retry.
  Arrival matches [918,760], float [918.5780029296875,760.1158447265625], heading6.
  Real PORT_ONLY follow moves camera [176,294]→[176,342]; current/stale mapping
  distinguishes [75,84]/[75,79], and subsequent ordinary input reaches [75,84].
  Each log reports clean exit, no errors/callback tracebacks and14 post-follow
  display reconstructions without mismatch. These are recorded run results,
  not newly executed experiments in this review.
- Both runs share six recorded module/scenario pins and the same harness hash;
  all match current bytes. All seven recorded screenshot digests per scale
  match their files. Scale2 refusal and post-follow screenshots were visually
  inspected: explicit refusal, moved actor/camera and PORT_ONLY limits appear.
  The scene is512×384 at scale2; the larger screenshot includes controls/desktop.
- Captured/admitted occupancy, stationary NPCs and PORT_ONLY presentation/follow
  remain limits. No native game was launched for1124 integration.1123's legacy
  iteration759/phase metadata caveats remain, not new accounting IDs. Its cleanup
  is recorded; external writes were unobserved without Procmon, not absent.

## Why full scoped acceptance is not met

The archived r2 plan's dependent work step3 and Completed means require one frozen
scale1/2 viewer matrix including real required-input refusal/restoration/retry.
The1124 evidence itself identifies only a unit test for this arm:
`tests/test_ground_movement.py:479–482` calls the real occupancy loader with an
unknown ID, catches ValueError, then loads the valid ID. This is useful loader
coverage, but no actual viewer launch, disposable missing/wrong input file,
visible consumer refusal or restored ordinary retry is exercised there.

Both complete viewer-result event lists contain positive/SE-ablation/follow/final
phases, with no required-input refusal/recovery phase. The harness always starts
`input_play.main` with the valid snapshot at lines1180–1182. Its unrelated copied
callback definitions are not executed acceptance. Therefore the unit result and
two otherwise valid Tk runs cannot be joined into the original complete matrix.

Also, `viewer_verify.py:1188–1196` computes module/input and harness hashes AFTER
use. Matching current/scale1/scale2 hashes supports attribution, not the original
before-use frozen-input requirement. Capture pre-run identities and verify them
afterward in the final matrix; do not claim existing logs contain pre-run pins.
Preserve1124's canonical report, including its achieved-acceptance claim, verbatim;
this review records the independent contrary verdict rather than rewriting it.

## Remaining coherent work and necessary reuse

Finish the SAME outcome through the actual production occupancy loader/file-path
seam in a project-local disposable input copy. Remove or mismatch the new snapshot,
observe actual ordinary-launch refusal with no published viewer/movement, restore
the real bytes/path, and retry ordinary launch plus the same supported command.
The loader runs before Tk construction: an honest startup diagnostic is acceptable
for that refusal; do not invent a reload UI just to force an in-window error.
No whole-resolver exception stub or private-cache reset substitutes for recovery.
Do not mutate canonical evidence or protected inputs. No new native run is needed
unless a concrete contradiction invalidates the already supported native frame.

On one final production/harness revision, exercise positive, SE-only ablation and
same-click restoration, and actual-input refusal/restoration/retry at scene scales
1/2. Restored runs must traverse the exact route, settle, follow and issue the
current-camera command, with semantic images, real scheduled Tk actions and normal
callback-clean Quit. Pin relevant production, harness, scenario/snapshot and actual
configured inputs before use and verify stable/restored bytes afterward. Keep
outputs distinct by arm/scale and retain1123/1124 raw artifacts unchanged. No full
navigation, dynamic NPC/world simulation, native camera policy or prior partial
cycle repair is required. Original Completed means remains unchanged.

## Operational assessment and assistance

Two starts produced the needed native input and integrated consumer, not repeated
failed RE. The remaining bottleneck is inherited oversized harness phases plus
split unit/UI proof and end-only identity pins. Repair the local harness, not a
new framework/driver/telemetry system. No comparative CPU/token/cost/speed baseline
exists; optimization benefit is unmeasured. No genuine user-only prerequisite.
UA-C023-ATTACH stays dormant/optional; UA-OMO-VERSION stays fulfilled. LOOP policy,
model/config routing, standing authorization and shared STOP are unchanged.

## Owner artifacts and default STATE/NEXT alignment

Verbatim preimages: `reviews/archive/RE-C043/task-plan-r2.md`,
`iteration-reports-before-r3.md`, `global-plan-before-r3.md`,
`user-actions-before-r3.md`; revision disposition `revision2-closure.json` declares
cycle_closed:false and preserves2/4 plus2/10. Recovery record:
`reviews/transitions/RE-C043-r2-to-r3.pre-revision.json`. Final verification:
`reviews/archive/RE-C043/revision3-verification.json`. Ready revision receipt:
`reviews/transitions/RE-C043-r2-to-r3.json`. No closed-cycle reporter input.

Default must independently verify completed bridge role/definition identity,
success, actual usage and nonempty result; then verify-revision; align factual
STATE and sole Current NEXT; apply revise/status, NOT activate. Keep Iteration1124,
1123/1124 completed exactly once,1122 interrupted, all history/lessons/mode/standing
authorization. Correct1124's summary from full acceptance achieved to supported
integration/continuation with original consumer-input gate still unmet, citing
this review; do not erase its factual successful results.

Recommended sole NEXT: after verified RE-C043 r2→r3 application, finish the actual
required-snapshot loader refusal/restoration/ordinary retry and final pre/post-pinned
scale1/2 SE consumer matrix; preserve old2/4, cycle2/10, new0/3 above1124, first
unused1125, review by1127/standing early criteria. Re-read live STOP/mode/ownership/
STATE/plan/status and all lifecycle gates before any begin. No new RE start, driver,
runtime, tests/builds, agents, implementation/evidence/STATE/status/results changes,
staging or commit was performed by this reviewer. Parent owns pending status and
application. Whole project incomplete; no external blocker identified.
