# RE-C387 r4 final review — CLOSED PARTIAL (PORT_ONLY)

**Decision: `close_partial` → RE-C388 r1/G4/N3.** Keep C387 baseline2377 and final review baseline2384. All eight canonical partial starts/reports2378–2385 remain preserved (final interval2385,1/1; cycle8/10). No failed, interrupted or unfinished start remains. The two unused ceiling starts do not transfer. `gameplay_target_met:true`, `acceptance_met:false`; G2/G4 and `project_complete:false`.

## Actual behavior and retained proof

- The production P756→P551 callback still moves through a real generated ground event, starts P756, retargets to current P551, reaches the one-shot `panel.after(1200)` refusal, accepts the unchanged P551 event, stops P756 once with `reason=retargeted`, rejects controlled stale P756 without a P756 token/page, and consumes808→5077→568. Only `L13_female1_povtor` changes0→1 in the checked projections.
- The child refuses Tk `focus_force`/`lift`/`tkraise` and Win32 `SetForegroundWindow`/`BringWindowToTop`/`AttachThreadInput`/`SetFocus`; the retained call list is empty. Root/Toplevel creation, generated events and pumps are gated. `panel.after` identity is asserted restored after the injected fault.
- Final manifest: `runs/c255-acq-20261128T141918Z-18008-308900/c387-marker-retarget/manifest.json`, SHA `f5c5e074fb00419784af17e877a12065a62cc485f12fa378494df6d98bb856a7`; producer SHA `fd4b641476306050a314460b8edc69ddc91a0a1cd66b7f8541328dca21b47eda`; child PID9356. Current test SHA `2916e1774f45461aea9625f3ddbe3660fadf17ce5fe656e9cc18ceb812c96803` equals the manifest pin. The six retained source/paid2/l10_5 pre/post pairs are equal.
- Recorded verification is one C387 behavioral test OK37.824s. The C334 positive control passed in the earlier2384 integration run, but r4 did not rerun it as its plan required. This review ran no test, build, game, debugger, input or capture. All behavior is PORT_ONLY; optimization is UNMEASURED.

## Why r4 acceptance is still false

1. **The declared snapshot is still incomplete.** `declared_snapshot()` projects only seven token keys (`state`, `kind`, `after_id`, `index`, `reason`, `person_id`, `position`). The final manifest confirms those exact keys; full token `events`, goal/after identity and the declared actor/exit/action-ledger boundaries are absent. The new `assert_delta` calls fail closed over the represented schema, but that schema is not the planned full contract.
2. **Actual child argv is not retained.** Parent and child both record the hardcoded gameplay argv (`--play l1_3 --resume-checkpoint ...`), not the actual child invocation (`python ... --child <out_dir>`). This is the same r3 defect.
3. **The action ledger is incomplete.** `actions` contains only `distant-ground`, `P551-fault`, `P551-retry` and `stale-P756`. Load, actor selections, Go and replies808/568 are absent.
4. **Packaged resources are post-run only.** Two packaged dialogue hashes appear under `artifact.packaged_sha256`, but `pre_post_sha256` contains only test/product/l10_5/paid2 paths. No packaged pre/post pair exists.
5. **Sentinel counts and restoration provenance are narrower than claimed.** The manifest retains an empty call list, not seven explicit per-sentinel zero counts. Restoration is a string (`panel.after: real_after`); the identity assertion is real, but the manifest does not retain a callable/identity proof object.
6. **The required r4 C334 control was not rerun.** The earlier2384 pass remains valid history, not r4 acceptance.

Evidence2385 and its finish body overstate “complete provenance”; preserve both verbatim and narrow them through this review. No r4 product defect was reached. R4 is a real improvement in represented boundary comparisons, not completed acceptance. This was the final authorized C387 start: park the remaining proof tail and do not authorize r5.

## Successor — RE-C388 r1/G4/N3: continue P253 page16082

Select a different playable branch, not another C387 proof revision. C343 reached P253 page16079, chose16080 and observed page16082 with `hero_has_propusk_to_king=0.0`, then dismissed it. No retained evidence executes a successor from16082.

1. **2386 — bind and execute the live16082 successor in the ordinary CLI.** Reuse the earned paid2 route and `tests/test_palace_walk.py` palace/mask/P253 helpers. Decode the exact P253 packaged member and positive-control nodes for16079/16080/16082; in a distinct `--walk --resume-checkpoint` child, earn the palace visit and select only emitted16082 offers. Implement only a reached unsupported evaluator arm whose exact source semantics are bound.
2. **2387 — consume the first authored consequence.** Follow the emitted successor through one source-backed offered action into its first live page/scalar/request/item/travel consequence. Retain complete before/after declared state, Hero owner, sole P543 ledger, ordered requests, committed map, walker, page/last_reply, script owners, party and Diary, plus actual argv/actions/streams/source/resource hashes.
3. **2388 — reached-defect repair and focused acceptance only.** Otherwise review early. Close completed only if16082 and its first authored consequence execute through the ordinary child with exact retention; close partial with the first missing predicate if the branch is a hint/no-op or reaches a new unbound prerequisite. Do not manufacture a third start.

Acceptance is ordinary-terminal PORT_ONLY. C387's proof tail, physical pointer, screenshot/visual proof, native/captured parity, open-page/generalized save, P55/Vega/Konal, installed quest/Diary, commerce and optimization remain outside this cycle unless the exact16082 graph makes one a necessary producer. User assistance is not required.

## Default handoff and reporting

Keep `Iteration: 2385`, mode, STOP, ownership, role mappings, all eight C387 starts/reports and searchable STATE history. Record **RE-C387 final r4 CLOSED PARTIAL at8/10**: production P756→P551 retarget/fault/retry/stale/reply and zero-call activation sentinels are accepted PORT_ONLY; the represented full-delta assertions and `panel.after` restoration pass, but the snapshot omits full token/choice/action boundaries, actual child argv is still hardcoded, the action list omits Load/selection/Go/replies, packaged hashes are post-only, per-sentinel counts are absent and r4 omitted the C334 control.

Verify `reviews/transitions/RE-C387-to-RE-C388.json`, align factual STATE/NEXT, then `activate`. Dispatch and acknowledge one C387 reporter using `reviews/archive/RE-C387/reporter-inputs.json` and a fresh parent-clock `recorded_utc` before beginning2386. Sole NEXT after verified transition and acknowledged reporting: **RE-C388 r1/G4/N3 — next2386, review by2388: bind and play P253 page16082's emitted successor, then consume its first source-authored consequence through the ordinary paid2 CLI with exact state retention (PORT_ONLY).**
