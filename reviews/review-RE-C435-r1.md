# RE-C435 r1 review — acceptance PARTIAL; revise the same cycle to finish the single surface

**Decision: `revise_approach`.** RE-C435 remains open, PORT_ONLY. Baseline2509; r1 N3 is spent by canonical partial starts/reports2510–2512. All three count (3/10); no failed, interrupted or unfinished start remains. R2 takes review baseline2512, N2, next2513 and review by2514. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior retained

- Commit `438e7f55b` adds the exact selector Entry/button inside the existing Journey ownership Toplevel. `journey_item_detail` reads `inventory_selector_var`; close clears it. Ordinal and `kind:reference` matching remain in the shared detail pane, not Journey status (`replay/input_play.py:6833-6840,7152-7196`).
- Commit `bebdcc308` removes the main-panel item Entry, `List items` and `Item detail` buttons and migrates the two visible callers to `Inventory` plus in-window rows. Commander/paid schema26 consumers remain green.
- Recorded checks, not rerun: 2510 `py_compile`, Commander 1 OK63.289s and paid schema26 1 OK10.122s; after the last product edit, 2511/2512 `py_compile`, Commander 1 OK62.568s and paid schema26 1 OK10.047s. C301 did not run because `C301_SCHEMA16_DOC` is absent.
- Production remains calculated-Journey Tk with real widgets, programmatic events and mocked mainloop. No physical pointer, native/captured parity, equipment/use/drop/transfer, commerce, new owner model/viewer/route/save schema or measured optimization was added.

## First unmet planned predicate

**The calculated Journey still exposes the disabled main-panel inventory-preview twin.** `replay/input_play.py:9367-9377` creates and disables “Inventory is in the calculated journey panel”, and `tests/test_tk_journey_panel.py:1095-1097` still requires it. Therefore the planned single graphical inventory surface is not met. Dead `item_var` state and the now-unused `journey_list_items` helper also remain (`8867,8976,7161-7163`).

The visible-panel route is red at its save-refusal assertion: it expects injected `os.replace` failure, while the current no-earned-Hero save path refuses earlier. Iteration2512 traced this outside the inventory migration; no product repair was applied. That stale assertion blocked preview-twin removal and must be corrected without inventing a product save contract.

C301's earned bracelet25/reference1019 consumer remains unexecuted, so its movement, detail refusal/retry, Restart and earned-row acceptance are not independently met after the cutover. The new exact selector has no focused assertions for duplicate-row ordinals, `kind:reference`, malformed/ambiguous/out-of-range refusal or unchanged owner/status/session/checkpoint bytes. Existing paid row selection and recipient-reader atomicity remain intact.

## Operational assessment and r2 outcome

The recurring bottleneck is consumer/control selection and stale assertions, not the owner model or paid route. Another cycle rename for these same missing predicates would fragment accounting. Keep RE-C435 and revise the method:

1. **2513 — finish the surface and its verifier.** Remove the calculated-Journey preview twin, dead `item_var`/`journey_list_items`, and update the visible-panel assertion to require absence. Correct its save-refusal expectation to the actual named no-owner refusal with unchanged state/bytes; retain writer-fault coverage on the owner-bearing paid consumer. Locate or reproduce the C301 schema16 input through an existing supported producer, then add focused in-window exact-selector assertions to the paid caller, including duplicate ordinal identity and named invalid refusals with full state/byte preservation.
2. **2514 — intended-consumer acceptance; reached repair only if needed.** Run the ordinary paid Commander→P543 and C301 earned-bracelet consumers through `Inventory`, plus directly affected owner-reader/lifecycle checks. Require one Toplevel, no retired controls/twin, exact rows/details/total, selector refusal/retry, movement readability, Restart clearing and close/re-entry. Do not manufacture a second start if 2513 independently meets acceptance.

C434 recipient refresh/view identity/artifact tails, C426/P333 and native parity remain parked. No user action; optimization UNMEASURED. G1/G2/G3/G5 and `project_complete:false` remain unchanged.

## Accounting and default handoff

Archive r1 plan and pre-revision REPORTS verbatim; preserve starts/reports2510–2512 and immutable finish bodies. Write the r2 plan, update only REPORTS metadata/header, and issue `reviews/transitions/RE-C435-r1-to-r2.json` last. Default independently verifies the specialist bridge receipt/result, records the pending review, runs `python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C435-r1-to-r2.json`, aligns factual STATE/NEXT without rewriting owner edits, then runs `revise`. Do not run `verify-transition`/`activate`, reset REPORTS or dispatch a reporter.

Sole Current NEXT after revision: **RE-C435 r2/G3/N2 (3/10; next2513, review by2514): remove the remaining preview twin/dead selector remnants, correct the stale visible-panel save assertion, produce the C301 schema16 input through a supported path, and verify exact-selector plus paid/earned-bracelet consumers. PORT_ONLY.**
