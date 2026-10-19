<!-- re-plan {"cycle_id":"RE-C027","revision":2,"status":"active","type":"resource-backed locomotion presentation integration","global_milestone":"G6","baseline_iteration":1008,"review_baseline":1008,"N":3,"latest_review":"reviews/review-RE-C027-r1.md"} -->

# RE-C027 — Make the RL_5 controlled entity visibly turn, walk and idle

## Coherent outcome, baseline and budget

Replace the RL_5 controlled entity's static hero-generator cutout with
**resource-backed locomotion presentation driven by its actual calculated
movement phase and facing**. A real ground command must visibly select walking
frames/facing, arrival must return to idle, and a changed-direction command
must update presentation while movement and follow/current-camera input remain
unchanged. Resource decoding, contact sheets or a standalone animation window
are intermediate, not completion.

**G6; baseline/review baseline1008; N=3 unique substantive starts, 1 consumed
(Iteration1009); two remain.** Count failed, interrupted and research-only starts.
Iteration1009 delivered the production integration and five composed phases at
scales1/2; its achievement claim is qualified by `reviews/review-RE-C027-r1.md`.
The original consumer acceptance remains open: follow was never enabled, scale1's
two restored frames are walk plus idle, and turn/stationary temporal repaint
proof is incomplete. Same outcome, same cycle/baseline/N; no budget reset,
successor, closed-cycle reporter or native recapture. Checkpoints are dependent
work, not three queries or a quota. No substantive start in this review invocation.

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

### Revision2 acceptance correction after1009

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


## Review, stops and scope boundaries

Review at achieved outcome or N3, materially invalidated route/scope, necessary
protected-file change, or repeated equivalent failures with no useful in-plan
alternative. Default may repair local asset/query/harness issues and follow
required input producers within this target without per-step review. Do not
consume three starts merely to separate input, code and smoke bookkeeping.
No automatic extension, new cycle per missing animation edge or silent reduction
to a static visual swap.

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
No further version selection is pending. STOP remains and only the operator may
clear it; activation does not resume RE. RE-C027 r2 remains N3, starts[1009]1/3,
NEXT1010 unchanged, with the acceptance and real Sol/Luna/lifecycle gates above.
The4.19.4 Goal continuation failure is retained history, not the current blocker:
`runs/omo-autonomous-setup-20261019/strategist-followup-decision.md`.
No local patch/adapter, accounting mutation, new revision, transition or reporter.

## Revision recovery and factual handoff

Review: `reviews/review-RE-C027-r1.md`. Verbatim r1 plan/pre-r2 reports/global/user
actions and revision-only closure are under `reviews/archive/RE-C027/`.
Recovery: `reviews/transitions/RE-C027-r1-to-r2.pre-revision.json`.
Ready in-cycle receipt: `reviews/transitions/RE-C027-r2-review.json`.
Verify hashes/accounting directly; **do not use closed-cycle verify-transition
or activate**, reset reports, rename the cycle or dispatch a reporter. Historical
C026 close/activation/reporting remain unchanged.

Default preserves factual STATE high-water1009/history/lessons, qualifies the
achievement claim as delivered integration with consumer acceptance open, and
aligns active C027 r2 N3/1 consumed/two remaining and its sole NEXT to the
coherent turn/temporal/follow/current-camera verification above. Resolve pending
review only after revision verification under default ownership. Correct stale
C0264/5 prose without rewriting its archived records. No STATE, workflow-status
or RESULTS_RU edit by strategist; parent verifies actual routing. No new RE in
that review invocation. The operator-authorized control-policy correction permits
subsequent sequential iterations under one verified official native long-running
driver once explicitly selected and activated; STOP/ownership boundaries remain.
The historical4.19.4 failure does not revoke that authorization;4.14.1 is now selected.
These control-wording
corrections change no outcome, revision, N, starts, reports or pending markers and
create no transition or reporter. The r2 receipt remains historical evidence of
the reviewed acceptance revision, not a hash of these later control-wording edits.