<!-- re-plan {"cycle_id":"RE-C352","revision":1,"status":"active","type":"Source-bound P55 merchant transaction","global_milestone":"G3","baseline_iteration":2238,"review_baseline":2238,"N":3,"latest_review":"reviews/review-RE-C351.md"} -->

# RE-C352 r1 — One source-bound purchase from P55

## Outcome and accounting

From the reachable `l2_1` trader `L2_1.P55_Korchma_Trader1`, use the
ordinary walking consumer to take the actual page 11654 offer 4293 and,
if the reached source supports it, complete one purchase of one unit
from that trader. Bind the real merchant stock, price/currency and
commit path before changing ownership. If one of those joins cannot be
established, the honest partial/blocked result is the **first reached
unbound join** with a controlled boundary, not another preview.

Cycle and review baseline 2238, N3: next 2239, review by 2241/before
2242, hard maximum ten unique starts. The prior two begins were late:
after live gates, observe `start_recorded` for
`python tools/re_workflow.py begin --iteration 2239` before substantive
work. Do the same for each later start; review/setup do not consume N.

## Bounded dependent work

1. Reuse C183's ordinary P55/4293 offer and C302's placed-person/resource
   binding (`reviews/review-RE-C183-r3.md`,
   `reviews/review-RE-C302-r2-close.md`). Start on the supported
   `l2_2_1→l2_1` route, or the existing admitted walking entry if the same
   offer is emitted there. Trace the accepted offer's exact command
   through its consumer, using existing sources and exact actor/resource
   identity. Separate `inv009_armor_trader` definition rows from current
   merchant stock. Follow only the next reached producer/reader for one
   row, not a general inventory/command census.
2. Require source evidence joining one purchased item and quantity,
   merchant owner and live available amount, currency and price
   calculation, actual eligibility, and commit to the Hero owner. Use
   prior C165/C209 payment only as an ownership comparator, never as a
   merchant implementation. If static evidence needs a native trial,
   use only an already supported, gated route to this action in the
   disposable runtime; do not assume the P55 native action is reachable.
   If necessary data remains unbound, retain a matched positive witness
   for the observation method, label the precise remaining join, and
   review rather than making up stock, price, currency or owner data.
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

Latest review: `reviews/review-RE-C351.md`. Verify and apply
`reviews/transitions/RE-C351-to-RE-C352.json`, then wait for the
verified and acknowledged C351 report before 2239.
