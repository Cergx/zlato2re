# RE-C541 r1/G3 review — superseded before iteration

**Decision: `close_superseded` → RE-C542 r1/G3.** C541 was a paused administrative handoff at both baselines 2656, schema-only N1. There were zero starts, sessions and canonical reports, no iteration range or carry-over, and no C541 reporter is due. Final plan and REPORTS are archived verbatim in `reviews/archive/RE-C541/`. C540's sole result remains acknowledged (marker `2026-12-03T03:14:24Z`, bridge `20261203T031431Z-7605ab4f`); no redispatch.

## Observed behavior and limits

The sole C540 session reached the Load picker and visibly selected second-row `slot1`. The picker call in `runs/iteration2656-c540/drive.py` built its geometry from discovery `report['window']`: 1040×807, versus the 1024×768 client captures. Its `raster_not_client_size` refusal was before the confirm click. The retained pre/post frames accept **selection only** when given independently measured client geometry; C540 did not confirm a load or execute J, live X or Space. This was a false harness refusal, not a keyboard result. C540 preserved saves and tracked settings, reverified scoped HKCU, and exited cleanly. The owned window was already foreground; the activation/wait arm remained unexercised (10 s configured vs 5 s planned). C536 demonstrated the actual-build load control and diary open by HUD click, not J. C532/C534 previously stopped at picker/confirm and C538 at focus: fix the specific consumer boundary rather than change coordinates or input timing again. No measured optimization.

## Successor and handoff

C542 is schema-only at both baselines 2656, N1 under hard max 10, with only 2657 and at most one unattended disposable J-check session planned. No start, geometry fix or launch is authorized now. After explicit operator session authorization, one picker-boundary fix must supply independently measured fresh client geometry for the same owned HWND/PID and actual foreground pair. Offline, the actual route on C540 frames must replace the stale value and accept selection; with a different independently supplied fresh size it must still refuse raster mismatch. A manual re-verdict alone does not qualify the route. No offline failure may proceed to launch.

If qualified, use the proven menu coordinates, independently confirm the loaded slot1 scene, prove one J by the diary-open frame, prove gated X closure, then check one Space without attack. Stop on first refusal with a retained safe frame and actual comparator values; verify saves/settings and owned exit. Review 2657, acknowledge one C542 result after its eventual closure, then pause. No retry, relaunch, carry-over or `/loop`. No new playable/admitted or PORT_ONLY behavior or native/port parity; G3/G4 stay PARTIAL and RL_24/P55/Diary stay parked. `project_complete:false`.

Default independently verifies and binds the strategist bridge, verifies `reviews/transitions/RE-C541-to-RE-C542.json`, aligns the sole Current NEXT without advancing 2656, and applies the administrative handoff only (`reporting:null`). Schema `active`/`execute` does not lift the pause. `UA-C023-ATTACH` stays optional; no operator action is needed while paused.

Scope: `runs/c541-c542/assignment.md`. Retained sources: `reviews/review-RE-C540.md`, `evidence/product-iteration-2656.json`, `runs/iteration2656-c540/live/result.json`.
