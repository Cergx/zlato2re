<!-- re-reports {"cycle_id":"RE-C357","revision":1,"review_baseline":2249,"N":3} -->

# Active autonomous RE iteration reports

RE-C357 r1/G4/N3 — Connected placed debtor response.
Cycle/review baseline 2249; first 2250, review by 2252/before 2253.
Closed C356 reports: `reviews/archive/RE-C356/iteration-reports.md`.

<!-- re-start {"iteration": 2250, "iteration_id": "Iteration2250", "cycle_id": "RE-C357", "started_utc": "2026-11-26T16:21:19.067157+00:00"} -->

<!-- re-report {"iteration": 2250, "iteration_id": "Iteration2250", "cycle_id": "RE-C357", "outcome": "completed", "body_sha256": "60c5fdad26a28889045d6f3e90aa3e8ed119d64fdf03bbc15113e9acaaf8c643"} -->
## RE-C357 r1 / Iteration 2250 — COMPLETED (PORT_ONLY)

### Result

The earned D551 assignment carries over the authored return and opens the debtor's distinct response. No product evaluator change was needed; one focused regression test pins earned vs nonaccepted behavior.

### Source binding

- Debtor `L10.P552_Debtor` at l10_2 `(247,129)`, member `scripts\dialogs\l10_1\l10.p552_debtor.d552.age.cs`, SHA `796d2d685be5ad8fb3ed4a70f387eb0efc5d436f9dab5199abbee448088741d9`.
- Debtor node403 branches on `L11_Turbern_Capital_n3_GetMoney`: absent/0 opens 1620 `[3285]`; earned 1.0 opens 8057 `[8058,8060]`.
- Page8068 branch nodes207/234 call `RS_PersonAddItem(Hero,MON_1_0_1,500)`; page16933 reply2129 closes with `L11_Kredit_man_povtor=3.0`.

### Observed

- Earned actual CLI: paid P543 → D551 9734 (L11=1, exact ordered requests) → 8036 → `exits` reverse token `tg_exit_L10_2.scr` → `L10_2_e_L10_1_4 (44,154)` → speakers/speaker P552 → 8057 `[8058,8060]` → 8058→8061→8064→8067→8068. Owner 812 changes 995→1495 (exact +500); 16933 `[2129]` closes with `L11_Kredit_man_povtor=3.0`. Requests stay exact and once-only; P543 ledger and 532×1 retained.
- Matched control without earning 9734: same arrival/speaker opens 1620 `[3285]`; 3285 closes with no owner delta and no requests; only D551 decline `L11_Woman_povtor=2.0`.
- Paid input bytes unchanged in both arms.

### Verification

- Focused C357 test OK 3.088s; source/CLI verification `all_checks: true`.
- Evidence validator 0 failures.

### Artifacts

- `runs/iteration2250-c357/c357-earned.log` SHA `7e5e13a9d3a6873f3f1dd99cc0a1f9b3e5ab1b164d08575aa4a1cc48eac277db`
- `runs/iteration2250-c357/c357-control.log` SHA `61ba7d43d836864e0f53ad6281c19ed457758817959f954ebd8175a5b1685d00`
- `runs/iteration2250-c357/c357-source-bind.json` SHA `7a9cf1c058f11caa4a5d0ce4af2779daab0574fd8c4cdd9efe932c20e3ce2d78`
- `runs/iteration2250-c357/verification.json` SHA `e1d5e08659d4c652f3c6a3da56c469a597d4f1b82a9b9d054fe293f468e8daef`

### Limits

PORT_ONLY ordinary terminal. No native/captured/graphical, broader debt settlement, installed Diary, commerce beyond the exact add-item writer, P251, Vega/Konal or full-game completion. Optimization UNMEASURED.
<!-- /re-report -->
