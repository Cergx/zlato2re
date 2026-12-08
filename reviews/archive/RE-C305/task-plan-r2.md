<!-- re-plan {"cycle_id":"RE-C305","revision":2,"status":"active","type":"Calculated journey launcher re-entry","global_milestone":"G2","baseline_iteration":2171,"review_baseline":2172,"N":2,"latest_review":"reviews/review-RE-C305-r1.md"} -->

# RE-C305 r2 — Keep reopened journey input fresh

## Outcome and accounting

The same launcher must reopen a wholly fresh calculated journey after an
ordinary window close or a first-frame refusal. R1 already releases the
slot after retiring motion and child views, but marker hit history remains
in the shared panel dictionary. A reopened panel may refuse a ground click
because a closed panel drew a marker at the same position. Keep that hit
history within the panel that drew it. Close is not Save, Restart or Load.

Cycle baseline 2171; review baseline 2172; 2172 COMPLETED is retained.
N2, first 2173, review by 2174 before 2175.
Latest review: `reviews/review-RE-C305-r1.md`. Criteria 1 and 3 are supported
by the retained r1 run. Criterion 2 is partial at the map hit-test boundary.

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

For criterion 2, a new panel must not refuse a ground click because an old
panel drew a marker there. This is input from the fresh rendered map, not a
requirement to finish a new route or change the planner.

## Dependent work

1. Reuse C305's same-launcher Tk path and earned C285 `l1_2` Load. Join
   `prepare_journey_panel`'s previous-marker capture to the ordinary bound
   image click. Use actual old/new rendered marker geometry: pick an old
   box in the fresh image but outside every current marker. Compare the
   same coordinate, accounting for label/image offsets, on a clean fresh
   `l1_3` panel and after `l1_2` close/reopen. Prefer a point with a positive
   ordinary ground action; do not fabricate geometry, ground targets or
   callbacks. Record the inherited stale-scene refusal on r1.
2. Scope previous marker level, current boxes and stale boxes to one
   panel lifetime, including teardown on first-frame refusal. Keep the
   intentional stale-marker guard after a scene change within the same
   live panel. No general window manager, planner or rendering rewrite.
3. Verify the actual reopened image click dispatches the same fresh ground
   action as the clean control, and the existing within-window stale-marker
   refusal still holds. Retain ordinary close/reopen and first-compose
   retry coverage from r1; check one affected Tk consumer with installed
   image and live input, not a matrix. Update the affected usage notes.
   Optimization UNMEASURED.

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

Only after verified `verify-revision` and `revise`, factual NEXT alignment
and live workflow/STOP/owner preflight, record `begin --iteration 2173`.
No activation/report reset or reporter for r1. Review on achieved
outcome, materially invalidated route, or by 2174 before 2175.
