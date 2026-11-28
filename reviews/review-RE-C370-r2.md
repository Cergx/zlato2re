# RE-C370 r2 interval review — REVISE APPROACH, cycle remains open (PORT_ONLY)

**Decision: `revise_approach` → RE-C370 r3/G5/N2.** Keep cycle RE-C370 and baseline 2294. All six canonical starts/reports 2295–2300 remain `partial` and count (6/10; r2 interval 2299–2300, 2/2). None failed, interrupted or remains unfinished. The next review baseline is 2300; N2 permits starts 2301–2302, leaving two starts under the cycle ceiling after that interval. No cycle closure, REPORTS reset, activation or reporter is authorized.

## Actual behavior and limits

- Ordinary schema25 terminal Save and distinct argv resume remain accepted PORT_ONLY: exact post-7651 capital boundary, paid owner/sole P543 ledger, ordered P251 pair and one Commander 7644→7645 continuation with only Colonel1→2. The codec negatives and narrow same-child terminal refusal/retry remain retained.
- R2 added `COMMANDER_CLOSE_PROFILE` branches to Journey Save and held Load. Static inspection supports that an earned closed session at `l10_1` target `(210,125)` with entry `L10_1_e_L10_5` dispatches to `walk_save_commander_close_position`; this is not a graphical run.
- **Fresh graphical resume is not functional as written.** The l1_3 earned launcher calls `open_journey_panel('l10_1')`, which constructs target `(210,125)` and calls `session.walk_enable()` at `replay/input_play.py:8013`; the new Commander branch calls `walk_enable()` again at line 8043, which raises `walk mode is already enabled`. Even without that duplicate call, `walk_load_commander_close_position` accepts a fresh launch only when target is `(14,142)` and `entry_point is None` (`replay/placed_terminal.py:2560–2566`), not the constructed `(210,125)`.
- **Direct `--play l10_1 --resume-checkpoint` is also not wired.** `replay/input_play.py:742–747` constructs a base `PlacedSession` and calls its generic `resume`; `PlacedSession.resume` has no `COMMANDER_CLOSE_PROFILE` branch. Adding the profile to the CLI tuple at lines 10910–10916 only suppresses seed selection; it does not install schema25.
- The product commit `a48bd0da1` changed only `replay/input_play.py` and workflow/evidence files. The recorded five focused tests are codec/ordinary/held terminal tests; none observes the new graphical fresh/launcher dispatch. `py_compile` and those tests cannot establish consumer behavior.
- No real-Tk earned writer, held/fresh graphical reader, complete moved-state/file refusal pair, native/captured parity or optimization was observed. The recorded 29.389 s test result and validator 0 failures over 2629 files are assignment/report facts, not reviewer reruns. No reviewer game, test, build or desktop run was performed.

## Operational finding and successor

R2 again landed dispatch branches without a production-consumer regression, leaving two deterministic fresh-resume defects for the next start. The bottleneck is consumer sequencing, not more schema25 research. Do not fund another codec, provenance, anchor-location or report-only interval.

R3 keeps the same outcome and changes order: repair all three real admission paths (l1_3 earned launcher, direct l10_1 argv, held Journey Load), then prove them through production Tk widget callbacks in a window-free regression before any desktop attempt. That regression is support only. Reuse the C351/C368 paid2 route and C361 real-pointer harness/gates for the actual earned writer, moved invalid held Load/same-button retry, and distinct fresh graphical reader. Require complete alias-free state/path/file preservation, empty Tk callback exceptions, visible frames, one 7644→7645 consumption and unchanged paid owner/ledger/ordered requests. A foreground-gate skip remains an explicit unaccepted result, never a pass or a reason to invent another input route.

Native parity, installed quest/Diary, commerce, generic persistence, Vega and optimization remain outside this cycle. User assistance is not required; the existing standing authorization and fresh automated operator-away/foreground/idle gate are sufficient when available.

## Default handoff

Keep `Iteration: 2300`, mode, STOP, ownership, role mappings, all six starts/reports and searchable STATE history. Record **RE-C370 r2 interval complete; r3 revise_approach, 6/10 preserved, N2**: terminal schema25 accepted PORT_ONLY; graphical Save/held branches added but fresh launcher/direct argv resume statically defective; real-Tk acceptance and full direct refusal-state/file joins remain open. Do not rewrite immutable report/evidence prose.

After independently verifying the strategist bridge and binding its run ID, run `verify-revision` with `reviews/transitions/RE-C370-r2-to-r3.json`, align STATE, then `revise`. Do not use `activate`, reset REPORTS or dispatch a reporter. Sole NEXT: **RE-C370 r3/G5/N2 — next 2301, review by 2302: repair schema25 fresh/argv/held graphical admission, prove production Tk dispatch window-free, then earn visible Save and real-pointer held refusal/retry plus fresh 7644→7645 resume without owner/ledger/request drift (PORT_ONLY).** Recheck live STOP/owner/workflow gates before beginning 2301.
