<!-- re-reports {"cycle_id":"RE-C289","revision":1,"review_baseline":2122,"N":3,"latest_review":"reviews/review-RE-C288-r2-close.md"} -->

# Active autonomous RE iteration reports

RE-C289 r1/G2/N3 — fresh-start native movement and interaction;
baseline2122; next2123; review by2125 before2126.

<!-- re-start {"iteration": 2123, "iteration_id": "Iteration2123", "cycle_id": "RE-C289", "started_utc": "2026-11-17T23:41:16.030482+00:00"} -->

<!-- re-report {"iteration": 2123, "iteration_id": "Iteration2123", "cycle_id": "RE-C289", "outcome": "partial", "body_sha256": "07e876ab1a2fc382d098632d45f0f5fcd71e4393903a3457dde63f7b2c413342"} -->
# Iteration2123 — Native fresh-start Kotar interaction without movement

The retained C227 fresh-start entry was reproduced in bounded disposable runs. The fresh start auto-opened Kotar's dialogue; pointer answer clicks advanced through the opening pages and the farewell page closed it. The TALK step detected the initial page before any click. Native player entity id22 remained at pixel3354,643/grid279,71 across every valid sample (69 in the movement9 run); ground clicks at650,430 and550,250 changed the camera/content but not the player. TALK then could not relocate the NPC. An arrow-key attempt lost the GX-Class window (`run233759` FAILED), and a right-click experiment behaved likewise; the experimental tool addition was reverted. No native movement was observed, so a movement-to-Kotar-interaction join remains unbound.

Artifacts: `movement8.json` SHA256 `d744a947001473bc17caf0d9e95f411d11146f01d3c0df28907aafe4566ca3b2`, `movement9.json` SHA256 `7195333f74d8a75297477e82fd1f21aa91ee34660faf6ec21eeb6a8d4a79e9b3`, `movement10.json` SHA256 `125407adcf765506cda62989a6a2416f3d98683b29e8f1be6ae987df85bbc859`. Disposable reset was true and no owned process remains.

The corresponding port consumer was exercised through its fresh packaged producer: entry/reply1/farewell tests 3 OK13.818s, opening Kotar pages16546/12711 and committing the authored bracelet/quest. Because the native movement contract was not established, no product correction was made; the missing join is native movement input, not a port mismatch. PORT_ONLY; no native input/timing/landing parity. The durable iteration begin was recorded after this substantive work and is disclosed. UNMEASURED.
<!-- /re-report -->
