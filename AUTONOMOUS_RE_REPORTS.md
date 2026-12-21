<!-- re-reports {"cycle_id":"RE-C636","revision":2,"review_baseline":2886,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2883, "iteration_id": "Iteration2883", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:26:48.845736+00:00"} -->

<!-- re-report {"iteration": 2883, "iteration_id": "Iteration2883", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "0301c426164af1dac147e1fc8a1ac4d5c54e72797accb00759c113934edf9d36"} -->
Retained-dump check (r1 leg 1, first half): the C622 hit log runs/re-2821/observer/hits.jsonl (4832 PUMP records) carries ecx (the sheet object), fields +0x2c/+0x30/+0x3c, count, array, mask and r0-r19 record entries - but NOT [this] or [this+0x40]. The sub-object vtable therefore cannot be read from retained data; the plan's fallback, one bounded disposable session extending the C622 observer, is required (positive control available: count 30 at L20 vs 20 at L19). Limits: no live session run in this iteration; vtable address, slot targets and the 30->20 drop remain open. No port change. evidence/rl5-c636-retained-dump-check-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2884, "iteration_id": "Iteration2884", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:27:55.766442+00:00"} -->

<!-- re-report {"iteration": 2884, "iteration_id": "Iteration2884", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "692bafec3fe1294695535d1af0d3183c8ac62832891b024a20f2bea4662ad934"} -->
Observer extension prepared: runs/re-2884/ObservePump.cs is a verbatim copy of the C622 pump source (runs/re-2820/ObservePump.cs, original untouched) with ONE edit - the PUMP dump block also emits v0 = [obj] (owner vtable) and v40 = [obj+0x40] (sub-object vtable) beside the existing fields. No build or live run in this iteration; the next step is the rebuild plus one bounded disposable session, then RVA normalisation and the slot decompiles vs the C621 container. Positive control: count 30 at L20. Limits: v0/v40 not captured yet; the 30->20 drop remains unexplained. No port change. evidence/rl5-c636-observer-extension-prepared-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2885, "iteration_id": "Iteration2885", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:29:37.535320+00:00"} -->

<!-- re-report {"iteration": 2885, "iteration_id": "Iteration2885", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "84f022303a8c9b36c20bb13061958db611137d0f9414caaf9cfe09e1aee88413"} -->
Observer extension BUILDS: csc (Framework v4.0.30319, C# 5) -platform:x86 compiles runs/re-2884/ObservePump.cs with no errors into runs/re-2885/ObservePump.exe (51.5K, same size class as C622's build). Gotchas recorded: through bash the //platform form is rejected (use -platform), and relative paths were mangled (absolute Windows paths work). No live run in this iteration - the bounded disposable session capturing v0/v40 is the next step. Limits: v0/v40 not captured; 30->20 drop unexplained. No port change. evidence/rl5-c636-observer-built-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2886, "iteration_id": "Iteration2886", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:30:43.814570+00:00"} -->

<!-- re-report {"iteration": 2886, "iteration_id": "Iteration2886", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "e38a1f2a61f09f94aca03a64be3f4a81095dafe3ff1f64040a246efdd48e281e"} -->
Capture driver prepared: runs/re-2886/capture.py = the C622 driver with exactly two substitutions - the observer exe runs/re-2885/ObservePump.exe (the v0/v40 build) and the output dir runs/re-2886/observer; the points file (14007fb0 558BEC6AFF68) and the <pid> <seconds> CLI are unchanged (diff shows only 2 lines). No game launched in this iteration: the live session is the next stage and the C622 launch recipe must be re-read first. Limits: v0/v40 not captured; 30->20 drop unexplained. No port change. evidence/rl5-c636-capture-driver-prepared-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2887, "iteration_id": "Iteration2887", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:34:38.616458+00:00"} -->

<!-- re-report {"iteration": 2887, "iteration_id": "Iteration2887", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "b8dcdfbdeef76795355c1072a97575e6a65410334d9a509ddfd24cf3f02ca576"} -->
Offline bind (r2 first leg, static half): of the 35 triple-field container writers exactly one (FUN_140358d4) is table-referenced - at 0x14092ee8 inside the .data1 table 0x14092ed8, whose twelve dwords are ALL code pointers - so slot 0x10 = FUN_140358d4, exactly the slot FUN_14007e20 dispatches with this+0x40. The sub-object vtable is a strong CANDIDATE 0x14092ed8 (no other writer is table-referenced in .rdata/.data/.data1). Limits: the live instance was not read, so the table is not proven to be the sub-object's; FUN_140358d4's body is not yet decompiled; the 30->20 drop remains unexplained. No port change. evidence/rl5-c636-vtable-slot-bind-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2888, "iteration_id": "Iteration2888", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:36:11.211328+00:00"} -->

<!-- re-report {"iteration": 2888, "iteration_id": "Iteration2888", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "7c211d7729ed52e1f82d753962a50b2b46e969defd980c3c175e975796560896"} -->
Slot-0x10 bind check REFUTES the 0x14092ed8 candidate: FUN_140358d4 (body [140358d4, 14036255]) is __thiscall with FOUR arguments (this, param_1, param_2, param_3) while FUN_14007e20's dispatch passes exactly ONE (this+0x40); its only 0x44 access is a stack local (local_20 + 0x44 = 0), not a container write on this. The 2887 intersection was coincidental. Limits: the live sheet instance's vtable is still unread - the bounded disposable session is the only remaining route; the 30->20 drop remains unexplained. No port change. evidence/rl5-c636-slot-bind-refuted-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2889, "iteration_id": "Iteration2889", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:37:14.545261+00:00"} -->

<!-- re-report {"iteration": 2889, "iteration_id": "Iteration2889", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "1eb93d673c2b46d63eddedce3661e138e762115e5c9c4c543bbc54462655c566"} -->
Live-leg scoping: the launcher CLI is bound - tools/_native_menu_input.py --steps takes comma-separated KEY, SCAN:KEY, CLICK@x:y*count, BURST@x:y*15, HOVER@x:y, DOUBLE@x:y, with --interactive-seconds keeping the game alive for a concurrent observer attach. The live session itself was NOT executed: the exact picker click coordinates for slot1 at L20 and the attach timing inside the interactive window are not pinned in this cycle. Ready: the extended observer exe, the driver, the CLI contract. Limits: no game launched (a half-run could leave the WOW64 guest alive, which the project forbids); v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c636-live-leg-scoped-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2890, "iteration_id": "Iteration2890", "cycle_id": "RE-C636", "started_utc": "2026-12-21T14:38:15.012856+00:00"} -->

<!-- re-report {"iteration": 2890, "iteration_id": "Iteration2890", "cycle_id": "RE-C636", "outcome": "partial", "body_sha256": "6692e24cfb6111bffa09466f1aa8de3d28c4d43bb7de7f0ec7efa443d6806406"} -->
Live recipe pinned (from skill://zlato2re-picker-navigation): main menu (760,240) Играть -> (175,720) Загрузить; picker page II rows pitch 88 at y=142/230/318/406/494/582 (rows 5-6 unclickable), load button (618,693); variant saves go into runtime/disposable/work/game/Saves AFTER GAME_WINDOW_READY (a launch reset wipes them) and stale extras must be deleted between loads; the sheet opens on ХАРАКТЕРИСТИКИ after a held I; close via WM_CLOSE then verify the work tree. Remaining gap: a scripted orchestration staging the save between the launcher's picker clicks (--steps has no inline sleep or file copy) before the observer attach. Limits: no game launched; v0/v40 uncaptured; 30->20 drop unexplained. No port change. evidence/rl5-c636-live-recipe-pinned-20261221.json.
<!-- /re-report -->
