<!-- re-reports {"cycle_id":"RE-C349","revision":1,"review_baseline":2234,"N":3} -->

# Active autonomous RE iteration reports

RE-C349 r1/G5/N3 — Save and resume the walked palace-origin cave visit with earned P251 requests.
Cycle and review baseline 2234; next 2235; review by 2237, before 2238.
Closed C348 reports: `reviews/archive/RE-C348/iteration-reports.md`.

<!-- re-start {"iteration": 2235, "iteration_id": "Iteration2235", "cycle_id": "RE-C349", "started_utc": "2026-11-21T14:52:27.770691+00:00"} -->

<!-- re-report {"iteration": 2235, "iteration_id": "Iteration2235", "cycle_id": "RE-C349", "outcome": "completed", "body_sha256": "93d0553d4e9a7e9528a63721cb6d766b4a8fea2e5dc53f65fb6c723dcf28d671"} -->
## RE-C349 r1 / Iteration 2235 — COMPLETED (PORT_ONLY)

### Product change

- Added schema23 profile `calculated-placed-palace-cave-request-walk-closed-progress-v1` in `replay/placed_checkpoint.py`: exact `L21_2_e_L10_2_1` identity, origin `l10_1` Commander start, committed `L06=41`/Colonel2/P5511, ordered `RS_StageEnable(never,never_8)` + `RS_StageComplete(never,never_7)`, paid owner `532×1+812×995`, sole P543 `MON_1_0_1=5`, saved walker XY, packaged resource fingerprints.
- Wired ordinary terminal `save`, held `load`, fresh `--walk --resume-checkpoint`, and read-only `checkpoint-info`. Schema21/22 remain unchanged.

### Observed

- Before implementation, ordinary `save` at the cave refused with the existing commander/journey/companion guard; the new path did not exist.
- Ordinary paid2 CLI earned P251, saved schema23 at `3906,2914` (entry center `3906,2902`), moved to `3906,2902`, refused a wrong-entry document and a reversed-request document without installing, loaded the valid bytes on the same child back to `3906,2914`, returned via `L10_5`/`L10_1`, and played `13503→13504→13506→13507`; only `L11=2` was added and `13510 [13508,12873]` reopened.
- A different OS process resumed the same bytes at `3906,2914` with the same progress/requests and played the same return and P251 close/reopen.
- Paid2 and saved schema23 bytes stayed unchanged; no duplicate request or second payment.

### Verification

- Focused schema23 CLI test: OK 16.235s.
- Regression: 129 tests OK 172.951s.
- Evidence validator: 0 failures.

### Limits

`PORT_ONLY`. No native/graphical parity, generalized checkpoint/area admission, second phase, Vega/Konal, amulet or installed quest/journal. Optimization UNMEASURED.

### Artifacts

- `runs/iteration2235-c349/c349-palace-cave.journey` sha256 `d77889d89cd57d4876eb0e2894038e2b5a383cfe0d1b84a00ed8549a31fbbbee`
- `runs/iteration2235-c349/c349-checkpoint.json` sha256 `a4b2ff9f01b451a8c727f5e557bb578af3162f6d8519659aa762bf646e96b81e`
- `runs/iteration2235-c349/c349-cli.log` sha256 `04f2f824ee09a02eddbd5fc152d067db3a26874b37f85fc6cb94f706b548c4b2`
- First refusal `runs/iteration2235-c349/first-refusal.json` sha256 `637a360805fa8e40e833f74187fcc58ceb7524237cef77dc9838c5aed827334e`
<!-- /re-report -->
