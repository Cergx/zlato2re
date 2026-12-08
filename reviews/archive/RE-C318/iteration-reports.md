<!-- re-reports {"cycle_id":"RE-C318","revision":1,"review_baseline":2191,"N":3} -->

# Active autonomous RE iteration reports

RE-C318 r1/G5/N3 — Calculated Journey Load during scheduled ground or actor motion.
Baseline and review baseline 2191; first start 2192, review by 2194 before 2195.
C317 r1 and its completed start/report are preserved verbatim in `reviews/archive/RE-C317/`.

<!-- re-start {"iteration": 2192, "iteration_id": "Iteration2192", "cycle_id": "RE-C318", "started_utc": "2026-11-20T11:16:54.720972+00:00", "late_start": true} -->

<!-- re-report {"iteration": 2192, "iteration_id": "Iteration2192", "cycle_id": "RE-C318", "outcome": "completed", "body_sha256": "701ccd244c26353ce824fc9707d323431d21f8537bb1ebb96a93caab4274b9f7"} -->
# Iteration2192 — Moving ground and actor routes can Load

`journey_load` now permits an in-flight ground, actor or exit route. It stages the selected profile, clears both ground-goal slots before destination preparation, restores the session and goal on any refusal without a redraw, and retires the active token once only after successful preparation. Other motion kinds, stopped Load, open-page refusal and profile dispatch are unchanged.

The old product refused a moving ground Load with the stop-route guard while the token remained MOVING (`c318-prefix.json` SHA `be67f1…`). With the repair, a long positive ground route was Loaded while MOVING: the injected real photo-constructor refusal restored the source Player/scene/XY, token/index/`after#2`, exact photo identity/RGBA, goal, five progress fields and checkpoint bytes; the same token then advanced on its own. Retrying while still moving loaded the file's `[3846,583]`, stopped the old token with reason `loaded` and cleared its pending ID and both goals. A moving actor Go Load likewise loaded `[3846,583]` page-free with the old ID removed. From that loaded state the ordinary Priest marker/Go opened5224 and offered568 closed with earned owner/overrides/requests/diary/rows and bracelet1019/1 preserved.

Late begin disclosed: implementation/test preceded `begin --iteration 2192`, recorded before finish. Artifact `c318-moving-load.json` SHA `6d9db3e7…`; run OK attempt1 wall33.6 s. The prior moving-ground conflict test was migrated to the focused C318 contract. PORT_ONLY; generated gated Tk events. Optimization UNMEASURED.
<!-- /re-report -->
