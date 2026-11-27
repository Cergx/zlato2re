<!-- re-plan {"cycle_id":"RE-C364","revision":1,"status":"active","type":"P55 merchant-stock producer and visible generated-quantity preview","global_milestone":"G3","baseline_iteration":2266,"review_baseline":2266,"N":3,"latest_review":"reviews/review-RE-C363-r4.md"} -->
# RE-C364 r1 — Produce one source-backed P55 merchant stock record

## Outcome and accounting
Turn the existing reachable P55 offer into one visible, source-generated
merchant-stock record: the ordinary placed-terminal and existing graphical
preview show the exact selected item/reference and positive quantity from
P55's own mode1 inventory producer. This is a required input for later
commerce, not purchase code.

RE-C363 is CLOSED PARTIAL at 4/10 (2263–2266). Its selector-0x0e path is a
`MON_1_0_1` money transfer, not item-purchase proof. C352 and C362 remain
CLOSED PARTIAL; C361 repayment/schema24 v1 continuity remains accepted.
Neither closed cycle's unused ceiling starts transfer.

Cycle baseline2266; review baseline2266; N3, interval0/3, cycle0/10.
Next2267; review by2269/before2270. After verified transition activation,
one acknowledged C363 reporter and live STOP/owner/workflow gates, record
`python tools/re_workflow.py begin --iteration 2267` before substantive work.
N3 is a maximum, not a quota.

## Closed inputs and first missing join
Product1821 binds `l2_1` / `L2_1.P55_Korchma_Trader1` at(233,155), page11654,
offered reply4293 and SEF `inv009_armor_trader` (417 resource rows). Products
1138/883/786 classify `0x1404CAE8` as remove and `0x1404CD28` as add;
`0x140484C8` adds to its second resolved container and removes from its first.
The reached selector-0x0e subtype1 path carries money only and no item key.

Product800 binds mode0 `.inv` restore over actor+0xC/+0x10; product921 binds
the fresh-Hero producer and the existing single-row money loader. Product2263
retains creator `0x14018D19` calling dual routine `0x1404B1C0` with actor
handles, but the authoritative P55 mode1 stock/personal role names and one
generated row/quantity are not joined. Client panel+0x190 and container row
maps are statically bound by C352. Item price and the item-side trade action
remain separate later dependencies.

## Dependent route
1. **2267 — owner/quantity source gate.** Reuse products1138/883/786/800/921/
   1821/1826/2240/2241 and the retained C363 probes; validate current
   authoritative bytes before claims. Decode only the reached creator/dual
   routine/loader bodies needed to name P55 actor+0xC and+0x10 as trade-stock
   versus personal containers. Bind SEF `inv009_armor_trader` to the mode1
   trade-stock side and to Client panel+0x190/container maps. Recover the
   `.inv` row/loader mapping and select one actual row with a source-supported
   positive deterministic quantity under documented world-level and RNG-seed
   gates. Reuse `replay/inventory.py` `NativeRandom32`/`parse_inv` and
   `replay/item_catalog.py`; the existing Hero money row is the positive
   control. Wrong/missing item, failed level gate and zero/nonpositive quantity
   are matched contrasts. Do not infer price from numeric tuple ratios or use
   a preview ordinal/hardcoded amount. If owner role or quantity remains open,
   retain the first missing edge, implement nothing and request early review.
2. **2268 — smallest producer and visible consumer.** Implement only the
   selected merchant record through existing inventory and placed-preview
   paths. The ordinary P55 preview shows its exact technical item, resolved
   reference, positive quantity and source provenance. All unselected rows
   remain resource-only; no synthetic stock quantities, quote, Buy/Sell
   control, funds mutation or item transfer. Preserve owner/money/ledger/
   ordered requests and the existing paging/detail behavior.
3. **2269 — intended-consumer proof or focused repair only.** From ordinary
   reachable P55, verify page11654→4293 publishes the same generated record in
   the real terminal and existing graphical preview. Close/dismiss/reopen
   without duplication. Restart/load behavior must be deterministic or
   explicitly refused; no new save schema. A reached source/preparation
   refusal preserves owner/money/ledger/requests and the identical valid retry
   succeeds once. No detached direct-call or decoder-only acceptance.

## Observable acceptance
- Source evidence names both P55 mode1 containers, identifies the trade-stock
  side, and joins one actual `inv009_armor_trader` row to a positive quantity
  produced by the recovered loader gates. Positive and negative controls are
  recorded; no quantity is guessed from resource-row position.
- Ordinary P55 page11654/reply4293 shows the exact generated item/reference/
  quantity in terminal and graphical preview readouts. The other 416 resource
  rows remain explicitly resource-only.
- Owner, Hero money, ledger, scalars and ordered requests are unchanged.
  Close/dismiss/reopen does not duplicate the record; restart/load is
  deterministic or refuses without mutation. A reached source/preparation
  fault preserves the declared state and the same receiver retries once.
- No price, purchase, sale, funds debit, item transfer, merchant-stock
  mutation, native/captured parity or save-schema expansion is claimed.

## Boundaries and review
PORT_ONLY one P55 generated stock record in the live ordinary consumer.
No purchase/sale, generalized commerce, restock, equipment, combat, other
trader, item-side network action, native world-save format or whole-game
claim. The 417-row resource preview is not transaction acceptance. Protected
inputs remain immutable; configured legacy remains read-only; runtime effects
stay under the operator envelope and `runtime/disposable/work` rules.

Review at N, achieved scope, material owner/producer invalidation, necessary
protected-file change or repeated equivalent failure without a useful
in-plan alternative. If2267 leaves the owner/quantity gate open, do not spend
2268 on a standalone callee dump. No user prerequisite; UA-C023-ATTACH remains
optional/deferred; UA-OMO-VERSION fulfilled. Optimization UNMEASURED.

Latest review: `reviews/review-RE-C363-r4.md`. Default verifies the specialist
bridge and `reviews/transitions/RE-C363-to-RE-C364.json`, aligns factual
STATE/NEXT, then applies closed-cycle `activate`. One C363 reporter is required
before substantive C364 work.
