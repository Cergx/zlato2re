<!-- re-plan {"cycle_id":"RE-C027","revision":4,"status":"active","type":"resource-backed locomotion presentation integration","global_milestone":"G6","baseline_iteration":1008,"review_baseline":1011,"N":2,"latest_review":"reviews/review-RE-C027-r3.md"} -->

# RE-C027 — Make the RL_5 controlled entity visibly turn, walk and idle

## Coherent outcome, baseline and budget

Replace the RL_5 controlled entity's static hero-generator cutout with
**resource-backed locomotion presentation driven by its actual calculated
movement phase and facing**. A real ground command must visibly select walking
frames/facing, arrival must return to idle, and a changed-direction command
must update presentation while movement and follow/current-camera input remain
unchanged. Resource decoding, contact sheets or a standalone animation window
are intermediate, not completion.

**G6; cycle baseline1008; review baseline1011; revision4; N=2 unique substantive
starts in the next review interval (1012–1013), 0/2 consumed.** The cycle retains
all three starts1009/1010/1011 and their canonical completed reports, including
prior unsupported achievement claims qualified by reviews. No unfinished or
unreported high-water through STATE1011. Hard cycle maximum10; seven starts
remain overall, but this revision authorizes only two before the next review.
Review/setup adds no RE start. `decision: extend_budget`: the existing verifier
and consumer path can close the one remaining ablation gap without a new method.
1009 delivered integration;1010/1011 materially delivered normal consumer proof.
The original outcome/acceptance below remains unchanged, not reopened or reduced.

RE-C026 r2 genuinely completed in1004–1008 at **5/5 starts**. Native command-time
inputs, NE indirect route and settled arrival feed the actual mover/viewer;
the supported north extension moves PORT_ONLY follow and a subsequent command
is world-correct at scales1/2. Final review/archives/receipt:
`reviews/review-RE-C026.md`, `reviews/archive/RE-C026/`,
`reviews/transitions/RE-C026.json`. No routing continuation is selected.

## Existing producers, consumers and labels

- Iteration1009 replaced the RL_5 `_player_sprite` cutout with
  `EntityPresentation`, loaded once from the admitted idle/walk resources and
  observed by `movement_tick`/`compose_movement_view`. Presentation frame changes
  now request repaint; other modes intentionally retain the static bitmap.
- `replay/ground_movement.py:GroundMovement` already produces selected entity,
  heading, turning/moving/arrival state and processed movement clock. Preserve
  native-supported command, turn-before-walk, float accumulation, route and
  clock contracts; visuals observe them, never write back.
- `replay/scene_render.py` already exposes `pad_record`, `person_grid`,
  `person_frame` and `person_cell_for`; reuse relevant existing resource and
  caller-owned PAK conventions instead of a second decoder/animation framework.
  `replay/csx.py` decodes sheets; `replay/person_script.py` resolves declared
  visual resource names. Inspect actual selected assets, not only helper comments.
- Existing PAD geometry/frame helpers do **not** by themselves establish the
  controlled entity's native appearance, direction-row/mirror order, anchor
  interpretation, phase reset or walk pacing. The row-major crop is already
  documented as a port assumption. Do not apply the helper's sequencer timing
  blindly to locomotion, or advance one global index across direction rows.
- One explicitly admitted packaged visual exemplar with usable idle/walk sheets
  is enough. Identify exact archive keys/geometry and supported anchors. Mark
  its association with entity1 and any unproven direction/phase/clock policy
  **PORT_ONLY**, visibly and in evidence/docs. It is not native actor identity
  or native animation parity. Natural entity-to-art recovery is not required
  to execute this independently useful presentation subset.
- Reuse C026's admitted `iteration1006-northeast-detour-command` world input,
  route/arrival oracle and actual viewer launch surface. Default snapshot,
  frozen synthetic control, manual camera and follow remain distinct.

## Dependent work and observable acceptance

1. **Close only the visual inputs/policy needed by the real mover.**
   Select one shipped visual family with valid idle/walk frame geometry through
   existing resolvers, retain exact resource provenance and usable frame/anchor
   expectations, and establish the supported phase/facing/clock mapping.
   Source-backed parts and explicit PORT_ONLY choices must be separate. Do not
   infer animation identity from placement order or borrow another scene's actor
   identity. No broad corpus census, full PAD/animation graph or native actor
   loader is needed. Absent/invalid selected inputs must fail explicitly, not
   silently replace the visual with unrelated art or a success placeholder.
2. **Integrate presentation through production movement/render/tick callers.**
   The actual controlled entity's phase/facing selects the correct supported
   idle/walk row and frames; turning updates facing without invented movement.
   Arrival/retarget have explicit visual transitions and deterministic bounded
   timing. Continue stationary idle advancement when its selected resource has
   multiple frames, without inventing world ticks. Decode required sheets once
   per admitted resource rather than reopening/decoding full atlases per frame.
   Keep native world position, tick clock, routes, occupancy, camera and click
   resolution independent of all visual choices. Update affected callers,
   behavior regressions and launch/coverage docs; remove the obsolete static
   cutout path for RL_5, preserving intentional static use in other modes.
3. **Exercise the actual intended consumer, not a contact sheet.**
   In fresh real Tk RL_5 sessions at scales1/2, send ground commands through the
   real binding and observe initial idle, turn/facing, multiple walk frames,
   arrival-idle and a changed-direction subsequent command. Show distinct
   stationary idle frames if the admitted sequence has more than one.
   Use an already-supported route/extension to exercise follow/current-camera
   command continuity without changing routing. Retain composed actor crops/
   frames plus phase/facing/frame/anchor records tied to actual production state;
   expect exact resource pixels/feet placement under the declared policy.
   Deliberately freeze/disconnect the presentation producer: visible-frame/state
   acceptance must fail, then pass after restore. Compare movement-state sequences
   with presentation active/inactive at identical command/tick inputs; native
   route/float/heading oracle remains unchanged. Preserve default/manual follow,
   HUD/modal exclusions and unsupported target rejection. Close owned Tk and
   temporary instrumentation; leave no test-only override in production.

**Completed means:** normal RL_5 gameplay renders the admitted resource-backed
controlled entity with observing phase/facing/frame transitions, arrival/next-
command continuity, actual scale1/2 consumer proof and an observing ablation.
A frame API, advancing NPC/global animation constant, sprite swap with no phase
connection, test-only renderer, or newly recorded native capture alone is not
completion. PORT_ONLY presentation is the selected deliverable, not a claim of
recovered native appearance, row ordering, pacing or animation parity.

### Historical revision2 acceptance correction after1009

Preserve the delivered `replay/entity_presentation.py` integration and admitted
`l0.p1035_siger` idle/walk resource policy. Do not repeat asset recovery or add
a new movement quadrant. Complete the original acceptance coherently:

- In the actual scheduled Tk viewer at both scales, retain turn-in-place
  heading/presentation with unchanged world position, at least two distinct
  walking frames during one translating phase/row, and distinct stationary
  idle frames at identical position. Sample normal automatic repaint before
  forced refresh; otherwise a broken repaint trigger can pass composition checks.
- Enable the real follow control; use C026's supported detour/north extension
  to move camera, then command/arrive world-correctly from that moved view with
  presentation active. Keep default/manual/HUD/modal/target guards separate.
- Freeze only presentation and require the same temporal acceptance to fail
  while world motion remains live; restore and pass. Filter walking-frame counts
  to moving tb_go samples, not an idle transition. Pixel-check each claimed
  displayed sample rather than labelling an end-of-window check "each frame".
- Compare active/inactive movement at identical command/tick inputs, including
  float, route/index, heading, clock, occupancy and camera. Preserve retained
  native route/arrival oracles; do not infer native appearance or animation timing.
- Independent reconstruction currently validates composition using the producer's
  own frame; keep decoder identity/policy checks separate. Document feet anchor
  as existing port convention, not recovered native alignment. Preserve the
  1009 evidence/report and explicitly correct overclaims rather than rewriting them.

No new runtime defect is established by these missing observations. Repair code
only if this acceptance exposes a real in-scope defect. The observed southward
return assertion remains a carried movement hazard, not permission to suppress
exceptions, extend routing or declare a frozen world successful. Its proposed
occupancy-replan cause is unverified; preserve its traceback and source limitations.

### Historical revision3 acceptance qualification after1010

The original outcome/criteria above are unchanged, not reduced. Preserve the
1009 integration, both completed reports,1010's real follow/current-camera and
stationary automatic-repaint evidence, and the retained native arrival oracles.
Do not repeat resource recovery, add a quadrant or invent an animation graph.

- Capture scheduled display/state pairs BEFORE forced refresh. Pixel-check every
  sample used to claim turn-in-place, >=2 moving `tb_go` frames in one row,
  distinct same-position idle frames and frozen/restored temporal behavior at
  scales1/2. Producer-frame hashes and changing moving-crop hashes alone are
  insufficient. Capture cheaply and compare retained immutable samples after
  the window if reconstruction would stall Tk. Keep forced-refresh composition
  and decoder/policy checks separate; no native appearance upgrade.
- Complete normal consumer acceptance without writing private mover clock
  state.1010 sets `_last_tick=None` before each click; that is controlled-clock
  evidence, not the ordinary retained-clock path. Its headless differential
  compares active/inactive producers, not clock-reset versus normal trajectories.
  Use nonblocking input/sampling. Fix production only if a real in-scope defect
  is exposed, preserving its existing command/tick contracts.
- Retain the identical-command/tick headless comparison, but include detached
  deterministic occupancy cell/value records, not `tuple(occupancy)` dictionary
  keys alone. Preserve float, route/index/error, heading, clock and camera
  comparison. Align the existing regression's claimed coverage with what it
  actually snapshots; no second live-viewer differential or new test framework.
- Preserve already supported follow/arrival/idle findings and inherited
  unchanged guards; correct1010 overclaims explicitly, never rewrite canonical
  reports. Product1010's three-start/N-boundary wording double-counts1010;
  actual accounting is2/3, one remains. No new substantive work in this review.

Those were the r3 interval's remaining criteria.1011 materially delivered the
normal scheduled pixels, ordinary clock and occupancy-value differential, but
the frozen/restored criterion remains open. Its old prohibition on extension is
superseded only by the explicit revision4 decision below; no automatic extension.
The southward assertion remains a separate carried hazard.

### Revision 4 — display-linked frozen/restored temporal acceptance

Decision: **extend_budget**, same cycle/outcome; **N=2** to the next review,
review baseline1011. This finite interval covers one focused consumer proof and,
if needed, an in-scope harness correction. It is a ceiling, not a two-step quota:
request review immediately when acceptance is achieved, otherwise after1013.

Only the remaining gate is selected. Reuse
`runs/iteration1011-r3-verification/viewer_verify.py` and its existing
`display_probe` / `verify_display_pixels` path with the retained1006 world input
and admitted `l0.p1035_siger` policy. In fresh real Tk RL_5 sessions at scales1
and2, deliberately freeze only presentation while production world motion stays
live, then restore it. Pixel-check **both** frozen/restored windows through
`verify_display_pixels`; capture scheduled display/state pairs before forced
refresh and retain the per-sample comparisons. Derive the temporal criterion
from that validated displayed output, not `fed_hash`/selected-frame counts or
moving-terrain crop hashes alone: frozen must fail animation acceptance while
the entity actually translates; restored must pass with at least two distinct
moving `tb_go` frames in one row at each scale. Exact composition can match the
single frozen frame while temporal acceptance correctly fails. A renderer that
ignores the restored producer must not pass. Preserve the ordinary retained clock
and existing compositor draw order; deferred comparison may avoid stalling Tk.

Do not repeat delivered acceptance items as new work, re-open resource recovery,
add a quadrant/framework, require native recapture or invent frame-selection/
native-animation parity. Carry forward normal turn/walk/idle, follow/current-
camera continuity, occupancy-value differential and retained route/arrival proof.
Keep their labels and all canonical reports/evidence; explicitly qualify earlier
ablation overclaims. Repair production only if this proof exposes a real in-scope
defect. Close owned Tk/instrumentation and preserve reproducible output under
project_root. No runtime defect or speedup is established by the missing proof.


## Review, stops and scope boundaries

Review at achieved outcome or the N2 interval checkpoint, materially invalidated
route/scope, necessary protected-file change, or repeated equivalent failures
with no useful in-plan alternative. Default may repair local harness issues and
follow required inputs within this target without per-step review. A completed
review must decide extend, revise, or honestly close-and-reselect; default verifies
and applies it. N exhaustion/incomplete acceptance/changed approach are not user
blockers. Keep all starts; at10 total only honest closure and re-selection are
allowed. No automatic extension, renamed edge cycle or acceptance reduction.

No new movement quadrant, terrain/world admission, dynamic NPCs, formation,
combat/equipment sprites, full animation graph, draw-order/occlusion recovery,
native camera parity, save format, generic VM or new framework. C017/C020 L1_3,
C023 travel, C024 voice/transport, P382/Ivlis, checkpoint polish and repeated
farewell/item conformance stay paused. Native launch is not required for this
explicit PORT_ONLY outcome; any separately justified native observation still
uses existing standing authorization and ownership/screenshot/cleanup rules.

Do not claim a speedup. Observe a fixed representative render/sequence baseline
and changed cost if the integration adds material per-frame work; report measured
comparison or honest unmeasured limits. This is presentation integration, not an
optimization cycle. No broad cache/telemetry system or full-suite repetition
just to observe a local animation is required.

Resolve host paths through `automation.host_paths`; protected inputs stay
immutable and all intentional outputs stay inside project_root. Game/runtime
writes only under disposable/work. Operator STOP and explicit UAC confirmation
remain. Under one operator-authorized verified official native long-running driver,
finish/report/verify/clean up/commit each separately begun iteration, then re-read
live status/NEXT and continue without a new user command at ordinary milestones.
Keep only current-iteration todos. At N/early-review boundaries wait for real Sol
review and verified revision/transition; after genuine archived closure/activation
wait for real Luna reporting and acknowledgement before the corresponding next
continuation. Preserve all counts/pending state; an ordinary milestone does not
complete the overall objective. STOP, explicit native stop, a genuine user-required
blocker or unrecoverable workflow/provider failure halts continuation without retry
spin; optional help does not. The native driver supplies continuation, not RE
scheduling or STOP enforcement; raw abort/Esc alone is not a verified native stop.
No model-map changes, OMP `/loop`, fabricated native state or new user approval gate.
Dormant optional `UA-C023-ATTACH` does not block this independent route.

**Current harness selection (2026-10-19):** the operator selected official
OmO4.14.1 native `/ralph-loop`, now pinned and activated in the existing isolated
project profile. Effective configuration/native command registration and a real
working-profile STOP-to-`/cancel-ralph` diagnostic were checked: cancellation was
logged and loop state removed. The retained isolated proof observed two automatic
continuations and193.07 seconds idle after native cancellation; see
`docs/OPENCODE_GOAL_VERIFICATION.md` and
`runs/omo-4.14.1-activation-20261019/strategist-activation-decision.md`.
No further version selection is pending. The activation retained STOP and did
not resume RE; check live STOP/primary ownership before any substantive start,
and only the operator may clear STOP. RE-C027 r4 preserves1009–1011; next possible
iteration1012 after default verifies/applies this revision and live gates pass.
The4.19.4 failure remains historical:
`runs/omo-autonomous-setup-20261019/strategist-followup-decision.md`.
That harness activation created no adapter, RE start, revision or reporter.

## Revision recovery and factual handoff

Completed review: `reviews/review-RE-C027-r3.md`; its unchanged disposition is
`reviews/transitions/RE-C027-r3-disposition.json`. It rejected full acceptance,
not the materially delivered integration. This authorized limited revision adds
the executable extend decision; it does not rewrite that historical review.

Verbatim final r3 plan and pre-r4 reports are archived at
`reviews/archive/RE-C027/task-plan-r3.md` and `iteration-reports-pre-r4.md`;
`revision3-closure.json` supersedes only revision3, `cycle_closed:false`.
Ready receipt: `reviews/transitions/RE-C027-r3-to-r4.json`, written last.
R1/r2 archives/receipts and historical C026 close/activation/reporting stay intact.
REPORTS changes metadata only;1009/1010/1011 starts, bodies and hashes stay verbatim.

Default preserves STATE high-water1011/history/all135 lesson IDs through136;
align active summary and sole NEXT to r4, baseline1008/review1011,N2,
0/2 interval starts and3/10 cycle starts retained: complete display-linked
freeze/restore at scales1/2 with motion live. Verify using `verify-revision`,
then apply using `revise` under default status ownership. Do not use closed-cycle
`activate`/`verify-transition`, reset REPORTS or dispatch a reporter.
No STATE/status/RESULTS_RU edit, RE start or routing self-certification by strategist.
Standing official-driver authorization/live STOP/one-primary gates still apply;
this revision neither clears STOP nor launches a primary or adds a user gate.