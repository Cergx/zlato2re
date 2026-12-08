<!-- re-reports {"cycle_id":"RE-C438","revision":6,"review_baseline":2535,"N":1} -->

# Active autonomous RE iteration reports

RE-C438 r6/G4/N1 — publish byte-exact joined acceptance.
Baseline2528; review baseline2535; starts2529–2535 preserved (7/10); next2536,
review by2536. No failed, interrupted or unfinished start remains.

RE-C438 r5 is reviewed PARTIAL: the ordinary producer now executes
13497→9015→13499→close→open13503→dismiss→cave save, with distinct PIDs21440/18608,
schema23 checkpoint d77889d8..., exact current state, named refusals and 19 true
booleans. Declared stdout digests are LF-text hashes, not retained CRLF
file-byte hashes. The full ordered predicate, command-derived inspect counts,
strict exact state at every producer/reader boundary and mechanical source/
stderr/checkpoint reread joins remain incomplete. R5 changed no product and
recorded no focused test rerun. Native absent-root allocation remains
UNOBSERVED.

Default verifies `reviews/transitions/RE-C438-r5-to-r6.json`, records the pending
review, aligns STATE/NEXT, runs `verify-revision`, then `revise`. Do not activate,
reset REPORTS or dispatch a reporter. Preserve every start/report below verbatim
and all prior archives under `reviews/archive/RE-C438/`.

<!-- re-start {"iteration": 2529, "iteration_id": "Iteration2529", "cycle_id": "RE-C438", "started_utc": "2026-11-29T15:30:10.702024+00:00"} -->

<!-- re-report {"iteration": 2529, "iteration_id": "Iteration2529", "cycle_id": "RE-C438", "outcome": "partial", "body_sha256": "2d4cd78aece828308b3859c2de8d6307f36e72522278f28be02bc098ae0407eb"} -->
RE-C438 iteration2529: native stage-first contract pinned.

- Catalog 48/55/56; C794 three drain cases.
- Child-only notification implies no Diary row. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2530, "iteration_id": "Iteration2530", "cycle_id": "RE-C438", "started_utc": "2026-11-29T15:34:24.702285+00:00"} -->

<!-- re-report {"iteration": 2530, "iteration_id": "Iteration2530", "cycle_id": "RE-C438", "outcome": "partial", "body_sha256": "d67e10c76aeb50d3512fc5ec57bbcd245864fee66d1140ea59ff268364578220"} -->
RE-C438 iteration2530: bounded consumer implemented.

- Stage-complete and unknown-root allocation supported.
- Missing-child status1 ignored; child-only headers not diary rows.
- 88 tests OK127.084s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2531, "iteration_id": "Iteration2531", "cycle_id": "RE-C438", "started_utc": "2026-11-29T15:45:37.663794+00:00"} -->

<!-- re-report {"iteration": 2531, "iteration_id": "Iteration2531", "cycle_id": "RE-C438", "outcome": "completed", "body_sha256": "6e3ab83bc38ae5e147621eb8495069bc13829faf9f22c92c6e6e886054315fd6"} -->
RE-C438 iteration2531: ordinary acceptance.

- P251 root48/child56 registered; child55 absent.
- Diary installed but no localizable rows.
- 88 tests OK106.050s. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2532, "iteration_id": "Iteration2532", "cycle_id": "RE-C438", "started_utc": "2026-11-29T16:16:01.705064+00:00"} -->

<!-- re-report {"iteration": 2532, "iteration_id": "Iteration2532", "cycle_id": "RE-C438", "outcome": "partial", "body_sha256": "7ea3e2a77061d80c7662c6825aa7cd83f3cd8ed82e2ba5afb896bfdf673f4168"} -->
RE-C438 r2 iteration2532: absent-root fixture blocked.

- Unchanged-byte branch leaves existing-key oracle scope.
- Synthetic allocator/vtable extension hit unmapped fetch.
- No native absent-root result. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2533, "iteration_id": "Iteration2533", "cycle_id": "RE-C438", "started_utc": "2026-11-29T16:35:00.426237+00:00"} -->

<!-- re-report {"iteration": 2533, "iteration_id": "Iteration2533", "cycle_id": "RE-C438", "outcome": "completed", "body_sha256": "248038f67551c7b178a07eab8b1ef6470063c7c716daa6fd106dc937a8cced4f"} -->
RE-C438 r3 iteration2533: joined acceptance.

- Distinct producer/fresh reader PIDs.
- Schema23 checkpoint and named refusals.
- All 16 artifact assertions true. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2534, "iteration_id": "Iteration2534", "cycle_id": "RE-C438", "started_utc": "2026-11-29T16:50:43.142087+00:00"} -->

<!-- re-report {"iteration": 2534, "iteration_id": "Iteration2534", "cycle_id": "RE-C438", "outcome": "completed", "body_sha256": "2324ecf61ea5df0282eabb1cf7b824da1ac7fb84062adfbc5c57cb3a8d257807"} -->
RE-C438 r4 iteration2534: complete joined artifact.

- Raw stdout/stderr and parent/child PIDs retained.
- Non-vacuous ordered/exact assertions and 8 hashes.
- 19/19 assertions true. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2535, "iteration_id": "Iteration2535", "cycle_id": "RE-C438", "started_utc": "2026-11-29T17:00:25.478184+00:00"} -->

<!-- re-report {"iteration": 2535, "iteration_id": "Iteration2535", "cycle_id": "RE-C438", "outcome": "completed", "body_sha256": "059152769b8d1780c1862332b4f9098eb1145a6eb52f2d2177fa0aea41e8c290"} -->
RE-C438 r5 iteration2535: reopen joined artifact.

- Page13503 after close and before cave save.
- Separate raw streams/digests and exact inspect counts.
- 19/19 assertions true. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2536, "iteration_id": "Iteration2536", "cycle_id": "RE-C438", "started_utc": "2026-11-29T17:10:44.612426+00:00"} -->

<!-- re-report {"iteration": 2536, "iteration_id": "Iteration2536", "cycle_id": "RE-C438", "outcome": "completed", "body_sha256": "ce4e62428d49b76e4ec03bfd3fe0aed29cf555091ddc9e295cd626805a416264"} -->
RE-C438 r6 iteration2536: byte-exact artifact.

- Raw stream bytes and digests joined.
- Source/checkpoint rereads verified.
- 13/13 assertions true. PORT_ONLY.
<!-- /re-report -->
