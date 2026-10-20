# RE-C032 r1 interval review — PARTIAL; revise the approach in the same cycle

## Decision and accounting

**`revise_approach`; acceptance_met:false.** Keep RE-C032/G2 open as r2,
original baseline1038, new review baseline1042, **N=3 NEW starts**, first unused1043.
All four starts1039–1042 have final PARTIAL reports; no unfinished IDs. They remain
counted (cycle4/10), including1039's failed native comparison and1041's failed
bounds validation. Six starts remain under the hard maximum; this interval
licenses at most three, not all six. Review after those three or the existing
justified early gates. No cycle closure, rename, report reset or reporter.
Standing authorization continues after default verifies/applies the revision.

## Actual behavior and evidence limits

- **1039:** one gated disposable ground down/up really occurred. Native start
  `[73,81]`, target `[65,82]`; calculated first waypoint `[69,83]` versus sampled
  native `[70,83]`; later waypoints agree. The post-up actor is still moving.
  No settled arrival/continuity. The runner's prerequisite/NOT_RUN label must
  not erase that input. Product1039 records cleanup/reset/fingerprint checks.
- **1040:** digest-checked offline replay still differs on the first initialized
  native-route sample's own occupancy frame while entity1 remains at the start.
  Retained1006 NE control matches by the same method. The134.52ms selection-to-
  pre-down gap and ten changed occupancy cells demonstrate temporal risk, NOT
  the cause: neither sampled frame establishes exact planner invocation inputs.
- **1041:** narrowed a two-path candidate-validation dependency, but did not
  observe branch state for1039. Its bounds helper was UNVALIDATED. Neither an
  algorithm fix nor attribution of the active branch follows. No native input.
- **1042:** current reusable1005 observer refreshes the route expectation and
  rejects changed final-pre-down target/start/frame or absent candidate before
  mouse-down. Its log has an unchanged synthetic control and four rejection
  controls only. It did not exercise the real southward selector, sender ordering
  end-to-end, a native command, settled arrival, or the Tk consumer.

Independent source inspection confirms `NativeRouteWorld.plan_bounded` still
rejects southward indirect destinations. `GroundMovement` still initializes
pose/heading/timing from its scenario; snapshot ID selects occupancy, not pose.
Existing bounded NW/NE and direct movement/recovery remain the baseline; no new
executable gameplay was added1039–1042. RL_5 remains captured/admitted, static
occupancy and PORT_ONLY presentation/follow; Siger is not the native hero body.
Natural world/identity admission, full pathfinding and broader gameplay remain
unsupported. C032 is not complete and the whole project is not complete.

Inspected: products1039–1042, their canonical reports,1039 commands prefix,
1040 analysis,1042 console log, current1005 observer and1039 adapter, bounded
planner/mover initialization, live STATE/plans/LOOP/status and workflow schema.
`python tools/re_workflow.py status` returned `review_pending` with this agent ID;
no tests, builds, game, debugger, new binary analysis or other agents were run.

### Concrete corrections, not new evidence claims

1. The old1039 `observe_south.py` searches for the previous exact `required =`
   live-mode string, which1042 changed. Static inspection of the two sources
   establishes an obsolete adaptation anchor: **do not rerun it unchanged** or
   overwrite1039 artifacts. Update only a fresh attempt's thin existing-observer
   adaptation to current gates. No execution of that adapter was done here.
2. Product1040's printed `first_sample.world_frame` transcription differs from
   `runs/iteration1040-route-divergence/analysis.json`'s full frame ID. Use the
   digest-checked raw-frame/analysis identity, not that copied product string,
   for any new join. Preserve the original evidence/report; default may append
   an explicit factual correction if needed. This does not change route mismatch.
3. Active plan/global/report preambles and STATE's older selected/0-start
   summary lagged the four real starts. This revision corrects owner metadata;
   default must align the stale STATE clause without changing high-water1042.

## Why continue, and what changes

Four starts produced one native mismatch, one replay, one static narrowing and
one synthetic safety-gate milestone, **zero production movement integration and
zero actual consumer acceptance**. Those are honest operational/fragmentation
proxies, not CPU/performance measurements.1039 was not blindly repeated;1040
and1041 reduced uncertainty, but another gate-only iteration or unbounded helper
walk would repeat the fragmentation. Physical speedup and usage/time are
unmeasured/unavailable; no cache, telemetry, observer framework or optimization
campaign is justified.

The route remains executable: existing1005 selection/observer,1006 native
positive control, current bounded mover and1014 actual-consumer harness provide
concrete producers/callers. Revise from serial preparatory milestones to a
**guarded discriminating command-to-consumer pipeline**:

1. In one meaningful milestone adapt the current observer in a fresh path,
   exercise the actual southward selector through positioning/final-down hooks
   offline (positive and no-input failure controls), then, if live gates permit,
   make one newly gated native command attempt and analyze its route/settling.
   Preserve route-match protection; do not treat the pre-down sample as atomic
   proof of planner-call inputs. If it still diverges, that failure must drive
   one bounded, materially changed search/compression/branch-state method against
   the retained positive control, not another equivalent blind click. Default
   may fix local harnesses and follow necessary dependencies without review at
   each obstacle. No breakpoint or instrumentation design is pre-authorized here;
   any chosen runtime method must satisfy its existing skills/safety rules.
2. Only independently corroborated geometric/algorithmic support may reach
   `ground_routes`/`ground_movement`/snapshot admission/input/display. No whitelist,
   copied output, forced pose/clock or unrestricted southward support. Preserve
   prior route/recovery/rejection invariants. A useful bounded family suffices;
   resolving all native helpers or all southern routes is not required.
3. Complete actual scales1/2 Tk ground-click, scheduled arrival, follow/manual-
   current-camera subsequent-command continuity and narrow ablation/restoration
   acceptance in this same cycle. A capture or fixture is intermediate. Combine
   recovery/integration/verification as soon as supported; do not manufacture
   one-query starts. If repeated equivalent failures leave no useful in-plan
   alternative, review early and close honestly if appropriate, not a user stop.

Acceptance is unchanged from r1. No reopened C017/C020/C023/C024/C029/C030/C031,
rarity, appearance or natural-admission campaign. No full subsystem prerequisite.
No user-only blocker; retain optional dormant UA-C023-ATTACH and resolved
UA-OMO-VERSION. Only the operator clears STOP. LOOP/policy require no change.

## Preservation and application

Verbatim r1 plan/pre-r2 reports (plus global/user preimages) are under
`reviews/archive/RE-C032/`; `revision1-closure.json` declares cycle_closed:false.
Pre-replacement recovery is
`reviews/transitions/RE-C032-r1-to-r2.pre-revision.json`.
Ready revision receipt, written after owner files and preservation checks:
`reviews/transitions/RE-C032-r1-to-r2.json`.

Default: verify-revision, align factual STATE's sole NEXT and active summary to
r2/baseline1038/review1042/N3/cycle4/10/firstunused1043, then revise and read status.
Keep Iteration:1042, all lessons/history, four starts/reports and failure details.
Do not dispatch another r1 review, activate a new cycle or call a reporter.
Actual OMP model routing must be verified by the parent from metadata, not this
role label. No STATE/status/evidence/implementation/RESULTS_RU/LOOP edits here.
