<!-- re-plan {"cycle_id":"RE-C656","revision":1,"status":"active","type":"investigation+conditional fix: bind the global-map transfer from L25_1 through tg_exit_GM.scr (RS_GlobalMap, no packaged destination) now that L25_1 is natively reachable on foot (C655) - census-first GM domain/destination-candidate/route naming, pre-registered mode-entry vs direct-LoadArea vs cursor-only rivals, own slot6 reader gate + T23 arrival control re-proven in-cycle, continuous sampling through GM activation, at most two native sessions, port worldmap/travel consumer corrected only on a bound divergence and edge-flagged","global_milestone":"G2","baseline_iteration":2970,"review_baseline":2970,"N":6,"latest_review":"reviews/review-RE-C655.md"} -->
# RE-C656/G2 r1 - Глобальная карта из L25_1 через tg_exit_GM: что делает вход в маску GM-триггера

[Review C655](reviews/review-RE-C655.md) · [C655 closure](reviews/archive/RE-C655/closure.json) · [C655 r1 final plan](reviews/archive/RE-C655/task-plan-r1.md) · [C655 reports](reviews/archive/RE-C655/iteration-reports.md) · [2970 T23 evidence](evidence/rl5-c655-t23-2970-20261222.json) · [Доска RE](docs/RE_TASKS.md) · [Travel](replay/travel.py) · [Placed terminal](replay/placed_terminal.py)

**RE-C655 closed COMPLETED at revision 1 (one counted start 2970; five
interval starts and nine ceiling starts surrendered at the early acceptance
review): census reproduced the T23 geometry exactly and froze the packaged
entry L25_1_e_L25_2 (39,41) pre-load; one evidence session (pid10388; a
first launch pid8408 loaded a wrong residual save, was closed before any
drive and is retained on disk as a disclosed discard) passed the reader
gate with retained hit-test at the slot6 load, recovered a journal-panel/
camera pan-lock episode same-session by a recorded denser-path method
change, and with sampler3 continuous (734 rows, 0.25 s) traced: stand
(172,395) -> cursor hover at the representative point no fire -> click on
that active point walked the hero to (2081,3594), stationary, no fire
(reviewer-verified not an active pixel) -> centre-ward walk transitioned
after the active pixel (2082,3599), 71 px short of the destination,
arriving at (39,41) == packaged entry. Rival feet-entry discriminated at
pixel level against cell-membership, destination-arrival and cursor-only;
the internal predicate beyond active-pixel entry on foot is the carried
limit. The port ordinary exit walk was fixed edge-flagged to
l25_2/tg_exit_L25_1.scr/L25_1/asset23 goaling native-free active mask
cells with approach fallback (pre-fix endpoint cell (162,399) has zero
active pixels); exit-select unchanged. This cycle takes the board's
deferred global-map item: in L25_1, `tg_exit_GM.scr` calls
`RS_GlobalMap()` with no destination argument — the packaged graph gives
`GlobalMapExit` no target, the static map view does not prove selection
or transfer between levels, and the prior slot6 -> L1_2_10 route attempt
timed out at 1800 s never reaching L25_1. C655 removes that blocker:
L25_1 is now natively reachable on foot in one session, so what walking
into the GM mask does — global-map mode entry in place, direct LoadArea
to a destination entry, or cursor-only activation — is a feasible
discriminating observation, compared in the C655 review against the
reverse L1_2 edge (same trigger family just bound twice), a third feet
edge (transfer sample, no new consumer action), the L1_2_10 detour
resample (C653 boundary (a), unchanged), the priest trade-purchase save
(schema sprawl, no new evidence) and further rest/cast samples (sample
variation). Carried parked boundaries unchanged: POISON_DMG factor branch
PARKED per C648; sheet-effect mechanism gate parked after C646; 0x20
status-record branch PARKED per C630; Training cross-record stage
unobservable per C629; tick tail parked after C631; capacity branch
PARKED per C627; product-level clock-gated template rows PARKED per C633;
dark_boiling_blood reopening only on an independently verified learned
source per C650. G2 remains PARTIAL; G4 remains PARTIAL.**

## Outcome

Bind what the ordinary pedestrian entry into L25_1's global-map trigger
(`tg_exit_GM.scr`, `RS_GlobalMap()`) does natively — global-map mode
entry, direct LoadArea transfer, or cursor-only activation —
discriminated by traced positions with the sampler running continuously
through activation, and make the port's corresponding consumer (the
world-map hook currently restricted to l10_1/trigger_3, and the travel
graph's target-less `GlobalMapExit`) use the bound rule at its implicated
site with the slot6 -> L25_1 -> GM consumer route green; or prove the
named boundary and park the GM entry from L25_1 with exit-select and the
l10_1 hook unchanged. One coherent outcome: census and pre-registration
bundled in the first start before any native drive toward the GM trigger;
no prep-only starts (each start bundles census/pre-registration, the
measurement or retained join, and consumer acceptance, or the bound
park); at most two native sessions in this cycle (one discriminating
session plus one delivery-failure retry with a materially changed
method, never a third without new method evidence); no radius expansion,
no imported occupancy samples, no assumption that the l10_1 hook's
behavior transfers to this GM copy — `RS_GlobalMap()`'s effect here is
this cycle's own measurement.

Retained points the census must reproduce or refute: every packaged
`tg_exit_GM.scr` copy is byte-identical and calls `RS_GlobalMap()` with
no destination argument (`replay/travel.py` `GlobalMapExit` carries no
target); the port's world-map entry (`placed_terminal.worldmap-go` path)
is hard-restricted to level l10_1 and packaged trigger_3, so from L25_1
the port currently has no ordinary GM consumer at all. In C655 the hero
arrived in L25_1 at grid (39,41) key3 on foot and stayed there; L25_1's
GM mask, its asset index, and any foot-reachable route from (39,41) are
NOT yet bound — the census names or refutes them before load. Whether
global-map mode, once entered, offers a destination selection observable
from the snapshot reader (entity/camera/key continuity, a map marker, a
clickable destination) is likewise census-named or explicitly unnamed
before load; the prior 1800 s timeout reached neither L25_1 nor any map
selection.

- **Census leg (first start, before any drive toward the GM trigger).**
  (i) Reproduce the L25_1 GM geometry through the actual consumers
  (`travel.native_trigger_domain` for `tg_exit_GM.scr` in l25_1 — asset
  index, stored origin, rectangle, active pixels/bbox, representative;
  `load_exits` GlobalMapExit record for l25_1; `scene_render.Player.
  blocked` footprint; void and native BFS from the L25_1 arrival entry
  cell (39,41) (pos (474,373) cell centre) to the mask: nearest reachable
  position/distance, active points passing the footprint, mask-cell
  positions). Record agreements/differences numerically.
  (ii) Name the candidate observables before load: every packaged
  destination entry a direct LoadArea could plausibly target from this
  script (points_entrance records for levels the global map connects,
  resolved through `travel.entry_point` where a record exists), frozen
  as the LoadArea control set; and the mode-entry control (hero key
  persists, entities/camera change to the map view, no level-entry grid)
  with its snapshot signature stated before load. If the packaged
  resources name no destination candidate and no in-situ mode signature
  can be stated, that is boundary (a) below — recorded, not guessed.
  (iii) Bind the route: slot6 load cell (309,274) from the C655 census
  (re-derived from the save this cycle, not assumed), the proven T23
  waypoint route to the L25_1 arrival (39,41) re-derived from retained
  2970 artifacts (`runs/re-2970/path2.json`, census waypoints) as the
  intermediate checkpoint, then a concrete GM-ward route from (39,41)
  where every click point is screen-derivable from the live snapshot
  camera/viewport with exact integer `cell_px` at attainable cameras
  (minimap-pan branch named where a target is off-client; void/HUD
  pixels checked on retained frames/derivation before any session).
  (iv) Join both consumers: the world-map hook
  (`placed_terminal` l10_1/asset3 restriction) whose site a bound
  mode-entry divergence would implicate, and the travel graph
  (`GlobalMapExit`, exit-select as non-change control unchanged in
  every branch). Name the exact covering tests for the implicated
  consumer(s).
  (v) Reader controls: this cycle's own in-situ gate at the slot6 load
  with retained hit-test (C655 leg, now required every cycle), plus the
  T23 arrival control (39,41) as this cycle's intermediate checkpoint —
  the GM leg starts only from a reproduced arrival, never from an
  assumed transfer of the C655 session.
- **Pre-registration (before any drive toward the GM trigger).** Rivals
  for THIS GM mask, each predicting the furthest traced native actor
  position and the activation outcome: (a) **feet mode-entry** — the
  actor on foot enters the GM mask domain and global-map mode opens in
  place (key persists, snapshot signature changes, no LoadArea); a port
  rule that refuses the GM entry outside l10_1 is then wrong at its
  site. (b) **feet direct-LoadArea** — on-foot mask entry LoadAreas to
  one frozen destination entry (arrival grid/key == that entry). (c)
  **cursor-only / sprite-stop** — the actor stops at the census nearest
  reachable stand and mode/transfer fires only by cursor activation on
  a mask point from there (hover/click attempts from the stand
  discriminating, priced as in C654/C655: cursor click whose
  destination is an active point, hero arrival there, and no fire while
  stationary, refutes cursor-only; fire mid-walk short of the
  destination refutes destination-arrival). Rivals must differ
  observably by far more than the C653 arrival quantization (tolerance
  stated numerically before the session: Chebyshev 1 cell for furthest
  position unless the census binds tighter). Destination selection
  inside an opened map mode: attempted in the same session ONLY if the
  census named a concrete selection observable and a live-derivable
  selection point before load; its outcome (transfer to a frozen entry,
  or none) is recorded either way, and an unobserved selection is a
  carried limit on transfer destination, not on the mode-entry binding
  priced here. Sampling >=1 Hz snapshot pos/grid/key CONTINUES through
  the T23 arrival, the GM walk, the activation attempts and any
  mode/LoadArea transition (sampler must not terminate at a stand); the
  last pre-activation snap and any empty mid-load snap are recorded.
- **Native measurement leg (same bundled start if census gates pass).**
  Standard owned launcher route under standing authorization (verified-
  window gates; no global unlock keys, no security-policy change, no
  elevation); disposable work runtime only, slot6 staged only there and
  under `runs/<id>/`. Gates in order: reader in situ at the slot6 load
  (pos/grid within census tolerance, `cell_px` exact, retained hit-test
  == hero pointer) — fail = boundary (b), no drive. Then the T23 leg by
  settled ground clicks along the re-derived waypoints (checkpoint:
  arrival (39,41) key/camera discontinuity; fail = boundary (b) —
  C655's route is a hypothesis to re-prove, never an assumption). Then
  the GM leg along census-named waypoints, each screen point derived
  from the live snapshot and recorded, continuous sampling until
  mode/LoadArea activation, furthest position, a bounded timeout
  recorded in evidence, or a named branch fires. Cursor hover/click
  activation attempts on mask active points from the nearest reached
  stand, before the feet command into the mask. Screen frames at load/
  T23 arrival/GM stand/activation/result for visual confirmation.
  WM_CLOSE; verified reset with the captured-stdout reset artifact
  retained as a timestamped run artifact (any discarded capture
  disclosed; the claim must not rest on an asserted flag alone).
  Wrong-load launches before any drive are closed, retained and
  disclosed as in C655, never counted as evidence.
- **Consumer acceptance leg (same bundled start as the binding).** Join
  furthest-position and activation observables stage-by-stage against
  the pre-registered rival predictions, then land the staged acceptance
  through the implicated consumer: on (a), the world-map hook corrected
  at its l10_1-only site edge-flagged to l25_1/`tg_exit_GM.scr`/the
  census-bound asset (mode entry in place, selection behavior only as
  observed); on (b), the travel graph / ordinary exit walk corrected
  at the implicated site edge-flagged to this GM edge; on (c), the
  bound-domain pin if the port already matches natively; exit-select
  and the l10_1 hook behavior unchanged in every branch. RED before
  any fix through the intended consumer (retained log); GREEN after
  with `test_exit_goal`, `test_exit_point`, the world-map tests the
  census names, ground-movement and journey-walk controls intact.
  Re-pinning a radius to fit does not count.
- **Decision rule (fixed before the first start).** COMPLETED iff the
  census reproduces or explicitly refutes the retained GM geometry and
  names an addressable route from (39,41) plus frozen candidate
  observables, this cycle's own reader gate passes with retained
  hit-test and the T23 arrival control reproduces, one rival above is
  discriminated by the continuously traced furthest position +
  activation outcome (player-visible pricing above), AND the implicated
  port consumer is reproduced under the bound rule with controls
  intact. PARTIAL otherwise, with exactly one named boundary: (a)
  census cannot name a screen-addressable GM route or a bound candidate
  observable — missing observable = addressable (39,41)->GM route /
  destination-or-mode signature (no native session spent beyond the
  census start); (b) reader gate or T23 arrival control fails after
  the positive controls — missing observable = hero grid/hit at slot6
  load or the (39,41) arrival; (c) delivery failure on both sessions
  (route not driven or activation unreadable, one retry spent) —
  missing observable = the GM-ward position trace / activation read;
  (d) rivals stay tied at player-visible level, or map mode opens but
  no selection observable exists and the port consumer cannot be
  corrected beyond mode entry — missing observable = a second
  discriminator / the selection observable (named in the evidence).
  On (c) or (d) the GM entry from L25_1 is re-parked and the next
  successor picks a different gap.
- **Pre-begin gate (consumes no start).** Before `begin`, re-read STATE
  mode, STOP, owner and workflow status; executing session must equal
  `session_id` in `runs/opencode-control/owner.json`. On mismatch: no
  begin, no launch, no start consumed. Runtime scope derives afresh
  from AGENTS.md and live STATE; no inherited launch cap, offline
  limit, or never-foreground precondition is carried.

## Work

1. Pre-begin gate (above) before the first start.
2. Start 2971 (bundled): offline census (GM geometry reproduction/
   refutation, candidate observables, slot6 -> T23 -> GM route,
   consumer joins), rival pre-registration, reader gate and T23 arrival
   control and — only if the census gates pass — the discriminating
   native session with continuous sampling through GM activation;
   join and staged consumer acceptance; WM_CLOSE, verified reset
   (retained captured artifact).
3. Contingency within N=6 only for the named branches: (i) the single
   delivery-failure retry session (a materially changed delivery
   method, recorded — e.g. camera re-derivation per waypoint — never a
   blind replay); (ii) consumer acceptance of a landed fix. No third
   native session on this edge, no radius expansion.
4. Review due after 2976 (N=6 exhausted) or earlier on acceptance, on a
   bound park, or on material invalidation. Unused ceiling starts are
   surrendered at the close. N=6 is the workflow default for a new
   ordinary interval; census/session/retry/acceptance branches above
   are the bounded reason it is not shortened (expected consumption
   1–3).

## Boundaries

- GM entry from L25_1 only: exit-select unchanged (non-change
  control); the l10_1 world-map hook keeps its current behavior;
  no active-anchor connection beyond the bound rule, no widened
  activation radius, no runtime mask adoption, no imported samples.
  The l10_1 hook's mode-entry behavior transfers to this GM copy
  only if this cycle's own rivals bind it here.
- The L1_2_10 detour (C653 boundary (a)) and the reverse L1_2 edge
  are not reopened here; a destination selection inside map mode is
  attempted only under the census-named observable above. Evidence
  labels stay honest: retained offline geometry is decisive only
  where reproduced; the C655 T23 route and reader proofs transfer
  only through this cycle's own gates.
