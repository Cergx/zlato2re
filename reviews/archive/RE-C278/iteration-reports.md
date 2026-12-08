<!-- re-reports {"cycle_id":"RE-C278","revision":2,"review_baseline":2102,"N":3,"latest_review":"reviews/review-RE-C278-r1.md"} -->

# Active autonomous RE iteration reports

RE-C278 r2/G5/N3 — moving-ground snapshot Save and stopped Load into offered play.
Baseline2101; review baseline2102; next2103; review by2105 before2106.
Iteration2102 remains preserved below. Criterion2 is partial: the route stopped
at index2 of3 before completion, and exact pre-fault callback/scene/earned-state
comparisons were not established. R2 continues the same outcome; no report
reset, cycle closure or reporter. PORT_ONLY; native parity unknown; optimization
UNMEASURED.

<!-- re-start {"iteration": 2102, "iteration_id": "Iteration2102", "cycle_id": "RE-C278", "started_utc": "2026-11-17T16:40:07.148758+00:00"} -->

<!-- re-report {"iteration": 2102, "iteration_id": "Iteration2102", "cycle_id": "RE-C278", "outcome": "completed", "body_sha256": "b64200bbd72eb2995e0fee537a86dc52154df4ed749f7861801cec66844aba35"} -->
# Iteration2102 — Save the presented position during active movement

Journey Save is now admitted during an active **ground** route. It writes the existing earned l1_2 journey profile from the live presented Player XY and carried progress without reading or cancelling the motion token/callback. Actor routes and open pages retain their precise refusals.

In the held l1_2 journey the route was saved at3762,463/index1 with owner812/1000+1019/1 and diary482. A one-shot `os.replace` failure raised at the real writer publication boundary; the exact callable was restored, the sentinel `C278-SENTINEL` bytes remained unchanged, the same motion token stayed MOVING with its callback and XY, and no route was cancelled. Reinvoking the same Save wrote a 2871-byte document SHA256 `35a16b48843adb53fbeb34832dd7be547ee17cae1099f15f6c1898e934a3dbea` with profile `calculated-placed-journey-walk-closed-progress-v1`; the route subsequently advanced exactly one step to index2, with no duplicate completion.

Stop then Load restored3762,463 and the earned owner/diary from the saved document; the ordinary priest marker approach opened actual page5224 and its offered reply was consumed. Saving the active l1_3 route refused `earned l1_2 entry state` with the token preserved, and saving while the priest page was open refused without changing document bytes. The held panel retained Kotar, both exits, guardian scalar3, Inventory/Journal and Restart/fresh12711.

Stages: `runs/c255-acq-20261117T163747Z-11372-243900/exit-marker-shots/stages.json` SHA256 `e26cd6ebcbb28e18cfe8e80a242d048d0cdb958fd069e75ec13eb891b46e985d`; document as above; pixels01,01a,01a2,01b,02,02b,02c,02d,03–05. Changed held journey OK119.003s; affected C273/C271/C272 OK163.729s. PORT_ONLY earned journey profile only; no native/world-save semantics or mid-route callback state in the document. Full suite not rerun. UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 2103, "iteration_id": "Iteration2103", "cycle_id": "RE-C278", "started_utc": "2026-11-17T16:46:06.858347+00:00"} -->

<!-- re-report {"iteration": 2103, "iteration_id": "Iteration2103", "cycle_id": "RE-C278", "outcome": "completed", "body_sha256": "424b433bf2a1aecb4967835dfcb675c3fd692d742470bc8a11f55b52bf504a52"} -->
# Iteration2103 — completed route continuity after moving Save

The moving-Save boundary now retains the pre-fault callback identifier and the full immediate receiver. The one-shot `os.replace` failure restored the exact callable before raising while leaving the sentinel bytes, same motion token, same `after_id`, XY3762/index1 and the complete receiver unchanged.

After the successful retry, the same route completed to3786/index3 with exactly three step events for three plan steps and exactly one reached event, so no leg was duplicated or replayed. The saved 2871-byte journey document kept SHA256 `35a16b48843adb53fbeb34832dd7be547ee17cae1099f15f6c1898e934a3dbea`. A separate route was then stopped at its first presented position, and Load at the normal stopped boundary restored3762,463 with owner812/1000+1019/1 and diary482; the priest marker approach opened page5224 and consumed its offered reply. Saving an active l1_3 route still refused `earned l1_2 entry state` with the token intact; saving on an open priest page refused without changing document bytes.

Stages: `runs/c255-acq-20261117T164338Z-6988-754100/exit-marker-shots/stages.json` SHA256 `7934bf2b3c78cffcc11ae7e1a647e3818cdc86a888c73f1d167b39e54aaf33cd`; pixels01,01a,01a2,01b,02,02b,02c,02d,03–05. Changed held journey OK125.593s; affected C273/C271/C272 OK163.729s with no later product edits. PORT_ONLY journey profile only; no native/world-save semantics or callback state in the document. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
