# RE-C394 r2 final review — CLOSE PARTIAL; select post-T38 destination controls

**Decision: `close_partial` → RE-C395 r1/G2/N2.** Keep C394 baseline2403 and final review baseline2406. All three canonical partial starts/reports2404–2406 remain preserved (final interval2405–2406,2/2; cycle3/10). No failed, interrupted or unfinished start remains. The seven unused ceiling starts do not transfer. `gameplay_target_met:true`, `acceptance_met:false`; G2/G4 and `project_complete:false`.

## Actual behavior and retained proof

- Start2405 replaced the invalid historical-manifest scan with a fresh `monitored_run.prepare()`. `tests/test_c394_native_preflight.py:48-65` requires that run's own `awaiting_procmon_uac` manifest, run-local PML path and helper before any owned launch. The trusted-tool UAC confirmation is genuinely user-only; no bypass, game launch, foreground change or input occurred. This is not active-capture proof yet.
- Native receiver identity, mapped T38 hit-test, `WD_LoadArea`, L3_2 arrival and native actor landing remain unobserved. No native/port differential was possible.
- `replay/travel.py:316-357` still stages the exact supported Player at `L3_2_e_L3_1 (24,154,7)` after edge/domain/entry/blocked validation. `replay/input_play.py:4556-4559` assigns the returned scene/player only after success; `:4620-4625` now titles a supported port Player honestly. The recorded affected result is15 tests OK6.546s.
- The r2 viewer test improves the helper assertions but still does **not** directly observe the production closure. `tests/test_c393_viewer_handoff.py:52-94` captures `exact_t38_handoff`'s return and checks that object; removing the production `scene`/`player` assignments would not fail it. `scene.persons` being nonempty is not an unrelated-population preservation comparison. Evidence2406 and the canonical report therefore overstate direct production-consumer acceptance; preserve them verbatim and narrow the claim here.
- Canonical report body hashes for2405/2406 are `0bf7fb2b...`/`417c5ef5...`; current finish-body files hash `a1c2504a...`/`1d269874...`. The archive preserves the canonical markers and records current file hashes separately. No report is rewritten to hide the mismatch.

## Operational assessment

C392 and C394 spent separate starts on pre-launch ordering defects. R2 correctly collapsed capture setup into the native attempt, then reached the real UAC boundary. Do not authorize another gate-only or blind native start. C393/C394 also repeated a helper-result-versus-production-closure verification gap; the successor must observe actual installed consumer state. No optimization baseline or benefit was measured; optimization is UNMEASURED.

## RE-C395 executable outcome — post-T38 destination control context

The installed Player is usable source state, but the surrounding PORT_ONLY action context remains source-bound to L3_1: `port_only_seed`/`port_only_text` are not rebound at `replay/input_play.py:4556-4563`; `run_port_only_approach` still consumes the old seed against the current scene at `:4632-4649`; generic placed admission still requests RL_5 session inputs at `:4791-4801`. This is a source-visible risk, not yet a claimed runtime defect.

1. **2407 — bind and repair the destination action context.** Resolve supported L3_2 approach/dialogue inputs from current packaged state, or refuse unsupported actions before mutation. Keep ordinary arrow movement and pan bound to the installed Player/current viewport. Observe the actual production scene/player, not only the helper return; if no existing state surface suffices, use one narrow shared production install seam rather than a test-only hook.
2. **2408 — actual background-safe production-widget acceptance.** In a distinct mocked-mainloop child, invoke the real T38 button, retain stale refusal/same-button retry, and observe installed L3_2 scene/Player and exact entry. Exercise ordinary movement/pan and the destination approach/dialogue action: valid current-area behavior or explicit no-mutation refusal. Inject the stale source-context case and prove no cross-area teleport/page; retain complete before/refusal/retry/arrival snapshots, PID/argv/actions/streams and pre/post source/resource hashes. Gate every pump/wait; no foreground activation or physical pointer.
3. **Review at2408 or earlier achieved acceptance.** Close COMPLETED only for the installed post-T38 control context and intended-consumer proof. Close PARTIAL at the first missing source predicate; do not manufacture a third start.

Native T38 remains parked until an operator-confirmed trusted-tool UAC path is actually available. No new save schema, generalized travel, native parity, P55/Vega/Konal, quest/Diary installation, commerce, combat or speculative optimization is authorized. C395 is independent of UAC and requires no user action.

## Default handoff and reporting

Keep `Iteration: 2406`, mode, STOP, ownership, role mappings, all three C394 starts/reports and searchable STATE history. Record **RE-C394 final r2 CLOSED PARTIAL at3/10 (PORT_ONLY)**: current-run capture ordering is corrected but UAC stopped the native arm before launch; exact-edge port wiring and visible status are retained, while direct production-closure/population proof and every native T38 predicate remain incomplete.

Verify `reviews/transitions/RE-C394-to-RE-C395.json`, align factual STATE/NEXT, then `activate`. Dispatch and acknowledge one C394 reporter using `reviews/archive/RE-C394/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2407. Sole NEXT after verified transition and acknowledged reporting: **RE-C395 r1/G2/N2 — next2407, review by2408: bind post-T38 L3_2 movement/approach/dialogue context to the installed Player and prove it through the actual background-safe production widget, with stale-context refusal and no native/UAC dependency (PORT_ONLY).**

Assignment context: HEAD `48cb1fe067`; evidence validator0 failures over2735 files as supplied, not rerun. Evidence2404/2405/2406, current tests/callers and finish bodies were inspected. This review ran no test, build, game, debugger, input or capture.
