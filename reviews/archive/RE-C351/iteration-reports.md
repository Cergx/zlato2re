<!-- re-reports {"cycle_id":"RE-C351","revision":2,"review_baseline":2237,"N":1} -->

# Active autonomous RE iteration reports

RE-C351 r2/G5/N1 — Prove held paid2 Load → earned Tk palace-cave Save → independent walking continuation under fail-closed desktop gating.
Cycle baseline 2236; review baseline 2237; next 2238; review before 2239. The r1 start/report below is preserved.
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

<!-- re-start {"iteration": 2238, "iteration_id": "Iteration2238", "cycle_id": "RE-C351", "started_utc": "2026-11-21T16:19:24.453984+00:00"} -->

<!-- re-report {"iteration": 2238, "iteration_id": "Iteration2238", "cycle_id": "RE-C351", "outcome": "completed", "body_sha256": "5d439a224209a984538ecc490b09b49f98436c79eae377f8844778b8a42d7986"} -->
## RE-C351 r2 / Iteration 2238 — COMPLETED (PORT_ONLY)

Late begin disclosed: substantive work preceded the durable start; iteration2238 was reconciled with one start at `2026-11-21T16:19:24Z` after finish refused, without a duplicate begin or erased work. This is the second late start in C351; both are counted.

### Product change

- Added `tests/palace_cave_gui_writer.py`, a guarded child-process Tk producer: production `--play l1_3 --resume-checkpoint paid1`, actual Colonel1 state, Step, held `Load journey` of paid2, real King route, cave Save.
- Parent acceptance runs the foreground-free STOP refusal witness before the allowed child.

### Observed

- The refusal witness reached the gate with zero root/Toplevel/focus/state/mainloop/action/capture effects.
- Allowed child: paid1 loaded at `L10_1_e_L10_5` XY2454,1186, Colonel1/P5511; Step changed XY; actual held `Load journey` of paid2 restored the same panel/entry at XY2454,1186, Colonel2/P5511, paid owner/ledger and no L06/requests.
- Actual exits `tg_exit_L10_2.scr`, `tg_exit_L10_2_1.scr` and real P251 replies traversed `13482→9042→14946→9014→15102→13494→13498→9015` and close. Open-offer Save refused, created no file, preserved the offer. `L06=41`, ordered StageEnable/StageComplete once, owner/ledger retained.
- `tg_exit_L21_2.scr` arrival `3906,2902`; two legal Steps to `3918,2914`; `Save journey` wrote 3225-byte schema23 SHA `75a467ce…` matching the live receiver.
- Independent walking CLI resumed that exact file at3918,2914, returned `L10_5→L10_1`, played Commander page7649 offered7650/7651 and chose7651; only `L12` 2→1; requests/owner/ledger retained; inputs and produced file unchanged.
- Road-origin schema21 Tk save remains OK.

### Verification

- C351 r2 guarded real-Tk: OK 31.975s.
- Foreground-free refusal witness: zero effects.
- C335 road-origin schema21 save: OK 17.485s.
- Evidence validator: 0 failures.

### Limits

`PORT_ONLY`. No native/captured parity, generalized writer/admission, Vega/Konal, item exchange, amulet or installed quest/journal. Optimization UNMEASURED.

### Artifacts

- `runs/iteration2238-c351-r2/c351-r2.json` sha256 `756468c1bbb76df887f65a9ef02c71ac86972bca216e09608a0a3598150e3b05`
- `runs/iteration2238-c351-r2/c351-r2-tk-produced.journey` sha256 `75a467ce19b156da4e3e8903f9604b8a6c5c2421c147d083950db8dc02e06e3d`
- `runs/iteration2238-c351-r2/01-king.png` sha256 `5faaca86d173caeb58f0abdac13bc47c31d2fbfed1a94e4232888ed32fc79b44`
- `runs/iteration2238-c351-r2/02-earned.png` sha256 `34f61c794c9ff51a3d6d2e2e9ce5cb8c5f18cbb32a5190e3e18e4539cef46f67`
- `runs/iteration2238-c351-r2/03-saved.png` sha256 `c925ed50a6de562dd3fcb3c8e7c218c2288a12cfe5e1dee95184c1ead91b5cdb`
<!-- /re-report -->
