<!-- re-reports {"cycle_id":"RE-C296","revision":9,"review_baseline":2147,"N":1,"latest_review":"reviews/review-RE-C296-r8.md"} -->

# Active autonomous RE iteration reports

RE-C296 r9/G5/N1 — bounded returned-journey persistence;
baseline2139, review baseline2147; first2148, review by2148 before2149.

<!-- re-start {"iteration": 2140, "iteration_id": "Iteration2140", "cycle_id": "RE-C296", "started_utc": "2026-11-18T12:16:36.841560+00:00"} -->

<!-- re-report {"iteration": 2140, "iteration_id": "Iteration2140", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "aea801a7247d03b8d9a4bc2613e136ab8e0a58e410087816d594d9b08a68468d"} -->
# Iteration2140 — Save and resume the earned return to l1_2

The actual returned journey reached `L1_2_e_L1_1` (312,302; Player3750,2722) after reverse Take. Before the change, Save refused first on the applied 12px lattice and then in the schema16 walker codec (`journey walker identity is unsupported`). The new schema19 profile `calculated-placed-returned-journey-walk-closed-progress-v1` accepts only that packaged entry and exact walker, carries guardian3/Kotar1/MainQuest1, the exact Hero owner/requests/diary and the l1_3 restart origin, and deliberately does not apply the forward-entry lattice.

Save produced2912 bytes (SHA `bd908ae2…`). After Restart (fresh l1_3 at3354,643), a mutated wrong-entry document was refused without changing state, photo or bytes. A one-shot post-install `compose` failure restored the real callable before raising, retained the differing Restart frame/progress and status, and the identical document retried successfully. Load installed the exact entry and Player3750,2722, guardian3/Kotar1/MainQuest1, owner812/1000+1019/1, diary482 and two requests, page-free/stopped; offered priest page5224 reply was consumed with no duplicate effect. Restart again returned fresh l1_3, and the startup `walk_load_journey_position` method read the same document to the same entry/coordinates/committed state.

Focused real-Tk run OK90.439s; `test_placed_checkpoint` plus `test_farewell_walk_checkpoint` 27 tests OK87.275s. Artifact `c296-returned.json` SHA `6fbe88f7…`. PORT_ONLY; startup resume was method-level, not a new-process CLI run, and no native claim is made. UNMEASURED broadly.
<!-- /re-report -->

<!-- re-start {"iteration": 2141, "iteration_id": "Iteration2141", "cycle_id": "RE-C296", "started_utc": "2026-11-18T12:48:26.524913+00:00"} -->

<!-- re-report {"iteration": 2141, "iteration_id": "Iteration2141", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "c768d26ca22d9ec9b6c21c3a1909464c14a2fcd254ca6e0eb7799c89b71875a2"} -->
# Iteration2141 — Schema19 startup dispatch and old-reader order

Graphical startup previously sent the schema19 returned-journey document to the schema16 Kotar reader. Startup now recognizes `RETURNED_JOURNEY_PROFILE` in the initial identity prepass, the walker-profile gate, `walk_adopt_journey_entry` and the load dispatch. An actual terminal launch, `python replay/placed_terminal.py --walk --resume-checkpoint <schema19 doc>`, returned0 with `level=l1_2 target=[312,302]`, Walker3750,2722, `page null`, `resumed true` and entry `L1_2_e_L1_1`.

The schema16 `walk_load_journey_position` now checks for an open page before reading the payload again, restoring its old refusal ordering. `test_placed_checkpoint` plus `test_farewell_walk_checkpoint` passed27 tests in103.289s. The focused interactive run passed in92.089s and now compares the full saved owner/committed/requests/diary snapshots with the loaded state; artifact `c296-returned.json` SHA `a301eb13…`.

PORT_ONLY; the CLI startup check is terminal rather than a graphical window, and no native claim is made. UNMEASURED broadly.
<!-- /re-report -->

<!-- re-start {"iteration": 2142, "iteration_id": "Iteration2142", "cycle_id": "RE-C296", "started_utc": "2026-11-18T13:02:07.561244+00:00"} -->

<!-- re-report {"iteration": 2142, "iteration_id": "Iteration2142", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "58eb0af65e50726fc6662593efdd47732ecbc74fa5640daeff0a22566222cb0e"} -->
# Iteration2142 — Graphical schema19 startup and finite writer parity

The graphical consumer now recognizes the schema19 returned-journey profile in the `--play l1_3 --resume-checkpoint` detection and in `open_journey_panel`. An actual `input_play.play` run through the Open calculated journey button started at `l1_2`, entry `L1_2_e_L1_1`, Player3750,2722, page-free, `resumed`, with guardian3. The test passed in8.894s and recorded `c296-graphical-startup.json` SHA `327007d9…`.

The returned writer now rejects owner rows other than the exact earned owner and rejects a nonempty script ledger; Save passes the live ledger and returned Load installs the validated empty ledger. The focused route passed in90.494s and now checks exact wrong-file bytes after refusal, exact valid-file bytes before retry, and full post-priest owner/committed/requests/diary equality with the saved progress. Artifact `c296-returned.json` SHA `a53e7c37…`. Prior schema16 open-page ordering and27 checkpoint regressions remain green on the old readers; returned-only changes do not alter schema16/17.

PORT_ONLY; graphical startup uses an env-supplied retained document; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2143, "iteration_id": "Iteration2143", "cycle_id": "RE-C296", "started_utc": "2026-11-18T13:27:51.553710+00:00"} -->

<!-- re-report {"iteration": 2143, "iteration_id": "Iteration2143", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "3f537c0f368cdae1eb3cbeb8078596182dc2fdf3eb86d6711497f918f1d5c48e"} -->
# Iteration2143 — CLI routing and boundary evidence

`input_play.main(['--play','l1_3','--resume-checkpoint',doc])` now detects the journey-family profiles and forces the calculated journey branch rather than the port-only seed. A patched-capture test confirms `port_only_seed=None`, the exact resume path and nonempty dialogue pages; the resulting real Tk panel resumed at `l1_2` entry `L1_2_e_L1_1`, walker3750,2722, page-free, `resumed`, guardian3 (OK8.203s, artifact SHA `327007d9…`).

The focused lifecycle now captures the wrong-file preimage before Load and asserts it is unchanged after the named refusal; valid-file bytes are also unchanged at the reached prepare fault before retry. Post-priest owner/committed/ordered requests/diary are compared to the saved progress (OK90.455s, artifact `c296-returned.json` SHA `86b55529…`). The returned writer validates owner rows and rejects a nonempty script ledger, Save passes the live ledger, and returned Load installs the validated empty ledger; prior27 schema16/17 checkpoint regressions remain green.

Late begin disclosed: r4 code/test work began under the pending r3 review before the durable 2143 begin. PORT_ONLY; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2144, "iteration_id": "Iteration2144", "cycle_id": "RE-C296", "started_utc": "2026-11-18T13:43:56.420851+00:00"} -->

<!-- re-report {"iteration": 2144, "iteration_id": "Iteration2144", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "440c12e621c2a419738658e627ae92df7bad043dedfd1564cf0009eb0ef3c428"} -->
# Iteration2144 — Main routing and boundary controls

`resume_journey` is now defined in `main()` after CLI validation; the accidental reference inside the Kotar candidate helper is gone. The main-routing assertion now lives in the graphical startup test: `main(['--play','l1_3','--resume-checkpoint',doc])` routes `play` with `port_only_seed=None`, the exact document path and nonempty dialogue pages, and the real Open calculated journey panel resumed at l1_2/entry L1_2_e_L1_1/3750,2722, page-free, resumed, guardian3 (OK8.172s).

The focused route adds two controls: an open page refuses schema16 load before attempting a missing-file read, and the returned writer refuses a nonempty script ledger without creating a file. Wrong-file preimage bytes remain unchanged after refusal; valid bytes remain unchanged before retry; post-priest owner/committed/requests/diary equal the saved state. Focused run OK90.625s.

Late begin disclosed: r5 work began under the pending r4 review before durable 2144 begin. PORT_ONLY; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2145, "iteration_id": "Iteration2145", "cycle_id": "RE-C296", "started_utc": "2026-11-18T13:53:44.452155+00:00"} -->

<!-- re-report {"iteration": 2145, "iteration_id": "Iteration2145", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "ab0d490ac186f0ef6f1d28232b4252daf02c09cd55bd99d86672c90f3bb9efa8"} -->
# Iteration2145 — Graphical argv and scoped controls

The argv routing assertion now runs inside the graphical startup method after the retained document is configured: `main(['--play','l1_3','--resume-checkpoint',doc])` calls `play` with no port-only seed, the exact resume path and nonempty dialogue pages; the same test then opens the real panel at l1_2/entry `L1_2_e_L1_1`/3750,2722, page-free, resumed, guardian3 (OK9.117s).

The focused route adds the two remaining controls. With a page open, schema16 load refuses before reading the payload (`read_payload` call count0). A returned Save with a nonempty script ledger refuses while leaving pre-existing sentinel bytes exact. Wrong-file preimage bytes and valid bytes remain unchanged; post-priest owner/committed/requests/diary equal the saved state (OK90.415s). No product change in r6 beyond the r5 main routing.

Late begin disclosed for r6 work under the pending r5 gate. PORT_ONLY; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2146, "iteration_id": "Iteration2146", "cycle_id": "RE-C296", "started_utc": "2026-11-18T14:07:28.750650+00:00"} -->

<!-- re-report {"iteration": 2146, "iteration_id": "Iteration2146", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "e12645cae502282496b0ef2b505cb1832ed34705c278cc80eb0c7a0fb82facb1"} -->
# Iteration2146 — Real argv panel and UI Save refusal

The graphical startup test now calls `input_play.main(['--play','l1_3','--resume-checkpoint',doc,'--checkpoint-path',...])` directly with the real `play` path; only Tk root/mainloop creation is gated. It passed in8.800s and observed the returned placement l1_2/entry L1_2_e_L1_1/3750,2722, page-free, resumed, guardian3, artifact SHA `327007d9…`. No `play` mock and no separate direct `play` call remain.

The focused route now exercises the actual Save journey control with a nonempty script ledger: it refuses with `Journey save refused:` and leaves pre-existing sentinel bytes exact. Schema16 open-page loading still invokes `read_payload` zero times; wrong/valid boundary bytes and full post-priest progress remain checked (OK90.536s, artifact `c296-returned.json` SHA `922467a1…`). Closed schema16 positive single-read remains source- and regression-supported rather than a new live count.

Late begin disclosed for r7 work under the pending r6 gate. PORT_ONLY; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2147, "iteration_id": "Iteration2147", "cycle_id": "RE-C296", "started_utc": "2026-11-18T14:20:44.073230+00:00"} -->

<!-- re-report {"iteration": 2147, "iteration_id": "Iteration2147", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "0db25411182a2ddfb2a13ec80a199fe1b3a6eefe46d692f778836456983c439f"} -->
# Iteration2147 — Graphical byte binding and final controls

The real `input_play.main(['--play','l1_3','--resume-checkpoint',doc])` path now records the retained document SHA and decoded identity/committed, and the first installed panel must match the document entry/committed; the artifact also carries the full `print_inspect` installed snapshot. Run OK8.889s; artifact SHA `b10c66c4…`.

The focused route now performs the UI `Save journey` refusal only after a valid2912-byte returned file exists, with a nonempty ledger, and asserts those valid bytes are unchanged. It optionally loads a retained schema16 journey document after Restart and counts `read_payload` exactly once (level l1_2), complementing the open-page zero-read check. Run OK92.701s; artifact `c296-returned.json` SHA `da9b7eba…`.

No product change in r8. PORT_ONLY; documents are env-supplied retained files; no native claim. Optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2148, "iteration_id": "Iteration2148", "cycle_id": "RE-C296", "started_utc": "2026-11-18T14:34:53.785107+00:00"} -->

<!-- re-report {"iteration": 2148, "iteration_id": "Iteration2148", "cycle_id": "RE-C296", "outcome": "completed", "body_sha256": "aa35fda1b44782c946d092013dd65a7a0313f2ab74e78c05357a2a7ccba84a12"} -->
# Iteration2148 — Product-read bytes and same-path retry

The graphical argv test now wraps the product `read_payload`: during the real `main`→`play` launch it records four payload hashes, all `bd908ae2…`, exactly the retained document and the installed identity. Artifact `c296-graphical-startup.json` SHA `e1cdcb03…` carries the reader hashes, document and full installed inspect snapshot.

The UI Save refusal now runs against the existing valid2912-byte file and preserves it; restoring the ledger and invoking Save immediately on the same path then succeeds with `Journey saved 2912 bytes…`. The schema16 success path records `read_payload` exactly once and persists `schema16_read_count=1` in `c296-returned.json` SHA `f9de327f…`. Graphical run OK8.848s; focused run OK92.481s.

No product change in r9. PORT_ONLY; no native or whole-G5 claim. Optimization UNMEASURED.
<!-- /re-report -->
