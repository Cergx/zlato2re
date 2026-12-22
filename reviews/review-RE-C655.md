# RE-C655 r1 early acceptance review — close COMPLETED with pixel-separated bound claim

Verdict, stated once: ACCEPT 2970 as executed and recorded; close RE-C655
COMPLETED at revision 1 with one counted start (2970), five interval starts
and nine ceiling starts surrendered at the early acceptance review. The r1
decision rule is met at the player-visible level it planned: the census
reproduced the retained T23 geometry exactly and named an addressable
route, the reader gate passed in situ at the slot6 load with a retained
hit-test this time, rival (b) sprite-frame-stop-plus-cursor-from-stand
and rival (c) cursor-only were refuted, and the ordinary (non-exit-select)
exit walk now goals a native-free active mask cell in the port under the
edge-flagged rule with controls recorded green. The bound claim is
narrower and stronger than in C654: with sampler3 running continuously
(0.25 s rows) through activation, the hero was traced stationary at
(2081,3594) — reviewer-verified NOT an active mask pixel — after a click
whose destination was the active representative point, made no transition
from there, then walked on foot toward the mask centre and transitioned
after reaching (2082,3599) — reviewer-verified an active mask pixel —
71 px short of that destination, arriving at L25_1 grid (39,41), the
exact packaged entry frozen pre-load. What remains unseparated is only
the internal predicate at pixel level (strict anchor-in-mask vs
footprint overlap checked per movement tick); destination-arrival and
cursor-only semantics are refuted by the trace itself. Successor
RE-C656/G2 takes the global-map transfer from L25_1 through
`tg_exit_GM.scr` (`RS_GlobalMap()`, no packaged destination) — now
feasible because C655 proved L25_1 is natively reachable on foot in one
session — a distinct player action (world-map mode entry and destination
selection), not another feet-edge sample. Operator instruction for this
dispatch chain: apply the transition, run the closed-cycle reporter,
then STOP before any successor start.

## What 2970 actually established (independently re-checked)

- Census before load (`runs/re-2970/census.py` → `census.json`, reviewer
  re-hashed c95bff3e…): `travel.native_trigger_domain` reproduces the
  retained T23 geometry exactly (asset 23, stored origin (1944,3594),
  rectangle 316x152, 38132 active pixels, bbox [1945,3596,2253,3743] ==
  retained, representative (2084,3596)); destination entry frozen via
  `travel.entry_point` as L25_1_e_L25_2 (39,41,dir5) — reviewer
  re-resolved independently: `entry_point(pak,'l25_1','L25_1_e_L25_2')`
  == (39,41,dir5), and the reverse entry used by the port test,
  `entry_point(pak,'l25_2','L25_2_e_L25_1')` == (173,389,dir0), both
  from packaged `points_entrance` records, not from the arrival snap.
  Slot6 bound from save (area L25_2, saved cell (309,274), anchor px
  (3714,2470) == retained trace start, sha 7755e979…). Unlike
  trigger_11, the void sprite-frame BFS reaches the mask (46384
  reachable, 186 positions inside the mask frame, 23574 active points
  pass the footprint), so the port divergence here is not
  void-unreachability: the pre-fix port plan endpoint was
  (1950,3595) cell (162,399), which the reviewer verified contains
  **zero** active mask pixels — the stored-goal cell sits north-west
  of every active pixel, so goaling it can never fire the exit. Native
  BFS: 63699 reachable, 335 mask-cell positions, feet goal
  (2118,3595) cell (176,399), 436 steps, 38 waypoints. All sha256
  entries in `evidence/rl5-c655-t23-2970-20261222.json` (e02f92c0…)
  re-verify against the retained files, including
  `replay/placed_terminal.py` (7a214109…) and
  `tests/test_exit_goal.py` (73405953…); analysis.json (8903fd0e…)
  internal hashes (census c95bff3e…, preregistration b154a727…)
  re-verify.
- Pre-registration (`preregistration.json`, re-hashed b154a727…,
  census sha bound inside) froze rivals (a) feet traced into mask
  cells + transition to (39,41), (b) stop outside mask cells + cursor
  fire from stand (2070,3559), (c) cursor-only, with the gate
  (pos/grid/cell_px/retained hit), continuous sampling through
  activation, census waypoints, cursor attempts, feet command, and
  the LoadArea arrival control (39,41) before any load. The C654
  player-visible pricing carried over explicitly: internal predicate
  beyond on-foot arrival is a limit unless the trace separates it.
- Reader gate at the slot6 load (evidence session pid 10388,
  `gate2.jsonl`/`hit1.jsonl` in `analysis.json`): hero Cergx key22 pos
  exactly (3714,2470), grid exactly (309,274) == the census-bound
  saved cell; retained hit-test `hit1.jsonl` hit == hero pointer
  265366744 with hit_ids [22] — the C654 missing leg, retained this
  time.
- Session counting and the discarded first launch (risk 3): two
  launches total. pid 8408 loaded a wrong residual save after a
  failed stage insertion; its retained `gate.jsonl` shows hero
  "Вехтас" at (3354,643) grid (279,71) (the L1_3 fresh-entrance
  state, not slot6 Cergx) — the reviewer read it: the evidence's
  discard claim is honest and the attempt is retained on disk
  (`gate.jsonl`, `load.jsonl`, `closebad.jsonl` WM_CLOSE), not
  silently dropped. It was closed before any drive toward the
  trigger and relaunched clean with pristine slot6 (sha 7755e979…)
  staged into all work slots. Counting: 2 launches, 1 evidence
  session — inside the plan's cap ("at most two native sessions:
  one discriminating plus one delivery-failure retry") under either
  counting; pid 8408 is a setup wrong-load, not the retry, and is
  not evidence for anything.
- Leg-1 journal/pan-lock episode and same-session recovery (risk 2):
  drive leg 1 (sampler1, 1551 rows) reached (1603,3185) grid
  (133,353); a minimap-pan click opened the journal panel
  (`stand.png`), the hero stopped, the episode was closed via the
  panel X, and subsequent minimap clicks pan-locked the camera.
  Continuation stayed in the same session (pid 10388, same hero
  pointer throughout every retained snap) with a recorded method
  change: denser recomputed path (`path2.json`) to (1711,3289),
  walk clicks to (2095,3377), minimap pan creep to camera
  [1642,3099], then sampler3 (734 rows at 0.25 s) started before the
  final leg. Sampler restarts and leg-1 gaps are disclosed in the
  evidence limits; the continuity claim is correctly scoped to
  sampler3's final leg, which the reviewer traced row-by-row in
  `pos3.jsonl` from (151,368) through the stand to the arrival —
  no gap between stand, cursor attempts and transition. The
  recovery is a harness method change inside one session, not a
  spent retry and not a second discriminating session.
- Discrimination pricing (risk 1, the hard risk): stand reached
  (2070,3561) grid (172,395), outside mask cells (`curhovsnap.jsonl`).
  Cursor hover at the representative point (2084,3596) for 6 s: hero
  stationary, no fire. Settled click on that same active
  representative point: hero walked on foot and stopped at
  (2081,3594) grid (173,399) (`curclicksnap.jsonl`, and `pos3.jsonl`
  rows t≈169.5–170.5 stationary there for ~1 s of rows and ~5 s of
  wall time before the centre click). The reviewer verified against
  the packaged domain: (2081,3594) is **not** an active pixel (the
  cell (173,399) contains 32 active pixels, all at y≥3596; the hero
  anchor sat 2 px north of the active bbox). So at cell level the
  hero "entered a mask cell" on the representative click and did
  NOT transition — cell membership is not the predicate, and the
  evidence's cell-level shorthand must be read with this pixel
  fact. Then the centre click (2099,3670): `pos3.jsonl` shows the
  hero move to (2082,3599) (reviewer-verified **active** pixel),
  hold ~0.75 s, then a null mid-load row, then arrival key3
  (474,373) grid (39,41) (`curcentresnap.jsonl`, `arrivedsnap.jsonl`,
  `arrived.png`). Rival reading: (b) is refuted (hero traced past
  the census stand on foot into the mask, no cursor fire from the
  stand); (c) cursor-only is refuted (cursor click on an active
  point from the stand produced a walk, arrival at that destination,
  and no transition while stationary there); destination-arrival is
  refuted (transition fired at (2082,3599), 71 px short of the
  centre destination (2099,3670), mid-walk). What survives is feet
  entry: on-foot crossing into active pixels fired the transition
  to the exact frozen entry. A stale-output or different-field-order
  explanation would have to produce the null row and key/camera
  discontinuity ((22,[1642,3099]) → (3,[0,0])) exactly after the
  active-pixel row — the arrival snaps exclude it. Ambient damage
  en route (19/42 at one trace) is recorded and does not affect the
  route/transition observables.
- Arrival control (risk 5): arrival grid (39,41) == packaged entry
  independently verified above (entry_point re-resolution + frozen
  preregistration), with key 22→3, entity-set and camera
  discontinuities, stable across repeated snaps. The LoadArea
  control the plan required.
- Port fix and test validity (risk 4): `placed_terminal.walk_exit_plan`
  gains an `l25_l251_feet_edge` branch gated on level l25_2 +
  `tg_exit_L25_1.scr` + target L25_1, further checked against packaged
  asset 23; it goals native-free **active** mask cells
  (`feet_entry_cells`, ranked to the stored goal) via
  `_walk_plan_candidates` with approach fallback, and publishes them
  as `approach_cells` for the existing arrival gate. The branch sits
  after the `active_edge` block (this edge is not in it) and before
  the generic stored-goal plan. The divergence it fixes is real and
  reviewer-verified (old endpoint cell (162,399): zero active
  pixels). Test construction: `test_l25_2_feet_entry_goal_inside_t23_mask`
  builds a resumed session by setting `resumed=True` and
  `entry_point` from `travel.entry_point(levels,'l25_2',
  'L25_2_e_L25_1')` (173,389,dir0) — the reviewer re-resolved this:
  it is the exact packaged entry a hero carries after travelling
  L25_1→L25_2, i.e. a legitimate consumer state (resume after the
  reverse exit-select crossing), not an invented fixture; fresh
  `walk_enable` refusal for l25_2 is recorded in the census (l25_2
  not in WALK_ANCHORS), so the resumed path is the only ordinary-walk
  entry this level has, in native play as in the test. The assertion
  can fail (endpoint cell ∈ domain active-mask cells AND ∈
  `feet_entry_cells` AND ∈ `approach_cells` — three sources);
  evidence records RED first at cell (162,399), GREEN after; the
  retained log `test-exit_goal.log` shows 5 OK. Exit-select is
  untouched (non-change control). Limits: the RED-before-fix log is
  not retained (GREEN retained, parent reruns); control counts
  (exit_point 3, ground_movement 65, kotar_checkpoint 50) rest on
  executor logs, as in C654.
- Reset: captured-stdout artifact
  `reset-output-20261222T152600Z.json` (reviewer re-hashed
  e3f848bb…; `baseline_hashes_match:true`, `external_writes:false`)
  retained on disk; `launch.log` carries the reset block.
  Wrapper timeouts recorded in the evidence.

## Why COMPLETED, and why this successor

No named PARTIAL boundary fires: census named an addressable route
and frozen entry, reader gate passed with retained hit-test,
delivery succeeded in one evidence session (one wrong-load launch
discarded pre-drive, disclosed; one same-session method recovery,
disclosed), rivals are discriminated at the player-action level the
plan priced — and here pixel-separated, stronger than C654's
bracketing. The unseparated internal predicate (strict anchor vs
footprint-overlap-per-tick) cannot change the port rule: goaling a
native-free active mask cell and walking into it is the
player-visible equivalent observed on both bound edges. Extending
in-cycle for a pixel-exact firing cell would spend starts on a
mechanism distinction with no consumer consequence.

Successor comparison (distinct deliverable required; the feet rule
is now bound on two edges with opposite void-BFS geometry —
trigger_11 void-unreachable, T23 void-reachable — so a third feet
sample tests little):

1. **Global-map transfer from L25_1 (chosen, RE-C656/G2).** Board
   deferred item: in L25_1 `tg_exit_GM.scr` calls `RS_GlobalMap()`
   with no destination argument (`replay/travel.py`: "the global
   map is a mode, not a directed exit"); the static map view does
   not prove selection/transfer, and the prior slot6→L1_2_10 route
   attempt timed out at 1800 s never reaching L25_1. That blocker
   is now removed by C655 itself: L25_1 is natively reachable on
   foot in one session via the proven T23 route, so walking the
   GM mask from the L25_1 arrival entry (39,41) is a feasible
   discriminating observation — direct LoadArea vs global-map mode
   entry (key/camera/entity continuity) vs cursor-only activation
   are separable by continuous sampling. Consumer: the port's
   world-map hook, currently hard-restricted to l10_1/asset3 in
   `placed_terminal` (`worldmap-go`), plus the travel graph's
   target-less `GlobalMapExit`. Census-first: name the L25_1 GM
   domain/asset and an addressable route from (39,41) before any
   session; boundary (a) if it cannot.
2. **Reverse edge L1_2 -> L1_3.** Same trigger family just bound
   twice (C654/C655); direction symmetry alone is sample
   variation now. Rejected.
3. **Another-area / third feet edge.** Transfer of the feet rule
   to a third LoadArea edge; two bounds with opposite geometries
   already carry the operationalization. No new consumer action.
   Rejected while a named, reachable, distinct mode (global map)
   waits.
4. **L1_2_10 detour resample (C653 boundary (a)).** All targets
   south-exterior void, camera pan maxed at y=255 still void,
   interior scan empty from both starts; no new method evidence
   since. Unchanged.
5. **Priest save after trade-purchase dialogue close.** Real
   boundary (board priority 1), but the placed_checkpoint profile
   extension was rejected on schema-sprawl grounds at C653–C655
   planning and no new evidence changes it. Unchanged, deferred.
6. **Another spell/rest sample.** Sample variation of bound
   models against the same consumers; rejected unchanged.

## Limits carried forward

- Pixel-level firing predicate not separated: anchor-in-strict-mask
  vs footprint overlap vs movement-tick check. The trace separates
  cell membership (no fire at stationary (2081,3594), a mask cell
  with no active pixel at the anchor), destination arrival (no
  fire at the representative destination; fire 71 px short of the
  centre destination) and cursor-only (no fire on hover or on
  click-destination arrival from the stand). Port rule goals a
  native-free active mask cell — the player-visible equivalent.
- One evidence session, one edge. Leg-1 sampler gaps during the
  journal/camera episode disclosed; sampler3 continuous only from
  the final leg. First launch pid 8408 wrong load discarded before
  any drive, retained on disk, not evidence.
- RED-before-fix log not retained (GREEN retained, parent reruns);
  control-test counts rest on executor logs as recorded.
- Transfer beyond T23 unproven by design and not generalized in
  code: branch edge-flagged to l25_2/`tg_exit_L25_1.scr`/L25_1/
  asset23 with approach fallback. The reverse L25_1→L25_2 edge and
  all other edges keep prior behavior until bound.
- All other parked boundaries carry unchanged: POISON_DMG factor
  branch PARKED per C648; sheet-effect mechanism gate parked after
  C646; 0x20 status-record branch PARKED per C630; Training
  cross-record stage unobservable per C629; tick tail parked after
  C631; capacity branch PARKED per C627; product-level clock-gated
  template rows PARKED per C633; dark_boiling_blood reopening only
  on an independently verified learned source per C650. G2 remains
  PARTIAL (other edges/modes, integrated fresh start to ending,
  occupancy open); G4 remains PARTIAL.

## Reviewer verification

Read AGENTS.md, the bridge workflow ranges, STATE header through
its sole NEXT (Iteration 2970, C655 early-review NEXT), LOOP,
GLOBAL_PLAN top and G2 ledger row, active r1 plan/reports (archived
verbatim before reset, cmp-verified: plan 41c8588d…, reports
91c83e09…), evidence JSON (all sha256 entries re-verified), census/
preregistration/analysis JSON, `census.py`/`preregister.py`/
`step10.py`/`drive2.py`/`drive3.py`/`analyze.py`, and the raw traces
(`launch.log`, `gate.jsonl` pid8408, `hit1.jsonl`, `drive.jsonl`,
`drive3.jsonl`, `pos.jsonl`/`pos2.jsonl`/`pos3.jsonl` 734 rows,
`curhovsnap`/`curclicksnap`/`curcentresnap`/`arrivedsnap`,
`closebad.jsonl`, reset artifact, `test-exit_goal.log`) re-derived
into the timeline above; consumers `placed_terminal.walk_exit_plan`
(l25 feet branch, fallback, arrival gate), `travel.
native_trigger_domain`/`entry_point`/`GlobalMapExit`, and
`tests/test_exit_goal.py` read at the implicated ranges. Reviewer
pixel checks against the packaged domain (read-only): (2081,3594)
not active, (2082,3599) active, cell (173,399) 32 active pixels,
old endpoint cell (162,399) 0 active pixels; entry_point
re-resolutions (39,41,dir5) and (173,389,dir0). No tests were run
(parent runs checks after owners finish); no product, evidence,
STATE or workflow-status file was edited.
