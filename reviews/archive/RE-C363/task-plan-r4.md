<!-- re-plan {"cycle_id":"RE-C363","revision":4,"status":"active","type":"One source-bound P55 purchase through the ordinary terminal consumer","global_milestone":"G3","baseline_iteration":2262,"review_baseline":2265,"N":2,"latest_review":"reviews/review-RE-C363-r3.md"} -->
# RE-C363 r4 — Classify selector-0x0e and close whole-function P55 ownership, then buy once only if proven

## Outcome and accounting
Turn the existing reachable P55 offer into one actual, source-supported
purchase: the ordinary placed-terminal consumer opens P55's trade request,
selects one genuinely generated merchant item, shows the source-backed quote,
commits exactly one unit and the exact debit, and refreshes both live owners.
A reached insufficient-funds or preparation refusal preserves both owners,
Hero money and the open offer; the identical valid action retries once.

This remains the same G3 purchase outcome as r1/r2/r3. C352 remains CLOSED
PARTIAL; C362 remains CLOSED PARTIAL at 8/10 with reporting acknowledged.
Neither closed cycle's unused ceiling starts transfer.

Cycle baseline 2262; review baseline 2265; N2, interval 0/2, cycle 3/10.
Starts2263,2264 and2265 are preserved as partial/research-only. Next2266;
review by2267/before2268. After verified revision application and live
STOP/owner/workflow gates, record
`python tools/re_workflow.py begin --iteration 2266` before substantive work.
N2 is a maximum, not a quota.

## What is closed and what is not
Client `0x1206DC4D..0x1206DC52` pushes `(amount,0,1,0x0e)`; host
`0x40FF2B..0x40FF8E` serializes it; Server `0x140294A0` dispatches
`.data1 0x1408F834 -> 0x140299DA -> 0x1402F0A8` with subtype1 and the third
word. Product-iteration-941 is the matched transport control. The first word
is a transmitted amount, not proven Hero balance; actor
`+0x4D4/+0x4E4/+0x4E8` are not proven inventories.

Subtype1 calls `0x14048518(+0x4E8,+0x4D4,0)` and
`0x14048518(+0x4D4,+0x4E4,0)`, then for a positive amount calls
`0x140484C8(+0x4E4,+0x4D4,amount)`. The latter resolves two mapped container
IDs and invokes `0x1404CD28` on the second and `0x1404CAE8` on the first with
key `0x140920A8 = MON_1_0_1`. R3 proves that `0x1404CD28` rejects zero and
routes through `0x1404DBEC`; its retained listing is only the first window.
The `0x1404CAE8` listing stops at `0x1404CBBE`, before the mutation tail.
Add/remove direction, container roles, item movement, funds guard, partial
failure and whether selector0x0e is buy, sell or an unrelated transfer remain
unbound. P55 mode1 owner IDs, normal merchant side, generated item/quantity
and price also remain unbound.

## Final bounded route
1. **2266 — whole-function source gate; implement immediately only if closed.**
   Reuse the retained full Server disassembly, product1138/883 add/remove
   contracts, C179/1832/1833 SEF loader/numeric-ID maps, C352 Client row maps,
   product800 mode0 restore control, product921 creator anchor and product941
   transport control. Validate current authoritative bytes. Decode complete
   reached bodies, not first instruction windows, for Server `0x1404CD28`,
   `0x1404CAE8`, `0x1404DBEC`, `0x1404A04C`, `0x14048518` and `0x140484C8`,
   plus Client `0x1206DA08` and both sides of `0x1206DBB0..0x1206DCD6`.
   Bind ABI/argument order, signed quantity, source/target container owners,
   item key, guards, exact mutation order, partial-failure behavior and return
   semantics. Use known add/remove behavior as a positive control and
   wrong/missing-container, zero/negative and excess-amount cases as matched
   contrasts. Explicitly classify selector0x0e as purchase, sale or another
   transfer before calling it a buy.
   Join exact `L2_1.P55_Korchma_Trader1` person/SEF identity to actor
   `+0xC/+0x10`, the mode1 owner IDs and the normal merchant side, not the
   decreased personal side. Select one actually generated row/amount through
   existing `replay/inventory.py` RNG/fill and `replay/item_catalog.py`; never
   use a preview ordinal or hardcoded offer. Bind the selected item/reference,
   quote and transmitted amount through the Client consumer.
   If every named join closes and proves selector0x0e is the purchase commit,
   implement the smallest ordinary buy in the same start through existing
   owner/transaction/publication paths. Prepare quote, debit, one-unit Hero
   delta and merchant-stock delta before publication. If native helpers are
   non-atomic, use an explicit port preflight and single commit and label it a
   port safety boundary, not native parity. If the operation is sale/transfer,
   the merchant side cannot be distinguished, or any named join remains open,
   retain the first missing edge with matched controls, implement nothing and
   request early review.
2. **2267 — intended-consumer proof or focused repair only.**
   From ordinary reachable P55, take page11654 offer4293 and execute the real
   buy command for the source-backed item. Verify exact quote, Hero debit,
   one-unit transfer, merchant quantity/row refresh and unchanged unrelated
   state in the next ordinary inventory/trade readouts. Reach one consumer
   preflight insufficient-funds refusal and then the identical valid retry on
   the same receiver. Use this start for focused repair only if2266 exposes a
   concrete product/consumer defect; otherwise review early on achieved scope.
   Do not start2267 if2266 stopped at the source gate. No detached direct-call
   or decoder-only acceptance.

## Observable acceptance
- Retained source/result evidence classifies selector0x0e and joins exact P55
  identity to the native mode1 dual-container writer, one real generated
  merchant item/amount, native valuation inputs and the authoritative operation.
  It identifies both owners and records helper order, guard and partial-failure
  semantics. Positive controls use the known add/remove path, action2 transport
  and packaged item records; wrong/inactive item or insufficient stock is a
  reached contrast, not a guessed bitmap amount.
- The ordinary command loop buys exactly one unit once. Hero money changes by
  the exact quoted amount; Hero gains exactly one item instance; merchant
  stock loses exactly one unit; the next live readouts agree. Other owners,
  rows, scalars and ordered requests remain unchanged.
- Reached refusal preserves the complete declared live owner/stock/money/offer
  projection and the identical valid retry commits once. No synthetic stock,
  preview ordinal, direct registry/session call or mocked transaction counts.
  Any port-only atomicity/funds guard stronger than the decoded native helper
  is stated explicitly and is not labeled native behavior.
- If Save is requested while the new merchant-stock mutation is not represented
  by an existing exact writer, it refuses without changing the target or live
  state. No silent partial persistence and no speculative schema expansion.

## Boundaries and review
PORT_ONLY one P55 item and one proven buy direction in the live ordinary
terminal. No native/captured/admitted parity, generalized commerce, sale,
restock, equipment, combat, other trader, save-schema expansion, native
world-save format or whole-game claim. Preserve C165/C209 payment,
C301/C304 inventory, C302 preview/paging and C352's closed verdict. The 417-row
resource preview remains read-only and is not transaction acceptance.
Protected inputs remain immutable; configured legacy remains read-only;
runtime effects stay under the existing operator envelope and disposable/work
rules.

C352 plus C363 now total six research-only starts without commerce. This is the
final purchase interval: no generic Client row/offset census, loader-handle
chase, tuple sample, standalone callee dump or blind native merchant
click/projection hunt. If2266 leaves any named source gate open, the next review
must close C363 honestly rather than authorize another purchase probe. Review
at N, achieved scope, material producer/commit invalidation, necessary
protected-file change or repeated equivalent failure without a useful in-plan
alternative. No user prerequisite; UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled. Optimization UNMEASURED.

Latest review: `reviews/review-RE-C363-r3.md`. Default verifies the specialist
bridge and `reviews/transitions/RE-C363-r3-to-r4.json`, aligns factual
STATE/NEXT, then applies `revise`. No activation, REPORTS reset or reporter.
