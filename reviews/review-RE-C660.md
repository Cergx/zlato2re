# RE-C660 r1 review — close COMPLETED at revision 1

DISPOSITION: close-completed

Verdict: **COMPLETED rule met as narrowed below. RE-C660 closes
COMPLETED at revision 1 with one counted start (2977 completed;
five interval starts and nine ceiling starts surrendered at this
early acceptance review; review was due after 2982).** The frozen
census rule selected tg_exit_L1_2_4.scr (asset39): first candidate
tg_exit_L1_2_2/asset33 endpoint (1098,1732) already holds 90 active
px (no divergence), tg_exit_L1_3/asset57 is the bound C658 control,
tg_exit_L1_2_10/asset45 endpoint 41 px (no divergence), then
tg_exit_L1_2_4 endpoint (2790,1624) 0 active px with reachable
active mask cells closed=0 / door-open=4 (`census.json` screening +
`preregistration.json`, frozen before load). One native session
passed its own gate+hit, reproduced the trigger_11 arrival (309,51)
under an owned sampler continuous through every priced leg, refuted
cursor-only and representative-click firing at asserted stands, and
entered the trigger_39 mask on foot, transitioning to the packaged
L1_2_4 entry (32,56) pos (390,508). The edge-flagged asset39 port
fix reproduces that player action through the ordinary exit walk
(endpoint (2814,1615) cell (234,179), 108 active px). Successor
**RE-C661** takes the next screened divergence, tg_exit_L1_1.scr
(asset51). No successor execution in this dispatch.

## Independently checked (2977)

- Selection discriminates: the unchanged port would not pass — its
  census endpoint (2790,1624) cell (232,180) holds 0 active px with
  `feet_entry: false` (`census.json` selected_detail port_plan,
  `preregistration.json` port_pre_fix), while the fixed endpoint
  (2814,1615) cell (234,179) holds 108 active px. A stale census
  read cannot fit the changed endpoint: the pin
  `test_exact_l1_2_trigger39_feet_goal_through_open_door`
  (`tests/test_exit_goal.py:78`) asserts asset_index 39, endpoint
  cell in the native mask cells and in `feet_entry_cells`, frozen
  state unchanged — all through the actual `walk_exit_plan`
  consumer (`replay/placed_terminal.py:5284` `l12_l124_feet_edge`,
  `_feet_asset` 39, `_feet_door` `door_market` for this edge only).
  Retained GREEN logs per evidence: exit_goal / exit_point /
  ground_movement / kotar_terminal_checkpoint OK
  (`runs/test-battery/runs/re-2977/`); parent reruns tests.
- Gate+hit exact: `analysis.json` gate hero (3354,643)/(279,71)
  key22 pointer retained, hit_control exact (evidence). T11 arrival
  (309,51) pos (3714,463) in-driver (key76). Sampler owned
  in-driver through EVERY priced leg including the feet leg: 1193
  rows, 300.8 s span, `gaps_over_1s: []`, 40 arrival rows at
  (390,508); `skipped: []`, no driver exception. Unlike C659 there
  are no manual post-driver legs — the continuity claim holds in
  full for this start.
- Decode through the existing consumers (`evidence` occupancy_decode,
  `preregistration.json`): CG_market 14 cells bbox [234,177,239,181]
  overlapping 7 mask cells; door_market SEF-closed (state 0); open
  trigger L1_2_T38_to_open_market at (2762,1522), static_8. Binding
  controls pass: feet-goal cell (235,180) blocked closed / free
  open; census stand (2814,1642) cell (234,182) free closed, 45.7 px
  from representative (2832,1600); reachable active closed=0 /
  open=4. Mask bbox [2798,1600,2832,1634], 639 active px (census
  selected_detail domain).
- Rivals at asserted stands (`analysis.json` asserts/drive10):
  stand asserted d=2 at (2812,1640) before hover and rep-click;
  hover over the representative point >=6 s — no transition
  (cursor-only refuted). ONE rep click: hero walked to (2792,1650)
  cell (232,183), no transition; feet-leg stand assert d=22 ok
  without re-approach (within the plan's 24 px tolerance).
  Feet click onto (2826,1624) cell (235,180): `arrived_reverse` on
  the first watch poll, hero (390,508)/(32,56) == packaged
  `L1_2_4_e_L1_2` anchor (390,508) (census selected_detail entry).
  No skipped legs.

## Judgement on the two assigned questions

1. **Door-state at the feet click (indeterminate): PORT_ONLY
   opened-door planning is acceptable, as in C659, with the
   correction below.** Retained frames show an empty message bar
   (messages expired before frames) and the south-door crop change
   (rep_before->rep_after 32.70) is confounded by the hero sprite
   entering the crop; the door_point crop is unchanged. So
   rep-click-opened-door_market (C659 pattern) and native
   feet-walking ignoring the closed CG_market remain unseparated
   rivals, exactly as disclosed. This does not change the port
   rule: the planning applies the opened-door state as a disclosed
   PORT_ONLY model, and the player-visible outcome it must
   reproduce — ordinary on-foot walk goals an active mask cell and
   transitions to (32,56) — is identical under either rival (if
   native ignores the closed CG, open-planning still routes the
   hero on foot into the mask; if the rep leg opened the door,
   open-planning models that opening). A separating observation
   (fresh feet click before any rep/door-area click, with
   immediately-captured message+glass frames) would refine only
   the internal predicate and cannot change this port verdict, so
   it is carried as a successor-design discriminator for future
   CG edges, not as a reason to spend another start on asset39.
2. **Remaining screened divergences: close now; successor takes
   the next.** The cycle outcome and decision rule were frozen for
   the ONE census-selected edge (later divergences L1_1/asset51,
   L1_2_5/asset49, L1_2_3/asset30 were recorded in the screening
   table, explicitly not selected), and that rule is met.
   Revising in-cycle to sweep the remaining edges would append
   new scope to fill surrendered N=5 against the plan's own
   early-review-on-acceptance rule. RE-C661 instead starts
   census-first at tg_exit_L1_1.scr (asset51: endpoint (3618,2641)
   0 active px, no intersecting CG/door screened, 660 reachable
   active cells closed=open — retained 2977 screening, to be
   re-screened through the actual consumers before load), then
   L1_2_5/asset49 (CG_kuzna/door_kuzna, closed=0/open=7) and
   L1_2_3/asset30 (CG_dvuhet/door_dvuhet, closed=0/open=7) in
   catalog order under the same frozen selection rule.

## Corrections to the 2977 evidence claims

1. **Door-opener attribution narrowed (already disclosed in
   evidence/finish; bound here as the review statement).** The
   evidence correctly records door state at the feet click as
   indeterminate. The finish wording "door branch priced but not
   needed" is narrowed: the feet leg executed at the
   preregistered closed-door-control position, but because the
   door's closed status at that moment is not frame-proven, it
   binds neither "closed-door feet entry fires" nor "door branch
   unnecessary because the door was open" — it binds feet entry
   after the rep walk, door state unseparated. The
   `placed_terminal.py` comment for this edge ("natively
   door-area interaction opened the door during the priced legs,
   and only then does on-foot entry fire", shared with the C659
   asset42 branch) overclaims the C660 leg; behavior is
   unaffected (planning applies the opened state either way) and
   the parent may align the comment opportunistically.
2. **Sampler scope stands in full (contrast C659 correction 2).**
   The owned in-driver sampler covers gate/T11/stand/hover/rep/
   feet with no skipped legs and no gaps >1 s (`gaps_over_1s: []`
   is the retained no-gap proof). No narrowing needed.
3. **RED-before-fix is a retained census assertion, not a retained
   failing-test log.** The 0 px endpoint rests on
   `runs/re-2977/census.json` port_plan / `preregistration.json`
   port_pre_fix through the actual consumers; GREEN control logs
   are retained under `runs/test-battery/runs/re-2977/`. Parent
   reruns the pin and controls.

## Why COMPLETED now, and the successor

Every component of the frozen r1 rule is met on retained
artifacts as narrowed: selection by the frozen census rule; own
gate+hit exact; T11 arrival (309,51) under a continuous owned
sampler covering every priced leg; CG_market decode binding
controls pass; rivals separate by traced position (hover no-fire
at d=2 asserted stand; rep-click walk no transition; feet click
into cell (235,180) -> arrival (32,56)/(390,508)); port consumer
reproduced under the bound rule (0 px -> 108 active px) with
controls green in retained logs. The plan's PARTIAL kill (d) did
not fire: a reachable active cell exists under the decoded open
layer and the feet leg fired on its first click. Successor
**RE-C661/G2** binds the next screened L1_2 divergence
(tg_exit_L1_1/asset51 first), carrying forward: sampler owned
through every priced leg (drive10 method retained), per-leg
asserted-and-enforced stands priced per branch, and — when a
CG/door precondition is decoded — a closed-door feet control
BEFORE any rep/door-area click plus message+glass frames captured
immediately after each leg (before message expiry), so the
door-state rival separates on the next CG edge if it can.

## Carried limits

- Door state at the feet click unseparated (rep-click opening vs
  native ignoring closed CG_market); exact firing pixel and the
  internal predicate beyond active-mask entry unseparated;
  click-armed-cursor residual as at C654-C659 (mouse parked at the
  clicked destination); transfer beyond trigger_39 unproven (fix
  edge-flagged asset39 only, opened-door planning for this edge
  only). `placed_terminal.py` door-opener comment over-specific
  for this edge (correction 1; parent may align opportunistically).
- RED-before-fix log not retained as a failing-test run (census
  assertion retained; GREEN retained, parent reruns).
- Parked boundaries unchanged: L25_1 global-map entry at C656
  boundary (d) (exact (1199,1227)-stand replay named there);
  L1_2_10 detour at C653 boundary (a) (screened 41 px here, not
  reopened as an objective); destination selection inside map
  mode unobserved; POISON_DMG factor branch PARKED per C648;
  sheet-effect mechanism gate parked after C646; 0x20
  status-record branch PARKED per C630; Training cross-record
  stage unobservable per C629; tick tail parked after C631;
  capacity branch PARKED per C627; product-level clock-gated
  template rows PARKED per C633; dark_boiling_blood reopening only
  on an independently verified learned source per C650. G2 remains
  PARTIAL; G4 remains PARTIAL.
- Optimization: no measured bottleneck; the drive10 owned-sampler
  method (continuous through every priced leg, zero skipped legs)
  is retained unchanged for the successor. No user assistance
  required.
