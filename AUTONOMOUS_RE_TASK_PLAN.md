<!-- re-plan {"cycle_id":"RE-C363","revision":3,"status":"active","type":"One source-bound P55 purchase through the ordinary terminal consumer","global_milestone":"G3","baseline_iteration":2262,"review_baseline":2264,"N":3,"latest_review":"reviews/review-RE-C363-r2.md"} -->
# RE-C363 r3 — Resolve selector-0x0e owner semantics and P55 mode1 stock, then buy once

## Outcome and accounting
Turn the existing reachable P55 offer into one actual, source-supported
purchase: the ordinary placed-terminal consumer opens P55's trade request,
selects one genuinely generated merchant item, shows the source-backed quote,
commits exactly one unit and the exact debit, and refreshes both live owners.
A reached insufficient-funds or preparation refusal preserves both owners,
Hero money and the open offer; the identical valid action retries once.

This is the same G3 outcome as r1/r2, not a C352 acceptance promotion and not a
continuation of C362's unbound debt row. C352 remains CLOSED PARTIAL. C362
remains CLOSED PARTIAL at 8/10 and its result is acknowledged; its unused
ceiling starts do not transfer.

Cycle baseline 2262; review baseline 2264; N3, interval 0/3, cycle 2/10.
Starts2263 and2264 are preserved as partial/research-only. Next 2265; review
by2267/before2268. After verified revision application and live STOP/owner/
workflow gates, record `python tools/re_workflow.py begin --iteration 2265`
before substantive work. N3 is a bounded integration interval, not a quota.

## Decisive source correction
The Client→host→Server transport is closed, but purchase semantics are not.
Client `0x1206DC4D..0x1206DC52` pushes `(amount,0,1,0x0e)`; host
`0x40FF2B..0x40FF8E` serializes it; Server `0x140294A0` dispatches
`.data1 0x1408F834 -> 0x140299DA -> 0x1402F0A8` with subtype1 and the third
word. Do not call the first word Hero balance without the Client producer
join, and do not call actor `+0x4D4/+0x4E4/+0x4E8` inventories without their
writer/consumer proof.

Subtype1 calls `0x14048518(+0x4E8,+0x4D4,0)` and
`0x14048518(+0x4D4,+0x4E4,0)`, then for a positive amount calls
`0x140484C8(+0x4E4,+0x4D4,amount)`. The latter resolves two mapped container
IDs, calls the known add primitive `0x1404CD28` on the second and known remove
primitive `0x1404CAE8` on the first with constant key `0x140920A8`, then
returns1 on the normal path. Existing evidence1138 establishes void removal,
possible partial drain and ignored leftover demand. This is not proof of a
funds preflight or atomic debit. `0x14048518` resolves two containers and
iterates source slots into `0x1404A04C`; its owner/mutation effects remain
unbound. The mode1 `FUN_14018990` branch calls `0x1404B1C0` at `0x14018D19`,
but P55's two owner IDs, normal merchant side, generated item/amount and
price remain unbound.

## Concrete inputs and dependent work
1. **2265 — close or decisively refute the source contract in one batch.**
   Reuse the retained full Server disassembly, product1138/883 add/remove
   contracts, C179/1832/1833 SEF loader/numeric-ID maps, C352 Client row maps,
   product800 mode0 restore control, product921 creator anchor and product941
   transport control. Validate current authoritative bytes; legacy `Trade.ts`,
   `verify-native-trade.mjs` and RE notes remain leads only.
   Resolve the constant at `0x140920A8`; decode complete `0x140484C8` and
   `0x14048518` bodies plus `0x1404A04C`; bind argument order, source/target
   container owners, item key, guards, partial-failure behavior and return
   semantics. Use the known add/remove command path as positive control and
   wrong/missing-container, zero/negative and excess-amount cases as matched
   contrasts. Do not infer success from the helper's constant return.
   Decode Client `0x1206DA08` and panel `+0x24C/+0x250/+0x254`; join the
   selected item/reference, quote and transmitted amount through
   `0x1206E8D0`. Bind exact `L2_1.P55_Korchma_Trader1` person identity to
   actor `+0xC/+0x10`, the mode1 owner IDs and the normal merchant side, not
   the decreased personal side. Select one actually generated row/amount via
   existing `replay/inventory.py` RNG/fill and `replay/item_catalog.py`, never
   a preview ordinal or hardcoded offer.
   Implement nothing unless the evidence proves that selector0x0e is the
   purchase commit and binds item/reference, quantity, price, both owners,
   funds guard and exact mutation order. If it is an unrelated transfer, the
   merchant side cannot be distinguished, or any named join remains open,
   retain the first missing edge with matched controls and stop for early
   review. No blind native merchant click/projection hunt.
2. **2266 — implement the smallest proven ordinary buy.**
   Add one bounded buy action to the existing `replay/placed_terminal.py`
   trade consumer, reusing existing owner/transaction/publication paths.
   Prepare quote, debit, one-unit Hero delta and merchant-stock delta before
   publication. If the native helpers are non-atomic, use an explicit port
   preflight and single commit and label that as a port safety boundary, not
   native parity. Unknown item, absent/insufficient stock, insufficient funds,
   duplicate commit, malformed source or preparation failure leaves both
   owners, Hero money, unrelated rows/scalars/requests and the open offer
   unchanged. Do not start this step if2265 stopped at the source gate.
3. **2267 — intended-consumer proof or focused repair only.**
   From ordinary reachable P55, take page11654 offer4293 and execute the real
   buy command for the source-backed item. Verify exact quote, Hero debit,
   one-unit transfer, merchant quantity/row refresh and unchanged unrelated
   state in the next ordinary inventory/trade readouts. Reach one consumer
   preflight insufficient-funds refusal and then the identical valid retry on
   the same receiver. Use this start for a focused repair only if2266 exposes
   a concrete product/consumer defect; otherwise review early on achieved
   scope. No detached direct-call or decoder-only acceptance.

## Observable acceptance
- Retained source/result evidence joins exact P55 identity to the native mode1
  dual-container writer, one real generated merchant item/amount, native
  valuation inputs and the authoritative selector-0x0e operation. It proves
  whether the operation is a purchase, identifies both owners and records
  helper order, guard and partial-failure semantics. Positive controls use
  the known add/remove path, action2 transport and packaged item records;
  wrong/inactive item or insufficient stock is a reached contrast, not a
  guessed bitmap amount.
- The ordinary command loop buys exactly one unit once. Hero money changes by
  the exact quoted amount; Hero gains exactly one item instance; merchant
  stock loses exactly one unit; the next live readouts agree. Other owners,
  rows, scalars and ordered requests remain unchanged.
- Reached refusal preserves the complete declared live owner/stock/money/offer
  projection and the identical valid retry commits once. No synthetic stock,
  preview ordinal, direct registry/session call or mocked transaction counts.
  Any port-only atomicity/funds guard that is stronger than the decoded native
  helper is stated explicitly and is not labeled native behavior.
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
alternative. The2265 named source gate is a hard stop: do not spend another
start on a generic Client row/offset census, loader-handle chase, tuple sample,
standalone callee dump or blind native merchant click/projection hunt. No user
prerequisite; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Optimization UNMEASURED.

Latest review: `reviews/review-RE-C363-r2.md`. Default verifies the specialist
bridge and `reviews/transitions/RE-C363-r2-to-r3.json`, aligns factual
STATE/NEXT, then applies `revise`. No activation, REPORTS reset or reporter.
