# RE-C026 r2 — completed-outcome review after Iteration1008

## Verdict: completed, five starts retained

Close **RE-C026 revision2, G2, baseline/review baseline1003, total N=5**.
All five starts1004–1008 have final reports: research-only, interrupted,
partial, completed, completed. No unfinished start or remaining budget. R1 was
superseded without closing the cycle;1008 now satisfies its unmet actual-consumer
acceptance. This is a genuine outcome close, not a rename to escape exhaustion.
Review/transition work starts no gameplay RE iteration.

## Independent acceptance assessment

Read AGENTS and the cycle workflow explicitly, ran workflow status (review pending),
and inspected active STATE/LOOP/plans/reports/status, product1008, product1007,
the1006/1007 oracle references, both1008 result files, the complete1008 harness,
production command/follow/tick/compositor paths and existing animation interfaces.
Parsed both result event populations and hashed all **20 referenced screenshots**;
each matches its event SHA-256. Visually inspected scale1 `05-camera-moved.png`
and scale2 `08-post-move-arrival.png`: actual terrain, actor, HUD preview, controls
and bounded/PORT_ONLY labels are present. No new game, debugger, Tk session,
test/build/formatter or substantive research was run by this review.

- The real Enable camera follow button changes `(176,294)` to `(176,342)`.
  At both scales, the real Label ground binding calculates the admitted NE detour
  `(73,81)->(76,77)` as `[[74,78],[75,77],[76,77],[76,77]]`, settling at float
  `(915.74755859375,697.521728515625)`, cell `(76,77)`, heading6: the retained
  independent1006 native oracle, not route/position playback.
- The detour alone remains clamped. The supported direct north extension to
  `(76,68)` advances the actor through the production tick and moves the follow
  camera from `(176,342)` to `(176,303)`. This is genuine motion-driven follow,
  not just the initial enable/reacquire jump. Camera x is clamped by scene extent.
- From the moved view, the same displayed point resolves to `(78,68)` rather
  than stale-camera `(78,72)` and arrives at world `(942,616)`, float
  `(942.016845703125,616.586669921875)` at both scales. Scale1 click `(766,313)`
  and scale2 `(383,156)` are interpreted through the scaled production callback.
- The harness temporarily freezes `update_camera_follow` and camera at
  `(176,342)`: the identical click really commands wrong cell `(78,72)`.
  It restores the method **and explicitly restores the previously observed
  `(176,303)` camera** before reissuing the click. That second command reaches
  `(78,68)`. This is an observing wrong-target/restore check, not an uninterrupted
  natural-camera trace through the ablation, and not a native camera comparison.
  The normal extension already independently demonstrates production follow.
- Manual pan changes camera y302->318 and disables follow; re-enable and a
  HUD-band click preserve destination. Both runs record `errors:[]` and
  `clean_exit:true`; Quit is the real button. The unchanged production callback
  retains inventory/dialogue/modal guards. Successful1008 smokes do not exercise
  every modal or blocked-target exclusion;1007 route rejection/ablation and
  existing tests are reused, not claimed as fresh1008 observations.
- Normal-mode stale SW-only docstring/banner/overlay were corrected; the separate
  frozen synthetic control retains its SW-only label. No route, camera-policy,
  occupancy or timing semantics changed in1008. Parent reports21 movement tests
  passing,363 suite tests with the pre-existing unrelated
  `_calculated_retained_kotar_repeat` NameError, and zero evidence-validation
  failures. Those checks were not rerun here and the suite is not described green.

Thus r2's composed detour -> observable camera movement -> world-correct subsequent
command/arrival acceptance is met at scales1/2. Exact per-leg native velocity/turn
parity, native camera behavior and broader world admission remain unestablished.
Native support is one retained scene/frame/target family; occupancy is frozen,
NPCs stationary, actor/HUD imagery proxy and follow explicitly PORT_ONLY.
No native process ran in1007/1008;1006's cleanup is retained evidence, not a fresh
cleanup assertion. G2 and the full game remain incomplete.

## Accounting and operational findings

Preserve1004's in-flight-only result, rejected/occupied staging and tuple/list
normalization repair;1005's operator STOP and counted interrupted start;1006's
settled native result;1007's delivered integration and fixed-camera acceptance
omission;1008's completed acceptance. No report body is rewritten. Archived prose
still says0/4 and the final r2 plan still contains its pre1008 4/5 narrative plus
an older `budgets4` line: canonical markers/header establish **5/5, total N5**.
The final revision and full reports are archived verbatim, not silently repaired.

C023's10 starts and C024's4 without connected consumers remain warnings against
fragmented prerequisite campaigns, not refutations of those features. C026 did
connect matched native inputs to the actual mover, then closed an identifiable
acceptance omission without a native rerun. Keep consumer acceptance explicit in
the next cycle rather than repeating capture, another quadrant or follow polish.
No CPU/speedup or optimization benefit is measured; usage/time unavailable.
No new framework, cache or optimization cycle is justified.

## Successor: RE-C027 r1, G6, N=3

Select **movement-driven, resource-backed locomotion presentation for the RL_5
controlled entity**, replacing that mode's static hero-generator cutout. This is
a distinct independently useful integration outcome, not another directional
route edge or a continuation of blocked travel/audio/admission research.

Evidence for a reachable integration path is concrete: `_player_sprite` currently
loads `engineres\\hero_generator\\main.bmp`; `compose_movement_view` always draws
that unchanged sprite; `movement_tick` only refreshes on movement/camera change.
`scene_render` already exposes PAD action geometry and CSX frame decoding through
`pad_record`, `person_grid`, `person_frame` and `person_cell_for`. Reuse these
selectively, but do not mistake their comments/helpers for proven entity1 visual
identity, row/facing order or locomotion pacing. The current helper documents
row-major fill order as a port assumption; its clock is not automatically the
correct walk clock. No new binary-address claim is made by this source inspection.

One explicit packaged visual exemplar with usable idle/walk frames is sufficient;
its admission and any unproven phase/direction/clock policy must be visibly
PORT_ONLY. Native entity-to-appearance recovery is not a prerequisite for this
presentation subset and must not be fabricated. Establish the resource geometry,
usable frame/anchor inputs and supported mapping, connect actual mover phase and
heading to the real compositor/tick, then demonstrate turn/walk/arrival-idle,
changed direction, stationary frame advancement, post-follow commands and an
observing presentation ablation at scales1/2. Never feed animation back into
movement, use one global elapsed index that walks across facing rows, or replace
the actor with an unrelated moving screenshot. No full animation graph, combat,
equipment, NPC simulation, draw-order campaign or new routing is required.

N3 covers dependent input/policy closure, production integration and actual
consumer proof, not three queries or a quota. Implement reachable support in the
same start; review early only at the protocol triggers. No native rerun is required
for PORT_ONLY policy acceptance. C017/C020/C023/C024/P382/Ivlis/checkpoint campaigns
stay paused. Optional `UA-C023-ATTACH` remains dormant; no user assistance needed.

## Archives, activation and parent alignment

Final r2 plan/full reports/pre-successor global/user actions are byte-identical
archives under `reviews/archive/RE-C026/`; closure records completed5/5 with all
qualifications. R1 revision archives/receipt and C025 activation stay immutable.
Write ready `reviews/transitions/RE-C026.json` last, after validated successor
files, archive hashes and report reset; pre-transition recovery retains originals.

Default must independently `verify-transition --receipt reviews/transitions/RE-C026.json`,
preserve STATE high-water1008/history/lessons, correct stale active-summary4/5
prose, mark C026 completed/archived, and align its sole NEXT to C027's bounded
resource/phase/heading presentation integration. Activate only after verification;
then dispatch exactly one fresh closed-C026 results reporter, supplying archived
r2 plan/full reports/closure, this review and products1006/1007/1008 plus the1008
scale1/2 results. Do not start Iteration1009 in this review invocation. STATE,
workflow status, RESULTS_RU, LOOP/policy, implementation and evidence are unchanged
by the reviewer; parent owns activation/reporting and verifies actual routing.
