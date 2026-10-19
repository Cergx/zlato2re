# RE-C027 r3 — acceptance review after Iteration1011

## Verdict: acceptance incomplete; same cycle open, N3 exhausted

Iteration1011 materially closes the scheduled turn/walk/idle pixel link, ordinary
retained-clock observation and occupancy-value differential. **Do not close C027
as completed:** the explicitly required scheduled-display-linked freeze/restore
ablation is still absent. The live ablation runs, but still asserts producer
hashes only. This is an acceptance gap, not a demonstrated production defect.

RE-C027 remains revision3, G6 resource-backed locomotion presentation integration,
baseline/review baseline1008, N3, **3/3 unique starts:1009,1010,1011**. All three
have one canonical completed report, with valid body hashes; no unfinished or
unreported start through STATE1011. Local harness corrections are not extra IDs.
No revision4, budget extension, cycle close, successor, activation, report reset
or reporter is authorized by this review. The plan explicitly forbids extending N
to escape missing acceptance; this review honors that boundary rather than
silently weakening the gate or manufacturing a fourth uncounted verification run.

## Verified result and limits

Read the required project/workflow files, active state/plans/reports/status,
assigned evidence, complete1011 viewer/differential scripts, both results and
selected production/regression code. Ran workflow status and read-only artifact/
accounting/hash analysis; inspected ae7a52b's file scope. No runtime, tests/build,
agents, staging or commit. Existing suite failures were not rerun.

- Both viewer records:23 events, no errors, clean exit. All16 screenshot hashes
  match. Inspected scale1 follow-enabled and scale2 moved-camera-arrival images:
  actor, terrain/HUD, PORT_ONLY labels and enabled follow are visible.
- `display_probe` copies sprite/crop bytes and compositor inputs on the Tk thread
  without yielding or forcing refresh. `presentation.frame()` is production's
  supplier; `holder['frame']` is also supplied to the Label's PhotoImage. Exact
  agreement supports selected-sprite-to-viewer-fed pixels, not desktop readback
  of every sample or independent resource/frame selection.
- Reconstruction faithfully uses `compose_movement_view`: actor, then supported/
  occupancy/route/destination overlays, viewport crop and scale. The entire
  anchor crop is compared exactly, with no marker exclusions. Using the retained
  sprite does not weaken this composition check or establish native appearance.
- Walk22/28 samples and idle130/130 at scales1/2: zero mismatches/forced refresh.
  Walk includes turn samples; moving tb_go row7 cols4/5 and row6 cols6/7 each have
  two pixel-linked frames. Idle at915,697 shows12 fed/display frames per scale.
- Ordinary clock is preserved: settling uses real idle ticks, no private clock
  write. Scale1 has one held-position turning sample at882,733, heading1->25,
  after73.76ms blocking click work; scale2 has three after29.46ms. Facing-change/
  held-position/target-row8 is honest; multi-sample/native timing is not proven.
  Blocking refresh is a sampling limit, not proof of no performance defect.
- Differential: both sides have1321 snapshots, initial plus1320 identical
  advances. Sorted cell/occupant values agree, including18 non-empty entries;
  active feeds23 frames, inactive1. Equality is Python tuple equality, not byte
  serialization. Regression `_occupancy_records` also includes values; unlike
  the run differential, `_mover_state` still omits full route/error.
- Follow/current-camera continuity and retained arrival oracles remain supported.
  Scale2's intended766,313 becomes event-scaled766,312/world942,615, still cell
  78,68; do not call precomputed942,616 the exact sampled click coordinate.


## Unmet gate and factual corrections

The active plan lines147–150 expressly include **frozen/restored temporal
behavior** in the per-sample pixel check. `verify_display_pixels` has exactly two
callers: `walk_done` (line605) and the stationary idle callback (line649).
`frozen_done` (767–786) and `restored_done` (796–816) never call it. Their criteria
remain `walking window feeds >=2 distinct frames`, driven by `fed_hash`, not
scheduled displayed pixels. A renderer that ignores a restored producer can
still satisfy those ablation assertions. Normal walk/idle pixel agreement does
not substitute for deliberately disconnected/restored display acceptance.

Both1011 sessions actually repeat that weaker ablation: frozen16/20 total
samples with15/19 moving samples and one fed frame; restored20/20 total samples
with3/4 distinct moving frames. Thus product1011 `verification.ablation` saying
it was "Not repeated" is inaccurate. It was repeated, but not upgraded to the
required display-linked acceptance. The frozen/restored sample byte probes are
local to their callbacks and are not serialized in viewer-result.json; terminal
screenshots cannot reconstruct their temporal history. No retained artifact
inspected here supplies the missing comparison.

Preserve evidence/reports; explicitly qualify product1011/STATE's complete-item1
delivery claim. Correct1320(active)/1321(inactive) to1320 advances/1321 snapshots
on both sides and “byte-identical” to tuple-equal. Assignment validator1349/0
conflicts with product/report1348/0; no final validator log is in the inspected
run directory, and this review establishes neither count independently. Focused
11-pass and suite374/unrelated dialogue-subset NameError are producer reports.

Appearance association, heading rows, pacing and feet anchor remain ADMITTED/
PORT_ONLY, RL_5-only under the retained1006 input. No native identity/animation/
camera parity or G6 completion. The southward indirect-replan assertion/stopped
Tk callback remains separate with unverified cause. No ownership/protected-input
violation is apparent in inspected commit/harness scope; no external-write audit.


## Required ownership action

- Default preserves STATE1011/history/all135 lesson IDs through136 and all three
  canonical starts/reports. Qualify claims above. Sole NEXT: **C027 r3 acceptance
  blocked at exhausted N3 by missing display-linked freeze/restore proof; no
  further substantive start authorized.** Record this completed review and keep
  continuation blocked under pending-status ownership; do not spin reviewers.
- Missing technical action: pixel-check both frozen/restored windows through the
  existing verifier and derive the same temporal criterion from validated
  display output: fail frozen with motion live, pass restored at both scales.
  This needs new consumer evidence; this receipt authorizes no fourth start,
  uncounted rerun, budget extension, criterion reduction or renamed edge cycle.
  No user launch/PID/native capture is needed.
- Review-only blocked disposition, **not a plan revision or cycle transition**.
  Active owner files and previous archives/receipts stay byte-identical; their
  pre1011 accounting is historical, not another allowance. No replaced plan,
  archive/reset, genuine close, successor or closed-cycle reporter inputs.
- Receipt: `reviews/transitions/RE-C027-r3-disposition.json`. Verify hashes
  directly, never `activate`/`verify-transition`; no pending reporting. Parent
  verifies actual specialist routing/usage, not the role label.

Operational failure: positive observations improved, but mutation acceptance
remained producer-only after two reviews distinguished it from display evidence.
Preserve the integration, not its unsupported success label. No speedup/new
performance baseline or optimization cycle. UA-C023-ATTACH stays dormant;
UA-OMO-VERSION fulfilled. No new user approval gate, STOP/harness change.
Usage/time unavailable.
