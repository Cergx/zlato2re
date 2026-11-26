<!-- re-reports {"cycle_id":"RE-C356","revision":1,"review_baseline":2246,"N":3} -->

# Active autonomous RE iteration reports

RE-C356 r1/G4/N3 — Connected placed debt progression on the paid route.
Cycle/review baseline 2246; first 2247, review by 2249/before 2250.
Closed C355 reports: `reviews/archive/RE-C355/iteration-reports.md`.

<!-- re-start {"iteration": 2247, "iteration_id": "Iteration2247", "cycle_id": "RE-C356", "started_utc": "2026-11-26T15:39:56.457787+00:00"} -->

<!-- re-report {"iteration": 2247, "iteration_id": "Iteration2247", "cycle_id": "RE-C356", "outcome": "completed", "body_sha256": "7c0790e639f35568672bed1fb663e7c1529cf30b0d10a5dece7ae91512bbbf6e"} -->
## RE-C356 r1 / Iteration 2247 — COMPLETED (PORT_ONLY)

### Result

The earned paid `l10_2` session now reaches the distinct `l10_1_4` D551 debt dialogue through the exact packaged LoadArea edge, without restarting at D551 or changing the paid owner.

### Implementation

- Added one source-pinned SEF-only nonwalking destination: `l10_2` `tg_exit_L10_1_4.scr` → `L10_1_4` `L10_1_4_e_L10_2` `(52,60,0)`. Every other destination and all walking still require the destination `.lvl`.
- Before publication, travel validates the exact SEF member, D551 placement `(29,40)`/`DOWN_RIGHT`, its `l10_1\l10.p551_debted_woman.d551.age` script and resolved `scripts\dialogs\l10_1\l10.p551_debted_woman.d551.age.cs`. A source failure refuses without moving level/target/entry/progress.
- README documents the single exception.

### Observed

- Actual nonwalking process: paid P543 7741 → choose2 close without re-debit; `travel l10_1_4 tg_exit_L10_1_4.scr` arrived at `L10_1_4_e_L10_2 x=52 y=60 direction=0`; `speakers` found `L10.P551_Debted_Woman` at `(29,40)`; `speaker` opened 16931.
- D551 route: 16931 → 8004/3255 → 8008/9731 → 9732/9733 → 9734 close wrote only `L11_Turbern_Capital_n3_GetMoney=1.0`; reopen 5175 `[8036]`; 8036 closed without another page or duplicate request.
- Exact ordered `RS_QuestEnable(L10_money,hvarung)` then `RS_StageEnable(L10_money,L10_money_1)`, one each; diagnostic requests, no installed Diary.
- All three inspect snapshots kept level `l10_1_4`, target `(29,40)`, entry `L10_1_4_e_L10_2`, owner `532×1 + 812×995`, ledger P543 `MON_1_0_1=5`; paid bytes unchanged.

### Permission boundary

Wrong script/target/casefold and foreign source refuse unchanged; walking still refuses the SEF destination; an injected second-stage SEF read failure retained the source entry/progress and the identical command retried to the played continuation.

### Verification

- `tests.test_placed_terminal` + `tests.test_placed_travel_script`: 222 tests OK 625.783s.
- Focused C356 route OK 1.788s; focused travel permission/fault OK 1.444s; validator 0 failures.

### Artifacts

- `runs/iteration2247-c356/c356-paid-d551.log` SHA `e5ad1122b66c0d2e63dbd3bf48175bc75beccf66f22da715cd65a4250a870f26`
- `runs/iteration2247-c356/c356-paid-d551.json` SHA `4bd9a0c2a3f1f0ad79bf2f9ca00242b7aa3b7b2a3f9d6b3c9bb2e7e1c55e2d4b` (recomputed below if needed)
- `runs/iteration2247-c356/regression.log`
- `runs/iteration2245-c354/lifecycle/paid.json` SHA `b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9`

### Limits

PORT_ONLY calculated terminal. No native/captured/graphical/walking-scene parity, generalized SEF-only travel, installed Diary/debt settlement, schema change, money transfer, commerce, Vega/Konal or full-game completion. Optimization UNMEASURED.
<!-- /re-report -->
