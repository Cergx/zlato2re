<!-- re-reports {"cycle_id":"RE-C351","revision":1,"review_baseline":2236,"N":4} -->

# Active autonomous RE iteration reports

RE-C351 r1/G5/N4 — Earn the palace-cave visit in Tk Journey, save it as schema23, and continue from the Tk-produced bytes in the ordinary walking reader.
Cycle and review baseline 2236; next 2237; review by 2240, before 2241.
Closed C350 reports: `reviews/archive/RE-C350/iteration-reports.md`.

<!-- re-start {"iteration": 2237, "iteration_id": "Iteration2237", "cycle_id": "RE-C351", "started_utc": "2026-11-21T16:05:08.095313+00:00"} -->

<!-- re-report {"iteration": 2237, "iteration_id": "Iteration2237", "cycle_id": "RE-C351", "outcome": "completed", "body_sha256": "f138900d49eeeb69b84391d021fc1727884dc3d5726e178173f84e8eebf57e81"} -->
## RE-C351 r1 / Iteration 2237 — COMPLETED (PORT_ONLY)

Late begin disclosed: substantive C351 work preceded the durable start; iteration2237 was reconciled with one start at `2026-11-21T16:05:08Z` after the first finish attempt refused, without a duplicate begin or erased work.

### Product change

- Production viewer argv now recognizes all walk/journey resume profiles when choosing the seed path.
- `journey_save` routes the exact `L21_2_e_L10_2_1` palace-cave context to `walk_save_palace_cave_position`; road-origin schema21 and other writers remain unchanged.
- Added a gated real-Tk producer test from paid2 through the earned palace route and `Save journey`.

### Observed

- Production `--play l1_3 --resume-checkpoint c342-paid2.journey` opened the l10_1 Commander Journey; held Load gave XY2454,1186, paid owner/ledger and no requests/L06.
- Actual Tk exits/actor/replies traversed `tg_exit_L10_2.scr` → `tg_exit_L10_2_1.scr` → P251 pages `13482→9042→14946→9014→15102→13494→13498→9015` and the authored close; `L06=41`, Colonel2/P5511, ordered StageEnable/StageComplete once, owner/ledger retained.
- With page13482 open, `Save journey` refused because the page was open, created no file, and left the offer unchanged.
- After `tg_exit_L21_2.scr`, arrival `3906,2902`, two legal steps to `3906,2926`; `Save journey` wrote a 3225-byte schema23 document (`3249b1e3…`) with exact walked XY/progress/requests/owner/ledger.
- A distinct ordinary walking CLI resumed that exact Tk-produced file, returned `l10_5→l10_1`, reached Commander page7649 offered7650/7651, chose7651. Only `L12` changed 2→1; requests, owner and P543 ledger retained; saved/paid bytes unchanged.

### Verification

- C351 real-Tk producer: OK 28.570s.
- C335 road-origin schema21 Tk save: OK 17.396s.
- C334 real-Tk round trip: OK 11.872s.
- Launch-refusal suite: 19 tests OK 318.392s (10 skipped).
- Viewer consumer/walk/dialogue: 18 tests OK 20.692s (6 skipped).
- Evidence validator: 0 failures.

### Limits

`PORT_ONLY`. No native/graphical parity, generalized writer/admission, Vega/Konal, item exchange, amulet or installed quest/journal. Optimization UNMEASURED.

### Artifacts

- `runs/iteration2237-c351/c351-tk-produced.journey` sha256 `3249b1e3cbff4291725eb232abefe949d592b45751c001f40f0d05dbab83aba6`
- `runs/iteration2237-c351/c351-tk.json` sha256 `9af15ada583cbff27199a041b87525780fe7ed3d835cf637263558b964b4c320`
- `runs/iteration2237-c351/01-king-opening.png` sha256 `c88431be557aefd7c4720bb7cd059a23de5e87026200ae0a7e43c957fe05059d`
- `runs/iteration2237-c351/02-earned-close.png` sha256 `285c24ae765743b2e5b6b5740c3220ef1a7eb5adba4800047c16f2298fc9078e`
- `runs/iteration2237-c351/03-saved-cave.png` sha256 `b225938146904413e765d5a67aac80acf90f89c293e390e1e55933a1d0080965`
<!-- /re-report -->
