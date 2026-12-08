# RE-C387 r3 review — REVISE APPROACH to r4/N1

**Decision: `revise_approach`; RE-C387 stays open.** Keep baseline2377 and set review baseline2384. Canonical partial starts/reports2378–2384 remain preserved (r3 interval2383–2384, 2/2; cycle7/10). R4/N1 authorizes start2385, review by2385, with early review on achieved acceptance. No reporter, REPORTS reset, cycle closure or rename. `gameplay_target_met:true`, `acceptance_met:false`; G2 and `project_complete:false`.

## Actual behavior and retained proof

- Latest manifest `runs/c255-acq-20261128T140333Z-13460-236300/c387-marker-retarget/manifest.json`, SHA `d9d0b889050eecbf1db42e1d51b934ec2834f0b551e2bd9bef3489469a0c4c68`, records child PID14412. Current test, `input_play.py`, `placed_session.py`, `placed_terminal.py` and l10_5 fixture hashes equal its pins; all five pre/post pairs are equal.
- The unchanged production callback still starts P756 motion, retargets to current P551, reaches the one-shot `panel.after(1200)` refusal, accepts the unchanged P551 event, stops P756 once with `reason=retargeted`, rejects the controlled stale-P756 event without a P756 token/page, and consumes808→5077→568. The checked owner/request/script/party/Diary projections remain retained; `L13_female1_povtor` changes0→1.
- The child installs failing sentinels for Tk `focus_force`, `lift`, `tkraise` and Win32 `SetForegroundWindow`, `BringWindowToTop`, `AttachThreadInput`, `SetFocus`; `sentinel_calls == []` is asserted. Root/Toplevel creation, generated events and pumps remain gated.
- Recorded verification:2383 one behavioral test OK50.353s;2384 C387 plus the gated C334 positive control, two tests OK49.738s. This review ran no test, build, game, debugger, input or capture. All behavior remains PORT_ONLY; optimization is UNMEASURED.

## Why r3 acceptance is still false

1. **Snapshots were recorded, not asserted as one full contract.** At the scheduling fault the test compares eight `print_inspect` fields plus the panel projection minus status; it checks the retained P756 object but never compares one declared full snapshot. `retry_snapshot` and `close_snapshot` are only serialized. Stale replay compares only `progress` and `markers`. There is no explicit allowed-delta comparison at retry, stale rejection and close.
2. **The declared snapshot is incomplete.** Its token projection omits the full motion token, including `events` and ground goal. The panel projection covers path, combobox, buttons, frame and status, but the plan's actor/exit choices, full timer/after identity, event ledger and adopted-path boundary are not represented as one declared key set.
3. **Provenance is narrower than the plan.** The manifest's four action labels cover only distant-ground and the three marker/replay events; Load, actor selections, Go and replies808/568 are absent. `child_argv` is a hardcoded gameplay argv, not the actual child invocation with `--child <out_dir>`. Pre/post hashes cover five source/fixture files but omit the paid2 resume document and packaged dialogue resources; packaged hashes are post-run only. Stdout/stderr paths, the final manifest path, sentinel counts and explicit `panel.after` restoration are not retained.
4. **2384 departed from its conditional authorization.** The plan reserved it for a reached defect or regression; no defect was reached. The integration rerun was useful and passed, but it does not satisfy the missing assertions/provenance and must not be relabeled as conditional repair.

No product defect was reached. Canonical reports, evidence and finish bodies remain verbatim. R3 is a real improvement in runtime sentinels and retained data, not completed acceptance.

## R4 executable decision

Revise the verification method on the same production consumer; do not change route, callback, schema or product behavior. Start2385 must turn the retained observations into fail-closed comparisons and complete the manifest:

1. Declare one canonical snapshot/key schema covering full emitted session state, identity/checkpoint identity, walker/origin/step, page/replies/last-reply, owner/requests/script owners/party/Diary, publication/closed/delivery/retired header, adopted path, all combo values/current/get, actor/exit choices, markers, full motion token/events/after identity/goal, visible controls, frame/status and action ledger.
2. Compare that schema at the scheduling fault, unchanged-event retry, stale rejection and reply closure. Permit only named transition deltas; refusal boundaries permit only the named refusal status. Require P756 retirement exactly once, no stale P756 token/page, authored scalar/progress changes only, and retained owner/ledger/requests/party/Diary.
3. Record actual child argv, every widget action with target/label, zero-call counts for all seven sentinels, one-shot fault restoration, stdout/stderr paths and hashes, pre/post hashes for test/product/paid2/l10_5/packaged resources, and the final manifest path.
4. Rerun only C387 and the directly affected C334 positive control. Review early if every item passes. If2385 still misses this same acceptance tail, close C387 PARTIAL and park it; do not authorize an r5 proof-tail loop.

Acceptance remains production-callback PORT_ONLY. No physical pointer, screenshot/visual proof, native/captured parity, new save schema, P55/Vega/Diary installation, commerce or optimization. User assistance is not required.

## Default handoff

Keep `Iteration: 2384`, mode, STOP, ownership, role mappings, all seven C387 starts/reports and searchable STATE history. Record **RE-C387 r3 reviewed; r4/N1 active, cycle7/10**: runtime zero-call sentinels and both regressions pass, but full fault/retry/stale/close comparisons, complete snapshot keys, exact actions/actual argv and full document/resource/restoration provenance remain unmet. Verify `reviews/transitions/RE-C387-r3-to-r4.json`, align STATE/NEXT, then apply `revise`; no reporter. Sole NEXT: **RE-C387 r4/G2/N1 — next2385, review by2385: assert the declared full snapshot with allowed deltas at fault/retry/stale/close and complete actual-argv/action/document/resource/restoration provenance on the unchanged production P756→P551 consumer (PORT_ONLY); close partial if the same tail remains unmet.**
