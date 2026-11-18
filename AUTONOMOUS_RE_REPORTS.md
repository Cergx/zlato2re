<!-- re-reports {"cycle_id":"RE-C295","revision":2,"review_baseline":2138,"N":1,"latest_review":"reviews/review-RE-C295-r1.md"} -->

# Active autonomous RE iteration reports

RE-C295 r2/G4/N1 — scheduled exit handoff recovery;
baseline 2137; review baseline 2138; next and review 2139 before 2140.

<!-- re-start {"iteration": 2138, "iteration_id": "Iteration2138", "cycle_id": "RE-C295", "started_utc": "2026-11-18T10:49:43.055962+00:00"} -->

<!-- re-report {"iteration": 2138, "iteration_id": "Iteration2138", "cycle_id": "RE-C295", "outcome": "completed", "body_sha256": "f113f1703ebd08130341fd818da605ad3e1c5cbfb467b4e4523ba5aa623630b2"} -->
# Iteration2138 — Scheduled exit handoff survives destination preparation failure

The held earned l1_2 session selected authored `tg_exit_L1_1.scr` and ran a positive-step Approach through `walk_exit_select`. With the product unchanged, a one-shot compose failure conditioned on `session.level == 'l1_1'` left the destination model installed, the stale source photo visible, a premature `exit_handoff` event, an escaped callback exception, and a retry refused with `selected exit is no longer in the current scene`.

`journey_finish_exit` now snapshots the source transition/level/scene/walker before the handoff, prepares the destination frame before publishing `exit_handoff`, and on first destination-compose failure restores the source state, records `exit_handoff_refused`, and shows a visible refusal at the retained source endpoint3954,2647 without redrawing over the source image. The same selected Approach retries without walking, publishes one `exit_handoff` to l1_1, and offered guardian page2237/reply2238 commits `CryindgGuard_povtor=3.0` with one bracelet, `Kotar_povtor=1.0`, `L1_Svetlograd_s1_MainQuest=1.0` and diary root482 intact.

An unfaulted `C295_NORMAL=1` run also publishes one handoff and consumes guardian reply2238. Artifacts: defect `c295-defect.json` SHA `46b428c6…`, repaired `c295-repaired.json` SHA `5aaf9595…`, normal `c295-normal.json` SHA `80c1cb8f…`. Runs OK47.651s/54.455s/53.036s. PORT_ONLY; source rollback reuses the existing transition snapshot plus scene/walker refs, no generalized transaction or native claim. UNMEASURED broadly.
<!-- /re-report -->

<!-- re-start {"iteration": 2139, "iteration_id": "Iteration2139", "cycle_id": "RE-C295", "started_utc": "2026-11-18T10:59:34.696923+00:00"} -->

<!-- re-report {"iteration": 2139, "iteration_id": "Iteration2139", "cycle_id": "RE-C295", "outcome": "completed", "body_sha256": "efd3c996252e97d16624daf2ce73237c3d0e81bba6a2d786aea1e724c991432f"} -->
# Iteration2139 — Refusal and arrival receiver equality

The repaired C295 run now captures the full inspect snapshot at the source-endpoint destination-preparation refusal and again at l1_1 arrival before any guardian selection or interaction. `current_owner`, `committed_overrides`, `quest_requests`, `calculated_diary` and `calculated_diary_rows` are equal between the two snapshots. The refusal remains at l1_2 source3954,2647 with the retained source photo and `exit_handoff_refused` but no `exit_handoff`; the retry publishes exactly one handoff to l1_1 before the guardian step. The later guardian reply still commits `CryindgGuard_povtor=3.0` while `Kotar_povtor=1.0` and `L1_Svetlograd_s1_MainQuest=1.0` remain.

Artifact `c295-repaired.json` SHA `5deb9a8a891023da4d68a3430ca21830b376d6269022c247e5214358a4551b8b`; run OK55.084s. Test-only, no product change. PORT_ONLY; no native/general atomicity claim. UNMEASURED broadly.
<!-- /re-report -->
