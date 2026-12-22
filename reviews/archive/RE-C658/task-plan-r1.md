<!-- re-plan {"cycle_id":"RE-C658","revision":1,"status":"active","type":"investigation+conditional fix: bind the reverse pedestrian transition L1_2 -> L1_3 through tg_exit_L1_3.scr (trigger_57) on the proven C654 fresh-start -> trigger_11 route, then correct the ordinary exit walk endpoint semantics only on a bound divergence, edge-flagged","global_milestone":"G2","baseline_iteration":2973,"review_baseline":2973,"N":6,"latest_review":"reviews/review-RE-C657.md"} -->
# RE-C658/G2 r1 - Обратный пеший переход L1_2 -> L1_3 через восточный выход второй местности: герой возвращается в стартовую своим путём

[Review C657](reviews/review-RE-C657.md) · [C657 closure](reviews/archive/RE-C657/closure.json) · [C657 r1 final plan](reviews/archive/RE-C657/task-plan-r1.md) · [C657 reports](reviews/archive/RE-C657/iteration-reports.md) · [2973 evidence](evidence/rl5-c657-reverse2973-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C657 closed COMPLETED at revision 1 with one counted start
(2973; five interval starts and nine ceiling starts surrendered at
the early acceptance review): the census reproduced the trigger_1
domain exactly (asset1, bbox [382,230,522,353], 11809 active,
representative (427,230) HIT) and the packaged reverse entry
L25_2_e_L25_1 (173,389) through the actual consumers, with the
pre-fix port endpoint cell (32,39) holding 0 active pixels
(reviewer-recomputed); one slot6 session (pid20592) passed reader
gate+hit exact, reproduced the T23 arrival (39,41) under a
continuous owned sampler (1597 rows, reviewer-recomputed max gap
0.26 s), and from the asserted stand (d=0) showed the representative
hover no-fire, then one representative click walked the hero on foot
to the exact HIT pixel (465,348) in mask cell (38,38) (103 active
pixels) before the load to (173,389)/(2082,3505) ~0.75 s later —
cursor-only and sprite-stop rivals refuted by the traced rows;
`walk_exit_plan` gained the edge-flagged l251_l252_feet_edge branch
(asset1 checked; trigger_11 branch generalized via `_feet_asset`)
goal-ing native-free active mask cells. Final review corrections:
the named reset-output file is 0 bytes (baseline-true reset output
retained in `launch.log` with a clean COMPLETED runner block — the
successor pre-begin gate still re-verifies runtime cleanliness);
the plan's "(14,43)" arrival-cell text is an erratum
(`entry_point` x,y is the cell pair (173,389), anchor
x*12+6/y*9+4); a click-armed-cursor variant is not separated from
pure feet entry (same residual as C654/C655; reopening = walk into
the mask with the cursor parked off-mask). Carried parked
boundaries unchanged: the L25_1 GM entry stays parked per C656
boundary (d) (exact (1199,1227)-stand replay named there as its
reopening condition; destination selection inside map mode still
unobserved); L1_2_10 detour stays C653 boundary (a); POISON_DMG
factor branch PARKED per C648; sheet-effect mechanism gate parked
after C646; 0x20 status-record branch PARKED per C630; Training
cross-record stage unobservable per C629; tick tail parked after
C631; capacity branch PARKED per C627; product-level clock-gated
template rows PARKED per C633; dark_boiling_blood reopening only on
an independently verified learned source per C650. G2 remains
PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind, by a traced on-foot walk with sampling continuous through
the priced clicks, the reverse pedestrian transition from L1_2 to
L1_3 through `tg_exit_L1_3.scr` (trigger_57): from the proven
trigger_11 arrival in L1_2 (hero pos (3714,463), grid (309,51) =
`L1_2_e_L1_3` entry), walk the hero into the trigger_57 active mask
and observe the LoadArea arrival in L1_3 at the packaged entry
`L1_3_e_L1_2` (8,324, dir7; anchor (102,2920)). Separate, for THIS
mask (no transfer assumed from C654 trigger_11, C655 T23/asset23 or
C657 trigger_1), the firing rivals: feet entry onto an active mask
pixel (transition mid-walk, before the click destination),
sprite-stop at the destination with cursor activation, and
cursor-only from a stand outside the mask. Then make the port's
ordinary exit walk (`walk_exit_plan` for `tg_exit_L1_3.scr` from
the L1_2 entry (309,51)) goal the bound rule exactly, edge-flagged
to l1_2/tg_exit_L1_3.scr/L1_3/asset57, with the fresh-start ->
trigger_11 -> reverse consumer route green; or, if the port
already goals the bound rule, pin it with the observing regression.
One coherent outcome: no prep-only starts (each start bundles the
offline trigger_57 census refresh, own gate+hit and trigger_11
arrival controls, the priced cursor/feet legs with stands asserted
before every click, and consumer acceptance, or the bound park); at
most two native sessions (one evidence session plus one
delivery-failure retry with a materially changed delivery method,
never a third without new method evidence); the sampler is owned by
the driving process (started/stopped in-driver, continuity asserted
from row timestamps); **the driver must assert the priced stand
position within tolerance before dwell/click legs and refuse to
proceed on a failed assert** (2972 lesson; 2973 `assert_stand`
pattern retained); no radius expansion, no imported occupancy
samples.

Retained facts the census must reproduce before load
(reviewer-recomputed at the C657 close, to be re-derived through
the actual consumers, not assumed): trigger_57 domain asset57,
stored origin (3730,261), rectangle 122x232, bbox
[3733,281,3849,448], 9384 active pixels, fill_index 0,
representative point (3843,281),
`native_trigger_domain(l1_2, tg_exit_L1_3.scr)`; the reverse
LevelExit l1_2/tg_exit_L1_3.scr -> L1_3 entry `L1_3_e_L1_2`
(8,324, dir7) via `travel.entry_point` — arrival signature grid ==
entry cell pair (8,324), anchor (102,2920) (the C657 "(14,43)"
erratum lesson: signature is the entry cell pair, never a
re-derived pixel cell); the trigger_11 arrival hero pos (3714,463)
grid (309,51), ~15-19 px from the trigger_57 mask bbox; the current
port endpoint for `walk_exit_plan('tg_exit_L1_3.scr')` from entry
(309,51), reviewer-probed at the C657 close as (3726,400) cell
(310,44) — currently outside the mask cells with 0 active pixels
in that cell (a divergence candidate the census must confirm or
refute through the consumer, with the cell's active-pixel count
stated numerically before load); 112 mask cells. Reprising route:
fresh-start entrance (3354,643) grid (279,71) -> west waypoints ->
trigger_11 transition -> L1_2 arrival (309,51), re-derived from
retained C654 artifacts (`runs/re-2969/drive.py`, `drive.jsonl`,
`pos.jsonl`, census). Selection inside map mode and the L25_1 GM
entry are NOT reopened here (C656 boundary (d) park stands).

- **Evidence leg (bundled in the first start, only if the census
  gates pass).** Standard owned-launcher route under standing
  authorization (verified-window gates; no global unlock keys, no
  security-policy change, no elevation); disposable work runtime
  only. Gates in order: reader in situ at the fresh entrance
  (pos/grid exact, retained hit-test == hero pointer — the hit leg
  C654 did not retain is required here) — fail = boundary (b), no
  drive. West walk + trigger_11 transition to the (309,51) arrival
  control in L1_2 — fail = boundary (b). Then, with the stand
  **asserted** within tolerance before each priced leg: hover the
  mask representative point (3843,281) >=6 s from the outside stand
  (cursor-only control); ONE click on the representative point —
  sprite-stop/cursor rival: fire only if the hero stops on an active
  pixel; feet rival: hero walks toward/through the mask. Then ONE
  click to a census-named feet goal inside the mask (a native-free
  active pixel/cell, screen-derivable live) — fire mid-walk after
  the first active pixel permits the feet binding as in
  C654/C655/C657; arrival signature = key persists/changes to the
  L1_3 hero, hero pos/grid == packaged entry (102,2920)/(8,324) in
  L1_3, sampled continuously. Frames at gate/arrival/stand/each
  priced leg/result. WM_CLOSE; verified reset with a **non-empty**
  retained captured-stdout artifact written to its named file (any
  runner cleanup failure disclosed with the manual recapture, never
  asserted alone — the 2972/2973 lessons).
- **Consumer acceptance leg (same bundled start as the binding).**
  On a bound divergence: `walk_exit_plan` goals native-free active
  mask cells for this edge only (edge-flagged branch as in
  C654/C655/C657, asset57 checked, approach fallback as bound), RED
  before the fix (current endpoint/mask-cell assertion retained in
  the census), GREEN after; exit-select and all other edges
  unchanged. On no divergence: pin the current endpoint/mask
  membership with the observing regression. Controls intact:
  `test_exit_goal`, `test_exit_point`, `test_ground_movement`,
  `test_kotar_terminal_checkpoint` (named in census). Re-pinning a
  radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff
  this cycle's own reader gate+hit passes, the trigger_11 arrival
  control (309,51) reproduces, the rivals separate by traced
  position (hover no-fire control; representative-click and
  feet-goal traces with asserted stands; transition to the
  (8,324)/(102,2920) arrival signature), AND the implicated port
  consumer is reproduced under the bound rule with controls intact.
  PARTIAL otherwise, with exactly one named boundary: (b) reader
  gate or trigger_11 arrival fails after positive controls —
  missing observable = hero grid/hit at the fresh entrance or the
  (309,51) arrival; (c) delivery failure on both sessions (one
  retry spent) — missing observable = the priced click traces;
  (d) predicate stays tied (e.g. transition fires only at
  destination arrival with cursor, or feet entry into the active
  mask dwells without firing) — missing observable = a further
  discriminator (named in evidence); the reverse edge then keeps
  its prior port behavior (exit-select remains the verified route).
- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status; executing session
  must equal `session_id` in `runs/opencode-control/owner.json`;
  verify disposable runtime cleanliness (the C656 runner FAILED
  cleanup block and the 2973 empty named reset file are on record;
  the 2973 baseline-true reset output retained in `launch.log` does
  not replace this check). On mismatch: no begin, no launch, no
  start consumed. Runtime scope derives afresh from AGENTS.md and
  live STATE; no inherited launch cap, offline limit, or
  never-foreground precondition is carried. No successor start
  begins until the operator resumes the loop after the C657
  transition and reporting.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2974 (bundled): offline trigger_57 census refresh naming
   the feet goal and rival predictions, reader gate+hit and
   trigger_11 arrival controls, asserted-stand hover/representative/
   feet legs, join and staged consumer acceptance under the bound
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
4. Review due after 2979 (N=6 exhausted) or earlier on acceptance,
   on a bound park, or on material invalidation. Unused starts are
   surrendered at that review's decision. N=6 is the workflow
   default for ordinary intervals; expected consumption is 1
   (the route and session method are retained-proven by C654 and
   the arrival stand is ~15-19 px from the mask bbox), with the
   named contingencies above as the bounded reason the interval is
   not shorter.

## Boundaries

- Reverse L1_2 -> L1_3 pedestrian edge only (l1_2 /
  tg_exit_L1_3.scr / trigger_57): exit-select unchanged (non-change
  control); no generalization to other masks/edges without their
  own binding (a fix, if landed, is edge-flagged l1_2 /
  tg_exit_L1_3.scr / L1_3 / asset57 with approach fallback as
  bound); no widened activation radius, no runtime mask adoption,
  no imported samples.
- The L25_1 global-map entry stays parked at C656 boundary (d)
  (exact (1199,1227)-stand replay named there as its reopening
  condition); destination selection inside map mode is not
  attempted here. The L1_2_10 detour (C653 boundary (a)) and the
  other L1_2 interior exits are not reopened here. Evidence labels
  stay honest: retained C654/C655/C657 route facts transfer only
  through this cycle's own gates.
