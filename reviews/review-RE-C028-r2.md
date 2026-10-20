# RE-C028 r1 — final review after Iteration1014

**Verdict: COMPLETED; close RE-C028.** Reviewer: `ReStrategistC028Review2`.
G2 bounded movement robustness, final revision1, baseline/review baseline1012,
N3, **two unique starts1013–1014, both completed, zero unfinished starts**.
Early closure on achieved outcome; do not consume the unused third start.
The earlier review and its disposition remain immutable historical inspections.

## Independent inspection and actual behavior

Read AGENTS and the cycle workflow in full, active plan/STATE/LOOP/global/user
instructions, active reports/status, both product records, canonical1014 report,
raw1014 scale1/2 results and harness, red/green log and its source, corrected1013
results and preserved old-code failure. Inspected commit
`99958947fee583103b373d7a953af0841a632728`: only REPORTS, STATE and product1014
changed; no production code changed. All six dependency files equal their pinned
hashes and that commit's blobs; both harness hashes match the current harness.
The1014 canonical report is embedded verbatim, SHA-256
`d7a173ec0add2d7705054f06920354cb22060d87dd5eb6f128e8eee02f30d185`.
One start and one completed report exist for each1013/1014. Reviewed identities,
prior status and all22 referenced screenshot hash checks are preserved in
`reviews/archive/RE-C028/review-r2-inputs.json`.

Both raw1014 results have **28 ordered events, zero harness errors and
clean_exit:true**. The real ground binding and real viewer buttons are exercised:

- The retained NE detour ends at float915.74755859375,697.521728515625,
  heading6; the north extension retains918.70947265625,617.557861328125.
- The original failing south return, not an easier replacement, ends at
  world918,697, float918.70947265625,697.557861328125, current/next/destination
 76,77, moving:false and no route error. Production tick counts increase
  **68→101 / 82→119**. Subsequent valid movement really translates and settles.
- The real follow button moves camera176,294→176,342. Screen766,274 resolves
  to78,68 with that camera and78,63 with the stale one. The subsequent real
  command reaches78,68, world943,614, float943.1822509765625,614.9640502929688.
  This is not the different retained1008 leg's world942,616.
- Deferred reconstruction reads scheduled compositor-image crops before any
  forced refresh and compares them with the same production compositor using
  each sample's retained state. Post-follow38/49 samples have zero mismatches.
  Each stationary idle window has60 samples, one world position, tb_stay,
  12 fed and12 scheduled-display appearances, zero forced refreshes, and60
  exact reconstructions. Source also checks walking reconstructions; that
  walking return value is not separately emitted in the result JSON.
- Manual pan disables follow and changes camera176,302→176,318 without entity
  displacement. During genuine walking, the rejected outside-terrain/HUD
  clicks leave the20 recorded mover fields value-equal; the walk then settles.
  The modal ground click preserves16 command-relevant fields by source
  assertions and leaves the previous outside-terrain error unchanged. Clock
  fields are intentionally excluded from the modal check, not claimed frozen.
- The actual Tk callback hook captures its deliberate failing-callback positive
  control once per run, then records zero acceptance-phase callback errors.
  Scale1 has one **teardown-phase** focus_force-on-destroyed-root TclError;
  scale2 has none. Thus clean_exit is not a claim of exception-free teardown.

The retained red/green log records exits **0,1,1,0**:25 movement tests pass;
pre-repair source raises the retained _select_segment assertion; removing only
the destination-complete guard loses next_cell76,77 to76,78; production passes
again. Independently checked old git-blob hashes and reconstructed narrow-source
hashes without executing tests. RED-2's unchanged routes source has different raw
bytes only from newline serialization; it is not a second semantic mutation.
The log is now inspectable execution evidence, not merely an author assertion.
I did not rerun it, the Tk harness, full suite or evidence validator. The reported
validator0/1352 and the earlier two unrelated suite failures were not rechecked.

## Corrections and honest limits

The preserved `ablation-oldcode-scale1/viewer-result.json` hash is **identical**
to the failed scale1 JSON pinned by r1:9 events, one error, clean_exit:false.
The corrected1013 acceptance files now have19 events, zero errors, clean exits
and matching source identities at both scales. This verifies the disclosed
artifact-overwrite correction without rewriting the earlier inspection. The
original1013 report's stale tick figures and overclaim remain archived verbatim;
product1013 and this review qualify them rather than retroactively accepting them.

Minor1014 metadata discrepancies do not invalidate the actual event chain:
raw results inherit production_code_changed:true although the commit changes
no production files; each references11 screenshots, not product shorthand01–10;
one product paragraph says25 events although both raw results contain28.
Default should disclose these in product evidence, not alter archived reports.
The marker-exclusion method was explicitly rejected as non-discriminating
(430 opaque pixels, zero compared); acceptance uses reconstruction instead.

The return and post-recovery arrival floats remain **PORT_ONLY calculated**.
Only the retained NE/north oracles are native-backed. Python recovered-planner
self-route behavior is not a new native self-route observation. Scheduled image
readback/reconstruction proves the sampled production composition, not independent
native frame selection or desktop/Tk framebuffer readback of every sample.
Admitted snapshot/entity, fixed occupancy, exemplar appearance, direction/pacing/
anchor and PORT_ONLY camera policy remain bounded. No new route family, dynamic
NPC, natural admission, native animation/camera parity or whole-game completion.

## Strategic selection and operational assessment

The original producer/caller repair plus composed intended-consumer acceptance
is now coherent and sufficient; no additional recovery cycle is justified.
Benefit is a formerly dead callback becoming usable subsequent movement, not a
measured CPU speedup. Artifact reuse/overwrites and producer-only display claims
were demonstrated observation/provenance bottlenecks; existing tagged attempts,
source hashes and deferred reconstruction resolved this acceptance. Do not create
another harness/telemetry/cache project or repeat this complete campaign.

**Successor RE-C029 r1, G6, N4, baseline/review1014:** replace the arbitrary
admitted RL_5 controlled-actor appearance association with a native-backed exact
selected-entity→appearance-resource binding and consume it in the actual viewer.
Recover only the necessary idle/walk family or component assembly for this one
retained actor; do not demand complete world initialization or animation/render
parity. Package art plausibility alone cannot supply the missing identity join.
Existing identity, movement, decoder and presentation consumers are the concrete
anchors. The plan covers required producers, bounded implementation and actual
scale1/2 consumer verification, not a fixture-only research deliverable.
C017/C020 admission and exhausted C023/C024/P382/Ivlis campaigns stay paused.
Optional UA-C023-ATTACH remains dormant; no user prerequisite is introduced.

## Durable close and owner handoff

Final plan and reports were archived **verbatim and byte/hash checked before
replacement** in `reviews/archive/RE-C028/`, retaining both starts/reports and
all original prose. Before-snapshots preserve global/user instructions. Closure
records completed1013–1014, final r1,2/3 consumed; no failed count is dropped.
Successor plan/global/user actions are finalized before the active report reset.
Ready receipt is written last: `reviews/transitions/RE-C028.json`.

Record this reviewer ID and resolved last_review decision `close_completed` in
workflow status; retain the transition-pending review gate until default runs
`verify-transition` and `activate`. Per the explicit parent handoff, activation
and STATE alignment belong to default, not this reviewer. After successful
activation, **one re-results-reporter (@task) invocation for closed RE-C028 is
required**. Inputs: archived task-plan-r1.md, iteration-reports.md, closure.json,
this review, products1013/1014 and the r2 input snapshot. Successor plan is context
only. Do not dispatch it here or acknowledge reporting before its verified block.

Default: preserve high-water1014, historical narratives and all135 lesson IDs
through136. Mark C028 completed/archived with two starts, align active summary to
C029 r1,N4,0/4, baseline/review1014, and maintain **exactly one Current NEXT**:
verify/activate the ready C028 receipt, finish and acknowledge its one closed-cycle
reporter, then only under live STOP/one-primary/standing authorization begin the
next separately counted appearance-binding milestone. Remove stale active-C028
acceptance-open/review-request guidance; qualify the duplicated prior1013 summary
without erasing its facts. Never refinish1013/1014 or dispatch another review of
this completed state. No code/evidence/STATE/results/LOOP edits, native launch,
new RE start, other agent, git stage/commit or model mapping change occurred here.
Parent must verify actual model-routing metadata, not this reviewer's label.
