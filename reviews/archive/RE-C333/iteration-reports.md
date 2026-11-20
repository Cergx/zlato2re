<!-- re-reports {"cycle_id":"RE-C333","revision":2,"review_baseline":2212,"N":1} -->

# Active autonomous RE iteration reports

RE-C333 r2/G5/N1 — Placed excursion persistence; enforce exact Hero rows.
Cycle baseline 2211; review baseline 2212; next and review by 2213 before 2214.
The closed C332 reports are archived verbatim in `reviews/archive/RE-C332/iteration-reports.md`.

<!-- re-start {"iteration": 2212, "iteration_id": "Iteration2212", "cycle_id": "RE-C333", "started_utc": "2026-11-20T21:28:55.998165+00:00"} -->

<!-- re-report {"iteration": 2212, "iteration_id": "Iteration2212", "cycle_id": "RE-C333", "outcome": "completed", "body_sha256": "186abeca9ee4783bbdd7335594ee98067bd786ab13161cb9bb79ba767e911121"} -->
C333 schema20 l10_5 checkpoint. Saved the closed P551 visit (2683B, SHA6d5445e7) with exact L10_5_e_L10_1@90,126, Commander origin l10_1@210,125, walker594,1042, owner532x1+812x1000 and both scalars. Ordinary return to l10_1; held Load restored l10_5 with no page and its live return worked. Separate graphical --resume-checkpoint startup restored the same state and returned at174,1282. Injected held Load failure kept source/frame/choices and file bytes; same-file retry worked; mutated wrong entry refused unchanged. Test42.8s; artifact e6e16021; C332 regression33.0s.
<!-- /re-report -->

<!-- re-start {"iteration": 2213, "iteration_id": "Iteration2213", "cycle_id": "RE-C333", "started_utc": "2026-11-20T21:51:46.106831+00:00"} -->

<!-- re-report {"iteration": 2213, "iteration_id": "Iteration2213", "cycle_id": "RE-C333", "outcome": "completed", "body_sha256": "77691e57a1a27d28654b52d7294d168c0f85d0936979098036ad56c31c0d75f6"} -->
C333 r2 exact owner rows. Encoder/decoder now require exactly one 532x1 and one 812x1000 row via _l10_5_owner; valid retained doc decodes, duplicate doc refuses with the multiplicity message. Consumer duplicate-owner Load refused unchanged; valid held Load restored l10_5@594,1042 and returned L10_1_e_L10_5@174,1282; separate graphical startup did the same. Wrong-entry and injected failure still refuse unchanged. Tests41.0s; artifact72b32607; guard7ff3527a; PID/foreground/action/page-wait gates strengthened.
<!-- /re-report -->
