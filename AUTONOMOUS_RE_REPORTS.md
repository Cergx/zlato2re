<!-- re-reports {"cycle_id":"RE-C226","revision":2,"review_baseline":1977,"N":4} -->

# Active autonomous RE iteration reports

RE-C226 r2/G2/N4 — packaged walk-admission producer.
Baseline/review1977;cycle0/10;next1978;review by1981/before1982.
RE-C225 CLOSED COMPLETED; durable start1977/canonical report
preserved verbatim in reviews/archive/RE-C225/iteration-reports.md.
No substantive work before verified activation and ONE acknowledged C225 reporter.
Packaged-or-ABSENT admission rows for every exercised context; >=1 bound held-main consumer through offered play. C226 r1 superseded-before-iteration.
Background only; desktop paused; STOP/mode/pause/owner/roles unchanged.

<!-- re-start {"iteration": 1978, "iteration_id": "Iteration1978", "cycle_id": "RE-C226", "started_utc": "2026-11-13T12:55:38.079339+00:00"} -->

<!-- re-report {"iteration": 1978, "iteration_id": "Iteration1978", "cycle_id": "RE-C226", "outcome": "completed", "body_sha256": "e166d8f13474df156e49170feae23348913d73fad7cde239bfa202d150cd4c0b"} -->
# Iteration1978 — packaged walk-admission producer

Added read-only `replay/walk_admission.py` and ran it on the disposable packaged archives. For five exercised walk contexts it emits exact-origin incoming entries and a footprint BFS to the target speaker.

Result: `l10_2` P552 is PACKAGED from `l10_1` entry `L10_2_e_L10_1` (26,277), 321 steps; `l10_2` P543 same entry, 126 steps; `l2_1` P55 PACKAGED from `l2_2_1` entry `L2_1_e_L2_2_1` (49,83), 228 steps. `fresh-l10-1-commander` is ABSENT (no packaged origin); `l2_2_1` Zemfira is ABSENT because `L2_2_1_e_L2_1` (32,94) is blocked under the current port footprint. Two ABSENT rows prove the manual anchors are not source-derived.

Outputs: `runs/iteration1978-c226/admission.json` and `admission.tsv`; command recorded in evidence1978. No existing consumer/movement changed; no native landing, occupancy or nearby-cell adjustment claimed. The 321/228-step routes are footprint-only and not yet consumed by a held main. PORT_ONLY; optimization UNMEASURED.
<!-- /re-report -->
