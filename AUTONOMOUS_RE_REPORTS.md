<!-- re-reports {"cycle_id":"RE-C278","revision":1,"review_baseline":2101,"N":4,"latest_review":"reviews/review-RE-C277-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C278 r1/G5/N4 — moving-ground snapshot Save and stopped Load into offered play.
Baseline/review baseline2101; next2102; review by2105 before2106.
C277 CLOSED PARTIAL: both 2100–2101 starts and reports are preserved in
reviews/archive/RE-C277/. Actual actor Go replacement and its fault/retry
remain incomplete; no earlier partial verdict is promoted. PORT_ONLY;
native parity unknown; optimization UNMEASURED.

<!-- re-start {"iteration": 2102, "iteration_id": "Iteration2102", "cycle_id": "RE-C278", "started_utc": "2026-11-17T16:40:07.148758+00:00"} -->

<!-- re-report {"iteration": 2102, "iteration_id": "Iteration2102", "cycle_id": "RE-C278", "outcome": "completed", "body_sha256": "b64200bbd72eb2995e0fee537a86dc52154df4ed749f7861801cec66844aba35"} -->
# Iteration2102 — Save the presented position during active movement

Journey Save is now admitted during an active **ground** route. It writes the existing earned l1_2 journey profile from the live presented Player XY and carried progress without reading or cancelling the motion token/callback. Actor routes and open pages retain their precise refusals.

In the held l1_2 journey the route was saved at3762,463/index1 with owner812/1000+1019/1 and diary482. A one-shot `os.replace` failure raised at the real writer publication boundary; the exact callable was restored, the sentinel `C278-SENTINEL` bytes remained unchanged, the same motion token stayed MOVING with its callback and XY, and no route was cancelled. Reinvoking the same Save wrote a 2871-byte document SHA256 `35a16b48843adb53fbeb34832dd7be547ee17cae1099f15f6c1898e934a3dbea` with profile `calculated-placed-journey-walk-closed-progress-v1`; the route subsequently advanced exactly one step to index2, with no duplicate completion.

Stop then Load restored3762,463 and the earned owner/diary from the saved document; the ordinary priest marker approach opened actual page5224 and its offered reply was consumed. Saving the active l1_3 route refused `earned l1_2 entry state` with the token preserved, and saving while the priest page was open refused without changing document bytes. The held panel retained Kotar, both exits, guardian scalar3, Inventory/Journal and Restart/fresh12711.

Stages: `runs/c255-acq-20261117T163747Z-11372-243900/exit-marker-shots/stages.json` SHA256 `e26cd6ebcbb28e18cfe8e80a242d048d0cdb958fd069e75ec13eb891b46e985d`; document as above; pixels01,01a,01a2,01b,02,02b,02c,02d,03–05. Changed held journey OK119.003s; affected C273/C271/C272 OK163.729s. PORT_ONLY earned journey profile only; no native/world-save semantics or mid-route callback state in the document. Full suite not rerun. UNMEASURED.
<!-- /re-report -->
