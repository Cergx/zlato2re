# RE-C659 r2 review — close COMPLETED at revision 2

DISPOSITION: close-completed

Verdict: **COMPLETED rule met as narrowed below. RE-C659 closes
COMPLETED at revision 2 with two counted starts (2975 r1 partial +
2976 r2 completed); two r2 interval starts and eight ceiling starts
are surrendered at this early acceptance review (review was due
after 2978).** The bundled r2 start decoded the CG_durazky door
occupancy layer with its binding positive controls, reached the
re-priced primary stand (3426,1390) natively (assert d=1), refuted
cursor-only firing there by hover, opened door_durazky during the
representative-click leg (frames below), and then entered the
trigger_42 mask on foot after the feet-goal click, transitioning to
the packaged L1_2_8 entry (45,84) pos (546,760). The implicated
port divergence was real (pre-fix endpoint (3426,1390) cell (285,154),
0 active px, feet_entry false), and the edge-flagged asset42 fix
(edge-only opened-door planning state + native-free mask-cell goal)
reproduces the bound player action through the ordinary exit walk
(endpoint (3438,1309) cell (286,145), 104 active px). Successor
RE-C660 takes the next L1_2 interior pedestrian exit. No successor
execution in this dispatch.

## Independently checked (2976, plus 2975 controls)

- Gate+hit exact: drive9 `gate` hero (3354,643)/(279,71), hit id22
  (hit1 snap, pointer retained in analysis manual_legs). T11 arrival
  (309,51) pos (3714,463) in-driver (`t11_arrival`, key76) after the
  west route; sampler owned in-driver, 1168 rows / 294.1 s span,
  `gaps_over_1s: []` (`analysis.json`, recomputed by fit.py from
  pos.jsonl timestamps — note the stored `max_gap_s: null` because
  the gaps list is empty, so the no-gap claim rests on the empty
  list, not on a computed max).
- Occupancy decode through the existing consumers
  (`decode.json`/`decode2.json`/`reprice.json`/`preregistration.json`):
  CG_durazky 62 cells, bbox [286,144,292,155]; door_durazky SEF
  state 0 (closed); 59 mask-rectangle cells CG-blocked closed.
  Door point (3409,1289) triple-converges: open trigger T41
  (3379,1288), close trigger T40 (3408,1288), SDSC static_1
  placement (3409,1289). Binding controls pass: priced stand cell
  (290,154) and feet-goal cell (290,153) blocked closed / free
  open; rep cell (285,144) static-blocked outside CG; east corridor
  free in all layers.
- Rivals at the re-priced stand (drive9.jsonl): primary stand
  asserted d=1 at (3425,1389) before hover and rep-click; hover at
  rep (3425,1302) over the 8 s watch: no transition, hero stationary
  — cursor-only refuted at the re-priced stand (door closed in
  `hover.png`: flat glass, «Закрытая дверь»). ONE rep click: hero
  walked southeast to the edge stop (3462,1435)/(288,159), no
  transition; in `repclick.png` the door glass is swung open with
  message «Открытая дверь» — the door opened during this leg.
- Manual completion (same session pid5532, snap-sampled): doorbefore
  snap (3462,1435) door already open («Открытая дверь»,
  `doorbefore.png`); ONE door click (3409,1289) screen (477,551),
  delivery down/up recorded (`doorclick2976.jsonl`); doorafter snap
  22 s later same pos (3462,1435), door still open, message bar
  empty, no transition. Then ONE feet click (3486,1381) screen
  (554,643) (`feet2976.jsonl`); arrival snaps
  feet2976snap/feet2976snap2/arrival2976 all pos (546,760) grid
  (45,84) — exactly the packaged `L1_2_8_e_L1_2` anchor. Contrast
  2975 (fresh session, door closed): feet-goal click from the south
  leg stopped at (3460,1435) d=54 with no entry; east-stand feet
  click no move/no transition; every northward probe stopped at
  the footprint edge. A stale-reading or single-snap artifact does
  not fit the changing sequence (closed-door hover frame -> open-door
  rep frame -> edge stop -> arrival anchor).
- Port consumer (read directly): `replay/placed_terminal.py`
  `l12_l128_feet_edge` (l1_2 / tg_exit_L1_2_8.scr / L1_2_8),
  `_feet_asset` 42 for this edge, and for this edge only
  `set_state('door_durazky', 1)` on the walker scene before
  entry-cell computation (PORT_ONLY opened-door model); approach
  fallback below unchanged. New pin
  `test_exact_l1_2_trigger42_feet_goal_through_open_door`
  (`tests/test_exit_goal.py:49`) asserts asset42, endpoint in mask
  cells and in `feet_entry_cells`, frozen state unchanged. Retained
  logs: exit_goal 9 OK, exit_point 3 OK, ground_movement 65 OK,
  kotar_terminal_checkpoint 50 OK
  (`runs/test-battery/runs/re-2976/`). RED-before-fix and the
  0px -> 104px endpoint values rest on the retained evidence/
  portcheck (reviewer read the fix and pin; parent reruns).

## Judgement on the disclosed weaknesses

1. **Snap-sampled manual door/feet legs (assert-skipped in driver):
   acceptable-with-disclosure, scoped.** The driver asserted the
   primary stand for the door/feet legs (d=45 after the rep walk,
   both legs skipped) — a leg-pricing defect against the plan's
   door branch, which prices the door click from the footprint-edge
   stop; the manual completion from the proven edge stand
   (3462,1435, d=2 from (3460,1435)) follows the plan geometry.
   The walk into the mask is snap-bracketed (edge snap -> feet
   click -> arrival snaps), not sampler-traced row-by-row: the
   C654 precedent (sampler terminated at the stand, walk bracketed
   by snaps, closed COMPLETED) applies — the untraced firing pixel
   is a carried limit on the internal predicate, not on the
   player-visible outcome or the port rule. Correction 2 narrows
   the sampler claim accordingly.
2. **No same-session door-closed feet control immediately before
   the door click: acceptable-with-disclosure.** The 2975 session
   (fresh load, SEF0 closed door) supplies the closed-door controls
   at the same feet goal and stop line: south-leg feet click stops
   at the edge, east-stand feet click no move, northward probes
   stop at (3459-3460,1435); in 2976 itself the closed-door phase
   is retained (`hover.png` «Закрытая дверь», hero at primary
   stand d=1) before the rep click opened the door. Residual: no
   feet click from the exact edge stand while closed in the 2976
   session — named below as the successor-design discriminator if
   this edge is ever reopened; it cannot change the port rule,
   whose planning applies the opened-door state either way.
3. **Decoded south edge row155 vs native stop row159:
   acceptable-with-disclosure, with correction 3.** The binding
   controls above pass and the native entry through cell (290,153)
   after opening proves the passage traversable when open; the
   4-cell stop offset mechanism (hero sprite extent vs an
   undecoded occupancy fringe rows156-158) stays unseparated and
   is carried, not fitted.

## Corrections to the 2976 evidence claims

1. **Door-opener attribution narrowed.** Evidence/finish credit the
   manual door click (3409,1289) with changing door state (region
   diff 3.885). The retained frames discriminate otherwise:
   `hover.png` door closed («Закрытая дверь»); `repclick.png` door
   open («Открытая дверь», hero at edge); `doorbefore.png` already
   open with the open message; `doorafter.png` still open, message
   empty. The door opened during the rep-click leg (rep point
   (3425,1302) and door point (3409,1289) are ~20 px apart, both in
   the door interaction area); the manual door click produced no
   transition and no demonstrable state change — region diff 3.885
   (full frame 0.379) also fits message clearing / idle or NPC
   motion and is not proof of a toggle at that click. The bound
   statement is: door-area clicking opened door_durazky before the
   feet click; the exact opener click is unseparated. The
   `placed_terminal.py` comment ("a click on the door point opens
   it") carries the same over-specific wording; behavior is
   unaffected (planning applies the opened state), parent may align
   the comment opportunistically.
2. **Sampler scope narrowed.** "Under owned continuous sampler"
   holds for the drive9 legs (gate/T11/stand/hover/rep, 1168 rows,
   no gap >1 s by the empty gaps list). The manual door/feet legs
   ran after the in-driver sampler terminated and rest on snaps
   (doorbefore/doorafter 22 s apart, feet/arrival snaps); the
   (45,84) arrival is not in the sampler (`arrival_45_84_in_sampler:
   false`, correctly recorded in analysis.json).
3. **South-stop positive control does not pass literally.** Decode
   leaves cell (288,159) free in all layers (cg rows156-159 empty,
   row155 only x290); the r2 plan's literal "blocks the south stop
   line" control fails and is superseded by correction/judgement 3
   above (stop-line cells are where the hero stands, not cells the
   footprint occupies). The evidence's "all positive controls pass"
   wording is narrowed to the binding controls listed above.
4. **Driver leg pricing.** drive9 asserted the primary stand before
   the door/feet legs although the plan prices the door branch
   from the edge stop; the skips are a driver defect, disclosed,
   and the manual completion followed the plan geometry. Successor
   drivers must price each leg's stand in presistration and enforce
   it per leg (see RE-C660 plan).

## Why COMPLETED now, and the successor

Every component of the r2 rule is met on retained artifacts as
narrowed: own gate+hit exact; T11 arrival (309,51) under the owned
continuous sampler; decode binding controls pass (failure of the
literal south-stop control recorded, correction 3); rivals separate
by traced/snap position (hover no-fire at the re-priced stand with
door closed; rep click no transition, door opens, hero to edge;
door-area click no transition; feet click -> (45,84)/(546,760)
anchor); port consumer reproduced under the bound rule with
controls green in retained logs. The plan's PARTIAL kill (door
click with no transition AND no door-state change) did not fire:
the door-state change is retained in frames (closed at hover,
open from rep-click onward) and entry followed. No further start
on this edge could change the port verdict — a sampler-traced
walk or a same-session closed-door feet control would only refine
the internal opener/predicate (corrections 1-2), which the port
does not model beyond the opened-door planning state. Successor
**RE-C660/G2** binds the next L1_2 interior pedestrian exit
(census-first selection starting at tg_exit_L1_2_2.scr, catalogued
in `placed_terminal.py`), on the proven fresh-start -> trigger_11
route with arrival control (309,51), carrying corrections 1-4 into
its driver design (continuous sampler through every priced leg
including any door/feet completion, per-leg enforced stands priced
per branch, closed-door control before door opening when a CG
precondition is suspected, door state judged by before/after
message+glass frames). The GM park (C656 boundary (d)), the
L1_2_10 detour park (C653 boundary (a)), and all other carried
parks are untouched.

## Carried limits

- Exact opener click (rep vs door point), exact firing pixel, and
  the internal predicate beyond active-mask entry after door
  opening unseparated (corrections 1-2); click-armed-cursor
  residual as at C654-C658 (mouse parked at clicked destination);
  transfer beyond trigger_42 unproven (fix edge-flagged asset42
  only, opened-door planning for this edge only).
- South-edge discrepancy row155 (decode) vs stop row159 (native)
  unseparated (judgement 3); `placed_terminal.py` door-point
  comment wording over-specific (correction 1, parent may align).
- RED-before-fix log not retained (GREEN logs retained; parent
  reruns). Sampler `max_gap_s` stored null (empty gaps list is the
  retained no-gap proof).
- Parked boundaries unchanged: L25_1 global-map entry at C656
  boundary (d) (exact (1199,1227)-stand replay named there);
  L1_2_10 detour at C653 boundary (a); destination selection inside
  map mode unobserved; POISON_DMG factor branch PARKED per C648;
  sheet-effect mechanism gate parked after C646; 0x20
  status-record branch PARKED per C630; Training cross-record
  stage unobservable per C629; tick tail parked after C631;
  capacity branch PARKED per C627; product-level clock-gated
  template rows PARKED per C633; dark_boiling_blood reopening only
  on an independently verified learned source per C650. G2 remains
  PARTIAL; G4 remains PARTIAL.
- Optimization: no measured bottleneck; the owned in-driver sampler
  is the retained method, extended in the successor to cover every
  priced leg. No user assistance required.
