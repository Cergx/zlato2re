<!-- re-reports {"cycle_id":"RE-C284","revision":2,"review_baseline":2114,"N":2,"latest_review":"reviews/review-RE-C284-r1.md"} -->

# Active autonomous RE iteration reports

RE-C284 r1/G5/N3 — closed post-dialogue journey snapshot; baseline2113;
next2114; review by2116 before2117.

<!-- re-start {"iteration": 2114, "iteration_id": "Iteration2114", "cycle_id": "RE-C284", "started_utc": "2026-11-17T20:23:17.858878+00:00"} -->

<!-- re-report {"iteration": 2114, "iteration_id": "Iteration2114", "cycle_id": "RE-C284", "outcome": "completed", "body_sha256": "1bd648805214ddab0bafa6cb45a0080fa471deb3675eb695c26e7850d5d9b820"} -->
# Iteration2114 — Closed post-dialogue journey snapshot

The journey Save now derives a validated packaged destination identity from the adopted l1_2 entry. It accepts either the entry target or a target that is currently one of this scene's speaker rows, and always serializes the packaged destination target with the live walker position. Load applies the same narrower rule: same adopted entry plus destination or current speaker target; an arbitrary same-level target is refused.

After consuming the priest's offered reply and closing the page, the live target was289,59 and the walker3546,487. A one-shot `placed_checkpoint.os.replace` fault left the C284 sentinel bytes unchanged; the immediate retry wrote the supported journey profile with identity target309,51, validated `L1_2_e_L1_3` entry and walker3546,487, plus the live committed/requests state. After a ground route changed position, Load restored3546,487 with identical committed and quest_requests, no page and no MOVING token; an actual priest approach then opened page5224 and consumed another offered reply.

The same held scenario retained the C283 actor-moving Save/writer fault/page5224/stopped Load, C278 ground Save and Stop, and the open-page Save refusal. One held journey OK299.917s; returned-commander persistence OK71.688s. `test_zzz_guardian_resume` still fails its pre-existing immediate actor-open/fault expectations because supported routes move asynchronously; the temporary test-only timing edits were reverted and are not claimed.

Stages: `runs/c255-acq-20261117T200237Z-14532-250400/exit-marker-shots/stages.json` SHA256 `44e5ab0d213a1f88dc4f24011bc15c788ecf21ca8e50285c1fef63b8d19d95f1`. PORT_ONLY finite checkpoint; unsupported-entry/profile not independently exercised; no native save/world parity. Full suite not rerun. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2115, "iteration_id": "Iteration2115", "cycle_id": "RE-C284", "started_utc": "2026-11-17T20:32:06.395371+00:00"} -->

<!-- re-report {"iteration": 2115, "iteration_id": "Iteration2115", "cycle_id": "RE-C284", "outcome": "completed", "body_sha256": "8bb444705404f64fa350cc6914e67945d4bf223d89b5b2c11f6d9aee2ad1294e"} -->
# Iteration2115 — Post-dialogue refusals and fault joins

The held post-dialogue consumer now compares the full live receiver around the post-dialogue writer publication fault, in addition to the unchanged sentinel bytes and exact retry. Two independently written unsupported documents were exercised through the real Load boundary: a declared unsupported profile and a package-geometry entry name mutation. Both were refused with the receiver unchanged, after which the valid path was restored.

The ground departure immediately before valid Load now asserts its actual REACHED endpoint and that it differs from the saved3546,487 position. Load then restores the saved position, committed map and quest_requests with no page or MOVING token, and a later actor approach consumes an offered reply. C283 actor-moving Save/page/stopped Load, C278 ground Save/Stop and the open-page Save refusal remained in the same scenario.

Stages: `runs/c255-acq-20261117T202659Z-14504-902800/exit-marker-shots/stages.json` SHA256 `b20d0e43fabe8a1501859f8fde612df4ba5813cf7be6af4065e78d87c3771bea`. One held journey OK301.490s; returned-commander persistence OK71.688s with no r2 product change. PORT_ONLY finite checkpoint; no native save/world parity. The known guardian-resume asynchronous expectation remains out of this cycle's scope. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
