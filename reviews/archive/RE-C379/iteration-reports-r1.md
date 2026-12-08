<!-- re-reports {"cycle_id":"RE-C379","revision":1,"review_baseline":2343,"N":3} -->

# Active autonomous RE iteration reports

RE-C379 r1/G2/N3 — source-bound ordinary Commander 8390 branches and passive reopen.
Baseline/review baseline2343; next2344; review and honest close by2346.
RE-C378 final r2 CLOSED PARTIAL at5/10; all starts/reports2339–2343 are preserved
in `reviews/archive/RE-C378/iteration-reports-r2.md`.
C378 review/closure: `reviews/review-RE-C378-r2.md`,
`reviews/archive/RE-C378/closure.json`.
One C378 reporter is due after verified transition activation and must be
acknowledged before2344. C379 has no started iteration yet.

<!-- re-start {"iteration": 2344, "iteration_id": "Iteration2344", "cycle_id": "RE-C379", "started_utc": "2026-11-28T07:10:11.352431+00:00"} -->

<!-- re-report {"iteration": 2344, "iteration_id": "Iteration2344", "cycle_id": "RE-C379", "outcome": "partial", "body_sha256": "0f6a7ec699569b0565bf76da3cfdb96ee4a3f572d7b6f3287787b8b19f769a43"} -->
RE-C379 r1 attempted raw scripts.pak binding for keys 7634/7635 and found zero hits; a positive control on a known packaged file also missed known keys, proving the raw-byte method invalid rather than demonstrating absence. No packaged branch binding was established. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2345, "iteration_id": "Iteration2345", "cycle_id": "RE-C379", "started_utc": "2026-11-28T07:12:09.428466+00:00"} -->

<!-- re-report {"iteration": 2345, "iteration_id": "Iteration2345", "cycle_id": "RE-C379", "outcome": "partial", "body_sha256": "a9696a50f673e11ff5b7cf00d9449ffb2a7a6bef3741a49851feb49e289d3ae3"} -->
RE-C379 r2 bound both Commander 8390 continuation keys through parsed CScript nodes with positive controls for known keys. Keys 7634 and 7635 occur in exactly two packaged members with pinned SHA256s; per-branch graph/writer binding and passive close/reopen proof remain pending. PORT_ONLY.
<!-- /re-report -->

<!-- re-start {"iteration": 2346, "iteration_id": "Iteration2346", "cycle_id": "RE-C379", "started_utc": "2026-11-28T07:14:28.451559+00:00"} -->

<!-- re-report {"iteration": 2346, "iteration_id": "Iteration2346", "cycle_id": "RE-C379", "outcome": "partial", "body_sha256": "6ba6eaef7950ce3a68e45eb59a9d552ca92c499d3ef64b071561a9649be2793d"} -->
RE-C379 final interval rejected raw packaged-key search via a failed positive control, then bound keys 7634/7635 to two exact packaged Commander CScript members through parsed nodes with positive controls. Per-branch graph/writer binding, passive close/reopen and duplicate-effect proof remain unproven. PORT_ONLY.
<!-- /re-report -->
