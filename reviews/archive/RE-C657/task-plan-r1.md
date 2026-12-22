<!-- re-plan {"cycle_id":"RE-C657","revision":1,"status":"active","type":"investigation+conditional fix: bind the reverse pedestrian transition L25_1 -> L25_2 through tg_exit_L25_2.scr (trigger_1) on the proven slot6 -> T23 route, then correct the ordinary exit walk endpoint semantics only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2972,"review_baseline":2972,"N":6,"latest_review":"reviews/review-RE-C656.md"} -->
# RE-C657/G2 r1 - Обратный пеший переход L25_1 -> L25_2 через южный выход соседней местности: герой идёт обратно своим путём

[Review C656](reviews/review-RE-C656.md) · [C656 closure](reviews/archive/RE-C656/closure.json) · [C656 r2 final plan](reviews/archive/RE-C656/task-plan-r2.md) · [C656 reports](reviews/archive/RE-C656/iteration-reports.md) · [2972 evidence](evidence/rl5-c656-gm2972-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C656 closed PARTIAL at revision 2 with two counted starts
(2971 r1 recorded completed — its acceptance claim corrected
in-cycle by the r1 review — plus 2972 r2 partial; two r2 interval
starts and eight ceiling starts surrendered at the early boundary
review): both revisions reproduced the GM geometry exactly
(asset0, bbox [827,1218,1412,1440], 104557 active,
`GlobalMapExit` target-less), passed the reader gate+hit exact at
the slot6 load and reproduced the T23 arrival (39,41); the 2971
single map opening went unreproduced in 2972 under a continuous
owned sampler (2323 rows, reviewer-recomputed max gap 0.256 s) —
Step II's deep-destination click from a HIT stand, the dwells and
the probes all no-fire — so boundary (d) fired and the provisional
l25_1 world-map hook allowance was withdrawn (l10_1-only restored,
exit-select unchanged). The final review corrected 2972's
dwell/Step-I stand deviations (hero at (1410,400), not the intended
HIT stand), its empty retained reset artifact against a runner
FAILED cleanup block, and the unestablished 2971 fire-click
attribution (deep2/deep3 frames byte-identical); the exact
(1199,1227)-stand replay is the named reopening condition, not
scheduled here. Carried parked boundaries unchanged: the L25_1 GM
entry stays re-parked per C656 boundary (d) (destination selection
inside map mode still unobserved); POISON_DMG factor branch PARKED
per C648; sheet-effect mechanism gate parked after C646; 0x20
status-record branch PARKED per C630; Training cross-record stage
unobservable per C629; tick tail parked after C631; capacity branch
PARKED per C627; product-level clock-gated template rows PARKED per
C633; dark_boiling_blood reopening only on an independently verified
learned source per C650; the L1_2_10 detour stays C653 boundary (a).
G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind, by a traced on-foot walk with sampling continuous through
the priced clicks, the reverse pedestrian transition from L25_1
to L25_2 through `tg_exit_L25_2.scr` (trigger_1): from the proven
T23 arrival in L25_1 (hero pos (474,373), grid (39,41)), walk the
hero north into the trigger_1 active mask and observe the LoadArea
arrival in L25_2 at the packaged entry `L25_2_e_L25_1` (173,389).
Separate, for THIS mask (no transfer assumed from C654 trigger_11
or C655 T23/asset23), the firing rivals: feet entry onto an active
mask pixel (transition mid-walk, before the click destination),
sprite-stop at the destination with cursor activation, and
cursor-only from a stand outside the mask. Then make the port's
ordinary exit walk (`walk_exit_plan` for `tg_exit_L25_2.scr` from
the L25_1 entry (39,41)) goal the bound rule exactly, edge-flagged
to l25_1/tg_exit_L25_2.scr/L25_2/asset1, with the slot6 -> T23 ->
reverse consumer route green; or, if the port already goals the
bound rule, pin it with the observing regression. One coherent
outcome: no prep-only starts (each start bundles the offline
trigger_1 census refresh, own gate+hit and T23-arrival controls,
the priced cursor/feet legs with stands asserted before every
click, and consumer acceptance, or the bound park); at most two
native sessions (one evidence session plus one delivery-failure
retry with a materially changed delivery method, never a third
without new method evidence); the sampler is owned by the driving
process (started/stopped in-driver, continuity asserted from row
timestamps); **the driver must assert the priced stand position
within tolerance before dwell/click legs** (the 2972 lesson: an
unasserted stand silently invalidated two legs); no radius
expansion, no imported occupancy samples.

Retained facts the census must reproduce before load (reviewer-
recomputed at the C656 close, to be re-derived through the actual
consumers, not assumed): trigger_1 domain asset1, stored origin
(380,227), rectangle 145x130, bbox [382,230,522,353], 11809 active
pixels, fill_index 0, representative point (427,230),
`native_trigger_domain(l25_1, tg_exit_L25_2.scr)`; the reverse
LevelExit l25_1/tg_exit_L25_2.scr -> L25_2 entry
`L25_2_e_L25_1` (173,389, dir0) via `travel.entry_point` (arrival
cell (14,43)); the T23 arrival hero pos (474,373) grid (39,41),
~20 px south of the mask bbox; the current port endpoint for
`walk_exit_plan('tg_exit_L25_2.scr')` from entry (39,41),
reviewer-recomputed as (390,355) cell (32,39) — currently outside
the mask cells (a divergence candidate the census must confirm or
refute through the consumer, with the cell's active-pixel count
stated numerically before load); reprising route slot6 cell
(309,274) -> T23 arrival (39,41) re-derived from retained 2972
artifacts (`runs/re-2972/drive.jsonl`, `pos.jsonl`). Selection
inside map mode and the L25_1 GM entry are NOT reopened here
(C656 boundary (d) park stands).

- **Evidence leg (bundled in the first start, only if the census
  gates pass).** Standard owned-launcher route under standing
  authorization (verified-window gates; no global unlock keys, no
  security-policy change, no elevation); disposable work runtime
  only, slot6 staged only there and under `runs/<id>/`. Gates in
  order: reader in situ at the slot6 load (pos/grid exact,
  retained hit-test == hero pointer) — fail = boundary (b), no
  drive. T23 leg to the (39,41) arrival control — fail =
  boundary (b). Then, with the stand **asserted** within tolerance
  before each priced leg: hover the mask representative point
  >=6 s from the outside stand (cursor-only control); ONE click
  on the representative point (427,230) — sprite-stop/cursor
  rival: fire only if the hero stops on an active pixel;
  feet rival: hero walks toward/through the mask. Then ONE click
  to a census-named feet goal inside the mask (a native-free
  active pixel/cell, screen-derivable live) — fire mid-walk after
  the first active pixel, 71 px-style short of destination
  permitted as in C655, binds feet entry; arrival signature =
  key persists, hero pos/grid == packaged entry (173,389) /
  cell (14,43) in L25_2, sampled continuously. Frames at
  gate/arrival/stand/each priced leg/result. WM_CLOSE; verified
  reset with a **non-empty** retained captured-stdout artifact
  (any runner cleanup failure disclosed with the manual recapture,
  never asserted alone — the 2972 lesson).
- **Consumer acceptance leg (same bundled start as the binding).**
  On a bound divergence: `walk_exit_plan` goals native-free active
  mask cells for this edge only (edge-flagged branch as in C655,
  asset1 checked, approach fallback as bound), RED before the fix
  (current endpoint/mask-cell assertion retained in the census),
  GREEN after; exit-select and all other edges unchanged. On no
  divergence: pin the current endpoint/mask membership with the
  observing regression. Controls intact: `test_exit_goal`,
  `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint` (named in census). Re-pinning a
  radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff
  this cycle's own reader gate+hit passes, the T23 arrival
  reproduces, the rivals separate by traced position (hover
  no-fire control; representative-click and feet-goal traces with
  asserted stands; transition to the (173,389)/(14,43) arrival
  signature), AND the implicated port consumer is reproduced
  under the bound rule with controls intact. PARTIAL otherwise,
  with exactly one named boundary: (b) reader gate or T23 arrival
  fails after positive controls — missing observable = hero
  grid/hit at slot6 or the (39,41) arrival; (c) delivery failure
  on both sessions (one retry spent) — missing observable = the
  priced click traces; (d) predicate stays tied (e.g. transition
  fires only at destination arrival with cursor, or feet entry
  into the active mask dwells without firing) — missing
  observable = a further discriminator (named in evidence); the
  reverse edge then keeps its prior port behavior (exit-select
  remains the verified route).
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`;
  verify disposable runtime cleanliness (the C656 runner FAILED
  cleanup block is on record). On mismatch: no begin, no launch,
  no start consumed. Runtime scope derives afresh from AGENTS.md
  and live STATE; no inherited launch cap, offline limit, or
  never-foreground precondition is carried. No successor start
  begins until the operator resumes the loop after the C656
  transition and reporting.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2973 (bundled): offline trigger_1 census refresh naming
   the feet goal and rival predictions, reader gate+hit and T23
   arrival controls, asserted-stand hover/representative/feet
   legs, join and staged consumer acceptance under the bound
   rule (or bound park); WM_CLOSE, verified reset (non-empty
   retained captured artifact).
3. Contingency within N=6 only for the named branches: (i) the
   single delivery-failure retry session on a materially changed
   delivery method (recorded — e.g. denser recomputed waypoints
   plus per-click camera re-derivation — never a blind replay);
   (ii) a second priced destination/stand variant in the same
   session if the first sample cannot distinguish the rivals;
   (iii) a split consumer-acceptance pass if the binding session
   cannot land the correction. No third native session on this
   edge, no radius expansion.
4. Review due after 2978 (N=6 exhausted) or earlier on acceptance,
   on a bound park, or on material invalidation. Unused starts are
   surrendered at that review's decision. N=6 is the workflow
   default for ordinary intervals; expected consumption is 1
   (the route and session method are retained-proven by
   2971/2972 and the arrival stand is ~20 px from the mask bbox),
   with the named contingencies above as the bounded reason the
   interval is not shorter.

## Boundaries

- Reverse T23 pedestrian edge only (l25_1 -> L25_2 via
  tg_exit_L25_2.scr/trigger_1): exit-select unchanged (non-change
  control); no generalization to other masks/edges without their
  own binding (a fix, if landed, is edge-flagged l25_1 /
  tg_exit_L25_2.scr / L25_2 / asset1 with approach fallback as
  bound); no widened activation radius, no runtime mask adoption,
  no imported samples.
- The L25_1 global-map entry stays parked at C656 boundary (d)
  (exact (1199,1227)-stand replay named there as its reopening
  condition); destination selection inside map mode is not
  attempted here. The L1_2_10 detour (C653 boundary (a)) and the
  reverse L1_2 edge are not reopened here. Evidence labels stay
  honest: retained 2971/2972 route facts transfer only through
  this cycle's own gates.
