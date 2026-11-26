<!-- re-reports {"cycle_id":"RE-C353","revision":1,"review_baseline":2241,"N":3} -->

# Active autonomous RE iteration reports

RE-C353 r1/G4/N3 — Walk the ordinary `exit-go` cave return to an active mask point.
Cycle and review baseline 2241; next 2242; review by 2244/before 2245.
Closed C352 reports: `reviews/archive/RE-C352/iteration-reports.md`.


<!-- re-start {"iteration": 2242, "iteration_id": "Iteration2242", "cycle_id": "RE-C353", "started_utc": "2026-11-21T17:01:33.361409+00:00"} -->

<!-- re-report {"iteration": 2242, "iteration_id": "Iteration2242", "cycle_id": "RE-C353", "outcome": "completed", "body_sha256": "22dda7a5da40deaf8bd0b74f9414b38df6c16753e36bb6f8677260314141f491"} -->
## RE-C353 r1 / Iteration 2242 — COMPLETED (PORT_ONLY)

### Result

The exact `l21_2 / tg_exit_L10_5.scr / L10_5` ordinary `exit-go` now walks to a reachable active mask anchor instead of the stored goal origin, revalidates the actual Player endpoint, and hands off once. The authored return and Commander consequence work with earned state retained.

### Observed

- Paid2 route: `l10_1` exit-select `[0,1079]` → `L10_5`, exit-select `[464,191]` → `L21_2` entry `(1146,3046)`, then `walk 1 0 3` → `(1182,3046)`.
- Cave `exit-go tg_exit_L10_5.scr` walked 12 legal steps to active endpoint `(1122,3130)` (representative `(1125,3128)`), `mask=hit`, and installed `L10_5_e_L21_2` once at Player `(510,436)`.
- On the schema23 route from `(3906,2914)`, the same command made 250 steps to the same active endpoint. Injected arrival mask read failed after the steps; the line consumer printed a walked refusal with actual XY, no `state unchanged` claim, no destination/page and retained owner/ledger/progress. Retry from the reached endpoint made 0 steps and handed off once. A non-hit contrast refused without synthetic position.
- Onward `tg_exit_L10_1.scr` reached `L10_1_e_L10_5`; Commander page7649 offered `[7650,7651]`, choosing7651 set only `L12=1` while owner `532×1 + 812×995`, P543 MON5, P551/progress and ordered P251 requests stayed. Paid2/checkpoint bytes unchanged.

### Implementation

- `travel.active_trigger_anchors`: one headless Player-lattice ∩ active strict-interior mask rule ranked by Manhattan distance.
- `walk_exit_plan`/`walk_exit_go`: exact cave edge uses active anchors; arrival re-reads the actual endpoint and requires `hit`; `PlacedSessionWalkedRefused` prevents a false unchanged-state claim after real steps.
- Tk `journey_exit_plan` uses the same helper; other `exit-go`/`exit-select` behavior is unchanged.

### Verification

- C353 focused active-mask/fault/retry/Commander test OK3.623s; paid2 route test OK3.551s.
- `tests.test_palace_walk` 14 OK72.771s; placed-travel 10 OK19.340s; exit-go/exit-discovery pass.
- C350 gated Tk cave consumer OK18.529s after the shared-rule refactor.
- Full `tests.test_placed_terminal` 209 tests has 1 failure + 6 errors in pre-existing save-profile paths (`guardian checkpoint does not represent script-person item moves`, missing temp A/B/journey files); C353 did not touch those paths.
- Evidence validator 0 failures.

### Artifacts

- `runs/iteration2242-c353/c353-cli.json` SHA `a00da5c6ed43b25d2d7f366e025b086b49419c5b35ab5f6e0cf1266d4ac50645`
- `runs/iteration2242-c353/c353-paid2.json` SHA `81b27e59e9f8da48e2c0565f3adb69137ecfd1e701b076ff0f9566817740e529`
- `runs/iteration2242-c353/c353-cli-paid2.log` SHA `2f26b65a1d1b6a5b22367429e0969eac25559a51fd60305a49a95d1bd06ae7d3`
- `runs/iteration2242-c353/palace-walk.log` SHA `9f59a8cdd6b13474ad3de21ca37cc5c5524d85a34e2fe248d58fcca36a5f8c00`

### Limits

PORT_ONLY calculated movement/exit integration. No native occupancy, cursor, timing, trigger, landing or dialogue parity; no generalized trigger/area, schema, commerce, saved-profile repair or optimization. G4 remains partial.
<!-- /re-report -->
