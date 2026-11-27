<!-- re-reports {"cycle_id":"RE-C361","revision":1,"review_baseline":2253,"N":3} -->

# Active autonomous RE iteration reports

RE-C361 r1/G4/N3 — Earn and close Ketil's repayment in the production Journey.
Cycle/review baseline 2253; first 2254, review by 2257/before 2258.
Closed C360 reports: `reviews/archive/RE-C360/iteration-reports.md`.

<!-- re-start {"iteration": 2254, "iteration_id": "Iteration2254", "cycle_id": "RE-C361", "started_utc": "2026-11-27T04:02:42.636719+00:00"} -->

<!-- re-report {"iteration": 2254, "iteration_id": "Iteration2254", "cycle_id": "RE-C361", "outcome": "completed", "body_sha256": "c77ff17c97de676773a3bd2109fe5419588b7a19f69ed43ad46976500ba65e10"} -->
C361 r1 completed (PORT_ONLY). The production Journey panel can now earn and close Ketil's repayment from an ordinary unloaded session. A new explicit nonwalking `l10_1(210,125)` debt context uses `PlacedTerminalSession(allow_tk=True)`, carries a panel mode flag across level changes, installs no walker and performs no resume. Visible speaker admission, packaged replies and the exact exit selector drive Commander7629 → P543 7742/7744 → exact SEF `l10_1_4(52,60)` → D551 8004/8008/9732/9734 → Grimhild8036 → `l10_2(44,154)` → P552 8058/8062/8065/8068/2129. The coin path was observed as 1000 → 995 → 1495 with no duplicate debit or grant; final state is Turbern=1, Kredit=3, Hero `812×1495 + 532×1`, sole P543 `MON_1_0_1=5`, ordered `L10_money` pair.

The real foreground-gated proof (`runs/iteration2254-c361/real-debt.json`) used actual pointer clicks on visible buttons and on combobox arrow/popup-list items (listbox `see` only scrolls the popup) with HWND-rect, Tk-widget-containment and foreground/PID gates; window-targeted frames retain the SEF terminal view, offer and closed state. A reached open-page wrong-edge travel refused with page `7748`, exit selection and full state preserved; the identical valid retry then succeeded once. All walker-dependent actions remain refused. SEF-only `l10_1_4` uses a compact labelled terminal frame with no markers; packaged `.lvl` read failures still propagate.

Visible Save wrote 2417 bytes of strict schema24 (`real-earned.json`, SHA `a4b3372a5b58d3ef4fa8e7064ad92c1db43ab228e34ba05589d961ae48f17bda`). A distinct graphical `--play l10_2 --resume-checkpoint` process and a held visible Load consumed those exact bytes and played 16934 `[16935]` without regrant (`resume-fresh-real-tk.json`, `resume-held-real-tk.json`). A child-process Tk regression drives the full authored route, refusal/retry and Save; its saved SHA matches the earned input. C360 evidence hashes were corrected after the generalized status text caused regenerated C360 artifacts; the immutable finish body was not rewritten.

Verification: focused child-process Tk regression OK 17s; full `tests.test_placed_terminal + tests.test_placed_travel_script`: 226 tests OK 692.148s (`regression.log` SHA `e7848ecb74c7e1ec497945650038c6ca4a7ecf9dfa35c4de0bdf69b49e87c280`); evidence validator 0 failures. PORT_ONLY calculated nonwalking Journey only; no native/captured parity, physical actor/XY/scene movement, generalized SEF travel, new schema/producer, report-back, installed quest VM, commerce or whole-game completion. Optimization UNMEASURED.
<!-- /re-report -->
