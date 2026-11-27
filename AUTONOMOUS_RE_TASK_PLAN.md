<!-- re-plan {"cycle_id":"RE-C363","revision":2,"status":"active","type":"One source-bound P55 purchase through the ordinary terminal consumer","global_milestone":"G3","baseline_iteration":2262,"review_baseline":2263,"N":2,"latest_review":"reviews/review-RE-C363-r1.md"} -->
# RE-C363 r2 — Close P55 stock and selector-0x0e settlement, then buy once

## Outcome and accounting
Turn the existing reachable P55 offer into one actual, source-supported
purchase: the ordinary placed-terminal consumer opens P55's trade request,
selects one genuinely generated merchant item, shows the source-backed quote,
commits exactly one unit and the exact debit, and refreshes both live
inventories. A reached insufficient-funds or preparation refusal preserves
both owners, Hero money and the open offer; the identical valid action retries
once.

This is the same G3 outcome as r1, not a C352 acceptance promotion and not a
continuation of C362's unbound debt row. C352 remains CLOSED PARTIAL. C362
remains CLOSED PARTIAL at 8/10 and its result is acknowledged; its unused
ceiling starts do not transfer.

Cycle baseline 2262; review baseline 2263; N2, interval 0/2, cycle 1/10.
Start2263 is preserved as partial/research-only. Next 2264; review by
2265/before2266. After verified revision application and live STOP/owner/
workflow gates, record `python tools/re_workflow.py begin --iteration 2264`
before substantive work. N2 is a bounded integration interval, not a quota.

## Concrete inputs and dependent work
1. **2264 — close the P55 producer and selector-0x0e settlement contract.**
   Reuse C179/1832/1833's SEF `scr_inv` loader and numeric container-ID map,
   C352's Client selected-entry/row maps, product800's mode0 restore control,
   product921's `FUN_14018990` creator anchor and product941's executable
   Client→host→Server action bridge. Validate current authoritative bytes;
   legacy `Trade.ts`, `verify-native-trade.mjs` and RE notes remain leads only.
   On Server, prove the `FUN_14018990` person-definition `+0x220` trader gate,
   the two owner IDs and mode1 `0x1404B1C0` call at `0x14018D19`; join exact
   P55 identity to the normal merchant side, not the decreased personal side.
   Select one actual generated item/amount through existing
   `replay/inventory.py` RNG/fill and `replay/item_catalog.py`, not a preview
   ordinal or hardcoded offer.
   Decode the remainder of Client `0x1206dbb0..0x1206dcd6` to its host writer;
   follow the product941 bridge through GoldenLand `0x40FEE4`, command3
   receiver `0x4167FB`, Server provider vtable `+0x3C` and `0x140294A0`.
   Extract selector `0x0e`'s jump-table target at
   `0x1408F7FC + 0x0e*4 = 0x1408F834`; bind its source/target/offer/money
   operands, funds refusal and exact debit/transfer order. Use action2 only as
   a transport positive control and C165/C209 only as ownership comparators.
   If either join remains unbound, retain the first missing edge with matched
   controls and stop before product installation for early review. If both
   close and the smallest boundary is supported, implementation may continue
   in this same start; do not manufacture a separate decoder/fixture finalizer.
2. **2265 — ordinary atomic buy and intended-consumer proof.**
   Add one bounded buy action to the existing `replay/placed_terminal.py`
   trade consumer, reusing the existing owner/transaction/publication paths.
   Prepare quote, debit, one-unit Hero delta and merchant-stock delta before
   publication. Unknown item, absent/insufficient stock, insufficient funds,
   duplicate commit, malformed source or preparation failure leaves both
   inventories, Hero money, unrelated rows/scalars/requests and the open offer
   unchanged. From ordinary reachable `L2_1.P55_Korchma_Trader1`, take
   page11654 offer4293 and execute the real buy command for the source-backed
   item. Verify exact quote, Hero debit, one-unit transfer, merchant
   quantity/row refresh and unchanged unrelated state in the next ordinary
   inventory/trade readouts. Reach one insufficient-funds refusal and then the
   identical valid retry on the same receiver. Use this start for a focused
   repair only if 2264 exposes a concrete product/consumer defect. No detached
   direct-call or decoder-only acceptance; do not start2265 if 2264 stopped at
   an unbound source gate and review is pending.

## Observable acceptance
- Retained source/result evidence joins P55 identity to the native mode1
  dual-stock writer, one real generated merchant item/amount, native valuation
  inputs and the authoritative selector-0x0e debit/transfer commit. Positive
  controls use the existing Hero fill, action2 transport and packaged item
  price records; a wrong/inactive item or insufficient stock is a reached
  contrast, not a guessed bitmap amount.
- The ordinary command loop buys exactly one unit once. Hero money changes by
  the exact quoted amount; Hero gains exactly one item instance; merchant
  stock loses exactly one unit; the next live readouts agree. Other owners,
  rows, scalars and ordered requests remain unchanged.
- Reached refusal preserves the complete declared live owner/stock/money/offer
  projection and the identical valid retry commits once. No synthetic stock,
  preview ordinal, direct registry/session call or mocked transaction counts.
- If Save is requested while the new merchant-stock mutation is not represented
  by an existing exact writer, it refuses without changing the target or live
  state. No silent partial persistence and no speculative schema expansion.

## Boundaries and review
PORT_ONLY one P55 item and one buy direction in the live ordinary terminal.
No native/captured/admitted parity, generalized commerce, sale, restock,
equipment, combat, other trader, save-schema expansion, native world-save
format or whole-game claim. Preserve C165/C209 payment, C301/C304 inventory,
C302 preview/paging and C352's closed verdict. The 417-row resource preview
remains read-only and is not transaction acceptance. Protected inputs
immutable; configured legacy remains read-only; runtime effects only under
the existing operator envelope and disposable/work rules.

Review at N, achieved scope, material producer/commit invalidation, necessary
protected-file change or repeated equivalent failure without a useful in-plan
alternative. Do not spend a start on another generic Client row/offset census,
loader-handle chase, tuple sample or blind native merchant click/projection
hunt. No user prerequisite; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Optimization UNMEASURED.

Latest review: `reviews/review-RE-C363-r1.md`. Default verifies the specialist
bridge and `reviews/transitions/RE-C363-r1-to-r2.json`, aligns factual
STATE/NEXT, then applies `revise`. No activation, REPORTS reset or reporter.
