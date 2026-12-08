<!-- re-plan {"cycle_id":"RE-C305","revision":1,"status":"active","type":"Calculated journey launcher re-entry","global_milestone":"G2","baseline_iteration":2171,"review_baseline":2171,"N":3,"latest_review":"reviews/review-RE-C304-r1-close.md"} -->

# RE-C305 r1 — Reopen the calculated journey from the same launcher

## Outcome and accounting

Make a new calculated journey reachable from the surviving launcher after the
previous journey window is closed. `open_journey_panel` refuses when
`journey_panel['window']` is non-null. `_journey_closed` cancels motion and
closes child windows but does not release the closed panel's receiver.
The first-frame render's Boolean result is also ignored; refused startup
can leave an unusable panel claiming that same slot. Make each successful
panel lifetime own the slot, and make ordinary close and refused publication
release it. Do not make close an implicit Save, Restart or Load.

Cycle and review baseline 2171; N3, first 2172, review by 2174 before 2175.
Latest review: `reviews/review-RE-C304-r1-close.md`.

## Consumer acceptance

1. Enter through the real `Open calculated journey` button. Use the existing
   held C285 forward journey, owned Inventory and Journal, and a real selected
   exit Approach in `l1_2` to reach one live pending motion timer. Close the
   journey window by its ordinary window-close action, not Restart and not
   by closing the launcher. Observe the old panel and children gone, the
   live timer removed with no later advance/handoff, and the held bytes
   unchanged. Before the fix the launcher action cannot open a new instance;
   record that visible consequence, not just a stale internal pointer.
2. In the same launcher invoke the same button again. See one new panel with
   the normal fresh `l1_3` entry, image and controls, without old loaded
   progress/selection/motion or child views. Open Kotar and execute an
   offered reply through the new panel. Opening again while that panel is
   live must not create a second receiver.
3. In an ordinary launcher open, refuse the first actual journey compose
   for a window that is otherwise ready (finite one-shot renderer fault).
   The launcher reports refusal and no half-open journey occupies the slot.
   Restore the exact renderer and retry the same action on that launcher:
   fresh first frame and Kotar controls are usable again. This is not
   constructor/checkpoint parse refusal, not an injected cleanup, and not
   a request to generalize every journey render transaction.

## Dependent work

1. Bind the launcher button, first render, own-window Destroy (not descendant
   Destroy), and the existing motion cancellation and child-close callbacks.
   Use the existing portable checkpoint/exit route; do not re-derive landing
   or scheduling rules to create the pre-close timer. Verify the failure with
   one focused gated Tk consumer.
2. Release only the current panel's slot and panel-owned state, after using
   its current receiver to retire the timer/children. Handle refusal of the
   first frame through the same lifecycle. Keep the launcher and its existing
   load/fresh entry choices intact. No general window manager or second
   journey state store.
3. Verify the changed close/re-entry path and first-frame recovery at the
   actual Tk button/window boundary and update the affected usage notes.
   Capture enough before/after to distinguish an inert reopened window from
   fresh playable input. No test matrix; optimization UNMEASURED absent a
   separate measured baseline.

## Boundaries and review

PORT_ONLY; no native/captured parity, automatic dialogue or fresh world
admission claim. No new entry context, save format, owner or travel rules,
audio-engine work or re-opening C298/C303/C304 proof gaps. Reuse the same
launcher context for verification; preserve the existing explicit
`--resume-checkpoint` semantics rather than silently changing the default.
Use only existing foreground/idle gates while operator is away; in
background-only mode do source work without launching/focusing/capturing Tk.
No new driver, role mapping or user prerequisite. UA-C023-ATTACH
optional/deferred; UA-OMO-VERSION fulfilled.

Only after verified closure/activation, C304 reporting acknowledgement and
live workflow/STOP/owner preflight, record `begin --iteration 2172`.
Review when the outcome lands, when the route is materially invalidated, or
by 2174 before a fourth start; do not reserve a proof-only iteration.
