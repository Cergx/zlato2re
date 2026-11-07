<!-- re-reports {"cycle_id":"RE-C170","revision":4,"review_baseline":1772,"N":2} -->

# Active autonomous RE iteration reports

RE-C170 r1/G6/N4; baseline/review1764,cycle0/10,interval0/4,next1765/review by1768 AFTER authentic strategist bridge, verify-transition/STATE alignment/activation and ONE verified acknowledged C169 reporter. DISTINCT outcome: foreground-free read-only packaged atlas through the existing ordinary placed terminal during earned/restored journey. Reuse accepted exact region-name/string association and separate level-pin directory; no region-level inference, native map semantics or new travel engine.

C169 CLOSED BLOCKED finalr3: TEN research-only1755–1764,10/10,final interval FOUR1761–1764,no product change; all FOUR ORIGINAL requirement-detail groups unmet. Final plan/full reports archived byte-exact BEFORE this reset under reviews/archive/RE-C169/. Prior r1/r2 revisions remain unchanged. Predicate/getter meanings are useful intermediate research; exact532 .itm-to-row values remain unknown. Host-only/static-impossibility/direct-only API and cache exclusions are unproved; argument-order/dword-width and prior scope corrections bind. Canonical reports stay verbatim.

Review reviews/review-RE-C169-r3.md; closure/reporter inputs reviews/archive/RE-C169/; ready receipt reviews/transitions/RE-C169-r3-to-RE-C170.receipt.json. C168/C166 BLOCKED, C157/C158/C162 PARTIAL and prior completed cycles unchanged. Project incomplete; optimization UNMEASURED. BACKGROUND ONLY; desktop terminally paused. Mode/STOP/pause/owner/roles/standing authorization unchanged. Reviewer starts no RE and leaves STATE/status/RESULTS_RU/LOOP/implementation/tests/evidence untouched.

<!-- re-start {"iteration": 1765, "iteration_id": "Iteration1765", "cycle_id": "RE-C170", "started_utc": "2026-11-07T05:55:45.205321+00:00"} -->

<!-- re-report {"iteration": 1765, "iteration_id": "Iteration1765", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "b2fcf6ffb344a9642c77db121edd56de57afa79839c8bfd38a648133a19d6c58"} -->
Iteration1765 delivered the first C170 product change: a read-only `atlas` command in the ordinary placed terminal.

**Behavior.** `print_atlas` stages every required read before the first output line: region records from `scripts\globalmap\region_names.scr`, exact keyed texts from `sdb\user_interface.sdb`, and `locimage` pins from `scripts\globalmap\pictures.scr`. It prints the region IDs, coordinates and Cyrillic names with their member provenance, the separately keyed pin metadata, and the current session level with either an exact case-insensitive pin or an explicit "no exact pin" line. Missing, duplicate or blank required text — and any archive read failure — becomes `Refused: atlas source read failed: ...; state unchanged.` with no partial atlas. The command never maps a region to a level, converts pin coordinates, marks discovery, or changes travel.

**Verification.** `tests/test_placed_terminal.py` gained four tests — packaged output (21 regions, 37 pins), exact case-insensitive pin matching, missing-text refusal without partial output, and read-only preservation of the earned owner — and the file now runs 61 tests OK (floor raised from 57 to 61). The ordinary child `printf 'atlas\nquit\n' | python -m replay.placed_terminal` exits 0 with 81 stdout lines (21 region rows, 37 pin rows, `Current level: l93_4`, `no exact pin`), empty stderr, and its own argv/pid in the header.

**Full suite status.** A full `tests/run_all.py` attempt is still running in the background (`runs/iteration1765-c170-atlas/suite-progress.log`); 14 of 80 files had passed with no FAIL at record time, including `test_placed_terminal.py` 61 OK. The suite is environment-slow here (~1.4 files/minute) and is not claimed complete.

**Next.** 1766 joins the live journey consumer: earned owner via reply 7629, repeated atlas with the page open and closed, the existing l10_1 journey and supported continuation, with whole-model and checkpoint comparisons.

**Limits.** PORT_ONLY read-only text access; no native map, discovery, route or travel claim; regions and pins remain separate namespaces.
<!-- /re-report -->

<!-- re-start {"iteration": 1766, "iteration_id": "Iteration1766", "cycle_id": "RE-C170", "started_utc": "2026-11-07T06:58:30.758556+00:00"} -->

<!-- re-report {"iteration": 1766, "iteration_id": "Iteration1766", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "f6899b1e8efcd525c56cebed79f0fee21061d60d9127638a81bef85c2e7e7c8d"} -->
Iteration1766 joined the live journey consumer and proved that the atlas is neutral to the supported model and checkpoint; a regression pins it.

**Joined ordinary children.** The same `l10_1` journey ran twice as real children, once with twelve `atlas` calls and once without: `7629` earns the owner, dismiss/open atlas reads, `travel L10_2`, speaker `158 283` (page `7741`, replies `7742` and `7744`), return `travel L10_1`, speaker `210 125` (replies `7628` and `7632`), `inventory`/`item 0 532`, then save at the closed boundary. Both children exit 0 with empty stderr and no refusals, and no reward is replayed.

**Neutrality proven.** The with-atlas child prints 12 atlas blocks whose context follows the live level exactly (`l10_1` ×4, `l10_2` ×4, back `l10_1` ×4; both levels truthfully report "no exact pin"). The two saved checkpoints are **byte-identical** — 2085 bytes, SHA-256 `48bcb76c…3397f1`.

**Regression.** `test_atlas_leaves_the_journey_checkpoint_bytes_identical` runs the plain and atlas journeys in-process and requires identical checkpoint bytes; the terminal file now runs **62 tests OK** (floor 61→62).

**Suite status.** The earlier full-suite attempt (`suite170b`) is tainted: the test file was edited while it ran, so its `test_placed_terminal` error reflects the edit race, not the tree. A clean unbuffered full run (`suite1766`, log `runs/iteration1766-c170-journey/suite-1766.log`) was started on the final tree and is not claimed complete.

**Next.** 1767 adds the strict Save plus a distinct fresh-process resumed-owner child that prints the same atlas, returns and continues without reward replay, then one consumed-source refusal with exact restoration and an identical same-child retry.

**Limits.** PORT_ONLY read-only atlas; no native map, discovery, route or travel claims; pins remain a separate namespace.
<!-- /re-report -->

<!-- re-start {"iteration": 1767, "iteration_id": "Iteration1767", "cycle_id": "RE-C170", "started_utc": "2026-11-07T07:08:48.494456+00:00"} -->

<!-- re-report {"iteration": 1767, "iteration_id": "Iteration1767", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "a048c9e5c0e17c8b938ef444baf200a8c92d0cd6c286b44d6d5e1bec4300130a"} -->
Iteration1767 proved resume and recovery with real children; no product change.

**Writer child.** `--level l10_1 --x 210 --y 125 --checkpoint-path runs/iteration1767-c170-resume/dest.json`, script `7629, dismiss, travel L10_2, speaker 158 283, 7742, dismiss, save, quit`: exit 0, empty stderr, no refusals, saved **2056 bytes at `l10_2`**.

**Reader child (distinct process).** `--resume-checkpoint` with `atlas, dismiss, travel L10_1, atlas, speaker 210 125, atlas, 7628, atlas, 7632, inventory, item 0 532, save, quit`: exit 0, empty stderr, zero refusals. Atlas contexts are `l10_2, l10_1, l10_1, l10_1`; the owner is restored with item `532` present and **no 7629 replay**; continuation reaches page `7631`; the re-save is 2085 bytes with `L12_Colonel_povtor=1`.

**Fault child.** `runs/iteration1767-c170-resume/fault_child.py` fails the exact consumed `sdb\user_interface.sdb` read once through a delegating wrapper on the session instance: one named refusal (`required global-map string table is missing …; state unchanged.`), the supported state is equal before and after, the wrapper's read is restored, and the identical `atlas` retry in the same child printed the real atlas.

**Suite status.** The clean unbuffered full suite (`suite1766`, `runs/iteration1766-c170-journey/suite-1766.log`) is still in progress — 11 files passed with no FAIL at record time — and is not claimed complete.

**Next.** 1768 is the final interval start: canonical background proof — raw streams, installed failing sink with zero attempts and independent positive controls, measured successful-end module inventory — then the review.

**Limits.** PORT_ONLY read-only atlas; the fault child is a real ordinary process but its injected reader failure is a callable simulation, not a native observation.
<!-- /re-report -->

<!-- re-start {"iteration": 1768, "iteration_id": "Iteration1768", "cycle_id": "RE-C170", "started_utc": "2026-11-07T07:12:57.577491+00:00"} -->

<!-- re-report {"iteration": 1768, "iteration_id": "Iteration1768", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "046f915b4f4d389706791f6118503faca3eb905082dcac1a3db5d42db9773544"} -->
Iteration1768 recorded the scoped background proof; no product change.

**Sink-installed consumer.** A canonical child (`runs/iteration1768-c170-proof/modules_child.py`) ran the ordinary atlas consumer with the retained failing sink installed (`PYTHONPATH=runs/iteration1727-c163-atomic/sink`, `ATOMIC_DESKTOP_LOG=runs/iteration1768-c170-proof/attempts.log`): exit 0, empty stderr, **150 modules, no forbidden module**, one real atlas block, and the attempt log was never created — zero desktop attempts.

**Canonical children.** The writer child and the fault child also ran under the sink with zero attempts: the writer saved 2056 bytes; the fault child consumed its one injected refusal, kept state equal and restored the read.

**Positive controls.** The independent `prove_desktop_guard.py` run passes with `all_guarded=true` and `one_independent_attempt_per_control=true` over all eleven cases — Tk, Toplevel, screen_grab, SetForegroundWindow, cached_foreground, keybd_event, SendInput, BlockInput, mouse_event, SetCursorPos, SetWindowPos — so the sink demonstrably fires when a desktop entry point is touched.

**Suite status.** The clean full suite (`suite1766`) is still in progress — 11 of 80 files passed, no FAIL, at roughly 1.5 files per minute — and is not claimed complete.

**Review.** The interval is 4/4 spent; the review decides the cycle outcome with the atlas command delivered, the journey and resume children proven, and the background proof recorded.

**Limits.** The sink and controls are the retained project harness; their results are background-process facts, not native-game evidence. No native map, discovery, travel or graphical parity claim.
<!-- /re-report -->

<!-- re-start {"iteration": 1769, "iteration_id": "Iteration1769", "cycle_id": "RE-C170", "started_utc": "2026-11-07T07:23:32.609893+00:00"} -->

<!-- re-report {"iteration": 1769, "iteration_id": "Iteration1769", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "171ae5714c24f142f0176ae987d740829f4c0422d4337029c8bf968f8c2b4f33"} -->
Iteration1769 closed the three r2 acceptance gaps with tests and a stream manifest.

**Read neutrality.** `test_atlas_leaves_full_live_state_unchanged_around_each_read` compares the full `_transition_snapshot` before and after one `atlas` read at a closed boundary, repeats the comparison with a page open, and saves, reads across an atlas read and compares the checkpoint bytes.

**Callable restoration and continuation.** `test_atlas_fault_restores_the_exact_callable_and_retries_then_continues` captures the bound `read`, injects a one-shot failure of the exact `sdb\user_interface.sdb` read, verifies the same child's identical `atlas` retry succeeds, identity-checks the restored callable, and shows authored continuation (page `7631`) in that child.

**Streams and identities.** `runs/iteration1769-c170-gaps/streams.py` produced `manifest.json`: writer, reader and fault children each with pid, argv, cwd, return code, and byte counts plus sha256 for stdin, stdout and stderr (all clean); the consumed member's before/after digest is unchanged; the checkpoint identity is 2085 bytes with SHA-256 `48bcb76c…`.

**Verification.** `tests/test_placed_terminal.py` runs **64 tests OK** (floor 62→64).

**Environment note.** The untouched `test_dialogue_placement.py` reached 15 of 30 "ok" in about twenty minutes standalone and was stopped, so the earlier full-suite stall is corpus runtime rather than a deadlock and is unrelated to the atlas change.

**Next.** 1770 is the interval's last start; the review then decides whether the r2 gaps are closed and the cycle can close.

**Limits.** No native map, discovery or travel claim; the injected read failure remains a callable simulation inside a real ordinary process.
<!-- /re-report -->

<!-- re-start {"iteration": 1770, "iteration_id": "Iteration1770", "cycle_id": "RE-C170", "started_utc": "2026-11-07T07:32:21.634662+00:00"} -->

<!-- re-report {"iteration": 1770, "iteration_id": "Iteration1770", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "1c2ed25f1186bb9cf32246d52d5136b23ae6debb08e5649d73a93ddc88e6901f"} -->
Iteration1770 pinned the no-fuzzy atlas boundary; no behaviour change.

**Exact-only regression.** `test_atlas_marks_only_an_exact_pin_and_never_fuzzily_matches` shows that a pin level matched case-insensitively marks the exact pin, while near variants — a leading or trailing space, an appended character, a truncated level — print "no exact pin" and never the pin. The atlas therefore cannot fuzzily attach a region pin to a near-matching session level.

**Verification.** `tests/test_placed_terminal.py` runs **65 tests OK** (floor raised 64→65).

**Full-suite status.** The first attempt did not start — its log directory was missing, so the redirect failed before any test ran. After creating the directory a fresh unbuffered run (`suite1770b`, log `runs/iteration1770-c170-boundary/suite-1770.log`) is in progress: 11 files passed with no FAIL at the last sample. It is not claimed complete because the corpus files run very slowly here; the untouched `test_dialogue_placement.py` needed more than twenty minutes for half its tests in a prior standalone measurement.

**Cycle state.** All four acceptance groups are addressed on the recorded evidence — sourced atlas output, live journey consumer with byte-identical checkpoints, distinct-process resume with restored 532 and no replay, and the scoped background proof — with the full-suite completion honestly reported as environment-limited.

**Limits.** No native map, discovery, route or travel claim; desktop remains paused.
<!-- /re-report -->

<!-- re-start {"iteration": 1771, "iteration_id": "Iteration1771", "cycle_id": "RE-C170", "started_utc": "2026-11-07T07:45:13.256506+00:00"} -->

<!-- re-report {"iteration": 1771, "iteration_id": "Iteration1771", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "f71f9d3a2eec5bd9d8b3bb4cb27a96358c48a8db7f68f6afa8764cd355b4511e"} -->
Iteration1771 replaced the misleading recovery claim with an honest sequence and extended neutrality to the whole live state; no behaviour change.

**Recovery.** `test_atlas_fault_restores_the_exact_callable_and_retries_then_continues` fails the exact consumed edge (`session.sdb.read` for `sdb\user_interface.sdb`) through a wrapper that never self-repairs. The session prints the named refusal with owner and committed state unchanged. The edge is then restored to the **exact real callable** and identity-checked with `is`, after which the identical `atlas` command succeeds in the same session and authored continuation reaches page `7631` with no residual refusal.

**Command-state neutrality.** The journey neutrality test now compares the **full** `_transition_snapshot` (checkpoint path excluded) between the plain and atlas sessions, alongside the already-required byte-identical checkpoints.

**Verification.** `tests/test_placed_terminal.py` runs **65 tests OK**.

**Suite status.** The full run remains at 11 of 80 files; the untouched corpus file `test_dialogue_placement.py` is the bottleneck. It is not claimed complete, and the prior review stated that suite incompletion alone does not block bounded acceptance.

**Next.** 1772 is the interval's last start; the review then decides closure.

**Limits.** No native map, discovery or travel claim; the injected failure remains a callable simulation inside a real ordinary session.
<!-- /re-report -->

<!-- re-start {"iteration": 1772, "iteration_id": "Iteration1772", "cycle_id": "RE-C170", "started_utc": "2026-11-07T07:50:56.590882+00:00"} -->

<!-- re-report {"iteration": 1772, "iteration_id": "Iteration1772", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "19e70140383a6a7f24a149695521f5b8a4c584123d1707bd756aaf2fc03b41c8"} -->
Iteration1772 ran the corrected recovery as a real child process under the retained desktop sink and completed the r3 interval.

**Real-child proof.** `runs/iteration1772-c170-proof/recovery_child.py` exited 0 with both commands returning 0. The first run produced exactly one named atlas refusal and no atlas block. The consumed edge was then restored to the exact real callable (identity checked), and the identical retry printed one atlas block with no refusal and reached continuation page `7631`. The owner stayed `None`, the consumed member digest was unchanged (8641 bytes, `553bcd…`), 150 modules loaded with no forbidden module, and the attempt log was never created — zero desktop attempts. stderr was empty.

**Combined evidence.** With the 65-test terminal suite and the full-state journey neutrality comparison, the r3 gaps are addressed: read neutrality, honest restoration before the retry, and attributable background evidence.

**Next.** Review due; 1773 follows the decision.

**Limits.** No native map, discovery, route or travel claim; the injected failure remains a callable simulation inside a real ordinary process.
<!-- /re-report -->

<!-- re-start {"iteration": 1773, "iteration_id": "Iteration1773", "cycle_id": "RE-C170", "started_utc": "2026-11-07T08:00:51.204640+00:00"} -->

<!-- re-report {"iteration": 1773, "iteration_id": "Iteration1773", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "70b1e23610e1d17f265a2f98412ab0081ad19473de36cee4abd9d6f35f1f0ecb"} -->
Iteration1773 proved all four r4 gaps in a single real child under the retained sink (`runs/iteration1773-c170-r4`).

**Every-command snapshots.** A stream tee snapshots the whole supported state at each prompt. The plain and atlas journeys produce equal snapshot sequences (seven versus nine boundaries); every atlas command is a no-op, so neutrality holds at every command boundary, not just at the end.

**Earned-owner recovery.** After `7629` earns the Hero owner, the exact consumed edge fails once: one named refusal, owner and state unchanged. The edge is restored to the exact real callable (identity checked), and the identical retry prints one atlas block with zero refusals and page `7631`, with the earned owner preserved.

**Raw product streams.** `.in` and `.out` files exist for all five runs with byte counts and SHA-256 recorded in the manifest; stderr is empty.

**Complete attribution.** pid, ppid, argv, cwd, executable, Python and platform versions, `PYTHONPATH`, `ATOMIC_DESKTOP_LOG`, the sink module and file, and the attempt log's absence are recorded. Before any save there are 153 modules and no forbidden module. The supported save path lazily imports the renderer font helper identically with and without atlas (182/182), and both checkpoints are byte-identical (2056 bytes, `b7cdbc…`). The consumed member digest is unchanged.

**Next.** 1774 is the interval's last start; the review then decides closure.

**Limits.** No native map, discovery, route or travel claim; the injected failure remains a callable simulation inside a real ordinary process.
<!-- /re-report -->

<!-- re-start {"iteration": 1774, "iteration_id": "Iteration1774", "cycle_id": "RE-C170", "started_utc": "2026-11-07T08:05:08.620810+00:00"} -->

<!-- re-report {"iteration": 1774, "iteration_id": "Iteration1774", "cycle_id": "RE-C170", "outcome": "partial", "body_sha256": "b20505c9028b3aa0df608cdd6f5efd5526c0b820ab06a5a007aa06319d9f44d7"} -->
Iteration1774 translated the child proofs into permanent regressions; all ten cycle starts are now consumed.

**Every-command neutrality.** `test_atlas_leaves_every_command_boundary_unchanged` snapshots the whole supported state at every prompt. The plain and atlas journeys produce equal snapshot sequences once the atlas commands are removed, and every atlas command is proven a no-op — neutrality holds at each command boundary.

**Earned-owner recovery.** The recovery test now earns the Hero owner first. The exact-edge failure produces one named refusal with owner and committed unchanged; the edge is restored to the exact real callable and identity-checked before the identical retry; the retry prints one atlas block and page `7631`, and the owner remains the earned one.

**Verification.** `tests/test_placed_terminal.py` runs **66 tests OK** (floor 65→66).

**Status.** Ten of the maximum ten starts are consumed. Only honest closure and re-selection remain; the accepted scope is the read-only packaged atlas inside the placed terminal with every-command state neutrality, earned-owner recovery and attributed raw-stream evidence.

**Limits.** No native map, discovery, route or travel claim; the corpus-suite completion is environment-limited and is not claimed.
<!-- /re-report -->
