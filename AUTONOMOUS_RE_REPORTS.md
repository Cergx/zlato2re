<!-- re-reports {"cycle_id":"RE-C348","revision":1,"review_baseline":2233,"N":3} -->

# Active autonomous RE iteration reports

RE-C348 r1/G4/N3 — Play the authored palace-to-cave exit with earned P251 state.
Cycle and review baseline 2233; next 2234; review by 2236, before 2237.
Closed C347 reports: `reviews/archive/RE-C347/iteration-reports.md`.

<!-- re-start {"iteration": 2234, "iteration_id": "Iteration2234", "cycle_id": "RE-C348", "started_utc": "2026-11-21T14:31:42.418513+00:00"} -->

<!-- re-report {"iteration": 2234, "iteration_id": "Iteration2234", "cycle_id": "RE-C348", "outcome": "completed", "body_sha256": "d7dca182e291f3703e4d170acd5840e9ab0557415cd81022dd5da938317223ed"} -->
## RE-C348 r1 / Iteration 2234 — COMPLETED (PORT_ONLY)

### Product change

- Admitted only the exact authored `(l10_2_1, tg_exit_L21_2.scr, l21_2)` walk edge in `replay/placed_terminal.py`; `l21_2` is not added as a global destination.
- Updated the supported-edge refusal text and the existing C347 assertion for the new edge list.

### Bound facts

- Edge `tg_exit_L21_2.scr` → `L21_2`, entry `L21_2_e_L10_2_1` at `325,322`, direction `0`.
- Trigger domain `levels\pack\l10_2_1\bitmaps\triggers\trigger_15.csx`, rectangle `[393,1642,100,160]`, 5832 active pixels; active point `417,1644`, inactive control `450,1700` (`transparent`).
- Different source or script is rejected by `walk_target_supported`; no generalized `l21_2` destination.
- Arrival scene/Player at `3906,2902` is unblocked; a legal `walk 0 1 1` reaches `3906,2914`.
- Injected `Player` preparation failure on `l21_2` leaves level/entry/scene/walker/XY/view unchanged; the identical active-point selection retries once and hands off.

### Ordinary CLI acceptance

One paid2 ordinary child:

`l10_2 → l10_2_1 → L21_2` (legal cave step) `→ L10_5 → L10_1`, then existing palace ingress back to `P251`, `13503→13504→13506→13507`, `L11=2`, reopened `13510 [13508,12873]`.

At the first close, on cave arrival/after walking, at the capital return, and through the final P251 close: `L06=41`, the two ordered requests (`RS_StageEnable never/never_8`; `RS_StageComplete never/never_7`), owner `532×1 + 812×995`, and sole P543 `MON_1_0_1=5` are retained. Only `L11` changes at the final close; no duplicate request or second payment. Paid2 bytes remain `81e689c3…`.

### Verification

- Focused C348 tests: 2 tests OK 18.430s.
- Final regression subset: 104 tests OK 100.048s.
- Evidence validator: 0 failures.

### Limits

`PORT_ONLY`. No native/graphical parity, checkpoint eligibility at the new entry, generalized `l21_2` admission, Vega/Konal, item/quest/amulet install or optimization measurement.

### Artifacts

- `runs/iteration2234-c348/c348-route.json` sha256 `db19bc8a3759385ffe0756e6f329952b82fa356c4d375388c0269c6d5a08d0bf`
- `runs/iteration2234-c348/c348-cli.log` sha256 `444175fb94863848155220897dfea669fa36b056345f57921d5fe91eb7d65fb4`
- `runs/iteration2234-c348/edge-control.json` sha256 `89395854a1dad0fdaf558f9fa6e173fcf458104870d83f77a426fbc9f5ad1484`
- Paid2 `runs/c255-acq-20261121T000948Z-13404-338000/c342-shots/c342-paid2.journey` sha256 `81e689c3ec07cbd5dcaf9615ede0c13ee38d1e2a1d055ec8dd483ba2cb47192d`
<!-- /re-report -->
