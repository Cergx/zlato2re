# RE-C435 r4 review — acceptance PARTIAL; use the final start for the two remaining predicates

**Decision: `revise_approach`.** RE-C435 remains open, PORT_ONLY. Baseline2509; r4 N2 is spent by canonical partial starts/reports2517–2518. Starts/reports2510–2518 all count (9/10); no failed, interrupted or unfinished start remains. R5 takes review baseline2518, N1, next2519 and review by2519. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior retained

- The single calculated-Journey Hero/recipient inventory Toplevel remains the only Journey inventory surface. Its in-window Entry/button calls `journey_item_detail`; main-panel item controls, the presented preview twin and both migrated callers' old route remain retired.
- Current `journey_item_detail` implements 1-based ordinal and `kind:reference` matching, rejects zero/multiple matches, and routes detail-reader exceptions to `Item detail refused`. `inventory_select` reads the selected row through `session.print_item_detail`; no transfer/use/drop/equipment action exists.
- Recorded, not rerun: `evidence/product-iteration-2517.json` reports C301 post-cutover **1 OK15.609s** with the pinned C285 schema16 fixture. Its retained `c301-inventory.json` records bracelet `[25,1019,1]`, unchanged listing/detail while moving, detail refusal/retry and Restart unavailability. Dead `item_var`/`journey_list_items` are absent from current source.
- Commander and paid schema26 were green before the last product edit. Current product/test hashes are `84e8bb039b7e...` and `82e72c479feb...`; no new post-edit Commander/paid result is claimed.
- Production remains calculated-Journey Tk with real widgets/programmatic events and mocked mainloop. No native/captured/physical parity, new owner model/viewer/route/save schema, commerce or measured optimization was added.

## First unmet planned predicate

**The migrated graphical caller set is still not green.** The assigned retained observation says `test_visible_journey_panel_route` remains red on a later actor-refusal/moving-status expectation. Current source distinguishes planning refusal (`Journey actor refused`), reached-open refusal and moving status; the next run must retain the exact reached status/token before changing an assertion. Preserve state/photo/control checks. Change product only if that trace demonstrates an atomicity defect.

## Second unmet planned predicate

**Focused exact-selector proof is absent.** Current tests select list rows directly; none drives the in-window Entry/button for ordinal, `kind:reference`, duplicate-row ordinal identity, or missing/malformed/ambiguous/out-of-range refusal with unchanged owner/status/session/checkpoint bytes and valid same-row retry. Production support is not a substitute for this consumer proof.

C301's retained green result closes its r4 input/consumer prerequisite. The remaining work is narrow: correct the reached visible-panel expectation and add/run the focused selector assertions, then rerun the directly affected paid, C301 and lifecycle consumers after the final edit. No new producer or subsystem is needed.

## Operational assessment and r5 outcome

The recurring bottleneck remains stale consumer assertions and missing focused verifier coverage, not the owner model or paid route. Renaming the cycle would fragment the same outcome. Keep RE-C435 and use its sole remaining start:

1. **2519 — final visible-panel and exact-selector acceptance.** Retain the exact visible-panel refusal/moving trace; correct only its stale expectation unless a reached atomicity defect requires product repair. Extend the real paid `Inventory` caller with ordinal/reference, duplicate-ordinal and named invalid-selector assertions, exact owner/status/session/checkpoint-byte preservation and same-row retry.
2. Re-run `test_visible_journey_panel_route`, `test_zzzz_commander_payment`, `test_zzzzzzzzzzzzzz_c301_carried_inventory`, the focused new selector assertions and directly affected C304/C305/schema26 checks only. If product changes, rerun every affected consumer once; do not substitute an aggregate suite.
3. Review early only on achieved outcome or a safety stop. Otherwise finish2519 honestly and **close RE-C435 at10/10** with completed/partial/blocked outcome and select the next useful task; no further C435 extension or rename is permitted.

C434 recipient-refresh/view-identity/artifact tails, C426/P333 and native parity remain parked. No user action; optimization UNMEASURED. G1/G2/G3/G5 and `project_complete:false` remain unchanged.

## Accounting and default handoff

Archive r4 plan and pre-revision REPORTS verbatim; preserve starts/reports2510–2518 and immutable finish bodies. Write the r5 plan, update only REPORTS metadata/header, and issue `reviews/transitions/RE-C435-r4-to-r5.json` last. Default independently verifies the specialist bridge receipt/result, records the pending review, runs `python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C435-r4-to-r5.json`, aligns STATE/NEXT without rewriting owner edits, then runs `revise`. Do not run `verify-transition`/`activate`, reset REPORTS or dispatch a reporter.

Sole Current NEXT after revision: **RE-C435 r5/G3/N1 (9/10; next2519, review by2519): retain/correct the reached visible-panel actor/moving expectation, add focused exact-selector refusal/retry proof, and rerun paid/C301/direct lifecycle consumers; then close at the hard maximum. PORT_ONLY.**
