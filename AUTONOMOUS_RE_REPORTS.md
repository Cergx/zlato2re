<!-- re-reports {"cycle_id":"RE-C356","revision":2,"review_baseline":2247,"N":2} -->

# Active autonomous RE iteration reports

RE-C356 r2/G4/N2 — Connected placed debt progression on the paid route.
Cycle baseline 2246; review baseline 2247; interval starts 2248, review by 2249/before 2250.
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

<!-- re-start {"iteration": 2248, "iteration_id": "Iteration2248", "cycle_id": "RE-C356", "started_utc": "2026-11-26T16:00:56.553544+00:00"} -->

<!-- re-report {"iteration": 2248, "iteration_id": "Iteration2248", "cycle_id": "RE-C356", "outcome": "completed", "body_sha256": "5cdd303261a0a52662b01958e55319a2ed1b1877263ece3919045ea08541a607"} -->
## RE-C356 r2 / Iteration 2248 — COMPLETED (PORT_ONLY)

### Result

The r1 connected paid→D551 route is retained. r2 drives the same ordinary line handler through the required refusal/retry and walking controls; no additional product change was needed.

### Observed

- Five named travel refusals from paid `l10_2`: wrong target `l10_1`, wrong script `tg_exit_L10_1.scr`, lowercase token, foreign `tg_exit_L10_5.scr`, and target `l10_2_1`. Each pre/post state — level, target, entry, page, publication, owner, ledger, committed, requests, checkpoint path and paid SHA — was identical.
- The first exact `tg_exit_L10_1_4.scr` travel reached an injected SEF member read after the exact edge and entry resolved. It refused with `travel source read failed: injected SEF member failure`; pre/post state stayed the paid l10_2 entry. The identical command then made exactly one handoff to `L10_1_4_e_L10_2 (52,60)`.
- From that retry, the same receiver admitted D551 at `(29,40)` and played 16931→3255→9731→9733→9734, reopen 5175 `[8036]`, 8036 close. `L11_Turbern_Capital_n3_GetMoney=1.0` and the ordered QuestEnable/StageEnable pair appear once; owner 532×1 + 812×995, P543 MON5 and paid bytes are retained.
- Actual `--walk` startup travelled to l10_2 at walker `318,2497`; the exact `travel l10_1_4` then refused at the real walk boundary with walker and scene retained and no destination handoff.

### Verification

- `runs/iteration2248-c356-r2/verify_controls.py`: all five wrong refusals preserved state, fault reached/preserved/retried once, walking refused/no handoff/Player retained.
- r1 222-test regression retained; r2 changed no product or test source.
- Evidence validator: 0 failures.

### Artifacts

- `runs/iteration2248-c356-r2/fault_line.py` SHA `74a717a2268b5cce3e023b23995a4d5323695c5fe6797c052b2b1caf8ad044af`
- `runs/iteration2248-c356-r2/fault_line.json` SHA `bf43499de141989481be4a0e7cb78879692ee402419a0fcbb89e9a6a206cd927`
- `runs/iteration2248-c356-r2/verification.json` SHA `423b683d0caa717b5db1889029df4408e9cac89f916f015ca3ca0d96b40afeec`
- `runs/iteration2248-c356-r2/c356-walk-refusal.log` SHA `6d4bd3857ace456623e0edf9a5b2fedebaa616f4aa306820cea911569ce1417f`

### Limits

PORT_ONLY. The harness is an actual OS process driving the real line handler, not native/graphical parity. No installed Diary/debt settlement, schema, commerce, walking scene, native/captured or full-game completion. Optimization UNMEASURED.
<!-- /re-report -->
