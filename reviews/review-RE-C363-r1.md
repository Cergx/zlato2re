# RE-C363 r1 review — revise the same purchase outcome; no close

**Decision: `revise_approach` → RE-C363 r2/G3/N2.** Keep cycle `RE-C363`, baseline2262 and the one preserved partial start/report2263 (cycle1/10). New review baseline2263, interval0/2, next2264, review by2265/before2266. No REPORTS reset, cycle closure, activation or reporter. `acceptance_met:false`; `project_complete:false`.

## Actual behavior and decisive correction

The ordinary P55 route still reaches page11654/reply4293 and opens the person-bound 417-row `inv009_armor_trader` resource preview. It remains read-only: no merchant owner, current stock, quote, funds test, debit, transfer or refreshed stock. Iteration2263 added no product behavior, owner mutation, checkpoint change, graphical acceptance or native observation. Evidence `product-iteration-2263.json` is authoritative; validator reported0 failures.

R1's matched control correctly identifies `0x1404B1C0` mode0 as per-actor `.inv` restore/initialization over two mapped containers. That does **not** prove P55 merchant stock, but it also does not invalidate the dual-generator route: retained authoritative disassembly shows `FUN_14018990` testing person-definition `+0x220`, taking the trader branch at `0x14018A64`, creating two owner IDs and calling `0x1404B1C0(...,1)` at `0x14018D19`. The remaining task is to bind P55 to the normal merchant side and bind settlement, not to rerun a generic Client row census.

The r1 schedule was wrong to combine validation and implementation before those joins closed. R2 makes the source gate explicit. C179/1832 already bind SEF `scr_inv` through `0x14023AA0`/`0x140489EC` to a numeric person-record container ID; 1833 establishes the ID/map representation; C352 binds the Client selected-entry and `+0xC/+0x14` row maps. Reuse those results. Do not repeat loader-handle or tuple-shape work.

## Concrete bounded route

1. **Producer side.** Validate the current `FUN_14018990` trader gate and mode1 dual call; join exact P55 person/SEF identity to the two owner IDs and prove which is normal merchant stock versus decreased personal stock. Select one actually generated row/amount with the existing `replay/inventory.py` RNG/fill and `replay/item_catalog.py`; keep the 417-row preview as a control, never as stock.
2. **Settlement side.** Decode the rest of Client `0x1206dbb0..0x1206dcd6` to its actual host writer. Follow the already-proven action bridge from product941: Client API → GoldenLand host `0x40FEE4` → command3 receiver `0x4167FB` → Server provider vtable `+0x3C`/`0x140294A0`. Extract selector `0x0e`'s jump-table target at `0x1408F7FC + 0x0e*4 = 0x1408F834` and decode its source/target/offer/money operands, funds refusal and exact debit/transfer order. Action2 is a transport positive control, not commerce proof.
3. **Only after both joins close**, implement the smallest ordinary buy boundary and prove it through P55's real terminal consumer. Unknown item, absent/insufficient stock, insufficient funds, duplicate commit or preparation failure must preserve both owners, Hero money, unrelated rows/scalars/requests and the open offer; the identical valid retry commits once. Save refuses if the new merchant mutation has no exact existing writer.

N2 is a bounded integration interval, not a quota: 2264 closes the source contract and may implement immediately if the full join is already supported; 2265 is intended-consumer proof or focused repair. If 2264 cannot close either join, stop at the first unbound edge with a matched positive control and request early review. No purchase code before closure.

## Limits, bottleneck and handoff

PORT_ONLY one P55 item/one buy direction only. No native/captured/admitted parity, generalized barter/sale/restock/equipment/combat, other trader, save-schema expansion or whole-game claim. C049 already consumed10 starts without an ordinary native Buy; do not restart a blind native click/projection hunt. C352 stays CLOSED PARTIAL and C179's loader findings are not transaction acceptance. The observed bottleneck remains fragmented producer↔commit acquisition; optimization UNMEASURED. No user-only blocker; UA-C023-ATTACH remains optional/deferred and UA-OMO-VERSION fulfilled.

Archives: `reviews/archive/RE-C363/task-plan-r1.md`, `iteration-reports-r1.md`, `revision1-closure.json`. Recovery: `reviews/transitions/RE-C363-r1-to-r2.pre-revision.json`. Ready revision receipt, written last: `reviews/transitions/RE-C363-r1-to-r2.json`.

Default verifies the specialist bridge and binds its real run ID, runs `verify-revision`, aligns factual STATE/sole NEXT, then applies `revise`. Do not run closed-cycle `verify-transition`/`activate`, reset reports or dispatch a reporter. Keep Iteration2263, all history/lessons, mode/STOP/owner/roles and C362's acknowledged reporting state.

Recommended sole NEXT: **RE-C363 r2/G3/N2 — next2264, review by2265: close P55's mode1 merchant-stock identity and Client→host→Server selector-0x0e settlement contract; only then implement and exercise one atomic ordinary P55 buy with exact owner/stock/funds refusal-retry behavior (PORT_ONLY).**
