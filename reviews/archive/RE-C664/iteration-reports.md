<!-- re-reports {"cycle_id":"RE-C664","revision":2,"review_baseline":2980,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2981, "iteration_id": "Iteration2981", "cycle_id": "RE-C664", "started_utc": "2026-12-22T19:26:22.527786+00:00"} -->

<!-- re-report {"iteration": 2981, "iteration_id": "Iteration2981", "cycle_id": "RE-C664", "outcome": "completed", "body_sha256": "b8b0e9ec597b133bd70951238e9056a805054990a98f4a985390173a9b543aa4"} -->
# RE-C664 r2 start 2981 — corrective code pass (COMPLETED, no native)

Outcome: completed. Independent reproduction before any change (`runs/re-2981/repro_walk.py`, run against HEAD into `repro_before.json` and against the fix into `repro_after.json`) confirmed both review remarks exactly:

- **Impurity:** `walk_exit_plan` set `door_durazky`/`door_market`/`door_kuzna` 0→1 on the live walker scene during plain planning and on the refusal path; `frozen(session)` stayed equal (it has no door keys); the checkpoint doors field leaked `{"doors": {door: 1}}` after planning alone.
- **Walk-then-refuse:** plan geometry was fine for all eight feet routes (endpoint inside mask), but `walk_exit_go` walked the hero and only then refused at the `walk_travel` gate for the five routes whose exact tuples were missing from `WALK_EDGE_DESTINATIONS` (assets 23/1/42/39/49).

Fixes in `replay/placed_terminal.py`:
- Planning purity: the opened-door assumption is snapshotted (exact record state incl. `None`) before the feet+approach computation and restored in `finally`; returned plans carry `door_open`. `walk_exit_go` applies it at execution only (initial plan and replans).
- Admissibility separation: `walk_exit_go` now fail-fast checks the exact-edge `walk_target_supported` before planning/walking; `walk_exit_plan` remains geometry-only; `walk_travel` keeps its gate as backstop.
- Five exact tuples added (asset23, asset1, asset42, asset39, asset49), each with bound native firing and destination entry proven by real in-process handoff. No generic widening of `WALK_DESTINATIONS`.

Verification: `tests/test_exit_goal.py` 17 OK (5 new pins: door purity on success/refusal/re-plan, 8-route end-to-end handoffs, unsupported fail-fast with walker unmoved, blocked-mask approach fallback); `test_door_triggers.py` 5 OK; `test_farewell_walk_checkpoint.py` 3 OK; palace `walk_exit_go` consumer tests 3 OK. After-fix reproduction: doors 0→0 everywhere, doors field `{}`, 8/8 handoffs with exact packaged entries.

Evidence: `evidence/rl5-c664-corrective-2981-20261222.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 2982, "iteration_id": "Iteration2982", "cycle_id": "RE-C664", "started_utc": "2026-12-22T19:29:52.585005+00:00"} -->

<!-- re-report {"iteration": 2982, "iteration_id": "Iteration2982", "cycle_id": "RE-C664", "outcome": "completed", "body_sha256": "970c8b7f12cd4f2a727acda1b1fb343773604b2a8cb42b0076b1c3210271e76b"} -->
# RE-C664 r2 start 2982 — native mechanism + player-knowledge checks (COMPLETED)

Outcome: completed. One reusable delivery mechanism now lives in `automation/native_delivery.py`, extracted from the drive6–drive14 lineage (each cycle had re-copied the same gate/snapshot/screen-point/pan/settled-click/sampler scaffolding). Camera-first pan, one long order, progress by observable polls with stall reissue, owned sampler lifecycle; the OMP control check, (pid, hwnd) window selection and writable-target asserts are unchanged.

Native measurements (one session, pid 7184, gate save slot0):
- **PK1 confirmed.** From the L1_3 gate, one minimap pan plus **one click** on the T11 exit: the hero pathed the whole map himself, feet-entry fired the transition, arrival L1_2 (309,51) px (3714,463) — the player-reported "pan to exit and click it" works from far away. Old drive14 route to the same arrival: 176.3 s and ~10 orders (7 waypoint clicks + pans + mask clicks). New: click→transition ≈44 s, 1 movement order + 1 pan.
- **PK2 confirmed with a target correction.** Clicking the domain representative pixel (3843,281) landed on temple-statue decor: the hero never moved in a 300 s watch — a blocked scenery point is not a move order. One click on a walker-free mask cell (313,44) fired the transition immediately → arrival L1_3 (8,324). Rule: click a walker-free mask cell, not the representative pixel.
- **PK4 refuted.** Double-click displacement rate 96.7 px/s vs single-click 104.4 px/s on the same proven ground: no run mode from double-click.
- **PK3 not observed.** No combat entry occurred on the PK1/PK2 walks and the driver lineage has no proven combat-entry route; wait-for-hero-turn + re-click stays untested (the mechanism's stall-reissue is the designated path once a route exists).

Cleanup: game terminated by taskkill and verified gone; disposable reset verified (`runs/re-2982/reset-after.json`). The interactive runner hit a tool deadline mid-session and was killed; the game pid survived and was driven directly (disclosed).

Evidence: `evidence/rl5-c664-corrective-2982-20261222.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 2983, "iteration_id": "Iteration2983", "cycle_id": "RE-C664", "started_utc": "2026-12-22T19:43:38.381698+00:00"} -->

<!-- re-report {"iteration": 2983, "iteration_id": "Iteration2983", "cycle_id": "RE-C664", "outcome": "completed", "body_sha256": "0a15592692e83fc8825bf6b7d104757eddf3ed509900dd8b7f4c775ec007734b"} -->
# RE-C664 r2 start 2983 — standing instructions + before/after close-out (COMPLETED)

Outcome: completed (documentation only; no code or native runs this start). Confirmed rules from starts 2981–2982 are now standing instructions:

- `AGENTS.md` gained a **Native character delivery** section: use `automation.native_delivery.NativeDelivery` (no copied driver scaffolding); camera-first pan + one long order; click a walker-free mask cell, not the domain representative pixel; progress by observable polls with stall-reissue-once then stop; mechanism-owned continuous sampler; double-click does not enable run; port-side planning purity + fail-fast admissibility separation.
- Managed skill `zlato2re-native-drive-camera-and-sampler` gained the RE-C664 corrective section (mechanism semantics, PK1/PK2 verdicts, PK4 refutation, PK3 status, offline gate-save identification via `load_hero_root_position`).

Before/after in one line each: door planning 0→1 leak → pure snapshot/restore with execution-only `door_open`; admissibility 3/8 with walk-then-refuse → 8/8 fail-fast exact tuples; native T11 route 176.3 s/~10 orders → ~44 s/1 order from the same gate to the same arrival (309,51); representative-pixel click → walker-free mask-cell rule after the statue-decor falsification; double-click run → refuted (96.7 vs 104.4 px/s); combat re-click → still not observed.

Remaining limitations: PK1 proven from the loaded gate save rather than the exact fresh-start post-Kotar frame; PK2 distance short; PK4 scope limited to open-ground walk polls; PK3 needs a proven combat-entry route first; asset36 census deferred to the successor cycle named by the r2 review.

Evidence: `evidence/rl5-c664-corrective-2983-20261222.json`.
<!-- /re-report -->
