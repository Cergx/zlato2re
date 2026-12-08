<!-- re-reports {"cycle_id":"RE-C316","revision":2,"review_baseline":2186,"N":2} -->

# Active autonomous RE iteration reports

RE-C316 r1/G2/N3 — Calculated Journey ground-retarget initial timer recovery.
Baseline and review baseline 2185; first start 2186, review by 2188 before 2189.
C315 final r1 and the 2185 start/report are preserved in `reviews/archive/RE-C315/`.

<!-- re-start {"iteration": 2186, "iteration_id": "Iteration2186", "cycle_id": "RE-C316", "started_utc": "2026-11-20T08:58:07.365904+00:00"} -->

<!-- re-report {"iteration": 2186, "iteration_id": "Iteration2186", "cycle_id": "RE-C316", "outcome": "completed", "body_sha256": "fc1d29a46f971ace813f261eee4093a11c9a30a3a646995b3b64ac0c6b15abb7"} -->
# Iteration2186 — Refused ground retarget keeps A's marker and live timer

When an initial ground-retarget timer registration refuses, `journey_publish_motion` now restores both `ground_goal` slots to the pre-publication A goal, restores the A motion token, and repaints the retained A frame. No candidate timer exists; actor/exit scheduling, C309 re-arm, zero-step and travel semantics are untouched.

The matched old build showed the split: A was MOVING at index1 with live `after#2`, but after B's initial registration refusal the goal was B cell319,64 and the frame painted B (yellow13) while A's patch was gone (yellow0) — `c316-prefix.json` SHA `acba1139…`. After the repair the same synchronous B click retained A's token/after#2, A goal and frame (A yellow13 at x778,y123; B yellow0), with no callback escape. A then advanced on its own schedule to index2, making the former `after#2` unpending. Retrying the identical B click from A's presented `3870,583` retired A (its then-live `after#3` unpending), started B from that position and advanced it once to `3834,583` cell319,64; the final frame showed only B's marker (yellow13, A yellow0). The ordinary Priest marker then opened5224 and offered568 closed with checked owner/overrides/ordered requests/diary/rows and bracelet1019/1 preserved.

Artifact `c316-retarget.json` SHA `6730aa2e…`; fixed run OK attempt1 wall39.8 s, prefix run 12–14 s. PORT_ONLY; generated gated Tk events with the fault click delivered `when=now`. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2187, "iteration_id": "Iteration2187", "cycle_id": "RE-C316", "started_utc": "2026-11-20T09:11:12.916137+00:00"} -->

<!-- re-report {"iteration": 2187, "iteration_id": "Iteration2187", "cycle_id": "RE-C316", "outcome": "completed", "body_sha256": "9240d88ccb333a770fc32dc26d5072021ae78711546cf6974a9df42e16c063e2"} -->
# Iteration2187 — Refused ground retarget restores A's installed photo directly

The scheduling-refusal branch for a ground retarget now restores the pre-publication `PhotoImage` object and image size together with the saved A goal and motion token, instead of invoking `prepare_journey_panel()` for recovery. There is no fallible second redraw, and no candidate timer is registered. Actor/exit scheduling and all prior contracts are unchanged.

The matched old-build split remained as pinned: A MOVING with live `after#2`, while the rejected B goal cell319,64 and its marker were painted over A (`c316-prefix.json` SHA `acba1139…`). In the repaired run the same synchronous B click was executed with a recovery `compose` guard that would raise if invoked: it was never called (`redraw_calls=0`), the panel kept the exact A PhotoImage object, A's patch stayed yellow13 at x778,y123, B's stayed0, and A retained its token/`after#2` with no callback escape. A then advanced to index2, making `after#2` unpending. The same B retry started from A's presented `3870,583`, retired A (then-live `after#3` unpending), advanced B once to `3834,583` cell319,64, and the ordinary Priest marker played5224→568 with earned owner/overrides/requests/diary/rows and bracelet1019/1 preserved.

Artifact `c316-retarget.json` SHA `b40f88de…`; fixed run OK attempt1 wall38.6 s. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->
