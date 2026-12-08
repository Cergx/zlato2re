<!-- re-reports {"cycle_id":"RE-C255","revision":6,"review_baseline":2057,"N":3} -->

# Active autonomous RE iteration reports

RE-C255 r6/G5/N3 — SAME graphical earned journey persistence, REVISE_APPROACH.
Baseline2052; review_baseline2057; next2058/review by2060 before2061; hard max10.
FIVE COMPLETED2053–2057 starts/reports below remain verbatim; no failed/
interrupted/late start disclosed. Cycle5/10/five ceiling starts remain.
No reset/close/reporter. Parent verifies bridge/revision, aligns STATE, revise
NOT activate. Review: reviews/review-RE-C255-r5.md.

Accepted r5: explicit reader drives writer if pair absent, order-independent;
writer collision checks before root/focus/input/capture; unique retained pair.
Full progress/pixels/explicit Save/recovery/priest/Restart remain supported.
Correction2057: claimed dead unlink removal is false; unreachable if-exists/
os.unlink remains at565–566 after assertFalse563 on the unique acquisition path.
No observed canonical overwrite; pre-root collision fix remains accepted.
Remove that dead branch, reconcile claim, no new desktop proof requirement.
Preserve all acquisitions. C254 PARTIAL/frozen; earlier verdicts unchanged.
PORT_ONLY; native parity UNKNOWN; full suite unrun; UNMEASURED; project_complete:false.
Factual corrections in STATE/new report, never rewrite canonical bodies.

<!-- re-start {"iteration": 2053, "iteration_id": "Iteration2053", "cycle_id": "RE-C255", "started_utc": "2026-11-16T06:13:54.185020+00:00"} -->

<!-- re-report {"iteration": 2053, "iteration_id": "Iteration2053", "cycle_id": "RE-C255", "outcome": "completed", "body_sha256": "bf6e6b4051d246f9b9b3d8e2e607b858b8693e2ec2280ca889d58e1044e4a97d"} -->
# Iteration2053 — graphical schema16 Save, Load and resume

The shared journey panel now has a checkpoint path entry and Save/Load controls bound to the same `PlacedTerminalSession`. Save at the UI-earned closed L1_2 arrival wrote a 2871-byte `calculated-placed-journey-walk-closed-progress-v1` document. A patched `os.replace` failure left the existing document bytes unchanged and showed `Journey save refused: injected writer preparation failure`; the identical retry saved. Restart returned page-free l1_3/3354,643 with empty owner/scalars/requests/diary/rows.

A patched `decode_journey_walk_checkpoint` failure during Load left the empty session and document bytes unchanged, showed `Journey load refused: journey walker diary source refused: injected reader preparation failure`, and the identical retry loaded destination walker 3714,463. `journey_load` restores the finite session snapshot on refusal and rejects an open-page load through the existing session guard.

`l1_3 --resume-checkpoint` now detects the schema16 profile and loads it into the panel session rather than the old Kotar loader. A distinct fitted graphical launch with that same document opened page-free at 3714,463; List speakers-derived `L0.P741_priest1` offered Page5224 and reply568; Inventory showed reference1019; Journal showed root482; Restart returned3354,643 and fresh Kotar page16546.

Screenshots and boundaries: `runs/tk-journey-c255-save` and `runs/tk-journey-c255-resume`. Save refusal, load refusal, destination, priest, Inventory, Journal, Restart and fresh screenshots are retained. Resume boundary records start `[3714,463]`, owner, requests, diary482 and one row.

Limits: PORT_ONLY; widgets/direct callbacks are not physical input; Inventory/Journal are text readouts. The distinct resume is a second fitted launch in the same test process, not a separate OS process. Native/world-save parity unclaimed. Tests: gated4/4 in36.040s; combined13 collected/3 UI skips/10 OK in70.568s. Full suite unrun; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2054, "iteration_id": "Iteration2054", "cycle_id": "RE-C255", "started_utc": "2026-11-16T06:31:35.962842+00:00"} -->

<!-- re-report {"iteration": 2054, "iteration_id": "Iteration2054", "cycle_id": "RE-C255", "outcome": "completed", "body_sha256": "0adf8298cac5557f34882e76f9f471481a5af8bfe9e0023c894eeceb4a377b7b"} -->
# Iteration2054 — fit the graphical persistence UI and prove the load boundary

The journey panel is now 1000x820 with a separate checkpoint-path row for Save/Load and a full action row. Retained screenshots show Open, Take exit, speaker entry, Go, List speakers, Inventory, Journal and Restart all visible; no controls are clipped. Load rollback now covers `area_key`/`seed`/`invocation_identity` and deletes an originally absent `_journey_origin_start` instead of restoring it as None.

The resume test now gates every action and capture with the existing STOP/owner/idle/foreground checks, raises the panel before capture, and writes a destination-panel PNG rather than the parent window. Its passive start and post-priest snapshots join all five fields (owner, committed scalars, ordered requests, calculated diary and localized rows) plus walker to the saved boundary. Start is 3714,463; the current priest closes and Inventory/Journal/Restart/fresh play remain.

Writer `os.replace` failure restores the real callable before raising; the arrival session projection is unchanged and existing document bytes are equal. The load fault now occurs at presentation preparation **after** the schema16 document installs: it restores the exact compose callable before raising, the empty committed session, old PhotoImage and offered-choice ids remain unchanged, and document bytes are equal; the identical retry loads destination and plays priest. Narrow open-page behavior remains the session guard.

Document: `runs/iteration2054-c255/journey-save.json`, 2871B, `calculated-placed-journey-walk-closed-progress-v1`. Artifacts: `runs/tk-journey-c255-r2-save` and `-resume`. Tests: gated4/4 in36.567s; combined13 collected/3 UI skips/10 OK in69.763s. PORT_ONLY; callbacks/widgets are not physical input, Inventory/Journal text, same-process second fitted launch, native/world-save parity unclaimed. Full suite unrun; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2055, "iteration_id": "Iteration2055", "cycle_id": "RE-C255", "started_utc": "2026-11-16T06:45:55.412439+00:00"} -->

<!-- re-report {"iteration": 2055, "iteration_id": "Iteration2055", "cycle_id": "RE-C255", "outcome": "completed", "body_sha256": "b1ee65fe1c8f797a9e4f79df52acef4f6895cb7d4fcc86a0bf0495f87f25750b"} -->
# Iteration2055 — honor explicit destination, gate resume effects, exercise narrow refusals

The journey panel now honors an explicitly supplied `--checkpoint-path` over resumed input; with no explicit path it keeps the journey default. The resume test asserts that exact path and saves the destination document (2871B schema16) through it. Resume panel focus, speaker-entry mutation, priest reply, path inspection and capture all pass fresh STOP/owner/120s-idle/foreground gates.

The visible route adds the narrow admitted-context refusals. On the open Kotar page, Save and Load both show the named `cannot ... while a page is open` refusal; the session projection, PhotoImage and choice widget ids are unchanged and no checkpoint file is created. At the closed arrival, an invalid `{}` profile Load shows a journey refusal; the session and bad-file bytes are unchanged. Normal Save/Load then proceeds.

The panel remains 1000x820 with separate path and action rows; screenshots show all controls. Writer prepublication and post-install presentation faults still restore the exact callable before raising, preserve document/session/photo/choice identity, and retry identically. Passive and post-priest five-field joins, destination panel pixels, priest/Inventory/Journal/Restart/fresh play remain.

New r3 artifacts: `runs/tk-journey-c255-r3-save`, `runs/tk-journey-c255-r3-resume`, `runs/iteration2055-c255/journey-save.json` and `resume-explicit.json`. Tests: gated4/4 in36.863s; combined13 collected/3 UI skips/10 OK in71.199s. PORT_ONLY; callbacks/widgets not physical input, Inventory/Journal text, second fitted launch same process, native/world-save parity unclaimed. Full suite unrun; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2056, "iteration_id": "Iteration2056", "cycle_id": "RE-C255", "started_utc": "2026-11-16T06:58:36.853986+00:00"} -->

<!-- re-report {"iteration": 2056, "iteration_id": "Iteration2056", "cycle_id": "RE-C255", "outcome": "completed", "body_sha256": "4907a962305b6f43ee4f553766f7bae29f7527280db48ee58813d3a3e3c16832"} -->
# Iteration2056 — unique paired acquisition and per-refusal presentation checks

The Tk persistence tests now allocate one unique per-process acquisition directory. The writer document, explicit-resume document, invalid profile, boundary JSON and all screenshots live under it; the writer fails before effects if its document already exists and no fixed canonical path is unlinked or overwritten. Path edits are gated before mutation.

Open-page Save and Load are now asserted immediately after each action: named page refusal, unchanged session projection, same PhotoImage, same offered-choice ids and no created file. The invalid-profile Load asserts the same presentation identities, unchanged `{}` bytes and the profile-specific `checkpoint has missing or unsupported fields` reason. Normal Save/Load follows.

The r4 acquisition is `runs/c255-acq-20261116T070213Z-20156-371700`; both documents are 2871B `calculated-placed-journey-walk-closed-progress-v1`. Passive/post-priest five-field joins, destination pixels, explicit Save, priest/Inventory/Journal/Restart/fresh play and the writer/post-install fault recovery remain.

Limits: PORT_ONLY; callbacks/widgets are not physical input; Inventory/Journal text; distinct resume is a second fitted launch in the same process; native/world-save parity unclaimed. Tests: gated4/4 in37.235s; combined13 collected/3 UI skips/10 OK in70.544s. Full suite unrun; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2057, "iteration_id": "Iteration2057", "cycle_id": "RE-C255", "started_utc": "2026-11-16T07:09:46.480180+00:00"} -->

<!-- re-report {"iteration": 2057, "iteration_id": "Iteration2057", "cycle_id": "RE-C255", "outcome": "completed", "body_sha256": "d8ee892625cf5ca1b09e766ab7a704a5fa1aaf3ed83a57dc968fda7ce0b1aece"} -->
# Iteration2057 — order-independent paired acquisition

The resume test now explicitly orchestrates the writer when its paired document is absent: running the reader alone drives the writer route in the same test process, then consumes that acquisition and retained boundary. It no longer depends on alphabetical method order or a stale fixed path. The reader-alone invocation passes 1/1 in33.940s; the full class also passes.

The writer reserves its unique acquisition before any Tk root: it fails if the boundary or document already exists, before focus/input/capture. The unreachable unlink of a fixed journey path was removed; no canonical input is deleted. The acquisition directory is created with `exist_ok=False`.

The r5 full acquisition is `runs/c255-acq-20261116T071156Z-11572-964400`; writer and explicit docs are both 2871B schema16. Full joins/pixels, explicit Save, priest/Inventory/Journal/Restart/fresh and the writer/post-install faults plus open-page/profile refusals remain.

Tests: gated4/4 in37.143s; combined13 collected/3 UI skips/10 OK in70.380s. PORT_ONLY; callbacks/widgets not physical input, Inventory/Journal text, second fitted launch same process, native/world-save parity unclaimed. Full suite unrun; UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2058, "iteration_id": "Iteration2058", "cycle_id": "RE-C255", "started_utc": "2026-11-16T07:20:54.265169+00:00"} -->

<!-- re-report {"iteration": 2058, "iteration_id": "Iteration2058", "cycle_id": "RE-C255", "outcome": "completed", "body_sha256": "77d4b7f162bc5dbfeb7a5db0422a9906583c770fc992f4d966e3340f373154a6"} -->
# Iteration2058 — remove the remaining dead fixed-path unlink

The last unreachable fixed-file `unlink(journey_path)` branch after the acquisition absence assertion is gone; grep finds no such deletion. The writer still asserts the unique acquisition document is absent before Tk root creation and never removes a fixed/canonical input.

Focused paired acquisition and narrow regressions were rerun: gated4/4 in37.026s; combined13 collected/3 UI skips/10 OK in70.583s. New acquisition `runs/c255-acq-20261116T072110Z-18428-38600`; all prior pairing/orchestration, pre-root reservation, UI refusals, full joins, fault recovery and play remain.

Correction: iteration2057's report claimed the dead unlink was removed, but this second unreachable branch remained; canonical 2057 bytes are preserved. PORT_ONLY; callbacks/widgets not physical input; Inventory/Journal text; native/world-save parity unclaimed. Full suite unrun; UNMEASURED.
<!-- /re-report -->
