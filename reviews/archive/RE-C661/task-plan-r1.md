<!-- re-plan {"cycle_id":"RE-C661","revision":1,"status":"active","type":"investigation+conditional fix: census-select the next screened L1_2 pedestrian exit divergence (first candidate tg_exit_L1_1.scr/L1_1 asset51), bind its firing rule natively on the proven fresh-start -> trigger_11 route with any decoded door/CG precondition, correct the port exit walk only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2977,"review_baseline":2977,"N":6,"latest_review":"reviews/review-RE-C660.md"} -->
# RE-C661/G2 r1 - Следующий расходящийся пеший выход из второй местности: перепись выбирает первую ещё не проверенную маску, живой проход и порт по доказанному правилу

[Review C660](reviews/review-RE-C660.md) · [C660 closure](reviews/archive/RE-C660/closure.json) · [C660 r1 final plan](reviews/archive/RE-C660/task-plan-r1.md) · [C660 preserved reports](reviews/archive/RE-C660/iteration-reports.md) · [2977 evidence](evidence/rl5-c660-trigger39-2977-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C660 closed COMPLETED at revision 1 with one counted start
(2977 completed; five interval starts and nine ceiling starts
surrendered at the early acceptance review): census-first
selection chose tg_exit_L1_2_4/asset39 (first candidate
tg_exit_L1_2_2 endpoint 90 active px, no divergence; L1_2_4
endpoint (2790,1624) 0 active px, reachable closed=0/open=4);
CG_market decoded (14 cells, bbox [234,177,239,181]; feet-goal
cell (235,180) blocked closed/free open); own gate+hit exact,
trigger_11 arrival (309,51) under an owned sampler continuous
through every priced leg (1193 rows, 300.8s, no gap >1s, zero
skipped legs — drive10 method); hover no-fire at asserted stand
d=2, rep-click walk no transition, feet click into (235,180) ->
L1_2_4 (32,56)/(390,508). Port fix edge-flagged asset39 with
opened-door planning for this edge only (PORT_ONLY; endpoint
(2814,1615) cell (234,179) 108 active px, controls green).
Review correction carried into this cycle: door state at the
feet click remained indeterminate from frames (rep-click opening
vs native ignoring the closed CG unseparated) — accepted as
PORT_ONLY opened-door planning because the player-visible port
rule is identical under either rival; the exact opener/firing
pixel stay unseparated and asset39 refinement is parked unless a
new discriminator appears that could change the port rule.
Carried parks unchanged: L25_1 GM entry at C656 boundary (d)
(exact (1199,1227)-stand replay named there); L1_2_10 detour at
C653 boundary (a); POISON_DMG factor branch PARKED per C648;
sheet-effect mechanism gate parked after C646; 0x20
status-record branch PARKED per C630; Training cross-record
stage unobservable per C629; tick tail parked after C631;
capacity branch PARKED per C627; product-level clock-gated
template rows PARKED per C633; dark_boiling_blood reopening only
on an independently verified learned source per C650. G2 remains
PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind the next screened pedestrian transition out of L1_2 through
one interior exit, selected census-first (first candidate
`tg_exit_L1_1.scr` -> L1_1, asset51, catalogued for l1_2 in
`replay/placed_terminal.py`; retained 2977 screening: endpoint
(3618,2641) 0 active px, no intersecting CG/door, 660 reachable
active cells — re-screened through the actual consumers before
load, not inherited as proof), on the proven fresh-start ->
trigger_11 route (arrival control L1_2 (309,51)): reproduce the
candidate mask domain and packaged destination entry, screen the
current `walk_exit_plan` endpoint through the actual consumers,
and only then spend native starts on the selected edge. If the
first candidate shows no divergence (endpoint already goals a
native-free active mask cell under a bound rule, or no reachable
mask), screen the remaining screened divergences in catalog
order — tg_exit_L1_2_5.scr asset49 (CG_kuzna/door_kuzna,
closed=0/open=7 in retained screening), tg_exit_L1_2_6.scr
asset36 (40 active px retained — expected no divergence),
tg_exit_L1_2_3.scr asset30 (CG_dvuhet/door_dvuhet,
closed=0/open=7) — in the same bundled census leg and select the
first with a 0-active-pixel endpoint divergence; the selection,
its numbers and the frozen rivals are recorded before any load.
Then separate for THIS mask (no transfer assumed from C654
trigger_11, C655 T23, C657 trigger_1, C658 trigger_57, C659
trigger_42 or C660 trigger_39) the firing rivals: feet entry
onto an active mask pixel, sprite-stop at the destination with
cursor activation, cursor-only from a stand outside the mask,
and door/CG interaction if the decode finds the mask behind a
closed door layer. Make the port's ordinary exit walk
(`walk_exit_plan` for the selected script from the L1_2 entry
(309,51)) goal the bound rule exactly, edge-flagged to the
selected edge (feet rule, door rule, or opened-door planning
state only if decode + native legs bound that precondition),
with controls intact; or, if no divergence is bound, pin the
current behavior with the observing regression. One coherent
outcome: no prep-only starts (each native start bundles census
confirmation, own gate+hit + trigger_11 arrival controls, priced
legs with stands asserted AND enforced per leg under an owned
continuous sampler running through every priced leg including
any door/feet completion — drive10 method, zero skipped legs —
and consumer acceptance, or the bound park); at most two native
sessions per start (one evidence session plus one
delivery-failure retry with a materially changed delivery
method, never a third without new method evidence); runtime
scope derives afresh from AGENTS.md and live STATE at begin (no
inherited launch cap, offline limit or never-foreground
precondition).

Retained facts the census must reproduce before load (through
the actual consumers `travel.native_trigger_domain` /
`native_trigger_point` / `entry_point`, `walk_exit_plan`, scene
walkers — not assumed): the selected script's packaged asset
index, mask bbox/active count, representative point status,
destination entry cell/anchor, feet-goal cell, and current port
endpoint with its active-pixel count and feet_entry flag. If
the census-priced stand sits behind a door/CG layer (as
trigger_42/trigger_39 did), decode that layer through the
existing consumers (`tile_grid` CGRP, `door_layer`,
`door_triggers`, sdsc) before load: the decoded layer must pass
its binding positive controls on retained/native-reached points
(stand and feet-goal cells blocked closed / free open, rep cell
status, corridor cells free); a literal control that fails is
recorded as a discrepancy, never fitted. Door state at every
door-area click is judged by before/after frames (message bar +
door glass) captured IMMEDIATELY after each leg, before the
message can expire (C660 correction: expired messages left the
door state indeterminate); a region pixel diff alone never
judges door state. When a CG/door precondition is suspected,
the legs run in the separating order: hover (cursor-only
control), then ONE closed-door feet-goal control click from the
asserted stand while the door is frame-proven closed (immediate
pre-click frame), then ONE representative click, then the door
branch if no entry yet, then ONE feet click if the door opened
without transition. If the closed-door feet control fires, the
native rule (mask entry ignoring the closed CG) is bound
directly; if it stops at the mask edge, the rep/door legs carry
the binding. A door state that remains indeterminate after
immediate frames is recorded as such, never fitted.

- **Census leg (bundled in the first start, before load).** For
  tg_exit_L1_1.scr first, then remaining screened divergences
  in catalog order only if needed: domain geometry,
  destination entry, port endpoint/active-px/feet_entry, MHDR
  reachability from the (309,51) arrival stand, priced stand +
  feet goal + representative, any door/CG layer overlapping
  the mask (decode + binding controls), screen-addressable
  waypoint route from (309,51), frozen rivals and arrival
  signature. Selection rule fixed here: first candidate (in
  the order above) whose pre-fix port endpoint holds 0 active
  pixels while a native-free active mask cell is reachable on
  the decoded layers; if none, the first candidate whose
  endpoint/entry is not already bound by a C654-C660 rule —
  recorded either way before load.
- **Evidence leg (bundled in the same start).** Standard
  owned-launcher route under standing authorization
  (verified-window gates; no global unlock keys, no
  security-policy change, no elevation); disposable work
  runtime only. Gates in order: reader in situ at the fresh
  entrance (pos/grid exact, retained hit-test == hero pointer)
  — fail = boundary (b), no drive. West walk + trigger_11
  transition to the (309,51) arrival control in L1_2, sampler
  continuous and owned in-driver through every priced leg
  (continuity asserted from row timestamps; assert failures
  recorded as branch outcomes, never a crash orphaning the
  sampler) — fail = boundary (b). Walk to the census stand —
  fail after the retry session = boundary (c). Then, stands
  asserted and enforced within tolerance before each priced
  leg (door/feet legs priced from their own edge stand, not
  the primary stand; a rep-click walk-off is re-asserted before
  the next leg or recorded as the branch outcome): hover the
  representative point >=6 s (cursor-only control, distance
  named, immediate frame); when a CG precondition is decoded,
  ONE feet-goal control click into an active mask cell while
  frame-proven closed (immediate pre/post frames); ONE click
  on the representative point (immediate frame); ONE feet-goal
  click into an active mask cell (if not already fired);
  door branch only if decoded/no-gap and no entry yet: ONE
  click on the decoded door point from the edge stand, watching
  pos/message/door glass >=15 s with immediate frames, then
  ONE additional feet click if the door opened without
  transition. Arrival signature = hero pos/grid == packaged
  entry anchor, sampled continuously. Frames at gate/arrival/
  stand/each priced leg/result, captured immediately after
  the leg. WM_CLOSE; verified reset with a **non-empty**
  retained captured-stdout artifact written to its named file.
- **Consumer acceptance leg (same bundled start as the
  binding).** On a bound divergence: `walk_exit_plan` goals
  the bound cells/point for the selected edge only
  (edge-flagged, asset checked), RED before the fix (census
  endpoint assertion retained), GREEN after; opened-door
  planning state only for an edge whose decode + native legs
  bound it (a native closed-door feet fire binds plain feet
  entry, no door state applied). On no divergence: pin the
  current endpoint/rule with the observing regression.
  Controls intact: `test_exit_goal`, `test_exit_point`,
  `test_ground_movement`, `test_kotar_terminal_checkpoint`.
  Re-pinning a radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED
  iff this cycle's own reader gate+hit passes, the trigger_11
  arrival control (309,51) reproduces under a continuous owned
  sampler covering every priced leg, any occupancy decode
  passes its binding positive controls (or its failure is
  recorded and the door branch carried the binding), the
  rivals separate by traced position (hover no-fire at the
  asserted stand; closed-door feet control / representative /
  feet / door traces with asserted-and-enforced stands;
  transition to the packaged entry anchor; door state judged
  by immediately-captured message+glass frames or recorded
  indeterminate with the PORT_ONLY consequence named), AND
  the implicated port consumer is reproduced under the bound
  rule with controls intact. PARTIAL otherwise, with exactly
  one named boundary: (b) reader gate or trigger_11 arrival
  fails after positive controls — missing observable = hero
  grid/hit at the fresh entrance or the (309,51) arrival;
  (c) delivery failure on both sessions (one retry spent),
  including failure to reach the census stand by the census
  waypoint route — missing observable = the priced click
  traces; (d) door/footprint kill: the decoded footprint
  covers every mask-adjacent cell with no door gap (or no
  occupancy layer decodes and no active cell is reachable)
  AND the delivery-verified door-area click from the edge
  stand produces no transition and no door-state change
  (message + glass immediate frames) within 15 s — missing
  observable = the entry mechanism through the door;
  reopening = a decoded door-object record naming a reachable
  entry cell/pixel not yet clicked natively. The selected
  edge then keeps its prior port behavior (exit-select
  remains the verified route). Review due after 2983 (r1 N=6
  exhausted) or earlier on acceptance or on the bound park.
- **Pre-begin gate (consumes no start).** Before `begin`,
  re-read STATE mode, STOP, owner and workflow status;
  executing session must equal `session_id` in
  `runs/opencode-control/owner.json`; verify disposable
  runtime cleanliness with a non-empty retained reset capture.
  On mismatch: no begin, no launch, no start consumed.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2978 (bundled): census selection + decode if priced,
   own gate+hit and trigger_11 arrival controls under an owned
   sampler covering every priced leg, asserted-and-enforced-
   stand hover/feet-control/representative(/door)/feet legs
   with immediate door-state frames, join and staged consumer
   acceptance under the bound rule (or bound park); WM_CLOSE,
   verified reset (non-empty retained captured artifact).
3. Contingency within N=6 only for the named branches: (i) the
   single delivery-failure retry session on a materially
   changed delivery method (recorded — e.g. denser recomputed
   waypoints plus per-click camera re-derivation — never a
   blind replay); (ii) a second priced stand variant in the
   same session (edge stop vs outside stand) if the first
   sample cannot distinguish the rivals; (iii) a split
   consumer-acceptance pass if the binding session cannot land
   the correction. No third native session per start on this
   edge, no radius expansion.
4. Review due after 2983 (r1 N=6 exhausted) or earlier on
   acceptance or on the bound park. Unused starts are
   surrendered at that review's decision. N=6 is the ordinary
   default for a new cycle.

## Boundaries

- Selected L1_2 interior pedestrian edge only (level / script
  / target / asset as census-selected and frozen pre-load):
  exit-select unchanged (non-change control); no
  generalization to other masks/edges without their own
  binding (a fix, if landed, is edge-flagged to the selected
  edge, with approach fallback as bound); no widened
  activation radius, no runtime mask adoption, no imported
  occupancy samples (retained traces are positive controls
  only). The trigger_42/asset42 and trigger_39/asset39
  opened-door branches and all C654/C655/C657/C658 feet
  branches are controls, not reopened objectives (exact
  opener/predicate refinement for trigger_39 is parked per
  the C660 review unless a new discriminator appears that
  could change the port rule).
- The L25_1 global-map entry stays parked at C656 boundary
  (d) (exact (1199,1227)-stand replay named there as its
  reopening condition); destination selection inside map mode
  is not attempted here. The L1_2_10 detour (C653 boundary
  (a)) is not reopened here except as census screening if it
  is reached by the selection rule. Evidence labels stay
  honest: retained C654-C660 route facts transfer only
  through this cycle's own gates.
