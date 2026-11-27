<!-- re-plan {"cycle_id":"RE-C363","revision":1,"status":"active","type":"One source-bound P55 purchase through the ordinary terminal consumer","global_milestone":"G3","baseline_iteration":2262,"review_baseline":2262,"N":3,"latest_review":"reviews/review-RE-C362.md"} -->
# RE-C363 r1 — One real P55 purchase from generated merchant stock

## Outcome and accounting
Turn the existing reachable P55 offer into one actual, source-supported
purchase: the ordinary placed-terminal consumer opens P55's trade request,
selects one genuinely generated merchant item, shows the source-backed quote,
commits exactly one unit and the exact debit, and refreshes both live
inventories. A reached insufficient-funds or preparation refusal preserves
both owners, Hero money and the open offer; the identical valid action retries
once.

This is a new G3 outcome, not a C352 acceptance promotion and not a continuation
of C362's unbound debt row. C352 remains CLOSED PARTIAL. C362 remains CLOSED
PARTIAL at 8/10; its unused ceiling starts do not transfer.

Cycle/review baseline 2262; N3, interval 0/3, cycle 0/10. Next 2263; review by
2265/before2266. After verified transition activation, live STOP/owner/workflow
gates and required C362 reporting acknowledgement, record
`python tools/re_workflow.py begin --iteration 2263` before substantive work.

## Concrete inputs and dependent work
1. **2263 — validate the producer and quote/commit contract, then implement the
   smallest supported stock projection.** Read the configured legacy tree's
   concrete `src/game/systems/Trade.ts`, `tools/verify-native-trade.mjs` and
   relevant `docs/reverse-engineering.md` sections first, strictly read-only.
   They identify Server dual-inventory generation `0x1404B1C0`, the existing
   single-inventory generator `0x140489EC`, Client valuation
   `0x1206e8d0..0x1206ec5c`, and quote/balance commit
   `0x1206dbb0..0x1206dcd6` / host action `0x0e`. Treat these as leads only.
   Validate the current authoritative Server/Client edges, exact P55 actor
   identity, which inventory is merchant stock, item instance/reference,
   availability quantity, base price and special/durability contributions.
   Bind the authoritative server debit/transfer consumer of action `0x0e`
   before any ownership mutation. Use the existing `replay/inventory.py`
   Hero fill/RNG and `replay/item_catalog.py`; do not create a parallel stock
   convention. Select one item from actual generated stock, not a preview
   ordinal or hardcoded offer. If the producer or commit cannot be joined,
   retain the first unbound edge with a matched positive control and stop
   before product installation for early honest review.
2. **2264 — one ordinary atomic buy boundary.** Add one bounded buy action to
   the existing `replay/placed_terminal.py` trade consumer. Prepare quote,
   debit, one-unit Hero delta and merchant-stock delta before publication.
   Unknown item, absent/insufficient stock, insufficient funds, duplicate
   commit, malformed source or preparation failure leaves both inventories,
   Hero money, unrelated rows/scalars/requests and the open offer unchanged.
   No generic barter, sale, restock, equipment, combat or new UI framework.
   The 417-row resource preview remains read-only and is not transaction
   acceptance.
3. **2265 — intended-consumer proof; repair only if exposed.** From the ordinary
   reachable `L2_1.P55_Korchma_Trader1` dialogue, take page11654 offer4293 and
   execute the real buy command for the source-backed item. Verify exact quote,
   Hero debit, one-unit transfer, merchant quantity/row refresh and unchanged
   unrelated state in the next ordinary inventory/trade readouts. Reach one
   insufficient-funds refusal and then the identical valid retry on the same
   receiver. If 2264 exposes a concrete product/consumer defect, use this start
   for its focused fix and reverification; otherwise review early. No detached
   direct-call or decoder-only acceptance.

## Observable acceptance
- Retained source/result evidence joins P55 identity to the native dual-stock
  writer, one real generated item/amount, native valuation inputs and the
  authoritative debit/transfer commit. Positive controls use the existing
  Hero fill and packaged item price records; a wrong/inactive item or
  insufficient stock is a reached contrast, not a guessed bitmap amount.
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
C302 preview/paging and C352's closed verdict. Protected inputs immutable;
configured legacy remains read-only; runtime effects only under the existing
operator envelope and disposable/work rules.

Review at N, achieved scope, material producer/commit invalidation, necessary
protected-file change or repeated equivalent failure without a useful in-plan
alternative. Do not spend a start on another generic Client row/offset census.
No user prerequisite; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Optimization UNMEASURED.

Latest review: `reviews/review-RE-C362.md`. Default verifies the specialist
bridge and `reviews/transitions/RE-C362-to-RE-C363.json`, aligns factual
STATE/NEXT, activates, then completes one verified C362 results report before
begin2263.
