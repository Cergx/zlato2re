<!-- re-reports {"cycle_id":"RE-C164","revision":1,"review_baseline":1728,"N":4} -->

# Active autonomous RE iteration reports

RE-C164 r1/G5/N4; baseline/review1728, cycle0/10/interval0/4, next1729/review by1732 AFTER authentic bridge verification, verify-transition/activate and ONE verified/acknowledged C163 closed-cycle reporter. NEW bounded travel-aware persistence for existing commander↔l10_2/P552 journey: verified saved level/target/entry, earned Hero and NONEMPTY commander overrides, ordinary Load after live changes, fresh resume and authored continuation. Planned, not implemented; original-profile destination refusal is deliberate, not a regression. BACKGROUND ONLY: no Tk/game/focus/input/capture or renewed desktop attempt; mode/STOP/owner/roles unchanged.

C163 finalr1 CLOSED COMPLETED: canonical COMPLETED1727/1728,2/10/final interval2/3/eight ceiling starts unused; all four ORIGINAL bounded atomic close/retirement groups supported. Final plan/full reports preserved verbatim at reviews/archive/RE-C163/task-plan-r1.md and iteration-reports.md; closure/reporter inputs/offline review there, review reviews/review-RE-C163-r1.md. Scope correction:1727 four fault children unguarded; only fresh/EOF plus all1728 children sink-proven, not blanket abstention. Recorded TOTAL929 includes8 skips;1728's “1729-test suite” phrase is a typo. Canonical evidence/reports unchanged.

C162 stays CLOSED PARTIAL with missing full-field scale1 graphical envelope; C155/C156/C159/C160/C161 COMPLETED and C157/C158 PARTIAL unchanged. Calculated PORT_ONLY; requests are diagnostics, no native parity or general saved world. Project incomplete; optimization UNMEASURED. No C164 start or report exists yet.

<!-- re-start {"iteration": 1729, "iteration_id": "Iteration1729", "cycle_id": "RE-C164", "started_utc": "2026-11-06T23:01:54.608405+00:00"} -->

<!-- re-report {"iteration": 1729, "iteration_id": "Iteration1729", "cycle_id": "RE-C164", "outcome": "completed", "body_sha256": "18d65891dfc267485872f7b3961a281863961efef7f21728a5b898b40a4cf1c5"} -->
Iteration1729 (RE-C164 r1/G5/N4, first start; begin `2026-11-06T23:01:54.608405+00:00`) implemented the travel-aware journey checkpoint in the shared placed core and smoke-tested it through real ordinary children.

**Before evidence (retained refusal).** The unchanged pre-1729 code refused a destination Save at `l10_2/(247,129)` with `the progress checkpoint supports only l93_4 at [103, 122] and l10_1 at [210, 125] in RL_5, not l10_2 at [247, 129] in RL_5; state unchanged.` after the ordinary route `7629 → dismiss → open → 7628 → 7632 → travel L10_2 → speaker 247 129 → 3285`; no checkpoint file was written.

**Implementation.** `replay/placed_checkpoint.py` gains `schema 4` / `calculated-placed-hero-journey-closed-progress-v1`: the identity now carries the exact packaged entry (`name/x/y/direction/source_level/script_name/target_level`), and its decode requires the caller-reconstructed identity plus the same bounded evaluation/session/resource blocks as the owner profile; `read_payload`/`document_profile` read the bounded bytes once. `replay/placed_session.py` selects the journey profile when a packaged travel entry is present, binds the resource blobs to the destination `.lvl`, the selected person's dialogue member and every exact `levels\<source>\scripts\<edge>.scr` copy, rebuilds the route from current packaged resources on load (single packaged edge between the levels, entry name/script/cell/facing equality, exactly one packaged placed person at the target), and dispatches resume by the document profile with an explicit live-context check. `PlacedSession.allow_journey` defaults `False`, so the graphical `l10_1` session refuses the profile by name; only `replay/placed_terminal.py` opts in. Guardian/schema3/owner documents keep their existing meanings.

**Ordinary-child smoke (`runs/iteration1729-c164-journey/attempt3-smoke/`).** Writer PID 21736: earned owner `7629`, committed `L12_Colonel_povtor=1`, travelled to `L10_2`, read the real P552 page `1620` (`Чего?`), replied `3285`, saved a 2006-byte journey document, then changed the live journey (reverse travel, commander `7644`, reply `7645` → `povtor=2`) and an ordinary `load` restored `l10_2` / `[247,129]` / `L10_2_e_L10_1` with the owner and `povtor=1`. Fresh reader PID (same bytes, before publication): resumed at `l10_2`, opened page `1620`, replied `3285`, reversed the packaged route, selected the commander at `7644` and replied `7645` to `povtor=2`; both children exited 0 with empty stderr.

**Checks.** Two new consumer-visible pins: the profile round trip with the graphical refusal (identity unchanged), and rejection of a tampered entry name or a target that is not a packaged person (state unchanged, nothing installed). The 1728 reader pin was migrated to the real `read_payload` edge, and the cross-level test now asserts the supported destination Save (two `povtor=1` saves, page `7644` instead of `7807`). `test_placed_terminal.py` 50 tests OK, `test_placed_checkpoint.py` 24 tests OK; `FLOORS` re-baselined 48→50 and re-verified through the runner; the full suite returned 933 tests OK with the 8 pre-existing skips, zero sink attempts, and `test_placed_terminal.py 50 tests OK` at the recorded floor (two unrelated modules print pre-existing `RAISE THE FLOOR` notes, left untouched).

**Limits.** Calculated PORT_ONLY for the bounded `l10_1` commander ↔ `l10_2` P552 route only: no native world/location/save parity, no graphical journey UI, no other destinations, no desktop operation. Committed quest/stage requests still refuse the progress checkpoint. C162's scale1 envelope stays unexecuted.
<!-- /re-report -->

<!-- re-start {"iteration": 1730, "iteration_id": "Iteration1730", "cycle_id": "RE-C164", "started_utc": "2026-11-06T23:56:54.978471+00:00"} -->

<!-- re-report {"iteration": 1730, "iteration_id": "Iteration1730", "cycle_id": "RE-C164", "outcome": "completed", "body_sha256": "e3ce934e5d3e754869a9809833af9465f20bd80b16dae5ea71d1b7423fdc7844"} -->
Iteration1730 (RE-C164 r1/G5/N4, second start; begin `2026-11-06T23:56:54.978471+00:00`) accepted the travel-aware journey through real ordinary children. No product code changed: the run verifies the 1729 profile end to end.

**Production and same-session restoration.** One child earned the source-backed owner (`7629` → `812/1000` + `532/1`), authored `L12_Colonel_povtor=1` (`7628`/`7632`), travelled `L10_2` with the packaged entry `L10_2_e_L10_1` at `(26,277)`/direction 7, read the real P552 page `1620` (`Чего?`), replied `3285` and saved the journey at `l10_2/(247,129)`. It then changed the live journey to `povtor=2` (reverse travel, page `7644`, reply `7645`) and an ordinary `load` restored `l10_2` / `[247,129]` / `L10_2_e_L10_1` with `povtor=1`, the same owner rows and no duplication; the continuation reopened page `1620`.

**Fresh-process restoration and later progress.** A distinct reader resumed that document before publication (startup page `1620`), travelled back, selected the commander at `7644`, chose `7645` (`povtor=2`) and its explicit Save rewrote the resumed document at `l10_1/(210,125)` with entry `L10_1_e_L10_2`. A second fresh reader resumed those exact bytes and opened the authored repeat page `7649` (the measured `povtor=2` page; `7807`/`7644` are the absent/`1` pages), then reached `L10_2` again; `quit` and EOF left the bytes untouched.

**Strict refusals and recovery.** An owner-profile document presented at a journey context, a truncated payload and a tampered entry name each refused by name with the whole session/checkpoint pair unchanged, and the real journey document still loaded afterwards. One injected journey-writer failure kept the previous bytes and one injected reader failure kept owner/place/path; each restored the exact callable and the identical command succeeded in the same still-running child. A tampered `--resume-checkpoint` exited 2 with empty stdout and a named stderr refusal, publishing nothing.

**Background envelope.** Nine children plus the 11 positive controls; every child carries an import-time guard record, records no Tk import and no desktop modules, and the sink log has zero attempts while the pins stayed equal (82). Verdict: `runs/iteration1730-c164-acceptance/verdict.json` (`all_cases_pass: true`).

**Harness history (retained, not product failures).** Earlier attempts aborted on a missing observer branch and space-joined commands; three later attempts revealed that the terminal adopts a resumed document path as its save path, so a second `--checkpoint-path` does not survive resume. The canonical attempt therefore uses a dedicated fault-writer (three saves: write, injected fault, identical retry) and lets the resumed reader rewrite its own document with new progress; that contract is recorded in the evidence limits.

**Limits.** Calculated PORT_ONLY for the bounded `l10_1` commander ↔ `l10_2` P552 route; no native world/location/save parity, no graphical journey UI, no desktop operation, and no full-suite re-run because the product is unchanged since the 933-test run in Iteration1729.
<!-- /re-report -->

<!-- re-start {"iteration": 1731, "iteration_id": "Iteration1731", "cycle_id": "RE-C164", "started_utc": "2026-11-07T00:04:17.868476+00:00"} -->

<!-- re-report {"iteration": 1731, "iteration_id": "Iteration1731", "cycle_id": "RE-C164", "outcome": "completed", "body_sha256": "870869b8f4e7edebb094ad8490644c2988b35aaef15bf04f2b1caa8beb8c5d00"} -->
Iteration1731 (RE-C164 r1/G5/N4, third start; begin `2026-11-07T00:04:17.868476+00:00`) pinned the one consumer-visible contract the 1730 acceptance discovered rather than invented: the terminal adopts the resumed document path as its save path, so a later explicit Save rewrites that same document.

**Measured contract.** `PlacedSession.resume` sets `checkpoint_path` to the resumed path for both the journey and the older profiles. In 1730 a second `--checkpoint-path` therefore did not survive resume, and the resumed reader's explicit Save rewrote its own document with new authored progress. Iteration1731 freezes that behaviour in `test_a_resumed_document_is_the_default_save_path`: resume journey A (saved at `l10_2/[247,129]/L10_2_e_L10_1`), travel back, select the commander page `7644`, choose `7645` (`povtor=2`), dismiss and `save`; the SAME file is rewritten to `l10_1/[210,125]/L10_1_e_L10_2` with `povtor=2`, printed as `(committed: L12_Colonel_povtor=2)`, and `checkpoint_path` is unchanged.

**Observability.** The pin was proved observing without touching the tree: a shadow copy of `placed_session.py` with the journey-branch `self.checkpoint_path = path` assignment deleted fails the pin on `checkpoint_path`, and the product SHA-256 is identical before and after (`runs/iteration1731-c164-contract/mutant-verification.json`).

**Checks.** `test_placed_terminal.py` 51 tests OK; `FLOORS` re-baselined 50→51 and re-verified through the runner's own comparison. Only a test file and the floor constant changed, so the product-wide result remains the 933-test suite from Iteration1729.

**Limits.** Calculated PORT_ONLY; no native or graphical claim. C164's four original acceptance groups were exercised in Iteration1730; the next checkpoint is the interval-end review (or an early achieved-outcome review). Desktop operations stay paused.
<!-- /re-report -->
