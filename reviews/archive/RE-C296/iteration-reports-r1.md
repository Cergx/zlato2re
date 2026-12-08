<!-- re-reports {"cycle_id":"RE-C296","revision":1,"review_baseline":2139,"N":3,"latest_review":"reviews/review-RE-C295-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C296 r1/G5/N3 — bounded returned-journey persistence;
baseline/review baseline 2139; first 2140, review by 2142 before 2143.

<!-- re-start {"iteration": 2140, "iteration_id": "Iteration2140", "cycle_id": "RE-C296", "started_utc": "2026-11-18T12:16:36.841560+00:00"} -->

<!-- re-report {"iteration": 2140, "iteration_id": "Iteration2140", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "aea801a7247d03b8d9a4bc2613e136ab8e0a58e410087816d594d9b08a68468d"} -->
# Iteration2140 — Save and resume the earned return to l1_2

The actual returned journey reached `L1_2_e_L1_1` (312,302; Player3750,2722) after reverse Take. Before the change, Save refused first on the applied 12px lattice and then in the schema16 walker codec (`journey walker identity is unsupported`). The new schema19 profile `calculated-placed-returned-journey-walk-closed-progress-v1` accepts only that packaged entry and exact walker, carries guardian3/Kotar1/MainQuest1, the exact Hero owner/requests/diary and the l1_3 restart origin, and deliberately does not apply the forward-entry lattice.

Save produced2912 bytes (SHA `bd908ae2…`). After Restart (fresh l1_3 at3354,643), a mutated wrong-entry document was refused without changing state, photo or bytes. A one-shot post-install `compose` failure restored the real callable before raising, retained the differing Restart frame/progress and status, and the identical document retried successfully. Load installed the exact entry and Player3750,2722, guardian3/Kotar1/MainQuest1, owner812/1000+1019/1, diary482 and two requests, page-free/stopped; offered priest page5224 reply was consumed with no duplicate effect. Restart again returned fresh l1_3, and the startup `walk_load_journey_position` method read the same document to the same entry/coordinates/committed state.

Focused real-Tk run OK90.439s; `test_placed_checkpoint` plus `test_farewell_walk_checkpoint` 27 tests OK87.275s. Artifact `c296-returned.json` SHA `6fbe88f7…`. PORT_ONLY; startup resume was method-level, not a new-process CLI run, and no native claim is made. UNMEASURED broadly.
<!-- /re-report -->
