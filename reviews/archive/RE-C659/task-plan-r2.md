<!-- re-plan {"cycle_id":"RE-C659","revision":2,"status":"active","type":"investigation+conditional fix: decode the L1_2 door/footprint occupancy layer beyond MHDR, re-price the trigger_42 stand outside the footprint (door-sprite branch if no gap), re-run hover/rep/feet rivals on the proven trigger_11 route, correct the port exit walk only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2974,"review_baseline":2975,"N":3,"latest_review":"reviews/review-RE-C659-r1.md"} -->
# RE-C659/G2 r2 - Пеший переход из второй местности в соседнюю по южному выходу: герой уходит в другую местность своим путём, стоянка переоценена вне башни

[Review C659 r1](reviews/review-RE-C659-r1.md) · [C659 r1 final plan](reviews/archive/RE-C659/task-plan-r1.md) · [C659 r1 preserved reports](reviews/archive/RE-C659/iteration-reports-before-revision.md) · [Пересмотр r1->r2](reviews/archive/RE-C659/revision-r1-to-r2.json) · [2975 evidence](evidence/rl5-c659-trigger42-2975-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C659 r1 executed one counted start (2975, partial; cycle NOT
closed — this r2 supersedes r1 by revise_approach, preserving 2975
verbatim): census reproduced the trigger_42 domain exactly (asset42,
bbox [3424,1302,3508,1383], 4577 active, representative (3425,1302)
HIT idx62, feet goal (3486,1381) HIT idx71; destination entry
L1_2_8_e_L1_2 (45,84) dir0 anchor (546,760) — the r1 finish/evidence
"L1_3" naming corrected in the review) and the port endpoint
(3426,1390) cell (285,154) with 0 active pixels; fresh gate+hit
exact, trigger_11 arrival (309,51) pos (3714,463) snap-verified.
But the MHDR-only priced stand (3486,1390) is unreachable: every
northward target stops the hero at (3459-3460,1435) with delivery
verified (enforced stand assert refused, d=45), while northward
motion east of the tower footprint reaches (3712,1408); at that
substitute stand the representative hover no-fired, one
representative click walked only to the footprint edge, and one
feet click produced no entry; no (45,84) arrival. asset42 feet
generalization correctly NOT admitted, no port change. Review
corrections carried into r2: hover refutation scoped to the
substitute stand (~305 px from the representative), feet no-fire
read as footprint block not feet refutation, sampler gaps (pos/pos2
orphaned by the poll timeout and the assert crash; pos3 manual) —
r2's driver owns sampler lifecycle in-driver. Carried parks
unchanged: L25_1 GM entry at C656 boundary (d) (exact
(1199,1227)-stand replay named there); L1_2_10 detour at C653
boundary (a); POISON_DMG factor branch PARKED per C648; sheet-effect
mechanism gate parked after C646; 0x20 status-record branch PARKED
per C630; Training cross-record stage unobservable per C629; tick
tail parked after C631; capacity branch PARKED per C627;
product-level clock-gated template rows PARKED per C633;
dark_boiling_blood reopening only on an independently verified
learned source per C650. G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind, by a traced on-foot walk with sampling continuous through
the priced clicks, the pedestrian transition from L1_2 to L1_2_8
through `tg_exit_L1_2_8.scr` (trigger_42) — now through the native
entry as it actually is, not the MHDR-only BFS model: decode the
door/footprint occupancy layer(s) of the L1_2 `.lvl` beyond the
MHDR walk layer, re-price the stand outside the footprint, and
separate for THIS mask (no transfer assumed from C654 trigger_11,
C655 T23/asset23, C657 trigger_1 or C658 trigger_57) the firing
rivals: feet entry onto an active mask pixel, sprite-stop at the
destination with cursor activation, cursor-only from a stand
outside the mask, and door-sprite interaction at the footprint edge.
Then make the port's ordinary exit walk (`walk_exit_plan` for
`tg_exit_L1_2_8.scr` from the L1_2 entry (309,51)) goal the bound
rule exactly, edge-flagged to l1_2/tg_exit_L1_2_8.scr/L1_2_8/asset42
(feet rule) or to the bound door point (door rule), with the
fresh-start -> trigger_11 -> southbound consumer route green; or,
if no divergence is bound, pin the current behavior with the
observing regression. One coherent outcome: no prep-only starts
(each start bundles the offline occupancy decode and stand
re-pricing, own gate+hit and trigger_11 arrival controls, the
priced cursor/feet/door legs with stands asserted AND enforced
before every click, and consumer acceptance, or the bound park);
at most two native sessions per start (one evidence session plus
one delivery-failure retry with a materially changed delivery
method, never a third without new method evidence); the sampler
is owned by the driving process (started/stopped in-driver,
continuity asserted from row timestamps, assert failures recorded
as branch outcomes — never a crash that orphans the sampler);
**the driver must assert the priced stand position within tolerance
before dwell/click legs and refuse to proceed on a failed assert on
every leg**; no radius expansion, no imported occupancy samples
(the 2975 traced stop/stand points serve only as positive controls
for the decoded layer, not as the layer itself).

Retained facts the r2 census must reproduce before load (through
the actual consumers, not assumed): trigger_42 domain asset42,
bbox [3424,1302,3508,1383], 4577 active pixels, representative
(3425,1302) HIT; entry `L1_2_8_e_L1_2` (45,84) dir0 anchor
(546,760); feet goal (3486,1381) HIT; port endpoint (3426,1390)
cell (285,154) 0 active pixels, feet_entry false. New for r2: the
decoded occupancy layer must (positive controls, all from 2975
traces) block the priced stand (3486,1390) and the south stop line
(3459-3460,1435), allow the east stand (3714,463)->(3712,1408)
corridor, and name the tower footprint rectangle around the mask
plus any door gap cell/pixel; the re-priced stand is the nearest
reachable cell outside the footprint (MHDR-free AND occupancy-free)
with concrete screen-addressable waypoints and minimap pans from
the arrival stand (3714,463), its distance to the representative
point stated numerically. If no non-MHDR occupancy layer is found
in the `.lvl` parsers, or the decoded layer fails a positive
control, the offline leg records that failure and the door-sprite
branch below is priced instead — no footprint is invented from
snaps. Reprising route: fresh-start entrance (3354,643) grid
(279,71) -> west waypoints -> trigger_11 transition -> L1_2 arrival
(309,51), re-derived from retained C654/C658/C659 artifacts
(`runs/re-2969/`, `runs/re-2974/drive7.py`, `runs/re-2975/`).
Selection inside map mode and the L25_1 GM entry are NOT reopened
here (C656 boundary (d) park stands).

- **Offline leg (bundled in the first start, before load).**
  Enumerate the L1_2 `.lvl` layers through the existing consumers
  (`scene_render` / `travel` parsers): name every layer beyond the
  MHDR walk layer that can encode static-object/door footprint
  occupancy; decode the tower footprint around bbox
  [3424,1302,3508,1383]; run the three positive controls above;
  name any door gap (cell/pixel coordinates) and the door sprite's
  map point. Re-price the stand outside the footprint and the
  feet goal reachable through the gap (if any); freeze the rivals
  (feet / sprite-stop+cursor / cursor-only / door-interaction),
  the exact screen points per leg, and the arrival signature
  grid (45,84) anchor (546,760) in L1_2_8 — all pre-registered
  before any load.
- **Evidence leg (bundled in the same start).** Standard
  owned-launcher route under standing authorization (verified-window
  gates; no global unlock keys, no security-policy change, no
  elevation); disposable work runtime only. Gates in order: reader
  in situ at the fresh entrance (pos/grid exact, retained hit-test
  == hero pointer) — fail = boundary (b), no drive. West walk +
  trigger_11 transition to the (309,51) arrival control in L1_2,
  sampler continuous and owned in-driver — fail = boundary (b).
  Southbound waypoint walk to the re-priced outside-footprint stand
  — fail after the retry session = boundary (c). Then, with the
  stand **asserted and enforced** within tolerance before each
  priced leg: hover the mask representative point >=6 s from the
  outside stand (cursor-only control, distance named); ONE click on
  the representative point; then ONE click to the census-named feet
  goal inside the mask reachable through the door gap (if decoded)
  — fire after on-foot active entry permits the feet binding as in
  C654–C658. **Door branch (only if the decode found no gap, or the
  feet leg cannot enter the mask):** from the footprint-edge stop,
  ONE click on the door sprite at its census-named map point
  (screen-derived live from the frame and camera), watching hero
  pos, the «Закрытая дверь»/door-open message and door state for
  >=15 s — a transition with the hero at the edge and no active-mask
  entry binds the door rule; no transition and no door-state change
  is the kill result below. Arrival signature = hero pos/grid ==
  (546,760)/(45,84) in L1_2_8, sampled continuously. Frames at
  gate/arrival/stand/each priced leg/result. WM_CLOSE; verified
  reset with a **non-empty** retained captured-stdout artifact
  written to its named file (any runner cleanup failure disclosed
  with the manual recapture, never asserted alone).
- **Consumer acceptance leg (same bundled start as the binding).**
  On a bound feet divergence: `walk_exit_plan` goals native-free
  active mask cells for this edge only (edge-flagged branch as in
  C654/C655/C657/C658, asset42 checked via `_feet_asset`
  generalization, approach fallback as bound), RED before the fix
  (current endpoint/mask-cell assertion retained in the census),
  GREEN after. On a bound door divergence: the port goals the bound
  door point/stand for this edge only (edge-flagged), never the
  mask cells, exit-select unchanged. On no divergence: pin the
  current endpoint/door behavior with the observing regression.
  Controls intact: `test_exit_goal`, `test_exit_point`,
  `test_ground_movement`, `test_kotar_terminal_checkpoint` (named
  in census). Re-pinning a radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff
  this cycle's own reader gate+hit passes, the trigger_11 arrival
  control (309,51) reproduces under a continuous owned sampler, the
  occupancy decode passes its positive controls (or its failure is
  recorded and the door branch carried the binding), the rivals
  separate by traced position (hover no-fire control at the
  re-priced stand; representative-click, feet-goal and/or door
  traces with asserted-and-enforced stands; transition to the
  (45,84)/(546,760) arrival signature), AND the implicated port
  consumer is reproduced under the bound rule with controls intact.
  PARTIAL otherwise, with exactly one named boundary: (b) reader
  gate or trigger_11 arrival fails after positive controls —
  missing observable = hero grid/hit at the fresh entrance or the
  (309,51) arrival; (c) delivery failure on both sessions (one
  retry spent), including failure to reach the re-priced stand by
  the census waypoint route — missing observable = the priced click
  traces; (d) door/footprint kill: the decoded footprint covers
  every mask-adjacent cell with no door gap (or no occupancy layer
  decodes) AND the delivery-verified door click from the footprint
  edge produces no transition and no door-state change within
  15 s — missing observable = the entry mechanism through the tower
  door; reopening = a decoded door-object record naming a reachable
  entry cell/pixel that has not yet been clicked natively. The
  L1_2_8 edge then keeps its prior port behavior (exit-select
  remains the verified route). The r2 review closes the cycle in
  every outcome; no r3 on this edge without a new discriminator
  (a decoded reachable stand/gap not yet clicked, or a door-object
  positive control).
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`;
  verify disposable runtime cleanliness (the C656/C658 runner
  FAILED cleanup blocks and the 2973 empty named reset file are on
  record; the 2974/2975 non-empty captures do not replace this
  check). On mismatch: no begin, no launch, no start consumed.
  Runtime scope derives afresh from AGENTS.md and live STATE; no
  inherited launch cap, offline limit, or never-foreground
  precondition is carried.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2976 (bundled): offline occupancy decode + stand re-pricing
   (or recorded decode failure pricing the door branch), own
   gate+hit and trigger_11 arrival controls under an owned
   continuous sampler, asserted-and-enforced-stand
   hover/representative/feet legs and the door branch if priced,
   join and staged consumer acceptance under the bound rule (or
   bound park); WM_CLOSE, verified reset (non-empty retained
   captured artifact).
3. Contingency within N=3 only for the named branches: (i) the
   single delivery-failure retry session on a materially changed
   delivery method (recorded — e.g. denser recomputed waypoints
   plus per-click camera re-derivation — never a blind replay);
   (ii) a second priced stand variant in the same session (south
   edge stop vs east outside stand) if the first sample cannot
   distinguish the rivals; (iii) a split consumer-acceptance pass
   if the binding session cannot land the correction. No third
   native session per start on this edge, no radius expansion.
4. Review due after 2978 (r2 N=3 exhausted) or earlier on acceptance
   or on the bound park; the r2 review closes the cycle in every
   outcome. Unused starts are surrendered at that review's
   decision. N=3 is shortened from the ordinary default for this
   concrete risk (one decoded layer, one priced stand, one bundled
   session expected); expected consumption is 1, with the named
   contingencies above as the bounded reason the interval is not
   shorter.

## Boundaries

- L1_2 -> L1_2_8 pedestrian edge only (l1_2 / tg_exit_L1_2_8.scr /
  trigger_42): exit-select unchanged (non-change control); no
  generalization to other masks/edges without their own binding
  (a fix, if landed, is edge-flagged l1_2 / tg_exit_L1_2_8.scr /
  L1_2_8 / asset42 feet, or the bound door point edge-flagged,
  with approach fallback as bound); no widened activation radius,
  no runtime mask adoption, no imported occupancy samples (2975
  traces are positive controls only).
- The L25_1 global-map entry stays parked at C656 boundary (d)
  (exact (1199,1227)-stand replay named there as its reopening
  condition); destination selection inside map mode is not
  attempted here. The L1_2_10 detour (C653 boundary (a), asset45)
  and the other L1_2 interior exits are not reopened here except
  as census screening. Evidence labels stay honest: retained
  C654/C658/C659 route facts transfer only through this cycle's own
  gates.
