# RE-C395 r1 early review — REVISE APPROACH; one final consumer start

**Decision: `revise_approach` → RE-C395 r2/G2/N1.** Keep baseline2406 and set review baseline2407. Canonical partial start/report2407 remains preserved (cycle1/10; final interval2408,1/1). No failed, interrupted or unfinished start remains. The nine unused ceiling starts do not transfer. `acceptance_met:false`; G2/G4 and `project_complete:false`.

## Actual behavior and retained proof

- `run_port_only_scene_switch` validates the exact T38 helper before mutation, then installs its destination scene/Player. On success it resolves `_approachable(scene)` and level-wide text from L3_2, or clears both for an unsupported area (`replay/input_play.py:4541-4588`). `run_port_only_approach` refuses before movement when no current context exists (`:4657-4670`).
- `PORT_INSTALL_OBSERVER` receives the actual installed state/scene/Player. `tests/test_c395_destination_context.py` observes L3_2, entry `(24,154,7)`, a non-null Player and actor coordinates; the recorded affected result is14 tests OK8.844s. This is PORT_ONLY, not native T38 parity.
- The retained population check is only `person_count > 0`; it is not an exact pre/post population comparison. The actor-coordinate assertion compares values derived from the same handoff, not a separately observed destination action.
- C393 still verifies stale-trigger refusal through the helper/labels and checks the captured helper return. C395 adds direct install observation, but no test yet moves or pans that installed Player, and no stale current-area gesture has been driven through the production widget.

## Necessary correction before acceptance

`open_placed_here` still requests `configured_area_save_inputs('RL_5')` and `placed_session_inputs('RL_5')` after the production scene has become L3_2 (`replay/input_play.py:4823-4833`). R1 therefore does not complete the destination dialogue boundary. The remaining work is not verifier-only: bind that path to a supported L3_2 source or refuse before session-input read, page publication, teleport or state delta.

Ordinary arrow handling already calls `player.step` and pan already changes `viewport['offset']` (`:4995-5061`, `:3094-3111`), but consumer acceptance must observe the same installed Player and current viewport rather than infer it from source.

## RE-C395 r2 executable outcome

Use the one remaining start2408 to finish the destination guard/binding and prove the actual production-widget consumer in a distinct background-safe mocked-mainloop child:

1. Exercise ordinary movement on the installed Player and pan on the current viewport; retain exact before/after positions and prove pan does not move the Player.
2. Drive destination approach/dialogue with supported current-L3_2 inputs, or observe an explicit pre-mutation refusal. Stale L3_1 seed/text/session input must produce no cross-area teleport, page or state delta.
3. Retain stale T38 refusal with complete pre-install state, same-button valid retry, installed scene/Player/entry, declared snapshots, PID/argv/actions/streams and pre/post source/resource hashes. Gate before root/Toplevel creation and every pump/wait; no foreground activation or physical pointer.
4. Review at2408. Close COMPLETED only for this installed control context and intended-consumer proof; otherwise close PARTIAL at the first missing source predicate. Do not manufacture a third start.

Reuse `tests/test_c395_destination_context.py`, `tests/test_c393_viewer_handoff.py`, `tests/test_c393_exact_edge.py`, `tests/test_travel.py`, `replay/input_play.py` and existing widget-child patterns. No native game/DXWnd/Procmon launch, UAC wait, new save schema, generalized travel, native parity, P55/Vega/Konal, quest/Diary installation, commerce, combat or speculative optimization. User assistance is not required. Optimization is UNMEASURED.

## Default handoff

Preserve `Iteration: 2407`, mode, STOP, ownership, role mappings, canonical start/report2407 and searchable STATE history. Record **RE-C395 r1 reviewed; r2/G2/N1 active at1/10**: destination L3_2 install/context observation and no-context approach refusal landed, while movement/pan, stale-gesture and destination dialogue consumer proof remain incomplete. Verify `reviews/transitions/RE-C395-r1-to-r2.json`, align STATE/NEXT, then apply `revise`; no `activate`, REPORTS reset, cycle rename or reporter. Sole NEXT: **RE-C395 r2/G2/N1 — next2408, review by2408: finish current-L3_2 dialogue/refusal binding and prove movement, pan, approach/dialogue and stale-context no-mutation through the actual background-safe production widget (PORT_ONLY).**

Assignment context: HEAD `422b16f9c5`; evidence2407 validator failures0 over2736 files as supplied, not rerun. Evidence2407, current source/tests and the immutable finish body were inspected. This review ran no test, build, game, debugger, input or capture.
