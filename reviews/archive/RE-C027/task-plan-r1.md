<!-- re-plan {"cycle_id":"RE-C027","revision":1,"status":"active","type":"resource-backed locomotion presentation integration","global_milestone":"G6","baseline_iteration":1008,"review_baseline":1008,"N":3,"latest_review":"reviews/review-RE-C026.md"} -->

# RE-C027 — Make the RL_5 controlled entity visibly turn, walk and idle

## Coherent outcome, baseline and budget

Replace the RL_5 controlled entity's static hero-generator cutout with
**resource-backed locomotion presentation driven by its actual calculated
movement phase and facing**. A real ground command must visibly select walking
frames/facing, arrival must return to idle, and a changed-direction command
must update presentation while movement and follow/current-camera input remain
unchanged. Resource decoding, contact sheets or a standalone animation window
are intermediate, not completion.

**G6; baseline/review baseline1008; N=3 unique substantive starts, 0 consumed.**
Count failed, interrupted and research-only starts. Dependent work below is an
outcome path, not three one-query milestones or a quota; implement reachable
support within the same start. No substantive start in the review/transition
invocation. Default verifies/activates the transition, dispatches one closed-C026
reporter and waits. Editorial failure stays durably pending without blocking
valid successor work within budget, as the workflow protocol allows.

RE-C026 r2 genuinely completed in1004–1008 at **5/5 starts**. Native command-time
inputs, NE indirect route and settled arrival feed the actual mover/viewer;
the supported north extension moves PORT_ONLY follow and a subsequent command
is world-correct at scales1/2. Final review/archives/receipt:
`reviews/review-RE-C026.md`, `reviews/archive/RE-C026/`,
`reviews/transitions/RE-C026.json`. No routing continuation is selected.

## Existing producers, consumers and labels

- `replay/input_play.py:_player_sprite` loads the static
  `engineres\hero_generator\main.bmp`; `compose_movement_view` draws that sprite
  at the controlled entity. `movement_tick` currently refreshes for movement/
  camera changes, not a dedicated stationary animation change.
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
writes only under disposable/work. Operator STOP, UAC confirmation and one
milestone per external invocation remain. No model-map/policy changes, `/loop`,
fabricated native state or new user approval gate. Dormant optional
`UA-C023-ATTACH` does not block this independent route.

## Transition and factual handoff

Default independently verifies `reviews/transitions/RE-C026.json`, preserves
STATE high-water1008/history/lessons, marks C026 completed/archived5/5, corrects
its stale4/5 summary and aligns its sole NEXT to the bounded C027 visual-input/
phase/facing integration above. Activate only after verification, then dispatch
one fresh closed-C026 results reporter with the archived r2 plan, complete
reports, closure, final review and selected1006/1007/1008 evidence. Do not rewrite
owner files or treat R1 supersession as a separate closed cycle.

Parent owns workflow pending/ack status and verifies actual specialist routing.
No Iteration1009 or native/runtime research is started in the review invocation.