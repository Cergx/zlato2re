<!-- re-plan {"cycle_id":"RE-C659","revision":1,"status":"active","type":"investigation+conditional fix: bind the pedestrian transition L1_2 -> L1_2_8 through tg_exit_L1_2_8.scr (trigger_42) on the proven C654 fresh-start -> trigger_11 route, then correct the ordinary exit walk endpoint semantics only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2974,"review_baseline":2974,"N":6,"latest_review":"reviews/review-RE-C658.md"} -->
# RE-C659/G2 r1 - Пеший переход из второй местности в соседнюю по южному выходу: герой уходит в другую местность своим путём

[Review C658](reviews/review-RE-C658.md) · [C658 closure](reviews/archive/RE-C658/closure.json) · [C658 r1 final plan](reviews/archive/RE-C658/task-plan-r1.md) · [C658 reports](reviews/archive/RE-C658/iteration-reports.md) · [2974 evidence](evidence/rl5-c658-reverse2974-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C658 closed COMPLETED at revision 1 with one counted start
(2974; five interval starts and nine ceiling starts surrendered at
the early acceptance review): the census reproduced the trigger_57
domain exactly (asset57, bbox [3733,281,3849,448], 9384 active,
representative (3843,281) HIT) and the packaged reverse entry
L1_3_e_L1_2 (8,324) through the actual consumers, with the pre-fix
port endpoint cell (310,44) holding 0 active pixels
(reviewer-recomputed); one fresh session (pid20288) passed reader
gate+hit exact, reproduced the trigger_11 arrival (309,51) under a
continuous owned sampler (535 rows, reviewer-recomputed max gap
0.50 s), and from the asserted stand (d=0) showed the representative
hover no-fire and one representative click neither firing nor
walking, then one feet-goal click walked the hero on foot to the
traced HIT pixel (3784,409) in mask cell (315,45) before the load to
(102,2920)/(8,324) ~0.75 s later — cursor-only and port-endpoint
sprite-stop rivals refuted by the traced rows; `walk_exit_plan`
gained the edge-flagged l12_l13_feet_edge branch (asset57 checked;
`_feet_asset` generalized 57/1/11) goal-ing native-free active mask
cells. Final review corrections: the feet-leg stand assert is
logged d=0 but the `assert ok` line is absent in `drive7.py` for
that leg (hover/representative enforced; successor driver must
enforce every leg); the reset captures are 164 bytes, not the
evidence text's 157 (non-empty, baseline-true — the C657 empty-file
defect not repeated); the runner FAILED cleanup block stands in
`launch.log` after the reset-true block (WM_CLOSE already ended the
game; recapture after PID-gone corroborates the reset); the
click-armed-cursor variant is not separated from pure feet entry
(same residual as C654–C657; reopening = walk into the mask with
the cursor parked off-mask). Carried parked boundaries unchanged:
the L25_1 GM entry stays parked per C656 boundary (d) (exact
(1199,1227)-stand replay named there as its reopening condition;
destination selection inside map mode still unobserved); L1_2_10
detour stays C653 boundary (a) — a different edge (asset45), not
reopened here; POISON_DMG factor branch PARKED per C648;
sheet-effect mechanism gate parked after C646; 0x20 status-record
branch PARKED per C630; Training cross-record stage unobservable
per C629; tick tail parked after C631; capacity branch PARKED per
C627; product-level clock-gated template rows PARKED per C633;
dark_boiling_blood reopening only on an independently verified
learned source per C650. G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind, by a traced on-foot walk with sampling continuous through
the priced clicks, the pedestrian transition from L1_2 to L1_2_8
through `tg_exit_L1_2_8.scr` (trigger_42): from the proven
trigger_11 arrival in L1_2 (hero pos (3714,463), grid (309,51) =
`L1_2_e_L1_3` entry), walk the hero south through L1_2 into the
trigger_42 active mask and observe the LoadArea arrival in L1_2_8
at the packaged entry `L1_2_8_e_L1_2` (45,84, dir7 per census;
anchor (546,760)). Separate, for THIS mask (no transfer assumed
from C654 trigger_11, C655 T23/asset23, C657 trigger_1 or C658
trigger_57), the firing rivals: feet entry onto an active mask
pixel (transition after entering the active domain, before/at the
walk destination), sprite-stop at the destination with cursor
activation, and cursor-only from a stand outside the mask. Then
make the port's ordinary exit walk (`walk_exit_plan` for
`tg_exit_L1_2_8.scr` from the L1_2 entry (309,51)) goal the bound
rule exactly, edge-flagged to l1_2/tg_exit_L1_2_8.scr/L1_2_8/asset42,
with the fresh-start -> trigger_11 -> southbound consumer route
green; or, if the port already goals the bound rule, pin it with
the observing regression. One coherent outcome: no prep-only
starts (each start bundles the offline trigger_42 census refresh
including the screen-addressable waypoint route from the arrival
stand, own gate+hit and trigger_11 arrival controls, the priced
cursor/feet legs with stands asserted AND enforced before every
click, and consumer acceptance, or the bound park); at most two
native sessions (one evidence session plus one delivery-failure
retry with a materially changed delivery method, never a third
without new method evidence); the sampler is owned by the driving
process (started/stopped in-driver, continuity asserted from row
timestamps); **the driver must assert the priced stand position
within tolerance before dwell/click legs and refuse to proceed on
a failed assert on every leg** (2972 lesson; C658 feet-leg
correction applied); no radius expansion, no imported occupancy
samples.

Retained facts the census must reproduce before load
(reviewer-probed at the C658 close, to be re-derived through the
actual consumers, not assumed): trigger_42 domain asset42,
rectangle/bbox [3424,1302,3508,1383], 4577 active pixels;
representative point from `native_trigger_domain(l1_2,
tg_exit_L1_2_8.scr)`; the LevelExit l1_2/tg_exit_L1_2_8.scr ->
L1_2_8 entry `L1_2_8_e_L1_2` (45,84) via `travel.entry_point` —
arrival signature grid == entry cell pair (45,84), anchor
(546,760); native BFS (scene_render Player, census method) from
the arrival stand (3714,463) reaches 64379 positions including 38
exact active pixels, nearest (3486,1381) at 126 steps — the census
must re-derive the BFS path and name concrete screen-addressable
waypoints (with minimap pans where needed, C658 drive pattern)
from the arrival stand to a census-named outside priced stand
adjacent to the mask; the current port endpoint for
`walk_exit_plan('tg_exit_L1_2_8.scr')` from entry (309,51),
reviewer-probed at the C658 close as (3426,1390) cell (285,154) —
currently outside the mask cells (a divergence candidate the
census must confirm or refute through the consumer, with the
cell's active-pixel count stated numerically before load).
Reprising route: fresh-start entrance (3354,643) grid (279,71) ->
west waypoints -> trigger_11 transition -> L1_2 arrival (309,51),
re-derived from retained C654/C658 artifacts (`runs/re-2969/`,
`runs/re-2974/drive7.py`). Selection inside map mode and the
L25_1 GM entry are NOT reopened here (C656 boundary (d) park
stands).

- **Evidence leg (bundled in the first start, only if the census
  gates pass).** Standard owned-launcher route under standing
  authorization (verified-window gates; no global unlock keys, no
  security-policy change, no elevation); disposable work runtime
  only. Gates in order: reader in situ at the fresh entrance
  (pos/grid exact, retained hit-test == hero pointer) — fail =
  boundary (b), no drive. West walk + trigger_11 transition to the
  (309,51) arrival control in L1_2 — fail = boundary (b). Southbound
  waypoint walk to the census-named priced stand outside the
  trigger_42 mask — fail after the retry session = boundary (c).
  Then, with the stand **asserted and enforced** within tolerance
  before each priced leg: hover the mask representative point
  >=6 s from the outside stand (cursor-only control); ONE click on
  the representative point — sprite-stop/cursor rival: fire only if
  the hero stops on an active pixel; feet rival: hero walks
  toward/through the mask. Then ONE click to a census-named feet
  goal inside the mask (a native-free active pixel/cell,
  screen-derivable live) — fire after entry onto an active pixel
  permits the feet binding as in C654–C658; arrival signature =
  hero pos/grid == packaged entry (546,760)/(45,84) in L1_2_8,
  sampled continuously. Frames at gate/arrival/stand/each priced
  leg/result. WM_CLOSE; verified reset with a **non-empty**
  retained captured-stdout artifact written to its named file (any
  runner cleanup failure disclosed with the manual recapture, never
  asserted alone — the 2972–2974 lessons).
- **Consumer acceptance leg (same bundled start as the binding).**
  On a bound divergence: `walk_exit_plan` goals native-free active
  mask cells for this edge only (edge-flagged branch as in
  C654/C655/C657/C658, asset42 checked via `_feet_asset`
  generalization, approach fallback as bound), RED before the fix
  (current endpoint/mask-cell assertion retained in the census),
  GREEN after; exit-select and all other edges unchanged. On no
  divergence: pin the current endpoint/mask membership with the
  observing regression. Controls intact: `test_exit_goal`,
  `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint` (named in census). Re-pinning a
  radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff
  this cycle's own reader gate+hit passes, the trigger_11 arrival
  control (309,51) reproduces, the rivals separate by traced
  position (hover no-fire control; representative-click and
  feet-goal traces with asserted-and-enforced stands; transition
  to the (45,84)/(546,760) arrival signature), AND the implicated
  port consumer is reproduced under the bound rule with controls
  intact. PARTIAL otherwise, with exactly one named boundary:
  (b) reader gate or trigger_11 arrival fails after positive
  controls — missing observable = hero grid/hit at the fresh
  entrance or the (309,51) arrival; (c) delivery failure on both
  sessions (one retry spent), including failure to reach the
  priced stand by the census waypoint route — missing observable
  = the priced click traces; (d) predicate stays tied (e.g.
  transition fires only at destination arrival with cursor, or
  feet entry into the active mask dwells without firing) —
  missing observable = a further discriminator (named in
  evidence); the L1_2_8 edge then keeps its prior port behavior
  (exit-select remains the verified route).
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`;
  verify disposable runtime cleanliness (the C656/C658 runner
  FAILED cleanup blocks and the 2973 empty named reset file are on
  record; the 2974 non-empty captures do not replace this check).
  On mismatch: no begin, no launch, no start consumed. Runtime
  scope derives afresh from AGENTS.md and live STATE; no inherited
  launch cap, offline limit, or never-foreground precondition is
  carried. No successor start begins until the operator resumes
  the loop after the C658 transition and reporting.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2975 (bundled): offline trigger_42 census refresh naming
   the waypoint route, priced stand and feet goal, reader gate+hit
   and trigger_11 arrival controls, asserted-and-enforced-stand
   hover/representative/feet legs, join and staged consumer
   acceptance under the bound rule (or bound park); WM_CLOSE,
   verified reset (non-empty retained captured artifact).
3. Contingency within N=6 only for the named branches: (i) the
   single delivery-failure retry session on a materially changed
   delivery method (recorded — e.g. denser recomputed waypoints
   plus per-click camera re-derivation — never a blind replay);
   (ii) a second priced destination/stand variant in the same
   session if the first sample cannot distinguish the rivals;
   (iii) a split consumer-acceptance pass if the binding session
   cannot land the correction. No third native session on this
   edge, no radius expansion.
4. Review due after 2980 (N=6 exhausted) or earlier on acceptance,
   on a bound park, or on material invalidation. Unused starts are
   surrendered at that review's decision. N=6 is the workflow
   default for ordinary intervals; expected consumption is 1
   (the route and session method are retained-proven by C654/C658
   and the census BFS path is pre-derived), with the named
   contingencies above as the bounded reason the interval is not
   shorter.

## Boundaries

- L1_2 -> L1_2_8 pedestrian edge only (l1_2 / tg_exit_L1_2_8.scr /
  trigger_42): exit-select unchanged (non-change control); no
  generalization to other masks/edges without their own binding
  (a fix, if landed, is edge-flagged l1_2 / tg_exit_L1_2_8.scr /
  L1_2_8 / asset42 with approach fallback as bound); no widened
  activation radius, no runtime mask adoption, no imported samples.
- The L25_1 global-map entry stays parked at C656 boundary (d)
  (exact (1199,1227)-stand replay named there as its reopening
  condition); destination selection inside map mode is not
  attempted here. The L1_2_10 detour (C653 boundary (a), asset45)
  and the other L1_2 interior exits are not reopened here except
  as census screening. Evidence labels stay honest: retained
  C654/C658 route facts transfer only through this cycle's own
  gates.
