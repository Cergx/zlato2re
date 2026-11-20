<!-- re-plan {"cycle_id":"RE-C334","revision":1,"status":"active","type":"Connected Journey travel","global_milestone":"G4","baseline_iteration":2213,"review_baseline":2213,"N":4,"latest_review":"reviews/review-RE-C333.md"} -->

# RE-C334 r1 — Continue the restored l10_5 journey into l21_2 and back

## Outcome and accounting

Give the player a new walkable destination beyond the closed P551 visit.
From the earned C333 checkpoint, take the authored l10_5 → l21_2 edge,
walk on the installed destination map, and take the authored return to
l10_5 with the Commander and P551 progress intact. The deliverable is
ordinary Journey play, not a diagnostic scene load. Baseline and review
baseline 2213; N4, next 2214, review by 2217 before 2218. Durably begin
before substantive work; hard maximum ten unique starts including failures.

## Dependent work

1. Bind required inputs before modifying eligibility. The C331 `stages.json`
   under `runs/c255-acq-20261120T201402Z-18332-725800/commander-progression-shots/`
   (`fa66a616…`) at `l10_5_arrival` records the real row
   `tg_exit_L21_2.scr` → `L21_2_e_L10_5` cell `(95,338)`, refused as
   `unsupported-target`. `runs/iteration2210-c331-l10_5/edge-negative.json`
   retains the reciprocal `l21_2/tg_exit_L10_5.scr` row as unsupported.
   These are route leads, not scene/landing proof. Use the existing
   packaged resolver and configured inputs to bind both exact scripts,
   live source action points/masks, named entry coordinates/directions,
   exact `.lvl`/lightmap reads through the standard loader, clear
   footprint landings and a demonstrably reachable destination walk.
   Use the admitted `l10_5→l10_1` edge as a positive resolver control.
   A `.sef` or `.sdb` alone is not a scene. Missing exact input or no
   supported landing gets a bounded blocker with the failing boundary;
   no nearest-entry rescue, fabricated asset or switch to l10_5_1.
2. If the inputs close, extend the existing `walk_target_supported`
   exact-edge policy only for `l10_5/tg_exit_L21_2.scr/l21_2` and
   `l21_2/tg_exit_L10_5.scr/l10_5`. Listing and actual travel must
   agree; keep `WALK_DESTINATIONS`, entry/mask/footprint guards and
   destination preparation/publication contracts. Leave unrelated
   sources/scripts unsupported. Reuse the earned, pinned C333 schema20
   (`6d5445e7…`, `save_path` in the retained consumer JSON listed in
   `reviews/archive/RE-C333/reporter-inputs.json`) via ordinary Commander
   graphical resume; do not replay Commander/P551,
   previous Take faults or Save/Load proof.
3. Verify one fitted Journey route and one reached new-edge preparation
   refusal. Gate before root/Toplevel, focus, actions, each wait/pump
   and target capture; bind HWND/PID and foreground at applicable
   boundaries, abort on user input or target loss, and clean only
   owned runtime. Do not reuse ungated pumps from the C333 harness.

## Intended consumer acceptance

- Ordinary graphical resume observes the closed l10_5 visit and selects
  the current `tg_exit_L21_2.scr` row. Take installs l21_2 at the bound
  entry with its own walkable map, current markers/rows and no stale
  page. A normal map action makes a nonzero visible ground walk there.
- On the same Journey choose the live reciprocal row and Take to
  the exact l10_5 return entry. Check published scene and current
  controls, exact Hero rows `532×1`, `812×1000`, and both earned scalar
  values across resume, arrival, walk and return, without scripted
  grant or seeded state. The admitted l10_1 edge and an unrelated
  unsupported source/script scope must still distinguish correctly.
- One reached fault at actual new-edge destination preparation:
  refusal retains inspected source, visible selector, installed frame
  and checkpoint bytes, then the same Take without reselection
  completes. Fit it into the one route; no broad regression suite
  without an observed contract break.

## Limits and review

- PORT_ONLY; no new checkpoint profile, arbitrary l10_5 admission,
  D551/lost entrance, native/captured parity or claimed native trigger
  radius. Fixture/preflight or desktop skip cannot pass gameplay
  acceptance. Background packaged work is allowed when desktop gates fail.
- Review at N or early only on achieved outcome, material invalidation,
  necessary protected-file change, or repeated equivalent failure with
  no useful in-plan alternative. Repair local methods in-cycle.
- No user-only prerequisite; UA-C023-ATTACH remains optional/deferred,
  UA-OMO-VERSION fulfilled. Honor live STOP, mode, ownership and
  immutable input boundaries.

Latest review: `reviews/review-RE-C333.md`. Verify specialist execution
and `reviews/transitions/RE-C333-to-RE-C334.json`, align STATE, activate
and acknowledge one verified C333 reporter before beginning 2214.
