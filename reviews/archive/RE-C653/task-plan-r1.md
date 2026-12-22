<!-- re-plan {"cycle_id":"RE-C653","revision":1,"status":"active","type":"product integration: bind native-comparison ground walking on a second area (L1_2_10 same-area walk, no exit/door transition) against the port ground_routes consumer, census-first with snapshot position reader positive control, staged acceptance or a named bound park","global_milestone":"G2","baseline_iteration":2967,"review_baseline":2967,"N":6,"latest_review":"reviews/review-RE-C652.md"} -->
# RE-C653/G2 r1 - Нативная ходьба по земле во второй зоне: одна команда клика в L1_2_10 против заранее записанного маршрута порта

[Review C652](reviews/review-RE-C652.md) · [C652 closure](reviews/archive/RE-C652/closure.json) · [C652 r1 final plan](reviews/archive/RE-C652/task-plan-r1.md) · [C652 reports](reviews/archive/RE-C652/iteration-reports.md) · [2967 rest bind](evidence/rl5-c652-rest2967-20261222.json) · [Ground routes](replay/ground_routes.py) · [Ground movement tests](tests/test_ground_movement.py) · [Hero anchor reader](runs/regen-watch/hero_anchor.py)

**RE-C652 closed COMPLETED at revision 1 (one counted start 2967; five interval
starts and nine ceiling starts surrendered at the early acceptance review): the
bundled census recomputed the Dec-12 traces pre-load (idle ~306 spacings; rest
rate60 10 uniform ~360 positive control) and pre-registered preserved-credit vs
rest-quantized vs clock-only vs flag rivals from the bound slot4 sheet (con 7,
skill20 2, edi 306) before any load; load1 idle window +12 over 3600 game-seconds
(pending0 ~230 inferred, counts robust), load2 same state native 1h rest exactly
+10 with uniform ~360 spacings — R1/R3/R4 excluded for this state; staged
KotarTerminalSession._rest pin prints +10, PORT_ONLY label removed from the rest
print only. RE-C653 compares distinct deliverables (C652 review) and rejects
another rest duration/edi through the same consumer (sample variation of a
just-bound model), a direct pending read (counts already pending-invariant, no
verdict could change), terminal idle wiring (no idle trigger exists in that
consumer — wiring would invent it), live tick continuation of the C651 cast
(same outcome, rejected as successor shape there), the global-map transfer
(unobserved destination selection, prior 1800 s timeout), and the priest save
after trade-purchase dialogue close (real boundary, but the profile extension
sprawls across placed_checkpoint schemas while the journey-walk profile already
saves at the priest pre-dialogue); it takes the distinct player action of
walking on the ground in a second area. Carried parked boundaries unchanged:
POISON_DMG factor branch PARKED per C648 (no return in any outcome); sheet-effect
mechanism gate parked per C646; 0x20 status-record branch PARKED per C630;
Training cross-record stage unobservable per C629; tick tail parked after C631;
trigger_11 PARKED per C628 (excluded from this target; reopening only on a
reader proven for another consumer); capacity branch PARKED per C627, not mixed
in; product-level clock-gated template rows PARKED per C633; dark_boiling_blood
reopening only on an independently verified learned source per C650. G2 remains
PARTIAL; G4 remains PARTIAL (connected progression and ending open).

## Outcome

Make one native ground walk bound end-to-end in a second area: exactly one
commanded same-area walk in L1_2_10 (the guardhouse area proven loadable in
2967), with the hero position trace read from snapshots during the walk, the
port route prediction pre-registered from `ground_routes.plan` before any
click, and the staged pin landed through the plan's actual consumer — or prove
the named boundary and park. One coherent outcome; census bundled in the first
start before any walk; no prep-only starts (each start bundles census/
pre-registration, the measurement or retained join, and consumer acceptance,
or the bound park); no invented click mapping (the screen point is derived from
the live snapshot camera/viewport at click time and recorded); no exit, door or
area transition in this outcome (same-area ground walk only — a bounded subset
of the G2 "native-comparison walking on other edges" boundary).

- **Candidate walk criteria (fixed before the first start).** One reachable
  ground target cell in L1_2_10, chosen from the port occupancy/route data,
  such that `ground_routes.plan(start_cell, target_cell)` returns a route whose
  endpoint differs from the start cell and which contains at least one detour
  cell (the route must not be a trivial straight line, so path agreement is
  discriminating). The target must not cross an exit/door, must not trigger
  combat or an NPC approach (path stays clear of the Ilon/Zemfira staged
  figures' trigger radius as far as retained evidence bounds it), and must be
  reachable without camera travel beyond what the live snapshot viewport can
  address at click time. Primary route: fresh slot4 load on the standard owned
  launcher (the 2967 route: same launcher, same area, hero in exploration mode
  with the actor LIFE/clock sampler joins already proven). Named pivot: a
  different target cell in the same area (same consumer, no new cycle).
  Excluded: trigger_11 or any exit edge (C628 park), combat-scene movement,
  multi-click marches invented at the keyboard, and any walk whose screen
  point cannot be derived from the live snapshot camera/viewport.
- **Census leg (first start, before any walk).** Join: the snapshot position
  reader (`runs/regen-watch/hero_anchor.py`: proxy key -> Client snapshot
  entity pos/grid join) against its retained positive control — the slot6
  L25_2 native position trace ([3714,2470] -> [2897,2318],
  runs/20261211T060816.717256Z-input-7032d818/outcome.md) must be re-found in
  the retained joins before any emptiness claim; the L1_2_10 occupancy/route
  data through `ground_routes` (native twin adapter) for start/target choice;
  the 2967 load evidence (area L1_2_10, hero exploration mode, sampler joins);
  and both consumers (`ground_routes.plan` and the placed-walk step consumer in
  `placed_session`/`scenario_demo` movement). Record what the retained walks do
  not discriminate: the slot6 trace was an aborted transition attempt bound by
  a counter, not a commanded same-area walk joined against a frozen plan.
- **Pre-registration (before any click).** From the census-chosen start/target
  cells: the frozen `plan(start, target)` cell list, endpoint cell and step
  count; the arrival tolerance (endpoint cell equal, or within the snapshot
  grid quantization the positive control exhibits — stated numerically in the
  evidence); and the rival readings: (P1) native path follows the planned
  cells to the planned endpoint (port plan exact for this edge); (P2) native
  endpoint matches but traversed cells diverge (adapter/occupancy site
  implicated — the named fix site then); (P3) native walk stops short or
  detours outside the plan (delivery or occupancy divergence — discriminate by
  whether the hero moved at all and where it stopped vs the target cell).
  A walk is discriminating only if P1/P2/P3 predictions differ observably for
  the chosen cells (detour cell on the planned route; endpoint distinct).
- **Native measurement leg (same or later start, only if the census leaves the
  comparison open — expected).** Standard owned launcher route under standing
  authorization (verified-window gates; no global unlock keys, no
  security-policy change, no elevation). Load slot4 into L1_2_10; verify hero
  entity (proxy key), start pos/grid, area and viewport from an initial
  snapshot adjacent before any click. Arm position sampling (snapshot entity
  pos/grid for the hero key at >=1 Hz) before the click; derive the screen
  point for the target cell from that snapshot's camera/viewport (recorded);
  one settled ground click; sample until arrival (stable pos at the endpoint
  cell) or a bounded timeout recorded in the evidence; no other input. Screen
  frames at load/click/arrival for visual confirmation. WM_CLOSE; verified
  reset; baseline hashes match. One commanded walk is one sample of one edge —
  stated in the evidence.
- **Consumer acceptance leg (same bundled start as the binding).** Join
  stage-by-stage (start cell -> click point derivation -> traversed cells ->
  endpoint cell -> settle) against the native observables, then land the staged
  pin through the plan consumer: `ground_routes.plan(start, target)` asserted
  equal to the frozen bound route in the ground-movement tests (placed-walk
  step consumer unchanged unless the implicated site is there), or the
  implicated site in `ground_routes`/adapter fixed on a bound divergence.
  RED before any consumer fix through the intended consumer; GREEN after, with
  the ground-movement tests, placed/journey walk tests, kotar checkpoint tests
  and non-change controls intact: priest-route walk (both sizes), exit-select,
  C652 rest pin, C651 fireguard pin, C650 spellbook lists. If the port already
  reproduces the bound route, the staged pin itself is the acceptance (C631
  shape) — a quiet comparison with no product change.
- **Decision rule (fixed before the first start).** COMPLETED iff one native
  same-area walk in L1_2_10 is bound by a snapshot position trace (start cell,
  traversed cells and endpoint cell observed) against the pre-registered plan
  prediction (match, or a divergence corrected at the implicated site) **and**
  the staged ground_routes consumer pin passes against the bound route with
  controls intact (a refuted pre-registered rival corrected to the bound
  observables still completes; re-pinning the plan to fit does not). PARTIAL
  otherwise, with exactly one named boundary: (a) click delivery cannot move
  the hero to the target after the named branches (second target cell, camera
  re-click) — missing observable = a native position trace of a commanded walk
  in L1_2_10; (b) the snapshot reader finds no hero entity pos/grid (missing
  observable = hero grid position during a walk, after the reader positive
  control); (c) the native path/endpoint contradicts the plan and no implicated
  site is isolated by the census — missing observable = a second native walk or
  an adapter trace naming the site.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read STATE mode,
  STOP, owner and workflow status; executing session must equal `session_id`
  in `runs/opencode-control/owner.json`. On mismatch: no begin, no launch, no
  start consumed. Runtime scope derives afresh from AGENTS.md and live STATE;
  no inherited launch cap, offline limit, or never-foreground precondition is
  carried.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2968 (bundled): census of the snapshot reader joins with the slot6
   positive control; choose start/target cells in L1_2_10 through
   `ground_routes`; pre-register the frozen plan cells/endpoint/tolerance
   before any click; if a retained walk already discriminates, join
   stage-by-stage and land the staged consumer acceptance in the same start;
   else run the clean measurement leg (one settled ground click, position
   trace to arrival), join, and land acceptance; WM_CLOSE, verified reset.
3. Contingency starts within N=6 only for the named branches: a second target
   cell in the same area when click delivery fails structurally on the first
   (camera/viewport mapping), or a camera re-click when the first click lands
   but the hero does not move. Each contingency is a different sample or
   method for the same consumer.
4. Review due after 2973 (N=6 exhausted) or earlier on acceptance, on a bound
   park, or on material invalidation (delivery failure on both target cells
   without a remaining named branch). Unused ceiling starts are surrendered at
   the close. N=6 is the workflow default for a new ordinary interval; the
   census + walk + contingency branches above are the bounded reason it is not
   shortened (expected consumption 1–2 starts).

## Boundaries

- Same-area ground walk only: no exit/door/area transition, no trigger_11 edge
  (C628 park), no combat/cast/rest work mixed in (C652/C651 items are
  non-change controls only). No invented screen mapping: the click point is
  derived from the live snapshot camera/viewport and recorded. No second hero
  or area as the measured sample.
- Evidence labels stay honest: a single commanded walk is PROVEN_RUNTIME for
  the sampled edge/story only; the slot6 retained trace is a reader positive
  control, not a walk-vs-plan join; port derivations (adapter cells, detour
  route) are labelled as model until the bound walk discriminates them.
