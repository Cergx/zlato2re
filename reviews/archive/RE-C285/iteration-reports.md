<!-- re-reports {"cycle_id":"RE-C285","revision":1,"review_baseline":2115,"N":3,"latest_review":"reviews/review-RE-C284-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C285 r1/G5/N3 — moving exit journey snapshot; baseline2115;
next2116; review by2118 before2119.

<!-- re-start {"iteration": 2116, "iteration_id": "Iteration2116", "cycle_id": "RE-C285", "started_utc": "2026-11-17T20:53:50.124926+00:00"} -->

<!-- re-report {"iteration": 2116, "iteration_id": "Iteration2116", "cycle_id": "RE-C285", "outcome": "completed", "body_sha256": "25a9dce5d62813ca1e8d7c482157e5b966e3827643a5b5fe6b3b202a0a640604"} -->
# Iteration2116 — Moving exit journey snapshot

`journey_save` now permits a MOVING exit approach in addition to ground and actor motion. It writes the same validated journey identity and live walker; no exit goal, motion token or callback is serialized.

During the real `tg_exit_L1_1.scr` approach an `os.replace` fault left the C285 sentinel bytes and the semantic receiver unchanged while the exit token remained MOVING `after#93` at3846,583/index37. The immediate retry wrote a document at3954,919, a position actually presented later on the same route while Save ran; the same token remained active. The original route then produced exactly one `exit_handoff` to l1_1 at438,544, where the guardian's page2237 was genuinely offered.

Restart returned to the l1_3 origin; Load of the exact document then restored l1_2 at3954,919 with no page, MOVING token or unsolicited travel. An actual priest approach opened page5224 and consumed an offered reply. A fresh exit approach retained the C279 planning-fault/retry handoff, and the same scenario retained C283/C284 snapshots, C278 ground Save, open-page/unsupported refusals and Restart/fresh play.

Stages: `runs/c255-acq-20261117T204749Z-14648-334200/exit-marker-shots/stages.json` SHA256 `e53c8fd4f8956252ace8b0e3db68e8af94cb3e7e4c3029c5978603e0a207b376`. One held journey OK345.981s. PORT_ONLY finite checkpoint; Save can capture a later presented route position than the pre-call sample, Load occurs through the supported Restart origin, and no native save/world/motion parity is claimed. UNMEASURED.
<!-- /re-report -->
