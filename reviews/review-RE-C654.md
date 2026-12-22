# RE-C654 r1 early acceptance review — close COMPLETED with narrowed bound claim

Verdict, stated once: ACCEPT 2969 as executed and recorded; close RE-C654
COMPLETED at revision 1 with one counted start (2969), five interval starts
and nine ceiling starts surrendered at the early acceptance review. The r1
decision rule is met at the player-visible level it planned: the census
reproduced the C628 geometry and named an addressable route, the reader
gate passed in situ at the fresh entrance (exact pos/grid; see the hit-test
limit below), rival (b) sprite-frame-stop-plus-cursor-from-stand was refuted
twice, and the ordinary (non-exit-select) exit walk now goals a mask-interior
cell in the port under the edge-flagged rule with the fresh-start route
green. The bound claim is narrower than the executor's shorthand: what is
proven is that a ground-walk command to a mask-centre destination caused
on-foot traversal well past the port's nearest-reachable stand and a
transition to the exact packaged L1_2 entry, while cursor click/hover at
the mask representative point from the stand did not fire. The exact firing
cell and the internal predicate (anchor-in-strict-mask vs destination
arrival vs proximity on approach) were not traced and are not claimed.
Successor RE-C655/G2 takes the deferred L25_2 -> L25_1 T23 pedestrian edge,
testing transfer of the feet rule on a distinct edge with the sampler kept
running through activation. Operator instruction for this dispatch chain:
apply the transition, run the closed-cycle reporter, then STOP before any
successor start.

## What 2969 actually established (independently re-checked)

- Census before load (`runs/re-2969/census.py` → `census.json`, reviewer
  re-hashed 6b42029f…): trigger_11 domain reproduced exactly via
  `travel.native_trigger_domain` (asset 11, stored origin (-1,2933),
  rectangle 72x97, 4565 active pixels, bbox [0,2935,69,3027],
  representative (28,2935)); 8-dir BFS under void-mask `Player.blocked`
  from the fresh entrance (3354,643): 2652 reachable, 0 inside the mask
  frame or its 480 px neighbourhood, nearest (2670,1195) at 3145.0 px,
  57 BFS steps, 0 active points pass the footprint, 34 lattice-12 active
  points all blocked (the C628 34-vs-33 caveat recorded in
  `runs/re-2852/geometry.py` is carried in the evidence). All sha256
  entries in `evidence/rl5-c654-trigger11-2969-20261222.json`
  (f6c7fb5f…) re-verify against the retained files, including
  `replay/placed_terminal.py` (4783eb94…) and `tests/test_exit_goal.py`
  (8897028f…).
- Pre-registration (`preregistration.json`, re-hashed 232ee807…, census
  sha bound inside) froze rivals (a) feet entry, (b) sprite-stop at
  ~(2670,1195) with transition only by cursor activation from there,
  (c) cursor-only/no activation from stands, with Chebyshev-1-cell
  furthest tolerance, 2-cell endpoint tolerance (rivals separated by
  ~3145 px), the reader gate, and the LoadArea arrival control before
  any load.
- Reader gate at the fresh entrance (one session pid 5212, `gate.jsonl`
  re-read): hero key22 pos exactly [3354,643], grid exactly [279,71]
  (the cell centre: 279*12+6=3354, 71*9+4=643), camera [2842,259].
  `cell_px` 12x9 exact is derivable from the gate snapshot's own entity
  pairs (e.g. hero->entity2 Δpos (60,-27) over Δgrid (5,-3)). Limit:
  the preregistered hit-test leg (derived anchor == hero pointer) has no
  retained hit file in `runs/re-2969/` — the reviewer searched; only
  `gate.jsonl`/`drive.jsonl` hit the word. The reader proof therefore
  rests on exact pos/grid, the entity lattice, and the successful
  live-derived drive that followed (waypoint clicks derived from the
  live hero pos moved the hero as predicted to the stand). That is
  functionally stronger than a single hit-test, but the hit leg itself
  is recorded as not retained, and the successor plan requires a
  retained hit file.
- Waypoint drive (`drive.jsonl` re-derived row by row): settled clicks
  derived live from snapshot camera/viewport reached hero (2669,1193),
  within 2 px of the port prediction (2670,1195) — inside the
  preregistered 2-cell endpoint tolerance. One NW leg timed out at
  (3232,679) for 30 s with the hero stationary, then recovered on the
  next waypoint; recorded in the trace, not hidden. Minimap pans
  attained camera [0,2412] (west end rendered, `westend.png`/
  `maskview.png` reviewer-hashed via the evidence).
- Cursor attempts from the stand (`drive.jsonl` mask_click at screen
  (28,523) for world (28,2935), pixel (56,56,32) non-void; `hov1.jsonl`
  6 s hover at the same point; `snaphov.jsonl` after them): hero
  stationary at (2669,1193) grid (222,132) throughout — no transition.
  This refutes rival (b)'s cursor-activation-from-stand leg in this
  session, at the representative point.
- Firing sequence (the hard risk): `act1.jsonl` settled click at screen
  (35,568) = world (35,2980), the mask centre under camera [0,2412];
  `act2.jsonl` a further settled click at (28,523); `finalact.jsonl`
  ~14 s after act1 shows the hero still in L1_3 (key22) on foot at
  (1466,1844) grid (122,204); `chase1.jsonl` ~19 s later is an
  empty-entity mid-load snap; `chase2.jsonl` shows arrival (below).
  So the transition did not fire instantaneously on a click whose
  destination was inside the mask: the hero was traced 1203 px west
  and 651 px south of the stand, on foot, in the old area, well after
  the clicks. What remains inseparable in this trace is the internal
  predicate — feet anchor entering the strict mask, arrival at the
  clicked destination cell, or proximity/hover on approach (the static
  script contract in `evidence/native-l1-3-exit-trigger-contract-20260915.json`
  records OnHover LoadArea / OnClick empty, a mouse-point semantics the
  port's `native_trigger_domain` docstring also carries). The preregistered
  rival (a) prediction "furthest x<72 traced" was therefore NOT confirmed
  at its stated tolerance: the sampler (`pos.jsonl`, 241 rows) terminated
  at the stand, and the west walk is bracketed only by the single
  `finalact` snap and the mid-load empty snap. Discrimination is at the
  ~1370 px-past-stand level against rivals separated by 3145 px, not at
  Chebyshev-1-cell level for the firing cell. The verdict is scoped
  accordingly; the evidence's own limits paragraph states the same.
- Arrival control (risk 2, independently verified): `chase2.jsonl`
  through `chase6.jsonl` (five snaps ~14 s apart) hero key76 pos
  [3714,463] grid [309,51] stable, camera [3008,79] — an area/key/camera
  discontinuity from key22/[0,2412]. Pos is the exact centre of cell
  (309,51). The port entry is not a hardcoded literal in the analysis
  (reviewer note: `analyze.py` writes `[309,51]` literals into its
  output, which were not relied on): `travel.entry_point` resolves the
  packaged `points_entrance` record, `tests/test_exit_goal.py` asserts
  the handoff text `L1_2 entry=L1_2_e_L1_3 x=309 y=51` and
  `entry_point['name'] == 'L1_2_e_L1_3'` through the ordinary exit-go
  consumer, and the packaged record (309,51,dir3) is independently
  recorded since iteration 845. Arrival grid == port entry stands.
- Port fix (risk 3): `placed_terminal.walk_exit_plan` gains an
  `l13_l12_feet_edge` branch gated on level l1_3 + `tg_exit_L1_2.scr` +
  target L1_2, further checked against packaged asset 11; it goals
  native-admission-free mask-interior cells (`feet_entry_cells`, ranked
  to the stored goal) via `_walk_plan_candidates`, and falls back to the
  prior PORT approach ring when no entry cell or route exists.
  `feet_entry_cells` is also published as `approach_cells`, which is
  what the existing arrival gate (`cell in approach_cells`) consumes —
  the wiring is real, not a test-only flag. Generality assessment: the
  edge flag is the narrowest scope the evidence justifies, and goaling
  *any* free mask cell is the honest operationalization — narrowing to
  the commanded centre (35,2980) would pin an executor-chosen click
  point as if it were a bound native firing cell, which no observation
  supports; the representative-point clicks from the stand failed by
  distance/approach, not by cell choice. What is NOT justified, and not
  claimed by the code, is transfer beyond this edge: no other
  level/script/asset takes this branch, and the fallback preserves prior
  behavior. `test_exit_goal` asserts the endpoint cell is independently
  in the domain's mask cells and in `feet_entry_cells` (two different
  sources, so the assertion can fail — the evidence records it RED
  first at approach cell (4,325), consistent with the pre-fix approach
  ring the reviewer traced in the code; the RED log itself was not
  retained, only the retained GREEN log `test-exit_goal.log` 4 OK).
  Exit-select is untouched (non-change control).
- Refusal test (risk 4): the extended synthetic test patches
  `walker.blocked` to always-True (which genuinely empties the
  feet-entry candidates through the real walker predicate) and
  `_exit_approach_candidates` to empty (mocked; redundant given
  blocked-everywhere, but disclosed in the test comment). It pins the
  refusal branch wiring and frozen-state preservation only. It is not
  evidence of a real corpus refusal leg — the comment records the
  2026-12-16 corpus scan found zero such legs — and is accepted on
  that disclosed basis.
- Reset (risk 5): `close.jsonl` records WM_CLOSE for pid5212;
  `reset-output-20261222T145336Z.json` is a captured-stdout artifact
  (`baseline_hashes_match:true`, `external_writes:false`, reviewer
  re-hashed e3f848bb…) loaded by `analyze.py` from disk (not an asserted
  flag — stronger than the C653 paperwork), and `launch.log` carries the
  identical reset block. Limit: the discarded literal-None first capture
  is disclosed in the evidence text but no such file is retained in
  `runs/re-2969/` for the reviewer to inspect; cleanup rests on the
  retained captured artifact plus the launch-log block, which agree.
  Not load-bearing for the boundary verdict.

## Why COMPLETED, and why this successor

No named PARTIAL boundary fires: census named an addressable route,
reader gate passed (pos/grid exact), delivery succeeded in one session,
and the rivals are not tied at the player-action level the plan priced —
(b) is refuted on both legs (feet passed the stand by ~1370 px; cursor
click/hover from the stand did not fire), leaving (a)'s on-foot
walk-to-mask family as the operative rule the port implements. The
untraced firing cell is a carried limit on mechanism, not a missing
player-visible observable: the consumer acceptance (ordinary exit walk
reaches a mask-interior cell and handoffs to the exact packaged entry,
controls green per executor logs: exit_goal 4, exit_point 3,
ground_movement 65, kotar_checkpoint 50) is the outcome the plan
defined. Extending in-cycle to trace the exact cell would be a second
discriminator for an internal predicate that cannot change the port
rule at this edge; it belongs, if anywhere, to the successor's design
(continuous sampler), not to a re-park.

Successor comparison (distinct deliverable required):

1. **L25_2 -> L25_1 through T23 (chosen, RE-C655/G2).** A deferred board
   item (`docs/RE_TASKS.md`: slot6 reached native [2897,2318] from
   [3714,2470] but trigger bbox [1945,3596]–[2253,3743] and the L25_1
   load were never reached; explicit condition "repeat as a separate
   bounded run with an accelerated route/intermediate checkpoints").
   That condition is now feasible in a way it was not then: the
   in-situ reader and live-derived waypoint/minimap method are proven
   (C653/C654), the retained slot6 partial walk gives a concrete start,
   and the deliverable is a distinct area/edge/site testing whether the
   C654 feet rule transfers — answered by fresh rivals for the T23 mask,
   never assumed. Consumer: ordinary exit walk for `tg_exit_L25_1.scr`.
2. **Another-area ground-walk detour (C653 boundary (a) follow-up).**
   Same ground-walk consumer; census would have to search for an
   addressable area open-endedly, deferring a spine transition. Legitimate
   later; not chosen while a named, bounded travel edge waits.
3. **Reverse edge L1_2 -> L1_3.** A transfer test, but the same trigger
   family and area just bound — the least distinct option. T23 tests
   transfer farther.
4. **Global-map transfer to L1_2_10.** Destination selection still
   unobserved after the prior 1800 s timeout; no feasible discriminating
   observation named. T23 is a LoadArea edge, not the RS_GlobalMap route.
5. **Priest save after trade-purchase dialogue close.** Real boundary
   (board priority 1), but the placed_checkpoint profile extension was
   rejected on schema-sprawl grounds at C653/C654 planning and C654 adds
   no evidence for it. Unchanged, deferred.
6. **Another spell/rest sample.** Sample variation of bound models
   against the same consumers; rejected unchanged.

## Limits carried forward

- One session, one edge, one trigger. Exact firing cell untraced
  (sampler terminated at the stand; west walk bracketed by one on-foot
  snap at (1466,1844), a mid-load empty snap, and the arrival snaps).
  Feet-entry vs destination-arrival vs proximity-on-approach predicate
  not separated; the port rule is goaling a mask-interior cell, the
  player-visible equivalent observed.
- Reader hit-test leg not retained for 2969 (pos/grid exact + lattice +
  live drive carry the proof); RED-before-fix asserted in evidence, RED
  log not retained (GREEN log retained, parent reruns).
- Waypoint leg 1 timeout at (3232,679) recovered on the next waypoint;
  arrival quantization beyond the stand untraced.
- Discarded None reset capture not retained on disk; retained captured
  reset artifact and launch-log reset block agree (baseline true).
- Transfer of the bound rule beyond trigger_11 unproven by design; the
  code branch is edge-flagged to l1_3/`tg_exit_L1_2.scr`/L1_2/asset11
  with approach fallback. L1_2_10 detour remains C653 boundary (a).
- All other parked boundaries carry unchanged: POISON_DMG factor branch
  PARKED per C648; sheet-effect mechanism gate parked after C646; 0x20
  status-record branch PARKED per C630; Training cross-record stage
  unobservable per C629; tick tail parked after C631; capacity branch
  PARKED per C627; product-level clock-gated template rows PARKED per
  C633; dark_boiling_blood reopening only on an independently verified
  learned source per C650. G2 remains PARTIAL (other edges, integrated
  fresh start to ending, occupancy open); G4 remains PARTIAL.

## Reviewer verification

Read AGENTS.md, the bridge workflow ranges, STATE header through its sole
NEXT (Iteration 2969, C654 early-review NEXT), LOOP, GLOBAL_PLAN top,
Current strategy and G2 ledger row, active r1 plan/reports (archived
verbatim before reset, cmp-verified: plan f4f83876…, reports 9ee2cd8f…),
evidence JSON (all sha256 entries re-verified), census/preregistration/
analysis JSON, `census.py`/`preregister.py`/`step9.py`/`drive.py`/
`analyze.py`, and the raw traces (`gate.jsonl`, `drive.jsonl`,
`pos.jsonl` 241 rows, `hov1`/`snaphov`/`act1`/`act2`/`finalact`/
`chase1`/`chase2`-`chase6`, `close.jsonl`, reset artifact, `launch.log`,
`test-exit_goal.log`) re-derived into the timeline above; consumers
`placed_terminal.walk_exit_plan` (feet branch, fallback, arrival gate),
`travel.native_trigger_domain`/`native_trigger_point`/`entry_point`,
and `tests/test_exit_goal.py` read at the implicated ranges. No tests
were run (parent runs checks after owners finish); no product, evidence,
STATE or workflow-status file was edited.
