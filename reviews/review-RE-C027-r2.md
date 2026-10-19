# RE-C027 r2 — acceptance review after Iteration1010

## Verdict: keep the same outcome open; revision3, total N3 unchanged

Iteration1010 closes most r1 observations, including real follow/current-camera
input and stationary automatic repaint. **The complete r2 acceptance is not yet
demonstrated:** temporal frame identity is counted at the producer but not checked
against the scheduled displayed pixels, and the differential omits occupancy
values. Preserve the delivered integration and both completed iteration reports;
do not equate an iteration's `completed` outcome with cycle acceptance.

RE-C027 remains G6, baseline/review baseline1008, total N3, **2/3 starts consumed:
1009 and1010; one remains**. Both have final reports; STATE high-water1010 has no
missing/unreported or unfinished start. Review/setup is not another RE start.
No cycle close, successor, report reset, closed-cycle activation or Luna reporter.

Explicitly read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md, then the active
STATE/LOOP/plan/reports/status/global/user actions, r1 review/revision receipt,
products1009/1010, full1010 viewer/differential/probe scripts, both raw results,
selected production clock/repaint/occupancy code and differential regression.
Executed workflow status and read-only artifact/accounting/hash analysis. Status
returns `review_pending` before its accounting branch, so accounting was checked
separately. Both canonical report body hashes match the helper's stripped-body
algorithm; all16 screenshot files match their event SHA-256. Visually inspected
scale1 `04-follow-enabled.png` and scale2 `05-moved-camera-arrival.png`: actor,
terrain, HUD preview, explicit PORT_ONLY policy and enabled-follow control visible.
No game/Tk/debugger/research run, tests/build/formatter, staging, commit or agent
launch was performed by this specialist. Existing reported suite failures were
not rerun. Runtime evidence below is retained producer evidence, not a fresh run.

## Supported result and exact limits

- Both raw viewer records contain22 events, `errors:[]`, `clean_exit:true`, the
  admitted `iteration1006-northeast-detour-command` snapshot and real Label binding.
  The walking traces retain26/28 samples at scales1/2. Five `turning:true` samples
  per scale hold world `(882,733)`; selected rows while turning are `[0,8]` /
  `[0,1,8]`. Distinct scheduled actor-crop hashes accompany those records.
- Filtering to `moving and not turning and anim == tb_go` confirms scale1
  row6 columns6/7, row7 columns5/6 and row8 columns1–4; scale2 row7 columns5/6,
  row8 columns1–5 (row6 has only column7). Thus the old walk-plus-idle counting
  error is corrected. The claimed2 distinct frames in a moving row are actual
  **producer-frame** hashes, not yet pixel-identified scheduled display frames.
- Stationary idle is a meaningful automatic-repaint observation:130 samples at
  world `(915,697)`,12 distinct producer frames and12 scheduled actor-crop hashes,
  zero forced refresh during that window. `holder['frame']` is the production
  image also assigned to the Label by `refresh`; this is not another renderer.
  Unlike a moving crop over changing terrain, an unchanged-position idle window
  supports automatic display change. Exact selection-to-display correspondence
  is still separate; idle raw per-sample records are discarded from the result,
  leaving aggregate clocks/columns/animations and a final screenshot.
- Follow is now exercised through its real button: camera `(176,294)->(176,342)`;
  supported north arrival gives `(176,303)`. Subsequent target cell `(78,68)` is
  accepted and arrives at float `(942.016845703125,616.586669921875)`, heading6;
  the previously live clamped camera would resolve `(78,72)`. Native-backed NE
  route/arrival and the retained north/east oracles are preserved. Scale2 records
  the unscaled intended point `(766,313)`; the actual generated Label event is
  `(383,156)`, mapping to `(766,312)` and world `(942,615)`, still cell `(78,68)`.
  Do not call the precomputed `(942,616)` a sampled exact scale2 click world.
- Three exact composition checks per scale are recorded: idle-start,
  arrival-idle and moved-camera-arrival. Compared pixel counts3300/3231/4706 and
  825/792/1182 agree with raw results. Every one calls a forced refresh first.
  The reconstruction uses the producer's own frame; it independently checks
  composition/anchor, not frame selection or native appearance.
- The live frozen producer remains one frame while the controller translates
  `(942,616)->(918,616)` with17/23 moving samples; restoring gives3/4 distinct
  **moving tb_go** frames with multiple columns in row6. This is useful causal
  producer disconnection. It is not a pixel-validated temporal-display ablation
  or identical-direction live trajectory comparison; frozen walks west, restored
  east. No second live-viewer differential is required by this review.
- The headless differential runs one identical NE command and1320 scheduled
  advances (1321 state snapshots including initial). Its recorded fields match
  under active/inactive presentation; active frames23, inactive1, same retained
  route/arrival. Equality is Python tuple equality, not byte serialization.
  Camera is included but follow remains off there; live follow proof is separate.

## Remaining acceptance, not new resource or route scope

1. **Check the scheduled temporal pixels against the selected frame.**
   The r2 plan explicitly requires pixel-checking each claimed displayed sample
   (lines114–125 of the archived r2 plan). `sample_series` only records producer
   `fed_hash` and `display_actor_hash`; `walk_done` and `restored_done` assert on
   producer hashes/columns, never compare the display to the selected resource
   composite. `assert_presentation_drawn` runs only at the three stationary
   checkpoints after forcing refresh. A stale/fixed actor image carried across
   moving terrain could satisfy the producer counts and changing crop hashes.
   This is a concrete observing gap, not proof that production repaint is broken.
   Retain pre-refresh scheduled image/state pairs for the turn, at least two
   distinct walking frames in one moving row, stationary idle and freeze/restore;
   pixel-check every sample used for those acceptance claims at scales1/2.
   Separate forced-refresh composition checks. Capture cheaply and validate
   immutable samples after the window if per-sample reconstruction would stall
   Tk; do not turn verification latency into a new movement clock policy.
2. **Compare occupancy values, not just occupied-cell keys.**
   `differential.py:54` stores `tuple(occupancy)`. `NativeRouteWorld.occupancy` is
   a dictionary mapping `(x,y)` to entity ID (`ground_routes.py:33–49`); iterating
   it omits values. An occupant change at an existing key is invisible. Compare
   detached deterministic cell/value records alongside the existing state fields
   at identical command/ticks. The permanent test uses `_mover_state`, which also
   omits full route, route error and occupancy; it does not repair this gap.
   Preserve the useful existing differential, correct its coverage claim and
   exercise the corrected comparison. No new routing or NPC implementation.

The temporal run also assigns `movement._last_tick = None` before **every** click
(`viewer_verify.py:347`). This selects an existing **port** initialization branch,
not observed native behavior. Production `command_screen` deliberately retains
processed clock for initialized movers (lines203–207). Resetting it changes
controller tick phase, not only presentation phase; the active/inactive headless
differential does not test the live-reset versus retained-clock trajectories.
Treat existing turn sampling as controlled-clock evidence. Complete the normal
consumer acceptance without private mover-clock writes; schedule lightweight
sampling/clicks without blocking refresh/screenshot work. If normal timing exposes
a real presentation/caller defect, repair its cause within the existing contract,
not by suppressing it or installing clock resets as production behavior. Native
animation timing parity is still excluded; no native recapture is needed.

These are one cohesive final acceptance continuation, not three query tasks.
Preserve already supported follow/arrival/idle findings and inherited unchanged
manual/HUD/modal/unsupported-target guards; avoid another broad asset search or
full-suite repetition merely to measure local display behavior. Review at achieved
outcome or the third counted start, whichever comes first; no automatic extension.

## Corrections, operational bottleneck and limits

Product1010 `next_action` incorrectly counts this same start twice as three starts
and calls2/3 the N boundary. Canonical accounting is two unique starts, early
achievement review, not exhausted N. `method_change` says "twice" but enumerates
four harness corrections. Its verification string says1347 evidence files while
the final report says1348; no new validation count was established by this review.
Keep original evidence/report verbatim and correct claims explicitly under default
ownership. Do not replace canonical completed reports or fabricate failed RE IDs
for local harness attempts.

All visual choices remain PORT_ONLY: admitted `l0.p1035_siger` association,
heading-to-row order, per-frame PAD duration policy and feet anchor. No native
actor identity, native animation/camera parity, new terrain/world domain, dynamic
NPCs, combat or full G6 completion. The observed southward return AssertionError
and stopped Tk callback remain carried hazards with unverified cause; do not
suppress them, expand routing or treat a frozen controller as animation success.

The operational bottleneck remains acceptance strength: producer state is being
substituted for displayed-frame identity, despite the prior review's warning.
Follow and idle observations materially improved; this is not a repeated total
failure or grounds to discard the integration. Prefer cheap retained samples plus
deferred comparisons, not another harness framework. No measured speedup or
optimization cycle is justified. Prior composition costs are descriptive only;
usage/time unavailable. Optional UA-C023-ATTACH remains dormant and nonblocking.

## Same-cycle revision and parent handoff

Archive r2 plan, pre-r3 REPORTS/global/user actions verbatim before replacement:
`reviews/archive/RE-C027/task-plan-r2.md`, `reports-before-r3.md`,
`global-plan-before-c027-r3.md`, `user-actions-before-c027-r3.md`.
`revision2-closure.json` supersedes only the plan revision: `cycle_closed:false`.
Recovery: `reviews/transitions/RE-C027-r2-to-r3.pre-revision.json`.
Ready revision receipt: `reviews/transitions/RE-C027-r3-review.json`, written last
following direct hash/accounting and complete canonical report-suffix checks.

Default verifies this revision directly, not closed-cycle `verify-transition` or
`activate`; aligns STATE high-water1010, retains history/all134 lesson identifiers
through Method lesson135, marks C027 r3 N3/2 consumed/one remaining and qualifies
1010's cycle achievement assertion as not yet accepted. Sole NEXT: complete the
remaining actual temporal-display/clock and occupancy differential acceptance.
Only after verified completion resolve pending review under default ownership.
No STATE/status/RESULTS_RU/LOOP/implementation/evidence/run edits by strategist;
no new RE start or reporter. STOP/primary ownership remain live policy checks,
not stale plan prose; only the operator clears STOP. Parent verifies actual model
routing rather than trusting this specialist's label.
