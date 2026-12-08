<!-- re-plan {"cycle_id":"RE-C435","revision":1,"status":"active","type":"Single calculated-Journey inventory surface and exact-row consumer cutover","global_milestone":"G3","baseline_iteration":2509,"review_baseline":2509,"N":3,"latest_review":"reviews/review-RE-C434-r1.md"} -->
# RE-C435 r1 — One calculated-Journey inventory surface

## Outcome and accounting
RE-C434 final r1 is CLOSED PARTIAL at2/10 (PORT_ONLY). Starts2508–2509 count;
2508's recipient-refresh attempt was reverted and 2509 is review/accounting work
only. C433's exact paid rows/detail/total and packaged-reader refusal atomicity
remain accepted. The eight unused C434 ceiling starts do not transfer.

Default independently verifies the specialist receipt/result and
`reviews/transitions/RE-C434-to-RE-C435.json`, aligns STATE/NEXT, activates
C435, then dispatches and acknowledges one C434 reporter before begin2510.

Baseline/review baseline2509; **N3: starts2510–2512 maximum**, hard maximum10
unique starts. Review early on achieved outcome; N is not a quota.

## One integrated outcome
Make the existing Journey-owned Hero/recipient Toplevel the only graphical
inventory surface for calculated Journey. Move exact row selection into that
window, retire the competing main-panel item entry/buttons and Journey-mode
disabled preview twin, migrate every affected caller, and verify the actual
paid and earned-bracelet consumers. Add no second viewer or owner model.

**2510 — single surface and exact selection.** Reuse the current Toplevel,
Listbox rows, shared detail pane and `journey_inventory_select_index`. Add the
existing ordinal and `kind:reference` selection behavior inside the Toplevel.
Remove the main-panel `item_var` entry, `List items`, `Item detail` and their
callbacks. In calculated-Journey mode remove the disabled “Inventory is in the
calculated journey panel” preview twin; preserve the separate non-Journey
preview and all terminal output. No item readout may overwrite Journey status.

**2511 — caller migration and intended-consumer acceptance.** Migrate all
graphical assertions that invoke the retired controls. Through the real
`Inventory` control, exercise the ordinary Commander→P543 paid Journey and
C301's earned bracelet25/reference1019 route. Assert exact current rows,
packaged details and complete total; duplicate-row ordinal selection; named
invalid-selector refusal; one reached detail-reader refusal with no partial
detail/owner/status/session/checkpoint mutation and exact same-row retry;
readability during selected-exit movement; Restart unavailability/empty detail;
close and same-launcher re-entry with one current window.

**2512 — reached repair/final acceptance only if needed.** Fix only a defect
observed in the migrated consumer, rerun the directly affected checks once,
and review. Do not manufacture a third start or broaden into equipment,
transfer, commerce or a new persistence model.

## Observable acceptance
- Calculated Journey exposes one active inventory control path. `Inventory`
  and `Recipient owners` open/reuse the same Toplevel and shared detail pane.
- No main-panel item entry, `List items`, `Item detail` or disabled Journey-mode
  inventory-preview twin remains. Non-Journey preview and terminal `items` /
  `item` / `owners` behavior are unchanged.
- Exact ordinal and `kind:reference` selection happens inside the Toplevel.
  Ordinals preserve duplicate identities; missing, malformed, ambiguous and
  out-of-range selectors produce a named detail refusal without changing
  owner, Journey status, session or checkpoint bytes.
- Paid consumer retains Hero812=995, sword532=1 and recipient
  `L10.P543_Anarchists_Agent/MON_1_0_1=5` with exact packaged detail and complete
  carried-total label. C301's earned bracelet25/1019 remains inspectable.
- Reached detail-reader failure leaves no partial detail, preserves the exact
  prior rows/selection/total and restores on same-row retry. Recipient-reader
  atomicity accepted in C433 remains intact.
- Movement status updates leave the same readable window; Restart clears or
  marks ownership unavailable and empties stale detail; parent close destroys
  the child and same-launcher re-entry creates one fresh window.
- Every migrated graphical caller/assertion passes after the final edit. Run
  the paid Journey, C301 and directly affected inventory/owner-reader/lifecycle
  checks only; no aggregate suite is required.

## Necessary reuse and boundaries
Reuse `replay/input_play.py`'s `open_journey_inventory`,
`journey_inventory_select_index`, `inventory_select`, `update_journey_inventory`,
`update_journey_recipients`, signature and close patterns; existing
`_inventory_rows`, `print_item_detail`, `print_owners` and
`_carried_total_with_contributions`; `tests/test_tk_journey_panel.py` paid and
C301 callers; and current lifecycle tests. Preserve unrelated dialogue, travel,
recipient and terminal behavior.

C434's recipient-refresh, view-identity and complete-artifact predicates remain
open but are not C435 acceptance. C426/P333 proof tails and native parity stay
parked. No equipment, item use/drop/transfer action, commerce, new owner
semantics, new viewer, route, save schema, generalized world save,
native/captured/physical parity or optimization claim. No user action;
optimization UNMEASURED. G1/G2/G3/G5 remain PARTIAL; `project_complete:false`.

Early review on achieved outcome, materially invalidated route/scope,
necessary protected-file change, repeated equivalent failure without a useful
in-plan alternative, or immediate safety stop. Latest review:
`reviews/review-RE-C434-r1.md`.

