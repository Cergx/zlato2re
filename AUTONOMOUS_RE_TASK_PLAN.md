<!-- re-plan {"cycle_id":"RE-C352","revision":3,"status":"active","type":"Source-bound P55 merchant transaction","global_milestone":"G3","baseline_iteration":2238,"review_baseline":2240,"N":2,"latest_review":"reviews/review-RE-C352-r2.md"} -->

# RE-C352 r3 — One source-bound purchase from P55

## Outcome and accounting

From the reachable `l2_1` trader `L2_1.P55_Korchma_Trader1`, use the
ordinary walking consumer to take the actual page 11654 offer 4293 and,
if the reached source supports it, complete one purchase of one unit
from that trader. Bind the real merchant stock, price/currency and
commit path before changing ownership. If one of those joins cannot be
established, the honest partial/blocked result is the **first reached
unbound join** with a controlled boundary, not another preview.

Cycle baseline 2238, review baseline 2240. Both research-only starts
and reports (2239–2240) remain counted (cycle 2/10, new interval 0/2).
Next 2241, review by 2242/before 2243; hard maximum ten unique starts.
After live gates and before substantive work, observe `start_recorded`
from `python tools/re_workflow.py begin --iteration 2241`; likewise for
any later start. Review and setup do not consume N.

## Bounded dependent work

1. **One bounded producer acquisition in 2241.** Reuse C183/C302 for
   the actual offered P55 identity and 2239 for the read-only boundary;
   do not rerun either as a milestone. Consult concrete commerce code
   in the configured legacy tree as read-only leads if present. Use
   `evidence/product-iteration-1827.json` only for Server actor activation.
   Start at the retained `runs/iteration2240-c352/fbc0.disasm`:
   panel `+0x190` → `0x120a4b24` on the receiver at `0x12110edc` →
   count/bitmap → row through `0x120a5e90/0x120a5f60`. Work backwards
   from that resolver and row helper to the insertion/update that feeds
   this row. Join stable P55 selection/activation to the correct side
   and the row's item instance/reference and available amount, including
   their authoritative producer. A bitmap slot is not an amount; equal
   numeric handles on opposite sides are not identity. Use a known
   `inv_gui.scr` carried row as a same-method positive control, and
   a wrong or invalid handle or inactive slot as a reached contrast.
   Retain concrete reader/writer edges, the controls and the first
   unbound value if no join. No manager/constructor census, broad
   `.itm` field scans or unproven P55 runtime target route.
2. **Conditional continuation by 2242.** Only after that row is joined
   and exposes a concrete next edge, follow its actual quote caller,
   item field writers (`+0x10/+0xb4/+0xb0` only where reached), currency,
   eligibility/funds and authoritative commit of debit plus one transfer.
   The 2240 helper's field reads, displayed constants and literal
   formula shape are not a bound quote or loader mapping. C165/C209
   are ownership comparators only. If the producer route is materially
   invalidated with no useful in-plan alternative, retain the controlled
   boundary for honest PARTIAL review; no chase for a quota or another
   automatic extension.
3. If bound, implement the smallest reached purchase using the existing
   live owners and transaction boundary. Start from a real funded
   receiver; follow a required input producer if the selected row demands
   one. Observe the quote/offer, buy one unit via the ordinary walking
   command loop, and use live Hero inventory and the same merchant's
   refreshed stock/offer as the consumers of the resulting committed
   delta. Use actual source bounds and identifiers; no hardcoded offer
   from a detached fixture.

## Observable acceptance

- The ordinary held child reaches the placed P55 offer and identifies
  the exact purchasable row, quote and settlement boundary from live
  stock, not a preview ordinal or the raw SEF tuple.
- One accepted command debits the source-backed amount, transfers exactly
  one unit to Hero, updates the actual merchant stock and any
  source-bound currency sink/recipient, and is visible in the next
  ordinary inventory and merchant readouts. Other items, progress and
  requests remain unchanged unless the reached source requires a
  specific side effect. Read-only preview still works without purchase.
- One reachable, source-bound rejected quote/item/funds case leaves
  both owners unchanged and publishes the appropriate refusal. Verify
  with one narrow ordinary scenario and the affected contract check;
  a mocked transaction, preview pass or disconnected parser does not
  satisfy the outcome.

## Scope and gates

One P55 item, no generalized commerce, sale, restock, equipment, save
schema, other trader, or world simulation. Calculated behavior is
PORT_ONLY; no native/captured/admitted parity without separate native
evidence. No speculative repair, old C351 desktop-driver reuse, or
C183/C302 proof replay. Prefer foreground-free acquisition/CLI; any
desktop work requires live STOP/owner/mode, operator-away/idle and
foreground gates before effects. Protected inputs immutable; runtime
only disposable/work. Local method changes need no review. Review
after N or on achieved outcome, material route invalidation, necessary
protected-file change or repeated equivalent failure with no useful
in-plan alternative. `UA-C023-ATTACH` optional/deferred;
`UA-OMO-VERSION` fulfilled.

Latest review: `reviews/review-RE-C352-r2.md`. After independently
verifying the specialist bridge and binding the run ID, run
`verify-revision` then `revise` with
`reviews/transitions/RE-C352-r2-to-r3.json`. No activation, report reset
or closed-cycle reporter for this revision.
