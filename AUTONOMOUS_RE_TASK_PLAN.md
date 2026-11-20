<!-- re-plan {"cycle_id":"RE-C336","revision":1,"status":"active","type":"Connected Journey travel integration","global_milestone":"G4","baseline_iteration":2215,"review_baseline":2215,"N":4,"latest_review":"reviews/review-RE-C335.md"} -->

# RE-C336 r1 — Walk from the restored cave to its authored exit

## Outcome and accounting

Leave the resumed l21_2 cave by moving the Player into the active
authored exit mask, then carry the Journey through l10_5 to l10_1.
Use **Approach selected exit**, not **Take selected exit**, for the
cave departure. The latter already works and is intentionally
point-selected, not a Player-position gate. Cycle and review baseline
2215; N4, next 2216, review by 2219 before 2220. Begin durably before
substantive work. Ten unique starts is the hard ceiling.

## Dependent work

1. Bind the exact `l21_2/tg_exit_L10_5.scr/l10_5` route. Reuse C334's
   `runs/iteration2214-c334/preflight.json`: `trigger_4.csx`, rectangle
   `[1030,3126,339,116]`, representative point `(1125,3128)` in
   client-map pixels, and landing `L10_5_e_L21_2` cell `(42,48)`,
   direction 4. Use the earned schema21 document
   `runs/c255-acq-20261120T221954Z-22096-782300/c335-shots/c335-cave.journey`
   (SHA-256 `99b4282bf22de690aad73ea2a39ab75c76d7b4c4616ad3076a75dbe906e60a84`);
   its `(1182,3046)` starts outside the trigger rectangle. Verify
   exact current mask/scene/landing reads, a hit/miss control and a
   positive cardinal Player route on the same lattice from the saved
   XY into a footprint-clear active pixel. Report no-route, limit
   and source failure distinctly; a representative hit alone is not
   a reachable endpoint.
2. Bind this exact scheduled departure to those candidates and the
   actual arrived XY. Reuse the packaged point policy, shared ranked
   bounded search and staged handoff. Do not decode the mask per
   candidate or change the unrelated scheduled exits. The old code
   plans to nearby footprint anchors and submits the representative
   point at handoff; measure its actual endpoint once if needed, but
   don't presuppose a bad handoff. Revalidate the live exact row and
   arrived point before travel. No instant Take fallback, widened
   mask, snapped substitute, new admission or schema change.
3. Establish a fail-closed acquisition method **before** any new
   desktop run. Gate each root/Toplevel, focus, input, pump and
   capture; verify owned HWND/PID before focus/effect, foreground
   where relevant and idle/user-activity at the required boundaries.
   Use target-window capture if capturing pixels. Do not reuse the
   C334/C335 lift/focus/pump-before-check helper or rectangle capture
   as target isolation. If the gate denies, continue background-safe
   source/consumer work without desktop effects; no skip or loader
   substitute counts as graphical acceptance.

## Intended consumer acceptance

- Resume the pinned file via the ordinary Commander Journey. Select
  the live cave return row. Approach presents a positive source
  walk and hands off exactly once, only after the actual reached
  Player XY passes the active mask and footprint checks. Join
  the selected row, moving/source and arrived coordinates, tested
  mask pixel and installed `L10_5_e_L21_2` at `(510,436)`.
- Exercise a bounded arrival refusal for this same row (e.g. a
  reached mask-read failure that is restored before retry); retain
  the shown source endpoint, selection and carried progress with
  no handoff. Retry the same Approach, without falling back to Take.
  Include an off-mask control that distinguishes using the Player's
  XY from silently reusing a good representative point.
- At the l10_5 arrival use the live `tg_exit_L10_1.scr` row for the
  onward leg to `L10_1_e_L10_5` at `(174,1282)`. Check current scene
  controls and exact carried `532×1`, `812×1000` and both earned
  scalars across the scheduled departure and onward travel. This
  consumes the new arrival; do not replay the C332 conversation or
  repeat C335 Save/Load acceptance. Exercise only the affected route
  and relevant existing controls.

## Limits and review

- PORT_ONLY movement-to-exit integration, not native trigger timing
  or collision parity, arbitrary travel, a generic footprint/trigger
  policy, new actor/quest behavior or checkpoint coverage. If the
  source-supported route cannot reach a clear hit, preserve the
  decisive bounded blocker; do not promote explicit Take instead.
- Review at N or early on achieved outcome, material invalidation,
  necessary protected-file change, or repeated equivalent failures
  with no useful in-plan alternative. Repair local methods in-cycle.
- No user prerequisite; `UA-C023-ATTACH` optional/deferred,
  `UA-OMO-VERSION` fulfilled. Honor STOP, mode, owner and protected inputs.

Latest review: `reviews/review-RE-C335.md`. Verify specialist execution
and `reviews/transitions/RE-C335-to-RE-C336.json`, align STATE, activate
and acknowledge one verified C335 reporter before beginning 2216.
