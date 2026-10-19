# RE-C027 r1 — acceptance review after Iteration1009

## Verdict: keep the same outcome open; revision2, N3 unchanged

Iteration1009 delivered a real resource-backed presentation integration, not just
an asset decoder. **Cycle completion is not yet demonstrated against its own
original acceptance.** Keep RE-C027, G6, baseline/review baseline1008, total N3;
1009 is the sole counted start, two starts remain. Its canonical `completed`
iteration report and achievement claim remain verbatim, explicitly qualified by
this review. Do not manufacture a cycle close, successor, report reset or reporter.

Explicitly read AGENTS.md and the cycle workflow before assessment, then the
assignment's plan/STATE/reports/status/evidence, full presentation implementation,
full consumer harness and tests, integration regions and both raw results.
Executed workflow status plus read-only artifact/accounting/hash analysis. All
16 referenced screenshot files match their event SHA-256. Visually inspected
scale1 `04-changed-direction.png` and scale2 `03-arrival-idle.png`: terrain,
resource-backed actor, HUD preview, PORT_ONLY labels and disabled follow control
are visible. No new Tk/game/debugger session, RE iteration, test/build/formatter,
staging or commit was run by this specialist.

## What is actually supported

- Both real-Tk records have 18 events, `errors:[]`, `clean_exit:true`, the admitted
  `iteration1006-northeast-detour-command` world input and real Label click binding.
  Initial idle, NE walk, NE arrival-idle, changed north direction and north arrival
  appear in order. NE arrival floats `(915.74755859375,697.521728515625)` and heading6,
  north arrival `(918.70947265625,617.557861328125)` reuse independent retained oracles.
- At all five phases per scale, the harness records exact composed-pixel equality
  in the actor box with nonzero actor contribution, excluding caption/HUD and
  separately checking marker-colour pixels. Counts3300/4135/3231/4436/4424 and
  825/998/792/1038/1110 agree with raw records. This is an independent **composition**
  over a transparent-actor baseline using PIL alpha compositing, not independent
  frame selection: `expected_frames()` uses the producer's own `frame()` output.
  The decoder test separately samples3x3 cells per animation against person_frame.
  It is not a pixel-exact comparison of every screenshot or every timeline frame.
- Freeze genuinely leaves one fed frame while the controller changes world
  `(918,617)->(942,616)`, with5/4 moving samples. Restore reconnects production
  update. This observes disconnection; it is not a same-command/same-tick
  trajectory differential: frozen walks east, restored walks west.
- Production `EntityPresentation.update` accepts primitive phase/heading/clock
  inputs and never receives a mover reference. Composition reads its frame;
  movement_tick calls the existing mover and camera update before presentation.
  Both sheets decode once; crops are cached. RL_5 selects this producer instead
  of the static cutout; other modes retain their intended bitmap use. No
  test-only override is present in the reviewed production path. Monkeypatching
  update is confined to the run harness, restored before its success path ends.
- `test_presentation_tracks_the_real_mover_and_never_writes_back` snapshots before
  and after visual updates at five selected ticks. Useful observe-only evidence,
  but not the plan's full active/inactive identical-command/tick comparison.
  Occupancy/camera/click/routing semantics are not supplied by presentation.
  No source inspection here establishes fresh native parity or every exclusion.

## Original acceptance gaps, not new scope

1. **Follow/current-camera consumer is absent.** Every movement-bearing event at
   both scales has camera `(176,294)`. The harness never invokes Enable camera
   follow. The inspected screenshots independently show that button unenabled.
   Reusing C026's north extension while leaving follow off does not satisfy
   r1 lines87–95 or its unchanged-follow integration claim. C026's earlier
   follow acceptance remains valid historically, not fresh C027 composition proof.
2. **Temporal checks admit false positives.** Scale1 restored window has precisely
   one moving `tb_go` sample (row2,col0,cell24), followed by stationary `tb_stay`
   cell12. Its reported two distinct frames therefore proves walk-to-idle, not
   multiple walk frames. Scale2 has two moving walk frames25/27 plus idle12.
   `live_done` counts all states together; `display_matches_each_frame` runs one
   pixel check at the end, not on each sampled frame. Freeze/restoration is
   useful, but the broader moving-animation acceptance is overclaimed at scale1.
3. **Turn and stationary temporal display proof are incomplete.** There are zero
   `turning:true` movement records in either run. Changed-direction samples are
   already translating. No deliberate same-position idle series checks distinct
   displayed frames at both scales. Incidental scale2 idle state differences
   across callbacks and an offline idle test are not that consumer verification.
4. **Repaint can be bypassed by the acceptance method.** Every exact check calls
   `ctx['refresh']()` first. This validates composition at sampled state, but
   would conceal a broken automatic repaint trigger. Sample the scheduled
   viewer-fed/displayed frame before forced refresh for temporal assertions;
   retain forced-refresh reconstruction only as a separate composition check.
   Compare active/inactive movers at identical commands/ticks, including clock,
   float, route/index, heading, occupancy and camera. Existing five-tick
   no-write-back samples do not replace this requested differential.

These are reachable verification gaps in the already selected integration, not
proof that production animation or follow is broken. Do not discard delivered
code or start another native/resource campaign. One cohesive continuation should
exercise turn-in-place, several moving frames in a single phase/row, idle
advancement, follow-driven camera movement and the next world-correct click at
scales1/2, with normal repaint observed and a presentation-only freeze/restore.
Use longer already-supported legs or denser sampling, not extra route domains.
Keep default/manual follow and HUD/modal/unsupported-target guards; reuse existing
regressions where unchanged, label which checks are inherited versus fresh.

## Limits and corrections

The admitted `l0.p1035_siger` association is PORT_ONLY, not recovered actor identity.
Row order/mirroring, monotone heading buckets and per-frame PAD duration use remain
unverified native policies. The feet anchor is an existing port compositing
convention, not recovered native alignment; `PROVENANCE['anchor']='SOURCE'` and
`anim_selection='SOURCE'` name repository conventions and must not be presented
as native proof. tb_stay5x12 and tb_go9x12 geometry do not establish a native
animation graph. G6 and the full playable game remain incomplete.

Two falsified alpha/palette/signature methods are honestly recorded. Do not use
terrain-dependent diff signatures as an animation oracle; inspect actor-frame
bytes/state and automatically delivered composition separately. The measured
17.236/18.484ms versus17.395/19.900ms composition medians are descriptive, not a
speedup. `first_update_and_frame_ms` actually times update only; `fresh.frame()`
is first called in the following timing block. Its cached0.0ms reporting-resolution
value does not establish cold crop cost. No optimization cycle is warranted.

The observed southward return `(76,68)->(76,77)` assertion and stopped Tk callback
are genuine user-visible hazards, but the trace alone does not establish the
proposed occupancy-replan root cause. The observation note's links to current
viewer-result/stdout are not immutable failing-run proof: current results are the
successful18-event runs. Preserve the traceback and limitation without claiming
those files still contain its failure. This unsupported-quadrant robustness issue
is not required to extend C027 scope or justify a new cycle now. Never suppress
AssertionError, mark a frozen world as animation success, or add route support
just to pass this presentation acceptance. Carry the hazard forward for a bounded
movement-correctness outcome after genuine C027 completion; if it blocks an
already-supported leg, diagnose its required cause within existing boundaries.

The pre-existing dialogue-suite NameError is not charged against1009 and was not
rerun. Parent-reported10 tests/373 suite tests/evidence validation are not fresh
review executions. Operational bottleneck is weak consumer temporal/follow
acceptance, not lack of native assets or another nearby function. This repeats
C026 r1's fixed-camera omission; require observing conditions rather than another
research-only producer dump. Usage/time unavailable; no speedup claimed.

## Same-cycle revision and parent handoff

Verbatim r1 plan, pre-r2 reports, global plan and user actions are archived under
`reviews/archive/RE-C027/`, with `revision1-closure.json` explicitly
`cycle_closed:false`. This closes only the superseded revision. Recovery record:
`reviews/transitions/RE-C027-r1-to-r2.pre-revision.json`. Ready revision receipt:
`reviews/transitions/RE-C027-r2-review.json`, written last after direct hash,
plan/accounting and report-suffix preservation verification. Original canonical
start/report/body hash remain unchanged; active REPORTS only changes its metadata
and adds a plainly separated reviewer qualification before the original markers.

**verify_transition is not applicable and has not passed for this revision.**
That function requires a closed-cycle/new-empty-reports transition, which would
be false here. Do not feed this receipt to verify-transition or activate. No
`reviews/transitions/RE-C027.json`, closed-cycle closure or reporter inputs are
created. Historical C026 activation stays intact. Parent verifies this revision's
hashes/accounting directly, then resolves pending review under its ownership.

Default must preserve STATE iteration1009, history and all lesson high-water
records; qualify its achievement claim as delivered integration/acceptance open,
mark active RE-C027 r2 baseline/review1008,N3,1 consumed/two remaining, and align
its sole NEXT to the coherent consumer-verification continuation above. Correct
stale C0264/5 summary prose when aligning factual state. No new substantive start
in this review invocation. STOP/primary ownership and fresh external invocation
rules remain; only operator may clear STOP. No user assistance, new authorization,
model-map change or native launch is required. LOOP policy, STATE, workflow-status,
RESULTS_RU, implementation, evidence and run artifacts are unchanged by reviewer.
