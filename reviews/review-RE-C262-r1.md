# RE-C262 r1 review — 2026-11-16, Iteration2071

## Decision

**REVISE_APPROACH, same cycle, r2/G2/N3.** Keyboard usability is implemented and useful PORT_ONLY; original intended-consumer acceptance is incomplete. No closure, new cycle, REPORTS reset or reporter. Baseline2070 and the one COMPLETED2071 start/report remain; its late begin is explicitly preserved. Review baseline2071, next2072, review by2074 before2075; cycle1/10, nine ceiling starts remain. N is a maximum, not a quota.

## Independently inspected behavior and discrepancy

Read AGENTS.md, cycle protocol, LOOP, current STATE/NEXT, plan/REPORTS/status, evidence2071, source/test, retained boundary.json and actual moved/fresh PNGs. Workflow status is review_pending. Source commit observed: 8da80825e, `Add journey keyboard controls`. No game, tests, build, formatter, research, agents, staging or commit executed by reviewer.

- `replay/input_play.py:5678–5741` binds journey Toplevel arrows/M/Return/current selectable ordinals, uses actual-window admission, consumes noneditable action events with `break`, and tracks held/released keys with FocusOut clearing. Same current journey session, not a second mover.
- `tests/test_tk_journey_panel.py:699–737,1109–1154,1192–1209,1488–1514` uses Win32 keybd_event with per-event control/foreground/no-new-input checks. Real clear Up3546,487→3546,475, M refresh, held-repeat suppression, release/opposite, Control refusal, reached compose-call restoration and same-key retry, editable digit, Return and held offered1 are supported at exercised scope. Carried owner/scalars/requests/diary/rows and Inventory/Journal are retained. PNGs show current map and usable fresh choices; not native parity.
- **Original criterion1 incomplete:** open-page refusal at1041 is `act('Step right')`; map-shown blocked refusal at1236 is `act(step_labels[blocked_direction])`. `act` at692–697 calls Button.invoke. Neither exercises an OS-delivered arrow in those states. The report/evidence wording “arrow during the priest page” overstates that acquisition. Preserve canonical2071; default appends a factual correction rather than rewriting it.
- **Original criterion3 incomplete:** Restart movement at1466 also calls `act(step_labels[restart_direction])`; its map at1458/1475 comes through the Local map button. Later Return/digit are real, but no post-Restart arrow or M proves rebinding to the new walker. Correct the “keys operated the new walker/map” claim similarly. Identity/new-walker behavior must be observed on the real key path, not inferred from widget success.
- Parent XY is sampled at1135, after the first arrow/M; later held/Control checks compare only XY. No complete pre-sequence parent camera/dialogue preservation witness is present. Source `break` supports isolation by inspection, not a complete runtime proof of criterion1. Capture available parent Player/camera/dialogue state before the key sequence; require a real Player rather than conditional None pass. No repo-wide verifier/declaration campaign.

Criterion2 supported at exercised keyboard/Entry/held-digit scope; criterion1 and3 partial. FocusOut reset is source-inspected, not an acquired real focus-loss/re-entry scenario. Parent reports gated5/5 in79.648s and narrow9 collected/4 UI skips/5 executed OK29.594s; reviewer did not rerun. Full suite unrun. Optimization UNMEASURED; no measured performance baseline or speedup.

## Necessary dependent completion

Keep the same fitted journey/action authority. Replace the three button-only acceptance edges with gated real arrows and use real M after Restart. Retain map-derived key/direction, pre/post live walker identity/XY, photo/choice identity and current status; match blocked/open-page refusal unchanged, and demonstrate Restart keys change only the new walker. Establish parent Player/camera/dialogue baselines before real actions and compare after. Keep the already reached arrow-fault immediate released/repressed retry, offered Return/digit continuation, carried progress, Entry/modified distinction and Inventory/Journal. Exercise safe focus loss/re-entry if needed to close the original held-state contract; release injected keys and never weaken desktop gates. Local consumer/source fixes remain authorized; no need for another review per local obstacle.

This is the original outcome, not an old-cycle proof finalizer. The bottleneck is substituting widget dispatch for named key-path acceptance and compressing those distinctions into evidence prose, not missing geometry/input infrastructure. One focused joined acquisition may finish it; do not manufacture three starts. If route becomes materially invalid or outcomes are achieved, review early; otherwise review by2074. Preserve current canonical artifacts in their own directory; new acquisitions use fresh paths.

## Limits and parent application

PORT_ONLY Tk keysym usability, not native scan-code/layout, occupancy, collision, navigation, animation or physical-input parity. C217/C254/C258/C259/C261 gaps and all prior verdicts remain frozen. No whole milestone/project completion, new subsystem, native experiment, user prerequisite or optimization claim. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled. STOP/mode/ownership/roles/LOOP unchanged.

Parent verifies bridge exact role/definition identity/execution/actual usage/nonempty result, then verify-revision and revise (NOT activate). No reporter. STATE stays Iteration2071; append the widget-versus-key/parent-baseline correction without changing report/evidence bytes or lesson high-water. Pending NEXT names revision verification; after apply NEXT names C262 r2/G2/N3, next2072/review by2074, same keyboard-playable journey outcome. No user-only blocker.
