<!-- re-plan {"cycle_id":"RE-C536","revision":1,"status":"active","type":"bounded unattended native menu control","global_milestone":"G3","baseline_iteration":2653,"review_baseline":2653,"N":1,"latest_review":"reviews/review-RE-C535.md","execution_status":"bounded","authorized_starts":1,"authorized_game_sessions":1,"game_launch_allowed":true,"game_launch_condition":"actual_build_menu_resource_client_layout_and_C534_frame_controls_PASS_and_exact_HEAD_preflight_and_live_unattended_gates","planned_game_sessions":1,"next_iteration":2654,"review_by_iteration":2654,"carry_over_starts":0,"carry_over_sessions":0,"reporter_required":true} -->
# RE-C536 r1/G3 — Bounded unattended native menu control

Both baselines 2653; N1, sole iteration and review deadline **2654**.
One pass, at most **one unattended disposable session**, conditional
on all pre-launch gates. No retries, relaunch, extension or carry-over.
Authorization: `runs/c535-c536/assignment.md`. Review: `reviews/review-RE-C535.md`.

## Outcome and acceptance

Prove that a source-derived click confirms the selected second-row
`slot1` and independently loads its scene. In that same session prove
one safe HUD click with no camera scroll, then one safe key with a
visible result. The offline result is a launch gate, not live acceptance.

## Ordered gates

1. **Entry.** Default verifies and binds the strategist bridge execution,
   verifies `reviews/transitions/RE-C535-to-RE-C536.json`, aligns STATE at
   2653 and activates C536 (`reporting:null`). C535 was administrative;
   no C535 reporter or C534 redispatch. Apply live STOP, ownership, pause
   authorization and workflow/accounting checks, then record
   `python tools/re_workflow.py begin --iteration 2654` before substantive work.
2. **Offline source and frame proof.** Resolve `save_load_menu.scr` as
   consumed from the actual disposable session build's resources. Record
   member provenance and digests, and cross-check decoded data against
   the consumed bytes; a separately extracted or legacy copy is not the
   authority. Bind Load confirmation to dialog object **2** and its
   rectangle; bind second-row `slot1` to the actual Client layout formula,
   including row index and origin. Stationary screenshot patches can
   anchor geometry; they are not buttons. Carry resource/layout → client
   → capture raster and screen transforms explicitly, with actual bounds,
   origin and offset. On the pinned C534 picker frames (`live/01-picker.png`
   and `live/02-picker-selected.png` under `runs/iteration2653-c534/`),
   show the derived row and confirm rectangle aligned to the drawn controls.
   Record a derived confirm point inside both the object rectangle and the
   drawn button; reject client `(693,656)` specifically on confirm geometry
   for that same valid picker/transform. Historical `(618,693)` is a
   cross-check, not an input constant. Reuse the C534 picker gate against
   the retained frames; distinguish selection from focus and from load.
   Do not rely on the stale saved `picker-gate.json` digest. Unbound source,
   ambiguous mapping, wrong-row acceptance or geometry refusal means **no
   launch**.
3. **Exact-build gate.** Preflight the exact invocation and closure to be
   launched; compare committed code to HEAD Git blobs, distinguish
   normalized blob identity from raw launch hashes, and independently
   verify new committed blobs. Exclude foreign edits or prove equivalence
   on the exact consumed surface; preserve them byte-for-byte. Pin the
   driver, imports and dependency versions, executable/DLLs, DXWnd
   executable/profile, config, actual menu resource and frame references.
   The launcher self-checks the pins and refuses drift before launch.
4. **One live pass.** Only with both offline gates green and current
   unattended, idle, foreground/owned-window and geometry gates valid:
   open Load, select `slot1`, and confirm the selected row on a fresh
   frame before issuing one direct click at the mapped object-2 point.
   Retain the first safe frame immediately after release; do not wait
   for the scene comparator to save it. Require a separate loaded-scene
   observation against the retained successful load comparator (C520/C528);
   packet insertion or a closed picker is insufficient. Only after scene
   confirmation, click one prequalified non-actor HUD control away from
   scroll edges; show its visible response and stable pre/post camera
   landmarks. Then send one known safe key once and show its visible
   response, not merely insertion. No separate Space or combat test.
5. **Stop and close.** At the first unmet condition, withhold all later
   inputs. Save that frame and exact refusal reason; if a fresh capture is
   unsafe, retain the last safe frame and state why no new frame was taken.
   Record gate observations, save census/hashes, and verified owned-runtime
   cleanup (including any unverified restoration). Finish 2654 by actual
   outcome, review and close at 2654 to a paused handoff. Verify and
   acknowledge exactly one C536 result with a fresh parent-clock
   `recorded_utc`, then stay paused. No further work scheduled.

## Boundaries

Use only `runtime/disposable/work` as writable game runtime. Preserve saves,
authoritative/legacy inputs and foreign edits. No actor clicks, attacks,
damage capture, debugger or product/port changes. No gameplay, admission,
PORT_ONLY or parity claim beyond observation; effects unmeasured unless
measured. G3/G4 stay PARTIAL; RL_24/P55/Diary stay parked. No `/loop`.
Mode, STOP, owner and roles unchanged; `project_complete:false`.
No user action required; `UA-C023-ATTACH` stays optional.
