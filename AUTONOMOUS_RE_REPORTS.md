<!-- re-reports {"cycle_id":"RE-C374","revision":1,"review_baseline":2324,"N":3} -->

# Active autonomous RE iteration reports

RE-C374 r1/G2/N3 — Production moving-actor retarget through the actual Journey marker callback.
Cycle baseline 2324; no starts yet; next 2325; review/close by 2327.
C373 final plan/reports: `reviews/archive/RE-C373/task-plan-r2.md` and `reviews/archive/RE-C373/iteration-reports-r2.md`.
C373 closure/review: `reviews/archive/RE-C373/closure.json`, `reviews/review-RE-C373.md`.

<!-- re-start {"iteration": 2325, "iteration_id": "Iteration2325", "cycle_id": "RE-C374", "started_utc": "2026-11-28T05:14:49.824267+00:00"} -->

<!-- re-report {"iteration": 2325, "iteration_id": "Iteration2325", "cycle_id": "RE-C374", "outcome": "partial", "body_sha256": "43ca0745be05bcf0e81bb0cffd9fe45e07d94a7e676ddfeb5330052ce5a215aa"} -->
RE-C374 r1 located the production journey_marker_click callback and its moving-actor retarget gate and actor-choice restoration path. No distinct window-free Tk child, A→B retarget, B registration refusal/retry, stale-A rejection or P551 5077/568 proof was produced. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2326, "iteration_id": "Iteration2326", "cycle_id": "RE-C374", "started_utc": "2026-11-28T05:16:02.306803+00:00"} -->

<!-- re-report {"iteration": 2326, "iteration_id": "Iteration2326", "cycle_id": "RE-C374", "outcome": "partial", "body_sha256": "9607878cf0f939698d126e04d6865248da9d8c6d05458c8611c0612ca462ea9b"} -->
RE-C374 r2 confirmed journey_panel['image_label'] is bound to the same image label at input_play.py:8279 and reset at :8317; the moving-actor retarget gate requires a different actor at :7640. No distinct window-free Tk child or A→B/B-retry/stale-A/P551 proof was produced. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2327, "iteration_id": "Iteration2327", "cycle_id": "RE-C374", "started_utc": "2026-11-28T05:16:59.508861+00:00"} -->

<!-- re-report {"iteration": 2327, "iteration_id": "Iteration2327", "cycle_id": "RE-C374", "outcome": "partial", "body_sha256": "15803f11ded669899abcea28e9aeca3ff6b4acd46b70146caa0c62fc9c5f57d5"} -->
RE-C374 final interval located and statically verified the production journey_marker_click retarget gate and image_label binding. No distinct window-free Tk child, A→B retarget, B registration refusal/retry, stale-A rejection or P551 5077/568 proof. PORT_ONLY.
<!-- /re-report -->
