<!-- re-reports {"cycle_id":"RE-C316","revision":5,"review_baseline":2189,"N":2} -->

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

<!-- re-start {"iteration": 2188, "iteration_id": "Iteration2188", "cycle_id": "RE-C316", "started_utc": "2026-11-20T09:17:14.614819+00:00"} -->

<!-- re-report {"iteration": 2188, "iteration_id": "Iteration2188", "cycle_id": "RE-C316", "outcome": "completed", "body_sha256": "a3b5a5ad8fd8ca59986634b50555ec6ceb81b5c7552d9dce94b64177286bce1a"} -->
# Iteration2188 — Ground retarget registers its timer before publishing B

A ground motion with steps now registers the 1200 ms timer before any candidate frame preparation. A registration refusal therefore restores the A goal/motion token without ever composing or installing B. If preparation refuses after registration, the candidate timer is cancelled and the saved A PhotoImage/goal/token are restored directly. Actor/exit publication and the C309 re-arm path remain unchanged.

The matched old-build split remains pinned (`acba1139…`): A live `after#2` while B's goal/patch were painted over it. In the repaired run the B registration refusal produced zero B prepares and zero recovery redraws, retained A's exact photo, `after#2`, goal, patch (yellow13 x778,y123) and left B's patch0; A advanced on its own schedule. A second B attempt then refused in photo preparation *after* its timer registered: the pending `after info` set was unchanged (candidate cancelled), A's token/photo/goal/patch stayed live, and the status named the preparation refusal. The same B click finally retried from A's presented `3870,583`, retired A (`after#3` unpending), advanced B once to `3834,583` cell319,64, and Priest5224→568 closed with earned progress and bracelet1019/1 preserved.

Artifact `c316-retarget.json` SHA `f2b11432…`; run OK attempt1 wall37.6 s. PORT_ONLY; generated gated Tk events (`when=now` for synchronous fault delivery). Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2189, "iteration_id": "Iteration2189", "cycle_id": "RE-C316", "started_utc": "2026-11-20T09:27:02.765147+00:00"} -->

<!-- re-report {"iteration": 2189, "iteration_id": "Iteration2189", "cycle_id": "RE-C316", "outcome": "completed", "body_sha256": "bdb4d4b8e5bd5ff29460d2fc1adc5a2436e9bb60db8d209760b327605e4fea80"} -->
# Iteration2189 — B is installed only after its timer and frame are ready

For a ground route with steps, publication now registers the 1200 ms timer first, prepares the candidate frame through a goal override while A's token/goal remain installed, and only then installs B's goal and motion token. A registration refusal never composes or installs B; a preparation refusal cancels the timer and restores A's photo. Late begin for r4 is disclosed.

The r3 build showed the defect at registration: `token_is_a=false`, goal cell B319,64, while A was still shown (`c316-prefix.json` SHA `fb7a7804…`). In the repaired r4 run the same B registration refusal reported A's token, A's goal cell324,68 and A's photo all still installed at the registration call, with zero B preparations and zero recovery redraws; A retained `after#2` and its yellow patch, B stayed unpainted, and A advanced on schedule. A preparation-photo refusal after registration left the pending `after info` set unchanged (candidate cancelled) with A's photo/goal/token usable. The same B click then retried from A's `3870,583`, retired A (`after#3` unpending), advanced B once to `3834,583` cell319,64, and Priest5224→568 closed with earned progress and bracelet1019/1 preserved.

Artifact `c316-retarget.json` SHA `cd42deab…`; run OK attempt1 wall37.8 s. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2190, "iteration_id": "Iteration2190", "cycle_id": "RE-C316", "started_utc": "2026-11-20T09:40:13.803840+00:00"} -->

<!-- re-report {"iteration": 2190, "iteration_id": "Iteration2190", "cycle_id": "RE-C316", "outcome": "completed", "body_sha256": "af84a1466a9281f18766723cf0b98e69f422fa22a6c7da24b2f95c0d75f82185"} -->
# Iteration2190 — Ticks reject a different motion token

`journey_motion_tick` now receives the motion token that scheduled it and returns immediately when that token is not the current panel token. Every initial and re-arm `after(1200)` registration passes the token. Ground timer-before-frame order, the local goal override and all refusal boundaries are unchanged. Late begin for r5 is disclosed.

Against the r4 build, manually dispatching A's captured stale callback against a live MOVING B advanced B from index0/`3894,595`/events1/`after#8` to index1/`3894,583`/events2/`after#9` (`c316-token-prefix.json` SHA `dc3466c5…`). A current-token positive control executed manually advanced A index1→2 with a real re-arm. After the repair, the same stale A dispatch against MOVING B left B's index, XY, events and `after#9` exactly unchanged; B then advanced on its own registration to `[3834,583]` cell319,64 and Priest5224→568 closed with earned progress and bracelet1019/1. At B's registration refusal A's token, goal cell324,68 and photo were all still installed (`b_prepare=0`); at the preparation-photo refusal the pending `after info` set stayed `[after#4, after#5]` and A's photo/token/goal remained usable.

Artifact `c316-retarget.json` SHA `844c7176…`; run OK attempt1 wall49.7 s. PORT_ONLY; manual foreign dispatch is labeled separately from ordinary Tcl delivery, generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->
