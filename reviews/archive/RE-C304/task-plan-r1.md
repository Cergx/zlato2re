<!-- re-plan {"cycle_id":"RE-C304","revision":1,"status":"active","type":"Live carried inventory row/weight recovery","global_milestone":"G3","baseline_iteration":2170,"review_baseline":2170,"N":3,"latest_review":"reviews/review-RE-C303-r3-close.md"} -->

# RE-C304 r1 — Recover the live carried Inventory after a source refusal

## Outcome and accounting

Keep the journey's open Inventory usable after a transient packaged-source
failure for an earned or restored Hero. `update_journey_inventory` currently
caches the new owner signature and clears the list/detail before resolving
rows and weight. On failure, the same-owner refresh skips the read and clicking
Inventory merely raises the window. The refusal can outlive the actual fault.
Only publish/cache a complete successful read; let the player retry the live
view without changing owner or closing the window. An old owner's rows or a
partial total must never be presented as current.

Cycle and review baseline 2170; N3, first 2171, review by 2173 before 2174.
Latest review: `reviews/review-RE-C303-r3-close.md`.

## Consumer acceptance

1. Reuse C301's ordinary calculated Tk journey and held C285 Load or actual
   earned Kotar owner. With Inventory open, arrive at a real owner change.
   Observe populated rows/total on an unfaulted control, then reach one
   precisely identified packaged name/weight read during the Inventory
   refresh. Fault that actual read only, not the Tk callback, not the detail
   method and not checkpoint or farewell preparation. Record the member
   and actual current owner with a distinguishing old/new item or ownership
   state. Pre-fix behavior is a persistent refusal on ordinary retry; keep
   the resulting visible state, not just a caught exception.
2. The journey's ordinary Load or earned farewell succeeds; it does not
   undo or duplicate progress because a read-only view refused. In the
   same open Inventory show a diagnostic and no selectable stale or partial
   readout. Restore the identical reader and invoke ordinary Inventory again
   with the same owner and same window, without Dismiss, Restart, or another
   owner change. Check the visible exact rows and full carried total against
   the unfaulted owner control; select one recovered row using the live
   kind/ref detail, and verify the owner and checkpoint bytes are unchanged
   across the refusal and read-only retry.
3. One real refresh with unchanged successfully rendered owner keeps its
   usable list/detail without redundant source work. A subsequent normal
   owner change or Restart switches the same view to the new live owner or
   the existing unavailable state, never stale selectable detail. No proof
   matrix, new controls for legacy Entry cutover, or broad suite.

## Dependent work

1. Bind the C301 Tk view and Load/farewell producer to the read calls in
   `replay/placed_terminal.py`: `_inventory_rows` resolves live item labels
   from SDB, and `_carried_total_with_contributions` resolves current weights
   via `carried_weights`/`resolve_item_weight`. Identify one consumed source
   member at the view refresh and use that boundary for the focused reproducer.
2. Repair the view's success cache and wire ordinary Inventory activation
   to retry a refused view. Reuse existing readout/detail paths and the ordinary
   panel refresh; avoid a second owner model, polling/background retries,
   rereading known-successful inventories on every movement frame, or accepting
   any weight that the shared reader rejects.
3. Verify the changed Tk consumer in its earned/restored session with the
   visible refusal, recovery and next owner state above. Keep one narrow
   observing regression on the actual view and update the affected usage notes.
   Report optimization UNMEASURED unless there is a separate measured baseline.

## Boundaries and review

PORT_ONLY. Do not reopen C301 cutover or isolated detail proof. No changes to
owner rules, terminal inventory semantics, checkpoint format, travel planner,
equipment, stock/prices/commerce, native parity or real audio. Use existing
foreground/idle gates only while the operator is away; in background-only
mode perform source work without launching/focusing/capturing Tk. Follow the
protected-input policy; use configured legacy reference read-only if relevant.
No new driver, role change or user prerequisite. UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled.

Only after the verified close, activation, C303 reporting acknowledgement
and live workflow/STOP/owner preflight, record `begin --iteration 2171`.
Review when acceptance lands, source/result materially invalidates this
route, or at N before a fourth start; do not reserve a proof-only finalizer.
