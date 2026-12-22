<!-- re-plan {"cycle_id":"RE-C660","revision":1,"status":"active","type":"investigation+conditional fix: census-select the next unbound L1_2 interior pedestrian exit (first candidate tg_exit_L1_2_2.scr/L1_2_2), bind its firing rule natively on the proven fresh-start -> trigger_11 route with any decoded door/CG precondition, correct the port exit walk only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2976,"review_baseline":2976,"N":6,"latest_review":"reviews/review-RE-C659.md"} -->
# RE-C660/G2 r1 - Следующий пеший выход из второй местности во внутреннюю соседнюю: перепись выбирает первую необвязанную маску, живой проход и порт по доказанному правилу

[Review C659](reviews/review-RE-C659.md) · [C659 closure](reviews/archive/RE-C659/closure.json) · [C659 r2 final plan](reviews/archive/RE-C659/task-plan-r2.md) · [C659 preserved reports](reviews/archive/RE-C659/iteration-reports.md) · [2976 evidence](evidence/rl5-c659-trigger42-2976-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C659 closed COMPLETED at revision 2 with two counted starts
(2975 r1 partial + 2976 r2 completed; two r2 interval starts and
eight ceiling starts surrendered at the early acceptance review):
the r2 start decoded CG_durazky (62 cells, bbox [286,144,292,155];
stand/feet cells blocked closed, free open), reached the re-priced
stand (3426,1390) at d=1, refuted cursor-only by hover with the door
closed («Закрытая дверь»), opened door_durazky during the
representative-click leg («Открытая дверь», hero to edge stop
(3462,1435), no transition), and after a no-transition door-area
click entered the trigger_42 mask on the feet-goal click,
transitioning to L1_2_8 (45,84) pos (546,760). Port fix edge-flagged
asset42: opened-door planning state for this edge only + native-free
mask-cell goal; endpoint (3426,1390) 0 active px -> (3438,1309) cell
(286,145) 104 active px; controls exit_goal 9 / exit_point 3 /
ground_movement 65 / kotar_terminal_checkpoint 50 OK (retained logs).
Review corrections carried into this cycle: the exact opener click
(rep vs door point) and firing pixel stay unseparated (snap-bracketed
manual legs, C654 precedent); sampler continuity scoped to in-driver
legs; the literal south-stop decode control failed (row155 vs native
stop row159) and is carried as a discrepancy. Carried parks unchanged:
L25_1 GM entry at C656 boundary (d) (exact (1199,1227)-stand replay
named there); L1_2_10 detour at C653 boundary (a); POISON_DMG factor
branch PARKED per C648; sheet-effect mechanism gate parked after
C646; 0x20 status-record branch PARKED per C630; Training
cross-record stage unobservable per C629; tick tail parked after
C631; capacity branch PARKED per C627; product-level clock-gated
template rows PARKED per C633; dark_boiling_blood reopening only on
an independently verified learned source per C650. G2 remains
PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind the next unbound pedestrian transition out of L1_2 through one
interior exit, selected census-first (first candidate
`tg_exit_L1_2_2.scr` -> L1_2_2, catalogued for l1_2 in
`replay/placed_terminal.py`), on the proven fresh-start ->
trigger_11 route (arrival control L1_2 (309,51)): reproduce the
candidate mask domain and packaged destination entry, screen the
current `walk_exit_plan` endpoint through the actual consumers, and
only then spend native starts on the selected edge. If the first
candidate shows no divergence (endpoint already goals a native-free
active mask cell under a bound rule, or no reachable mask), screen
the remaining l1_2 interior exits in the same bundled census leg and
select the first with a 0-active-pixel endpoint divergence; the
selection, its numbers and the frozen rivals are recorded before
any load. Then separate for THIS mask (no transfer assumed from
C654 trigger_11, C655 T23, C657 trigger_1, C658 trigger_57 or C659
trigger_42) the firing rivals: feet entry onto an active mask
pixel, sprite-stop at the destination with cursor activation,
cursor-only from a stand outside the mask, and door/CG interaction
if the decode finds the mask behind a closed door layer. Make the
port's ordinary exit walk (`walk_exit_plan` for the selected script
from the L1_2 entry (309,51)) goal the bound rule exactly,
edge-flagged to the selected edge (feet rule, door rule, or
opened-door planning state only if decode + native legs bound that
precondition), with controls intact; or, if no divergence is bound,
pin the current behavior with the observing regression. One coherent
outcome: no prep-only starts (each native start bundles census
confirmation, own gate+hit + trigger_11 arrival controls, priced
legs with stands asserted AND enforced per leg under an owned
continuous sampler running through every priced leg including any
door/feet completion — no manual post-driver legs without restarting
the sampler in-driver — and consumer acceptance, or the bound park);
at most two native sessions per start (one evidence session plus one
delivery-failure retry with a materially changed delivery method,
never a third without new method evidence); runtime scope derives
afresh from AGENTS.md and live STATE at begin (no inherited launch
cap, offline limit or never-foreground precondition).

Retained facts the census must reproduce before load (through the
actual consumers `travel.native_trigger_domain` /
`native_trigger_point` / `entry_point`, `walk_exit_plan`, scene
walkers — not assumed): the selected script's packaged asset index,
mask bbox/active count, representative point status, destination
entry cell/anchor, feet-goal cell, and current port endpoint with
its active-pixel count and feet_entry flag. If the census-priced
stand sits behind a door/CG layer (as trigger_42 did), decode that
layer through the existing consumers (`tile_grid` CGRP,
`door_layer`, `door_triggers`, sdsc) before load: the decoded layer
must pass its binding positive controls on retained/native-reached
points (stand and feet-goal cells blocked closed / free open, rep
cell status, corridor cells free); a literal control that fails is
recorded as a discrepancy, never fitted. Door state at every
door-area click is judged by before/after frames (message bar +
door glass), not by a region pixel diff alone. When a CG/door
precondition is suspected, include a feet-goal control click from
the edge stand while the door is closed, before any door-area click
(C659 correction carried forward).

- **Census leg (bundled in the first start, before load).** For
  tg_exit_L1_2_2.scr first, then remaining l1_2 interior exits in
  catalog order only if needed: domain geometry, destination entry,
  port endpoint/active-px/feet_entry, MHDR reachability from the
  (309,51) arrival stand, priced stand + feet goal + representative,
  any door/CG layer overlapping the mask (decode + binding
  controls), screen-addressable waypoint route from (309,51),
  frozen rivals and arrival signature. Selection rule fixed here:
  first candidate (in the order above) whose pre-fix port endpoint
  holds 0 active pixels while a native-free active mask cell is
  reachable on the decoded layers; if none, the first candidate
  whose endpoint/entry is not already bound by a C654-C659 rule —
  recorded either way before load.
- **Evidence leg (bundled in the same start).** Standard
  owned-launcher route under standing authorization (verified-window
  gates; no global unlock keys, no security-policy change, no
  elevation); disposable work runtime only. Gates in order: reader
  in situ at the fresh entrance (pos/grid exact, retained hit-test
  == hero pointer) — fail = boundary (b), no drive. West walk +
  trigger_11 transition to the (309,51) arrival control in L1_2,
  sampler continuous and owned in-driver through every priced leg
  (continuity asserted from row timestamps; assert failures recorded
  as branch outcomes, never a crash orphaning the sampler) — fail =
  boundary (b). Walk to the census stand — fail after the retry
  session = boundary (c). Then, stands asserted and enforced within
  tolerance before each priced leg (door legs priced from their own
  edge stand, not the primary stand): hover the representative
  point >=6 s (cursor-only control, distance named); ONE click on
  the representative point; ONE feet-goal click into an active mask
  cell (with the closed-door control first if a CG precondition was
  decoded); door branch only if decoded/no-gap: ONE click on the
  decoded door point from the edge stand, watching pos/message/door
  glass >=15 s, then ONE additional feet click if the door opened
  without transition. Arrival signature = hero pos/grid == packaged
  entry anchor, sampled continuously. Frames at gate/arrival/stand/
  each priced leg/result. WM_CLOSE; verified reset with a
  **non-empty** retained captured-stdout artifact written to its
  named file.
- **Consumer acceptance leg (same bundled start as the binding).**
  On a bound divergence: `walk_exit_plan` goals the bound cells/
  point for the selected edge only (edge-flagged, asset checked),
  RED before the fix (census endpoint assertion retained), GREEN
  after; opened-door planning state only for an edge whose decode +
  native legs bound it. On no divergence: pin the current endpoint/
  rule with the observing regression. Controls intact:
  `test_exit_goal`, `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint`. Re-pinning a radius to fit does
  not count.
- **Decision rule (fixed before the first start).** COMPLETED iff
  this cycle's own reader gate+hit passes, the trigger_11 arrival
  control (309,51) reproduces under a continuous owned sampler
  covering every priced leg, any occupancy decode passes its binding
  positive controls (or its failure is recorded and the door branch
  carried the binding), the rivals separate by traced position
  (hover no-fire at the asserted stand; representative/feet/door
  traces with asserted-and-enforced stands; transition to the
  packaged entry anchor), AND the implicated port consumer is
  reproduced under the bound rule with controls intact.
  PARTIAL otherwise, with exactly one named boundary: (b) reader
  gate or trigger_11 arrival fails after positive controls —
  missing observable = hero grid/hit at the fresh entrance or the
  (309,51) arrival; (c) delivery failure on both sessions (one
  retry spent), including failure to reach the census stand by the
  census waypoint route — missing observable = the priced click
  traces; (d) door/footprint kill: the decoded footprint covers
  every mask-adjacent cell with no door gap (or no occupancy layer
  decodes) AND the delivery-verified door-area click from the edge
  stand produces no transition and no door-state change (message +
  glass frames) within 15 s — missing observable = the entry
  mechanism through the door; reopening = a decoded door-object
  record naming a reachable entry cell/pixel not yet clicked
  natively. The selected edge then keeps its prior port behavior
  (exit-select remains the verified route). Review due after 2982
  (r1 N=6 exhausted) or earlier on acceptance or on the bound park.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`;
  verify disposable runtime cleanliness with a non-empty retained
  reset capture. On mismatch: no begin, no launch, no start consumed.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2977 (bundled): census selection + decode if priced, own
   gate+hit and trigger_11 arrival controls under an owned sampler
   covering every priced leg, asserted-and-enforced-stand
   hover/representative/feet(/door) legs, join and staged consumer
   acceptance under the bound rule (or bound park); WM_CLOSE,
   verified reset (non-empty retained captured artifact).
3. Contingency within N=6 only for the named branches: (i) the
   single delivery-failure retry session on a materially changed
   delivery method (recorded — e.g. denser recomputed waypoints
   plus per-click camera re-derivation — never a blind replay);
   (ii) a second priced stand variant in the same session (edge
   stop vs outside stand) if the first sample cannot distinguish
   the rivals; (iii) a split consumer-acceptance pass if the binding
   session cannot land the correction. No third native session per
   start on this edge, no radius expansion.
4. Review due after 2982 (r1 N=6 exhausted) or earlier on acceptance
   or on the bound park. Unused starts are surrendered at that
   review's decision. N=6 is the ordinary default for a new cycle.

## Boundaries

- Selected L1_2 interior pedestrian edge only (level / script /
  target / asset as census-selected and frozen pre-load):
  exit-select unchanged (non-change control); no generalization to
  other masks/edges without their own binding (a fix, if landed, is
  edge-flagged to the selected edge, with approach fallback as
  bound); no widened activation radius, no runtime mask adoption,
  no imported occupancy samples (retained traces are positive
  controls only). The trigger_42/asset42 opened-door branch and all
  C654/C655/C657/C658 feet branches are controls, not reopened
  objectives (exact opener/predicate refinement for trigger_42 is
  parked per the C659 review unless a new discriminator appears).
- The L25_1 global-map entry stays parked at C656 boundary (d)
  (exact (1199,1227)-stand replay named there as its reopening
  condition); destination selection inside map mode is not attempted
  here. The L1_2_10 detour (C653 boundary (a)) is not reopened here
  except as census screening if it is reached by the selection rule.
  Evidence labels stay honest: retained C654-C659 route facts
  transfer only through this cycle's own gates.
