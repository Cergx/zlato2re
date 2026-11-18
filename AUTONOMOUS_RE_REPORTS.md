<!-- re-reports {"cycle_id":"RE-C290","revision":3,"review_baseline":2125,"N":2,"latest_review":"reviews/review-RE-C290-r2.md"} -->

# Active autonomous RE iteration reports

RE-C290 r3/G2/N2 — fresh-opening dialogue admission;
baseline2123; review baseline2125; next2126; review by2127 before2128.

<!-- re-start {"iteration": 2124, "iteration_id": "Iteration2124", "cycle_id": "RE-C290", "started_utc": "2026-11-17T23:46:37.253419+00:00"} -->

<!-- re-report {"iteration": 2124, "iteration_id": "Iteration2124", "cycle_id": "RE-C290", "outcome": "partial", "body_sha256": "95dc3e574535080598a09fe4b73f1b5c3f503149831ac38a075c70ecbc8aa367"} -->
# Iteration2124 — Fresh-opening dialogue admission research

The C289 native run shows Kotar's opening dialogue automatically displayed after the fresh-start accept; pointer answers advanced through the pages whose narrative matches port pages16546,12711 and15151. The fresh `PlacedTerminalSession` at the same l1_3 entry3354,643 instead has no view after `walk_enable()` and requires explicit `open()`, which then produces those same pages. The fresh entry/reply1/farewell tests pass 3 OK13.818s.

The native opening trigger is not bound: the accept drag at847,724 and an authored intro script are indistinguishable in the retained screenshots, and no caller evidence was acquired. The calculated journey panel is an explicitly calculated/debug surface with explicit Open, while checkpoint/resumed sessions have distinct contracts, so auto-opening a page would invent an unproven trigger and change explicit/manual entry. No product change was made.

Missing join: native fresh-opening dialogue trigger/caller and equivalence between native world UI and the calculated panel. Research-only; PORT_ONLY. Native movement/trigger parity remains unbound. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2125, "iteration_id": "Iteration2125", "cycle_id": "RE-C290", "started_utc": "2026-11-17T23:51:18.584577+00:00"} -->

<!-- re-report {"iteration": 2125, "iteration_id": "Iteration2125", "cycle_id": "RE-C290", "outcome": "partial", "body_sha256": "d7fdcb55a545e64c1daec7a6c55595575ddcb69f281e01d94d41a9e40589e73f"} -->
# Iteration2125 — Accept-to-page state gate and caller search

In two independent native runs the page detector returned False on the char-page frame and True on the immediately post-accept gameplay frame from the same run. Run230829 step1 SHA256 `a5f30c2c54d93a3c7d6d1f652ca29c91f03e4dff562e592e83da9d8ee017266a`, step2 `a404e8aea2dc6b84f7f6bd777178fa76378f8272b96653c04560c524d13f449d`; run231152 repeats step1 and step2 `87d04579ac022d007f06b6d5235c0daad9c204dec553a2d7560a2bd753a34236`. This binds the first page to the accept transition rather than to any page before accept, but it does not identify the caller.

`scripts\persons\l1_3.p1_kotar.scr` is 2458 bytes SHA256 `0fbfcdacff0d1af9755ff1c94042d389f93d5481ffc20da637d854c5a807295a` and contains no dialogue/say/message/page directive, so the packaged person script does not expose the auto-opening caller. No level caller was bound. The fresh port session remains page-free after `walk_enable()` and explicit `open()` produces pages16546/12711/15151; fresh entry/reply1/farewell tests remain 3 OK14.065s.

Because the native caller and the equivalence of native world UI to the calculated panel remain unbound, no automatic opening was implemented and explicit/manual/loaded entry stays unchanged. Missing join: native fresh-opening caller and surface equivalence. Research-only; PORT_ONLY; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2126, "iteration_id": "Iteration2126", "cycle_id": "RE-C290", "started_utc": "2026-11-18T00:05:02.085916+00:00"} -->

<!-- re-report {"iteration": 2126, "iteration_id": "Iteration2126", "cycle_id": "RE-C290", "outcome": "partial", "body_sha256": "6f2b6dcc4f4ec05b4fdde9c00dc0edccac065796491999aba42bdeace81de5c9"} -->
# Iteration2126 — Kotar caller census and execution limit

An exhaustive package census found every `L1_3.P1_Kotar` reference in `levels.pak`/`scripts.pak`: the SEF `scr_dialog`, `core.scr`'s `RS_IsPersonExistsI` and `RS_StartDialog`, `init.scr`'s person-state/delete calls, and three dialogue-graph members. Only `core.scr` starts a Kotar dialogue, under `MainQuest==0`, `dialog1==0`, and Kotar/Hero existence, setting `dialog1=1` and calling `RS_StartDialog("L1_3.P1_Kotar","L1_1\L1_3.P1_Kotar.D1.age")`.

`GoldenLand.exe` and `Client.dll` contain neither the Kotar actor string nor the dialogue key; `Server.dll` contains the `RS_StartDialog` symbol/string but no Kotar actor/key. The native fresh accept immediately yields the Kotar page, and with no other packaged or engine Kotar caller found this is consistent with the `core.scr` call executing. It remains an inference from caller census plus observed page; no native callstack or engine invocation was observed.

Iteration966 already binds the same exact SEF/core call to the strict calculated consumer; its explicit **Start admitted Kotar** GUI smoke produced generation1 keys16546/13649 and remains PORT_ONLY. No product change was made: the intended admitted Kotar consumer is the explicit Start control, while the calculated journey panel is a distinct explicit surface. Remaining divergence is automatic native invocation versus explicit Start UI, not a page-identity mismatch. PORT_ONLY; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2127, "iteration_id": "Iteration2127", "cycle_id": "RE-C290", "started_utc": "2026-11-18T00:06:10.954563+00:00"} -->

<!-- re-report {"iteration": 2127, "iteration_id": "Iteration2127", "cycle_id": "RE-C290", "outcome": "partial", "body_sha256": "815d3a846123228127fbb24bddeb6f4a671df0dd6beba786aee76c09c5923a32"} -->
# Iteration2127 — Current admitted-consumer exposure check

An adapted real viewer smoke launched `--play l1_3` and attempted `Start admitted Kotar`; the button lookup found zero matches. `input_play.py` creates that button only when `movement is None and not calculated_journey_available`; for l1_3 with levels the calculated journey path is available, so the current viewer exposes the journey panel instead. The retained iteration966 explicit Start smoke is therefore historical and does not represent the current l1_3 entry surface.

The fresh terminal session still opens pages16546/12711/15151 explicitly and passes the fresh entry/reply/farewell tests. `core.scr` remains the bound Kotar caller, with native page consistent with its execution but not callstack-proven. Auto-opening the calculated journey panel would invent a current UI admission, so no product change was made.

Missing join: the current admitted/automatic fresh-start consumer surface under the calculated journey condition. Research-only; the viewer probe failed on the absent button, so no screenshot. PORT_ONLY; UNMEASURED.
<!-- /re-report -->
