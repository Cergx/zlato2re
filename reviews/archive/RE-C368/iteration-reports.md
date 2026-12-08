<!-- re-reports {"cycle_id":"RE-C368","revision":1,"review_baseline":2281,"N":3} -->

# Active autonomous RE iteration reports

RE-C368 r1/G4/N3 — Walk from the palace-origin cave to the capital Commander.
Cycle/review baseline 2281; first 2282; review by 2284, before 2285.
Closed C367 reports: `reviews/archive/RE-C367/iteration-reports.md`.
No C368 start or report yet.

<!-- re-start {"iteration": 2282, "iteration_id": "Iteration2282", "cycle_id": "RE-C368", "started_utc": "2026-11-27T20:43:34.970240+00:00"} -->

<!-- re-report {"iteration": 2282, "iteration_id": "Iteration2282", "cycle_id": "RE-C368", "outcome": "partial", "body_sha256": "240bd08ff6a2f994e606c61d682d787a1c6399535096cefba2187bcfbe8eb2e6"} -->
RE-C368 r1 applied the bounded active-mask gate to the exact road-to-capital edge l10_5/tg_exit_L10_1.scr→L10_1. The ordinary --walk terminal now travels palace→cave→road→capital using three exit-go legs (158/251/114 real steps, each mask=hit), reaches Commander 7649/7651 and consumes 7651 with Colonel 2→1 while owner, P543 ledger, L06=41 and ordered P251 requests remain intact. A reached road mask-read failure retains XY (1134,1180) and carried state; the same command retries with zero extra steps and one L10_1_e_L10_5 (14,142,6) handoff.

Four focused tests OK in 21.738s. PORT_ONLY terminal; no native parity or desktop input.
<!-- /re-report -->

<!-- re-start {"iteration": 2283, "iteration_id": "Iteration2283", "cycle_id": "RE-C368", "started_utc": "2026-11-27T22:16:55.251196+00:00"} -->

<!-- re-report {"iteration": 2283, "iteration_id": "Iteration2283", "cycle_id": "RE-C368", "outcome": "partial", "body_sha256": "138ac019e5e2be41557590fb18a16fd0cec40e2d0165be9281f2995e790870ea"} -->
RE-C368 r2 strengthened the ordinary CLI proof: exactly four handoff publications across the earned run (palace entry, cave, road, capital), with the final Commander page closed and `last_reply=7651`. Four focused tests OK in 20.844s.

PORT_ONLY terminal; no native parity, desktop input or optimization claim. Review at 2284.
<!-- /re-report -->

<!-- re-start {"iteration": 2284, "iteration_id": "Iteration2284", "cycle_id": "RE-C368", "started_utc": "2026-11-27T22:56:40.437067+00:00"} -->

<!-- re-report {"iteration": 2284, "iteration_id": "Iteration2284", "cycle_id": "RE-C368", "outcome": "partial", "body_sha256": "925cc1b0f369d681bf1eda9f0c999829009fa758dbd8087bb0cbfd19cc61c6b9"} -->
RE-C368 r3 closes the N interval. The earned palace-origin cave visit now walks out through both live exit masks to the capital in the ordinary CLI, plays Commander 7649/7651, and preserves the authored scalars/ledger/requests. The reached road mask-read refusal retains the walked XY and owner/progress; the identical command retries with zero extra steps and one handoff. The CLI pins four total handoff publications and the closed final page. Four focused tests OK in 20.844s.

PORT_ONLY terminal proof; no native trigger/landing parity, desktop input or optimization claim. Review at N.
<!-- /re-report -->
