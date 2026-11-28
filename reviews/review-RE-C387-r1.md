# RE-C387 r1 review — REVISE APPROACH to r2/N2

**Decision: `revise_approach`; RE-C387 stays open.** Keep baseline2377 and set review baseline2380. Canonical partial starts/reports2378–2380 remain preserved (r1 interval3/3; cycle3/10). R2/N2 authorizes starts2381–2382, review by2382. No reporter, REPORTS reset, cycle close or rename. `gameplay_target_met:true`, `acceptance_met:false`; G2 and `project_complete:false`.

## Actual behavior and retained proof

- Final r3 manifest `runs/c255-acq-20261128T133235Z-15516-656200/c387-marker-retarget/manifest.json` records child PID5348. Current test, `input_play.py`, `placed_session.py`, `placed_terminal.py` and l10_5 fixture hashes equal its pins.
- The production callback moved through a real ground marker, started P756 motion, retargeted to current P551, reached the one-shot `panel.after(1200)` refusal, preserved the P756 token and checked session fields, and accepted the unchanged P551 event. P756 stopped once with `reason=retargeted`; P551 became active.
- After controlled removal of the P756 marker row, the old event produced the named ground-endpoint refusal with no P756 token/page. Real reply controls consumed808→5077→568; only `L13_female1_povtor` changed0→1 in the checked owner/request/script/party/Diary projections.
- Recorded verification is one behavioral test plus one discovered no-op helper in 37.814s. This review ran no test, build, game, debugger, input or capture. No OS pointer, screenshot, native parity or optimization exists.

## Why r1 acceptance is false

1. **The background-safe claim is false.** `replay/input_play.py:8773` calls `root.focus_force()` unconditionally, and `refresh()` calls it again at2941 by default. C387's custom `gated_tk` does not wrap or refuse `focus_force`; its source scan covers only `run_producer`. The exercised code path therefore invokes a forbidden focus API. Actual focus change is unobserved, but the safety-contract defect is reached and blocks another child until repaired.
2. **The reached refusal is only partially asserted.** The test compares seven session fields, P756 object identity/state and absence of a stop event. It does not compare the declared identity/checkpoint, walker/origin/step, publication/closed/delivery, adopted path, marker/choice/selector/control state, ground goal, frame digest, timer/after identity or full event list. The final panel projection is recorded only after reply, not at refusal.
3. **The gate is incomplete.** Root and Toplevel creation plus explicit `panel.update()` calls are gated, but `markers()` calls `panel.update_idletasks()` without an adjacent gate and there is no zero-call focus/lift sentinel.
4. **The recorded test count is inflated.** `_ChildCase(unittest.TestCase).runTest` is a no-op and normal module discovery counts it. The honest result is one behavioral test, not two independent tests.
5. **Evidence2380 names the r2 manifest.** Its path `...132458Z...` lacks the r3 packaged/panel/source fields. The authoritative r3 manifest is `...133235Z...`, SHA `4c233f6a3006d61ff3cfaf9a70fbb23bf8bbaba3c8e669815fb20aba23f2206c`. Canonical evidence/report/finish bytes remain unchanged; this review supplies the correction.

No P756→P551 retarget defect was observed. The focus defect is a production viewer safety defect, not evidence that actor retargeting failed.

## R2 executable decision

Repair the actual focus boundary, then rerun the same intended consumer with discriminating assertions; do not close and rename the unmet safety/proof tail.

1. **2381 — production no-focus route and refusal proof.** Add an explicit background-safe/no-focus mode to the viewer/calculated-Journey path; preserve attended focus behavior outside that mode. Suppress the unconditional2941/8773 focus calls in the declared route. Instrument root/Toplevel focus, lift, state and foreground APIs with zero-call sentinels, and gate root creation, every event, `update`, `update_idletasks` and wait. Remove the no-op `TestCase` from discovered counts or select the behavioral test explicitly. Run only the directly affected viewer/Journey tests.
2. **2382 — exact C387 consumer rerun.** Reuse the unchanged P756/P551 events and one-shot scheduling fault. Declare and compare the full session/panel/path/token/frame key set before fault, at refusal, after unchanged-event retry, after stale rejection and after reply closure. Retain argv, exact actions, streams, pre/post source/resource hashes and the actual final manifest path. Repair only a retarget defect reached by this corrected consumer; otherwise review early.

Acceptance remains production-callback PORT_ONLY: zero focus/lift/foreground calls, exact current marker/resource pins, full refusal preservation, one valid replacement, stale-P756 refusal without token/page, and P5515077/568 with only the authored scalar delta. No physical pointer, screenshot/visual proof, native/captured parity, new save schema, P55/Vega/Diary installation, commerce or optimization. User assistance is not required.

## Default handoff

Keep `Iteration: 2380`, mode, STOP, ownership, role mappings, all three C387 starts/reports and searchable STATE history. Record **RE-C387 r1 reviewed; r2/N2 active, cycle3/10**: retarget/fault/retry/stale/reply behavior is observed PORT_ONLY, but the run invoked `focus_force`, full refusal/panel preservation is unasserted, the honest behavioral count is one, and evidence2380 points to the superseded manifest. Verify `reviews/transitions/RE-C387-r1-to-r2.json`, align STATE/NEXT, then apply `revise`; no reporter. Sole NEXT: **RE-C387 r2/G2/N2 — next2381, review by2382: repair and prove the production no-focus boundary, then rerun the exact P756→P551 fault/retry/stale/reply consumer with full preservation and honest counts (PORT_ONLY).**
