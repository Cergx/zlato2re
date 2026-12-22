# RE-C653 r1 early acceptance review — close PARTIAL on boundary (a)

Verdict, stated once: ACCEPT 2968 as executed and recorded; close RE-C653
PARTIAL at revision 1 with one counted start (2968), five interval starts
and nine ceiling starts surrendered. The r1 decision rule's PARTIAL
boundary (a) is met after its named branches: click delivery cannot move
the hero to a detour target in L1_2_10 because every detour target of the
pre-registered terrain model is a south-exterior cell that projects into
rendered void at every attained camera, and no screen-addressable interior
detour target exists from either tested start cell. No product change
landed, correctly: no native detour trace exists to contradict
`ground_routes.plan`, and no divergence site was isolated, so no pin or fix
was due. Successor RE-C654/G2 reopens the trigger_11 pedestrian edge,
whose stated reopening condition (a bound actor-position reader proven
for another consumer, C628/C629–C632) is now satisfied by this cycle's
reader proof. Operator instruction for this dispatch chain: apply the
transition, run the closed-cycle reporter, then STOP before any successor
start.

## What 2968 actually established (independently re-checked)

- Census before load (`runs/re-2968/census.py` → `census.json`, sha
  2c7b9627…, re-hashed): slot6 L25_2 positive control [3714,2470] →
  [2897,2318] re-found in the retained outcome (sha d38972ba…); slot4 saved
  cell (36,65); L1_2_10 has no own `.lvl` member, parent `l1_2` geometry
  binds (336×328 cells, 45827 static-blocked). Rings 30–80 scan gave 71
  detour candidates, nearest (44,97) Δ(+8,+32), route via (45,94),(45,96).
- Pre-registration (`preregistration.json`, sha e18f8bcd…) froze start
  (36,65), target (44,97), route, exact-cell tolerance, P1/P2/P3 rivals and
  the camera-re-click / second-target branches before any load. Hashes in
  `evidence/rl5-c653-walk2968-20261222.json` (sha ad765c3c…) all re-verify.
- Reader in situ (PROVEN_RUNTIME, one session pid 19432): initial snapshot
  hero grid [36,65] == saved cell; `cell_px` exactly 12×9 from all entity
  pairs (hero/Milos/Shuba deltas exact); hit-test at the derived hero
  anchor returned the hero entity pointer (`hit1.jsonl`). Parent-geometry
  binding (risk 5) does not weaken this: saved-cell/snapshot-grid agreement
  is in native grid space, whatever terrain model binds the route side.
- Frozen click (540,676): pure-black pixel verified in `ground.png`; the
  hero stayed at (36,65) for the whole pre-control segment of sampler1
  (542 rows, t 0.1–135.8). Camera branch: edge hover did not scroll;
  minimap pans reached camera [77,255] (y ceiling 255); the recomputed
  target point (463,626) is pure black in `voidclick.png`, and that click
  produced no movement.
- Method control walk (36,65) → (58,66) on visible floor: one settled
  click at the derived point (619,347) (anchor + Δ(21,+1)·12×9 + centre
  offset, exact) moved the hero along the traced corridor in all three
  concurrent sampler files. Endpoint overshot the commanded cell by +1
  east; recorded unfitted. This walk was NOT pre-registered and is a
  straight-line delivery/reader control only — it counts toward nothing
  beyond method control, and it does not discriminate P1/P2/P3.
- Cleanup honesty (risk 4): WM_CLOSE recorded (`close.jsonl`); the
  evidence discloses the launcher wrapper orphaned by the tool deadline
  and an explicit disposable reset afterwards; `launch.log` carries a
  reset block with `baseline_hashes_match: true`. Note the limit: the
  `reset_verified` flag in `analysis.json` is asserted by `analyze.py`,
  not independently timestamped; cleanup therefore rests on the launch-log
  reset block plus the evidence statement. No contradiction was found and
  cleanup is not load-bearing for the boundary verdict.

## The discriminating re-check (risk 2): second-target branch exhausted

The operator's second-target scan script was not retained in
`runs/re-2968/`, so this review recomputed it independently with the same
consumer (`NativeRouteWorld` over `tile_grid.static_blocked_cells('l1_2')`,
census criteria: route length ≥3 with an off-line waypoint) over the
complete square Δ∈[−60,60]² from both starts, then applied a deliberately
loose pixel filter (projected point inside the frame and non-black in the
retained frames `snap1.png` camera [0,205], `snap5.png`/`final.png`
camera [77,255]):

- From (36,65): 528 off-line hits; nearest detour targets all Δy ≥ +30
  south exterior (nearest (45,95) Δ(+9,+30)).
- From (58,66): 386 off-line hits; survivors' targets are Δy ≥ +40 south
  exterior cells ((31..39,106..112)).
- Loose-filter survivors: 212 projection combos from (36,65) and 47 from
  (58,66) — every one at frame y ≥ 703 (the HUD border strip, exactly the
  false-positive class noted in the probe) except four points from (36,65)
  at y ≤ 46, x ≥ 708 that land on the minimap (north-east cells
  (58,27),(60,23),(60,24),(61,22); minimap clicks pan the camera, they do
  not deliver ground walks — observed in this very session). Zero
  survivors land on rendered floor.

Reviewer scan outputs retained: `runs/re-2968/_review_pixscan_36.json`
(sha 4f4479fb…), `runs/re-2968/_review_pixscan_58.json` (sha 6bde944b…).
So the named second-target branch is exhausted a fortiori: no second
screen-addressable detour target exists in this area from either start,
under the pre-registered terrain model. A frame-pixel check cannot prove a
native actor footprint or a different terrain binding; the verdict is
scoped accordingly — boundary (a) for the L1_2_10 outcome as planned
(parent-bound terrain × rendered-floor addressability, both retained).

## Why close here, and why this successor

Boundary (a) is the r1 rule's own park for exactly this evidence, after
both named branches (camera re-click maxed and still void; second target
exhausted by complete scan). Extending in-cycle to another area would be
a sample change on the same consumer; the workflow prefers comparing
against another playable path, and a concrete reopening gate is now met:

1. **trigger_11 pedestrian edge (chosen).** C628 parked it solely because
   no actor-position reader existed ("reopening only on a reader proven
   for another consumer", repeated C629–C632 and in the G2 ledger). C653
   proves that reader for the ground-walk consumer (in-situ grid==saved,
   hit exact, traced control walk). The deliverable is distinct: the
   on-foot L1_3 → L1_2 transition through `tg_exit_L1_2.scr` (travel
   spine), consumer = ordinary exit walk (`walk_exit_plan`,
   `native_trigger_domain`/`native_trigger_point`, `Player.blocked`
   footprint). Retained offline geometry (2652 reachable positions from
   the fresh entrance, none within 480 px of the mask frame; nearest
   (2670,1195)) plus the partially driven office→arch→corridor route
   give the census a concrete starting point, and rivals (feet
   walkability / sprite-frame stop + cursor activation / cursor-only
   domain) predict different furthest positions and activation outcomes
   that the now-proven reader can trace.
2. **Another-area ground-walk detour.** Same consumer and outcome, new
   sample; legitimate later, but it would defer a spine transition for a
   sample variation of a just-parked area question.
3. **Global-map transfer.** Destination selection still unobserved after
   a prior 1800 s timeout; no feasible discriminating observation named.
4. **Priest save after trade-purchase dialogue close.** Real boundary,
   but the profile extension sprawls across placed_checkpoint schemas
   (rejected on that ground at C653 planning; no new evidence since).
5. **Another rest/cast sample, pending read, terminal idle wiring.**
   Sample variation of bound models, a verdict-invariant read, or an
   invented trigger — all rejected previously, unchanged.

## Limits carried forward

- One session/area/start cell in L1_2_10; exterior south of the interior
  renders void in this sub-area view regardless of camera pan.
- The frozen route via (45,94) is a port-model prediction over
  parent-bound terrain; no native detour trace binds or refutes it.
  Terrain-only footprint [(0,0)] vs native actor footprint stays untested.
- The control walk's +1 endpoint overshoot is recorded unfitted; arrival
  quantization for future commanded walks must be pre-registered, not
  assumed exact-cell.
- All other parked boundaries carry unchanged: POISON_DMG factor branch
  PARKED per C648; sheet-effect mechanism gate parked per C646; 0x20
  status-record branch PARKED per C630; Training cross-record stage
  unobservable per C629; tick tail parked after C631; capacity branch
  PARKED per C627; product-level clock-gated template rows PARKED per
  C633; dark_boiling_blood reopening only on an independently verified
  learned source per C650. trigger_11's park is superseded only through
  the successor's own decision rule. G2 remains PARTIAL; G4 remains
  PARTIAL (connected progression and ending open).

## Reviewer verification

Read AGENTS.md, the bridge workflow ranges, STATE header through its sole
NEXT (Iteration 2968, C653 early-review NEXT), LOOP, GLOBAL_PLAN top and
G2 ledger, active r1 plan/reports (archived verbatim before reset,
cmp-verified: plan 6fdacf4c…, reports 7883c0b7…), evidence JSON (all
sha256 entries re-verified), census/preregistration/analysis, sampler
segments re-derived row-by-row (stationary segment, concurrent control
traces, camera states), click/hit/void pixel checks in retained frames,
and the complete-square detour scans above. No tests were run (parent
runs checks after owners finish); no product, evidence, STATE or
workflow-status file was edited.
