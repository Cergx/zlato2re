<!-- re-reports {"cycle_id":"RE-C620","revision":2,"review_baseline":2809,"N":2} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2809, "iteration_id": "Iteration2809", "cycle_id": "RE-C620", "started_utc": "2026-12-21T05:51:48.697470+00:00"} -->

<!-- re-report {"iteration": 2809, "iteration_id": "Iteration2809", "cycle_id": "RE-C620", "outcome": "completed", "body_sha256": "b8bcb12794853f65c0174f801a6bd1ff9ca21c8a5751f94aa319868d441c01b7"} -->
## Iteration2809 (RE-C620 r1/G3): the completed hunt is negative - stop rule

- (a) Template side: every numeric field exposed by the parsed item stats for
  refs 6/76/297/265/381 tabulated; none brackets req(6) in [5,10], req(76)=19,
  req(297)=20.
- (b) Saved side: int8/int16 at every offset of the 0xc0 records and extras -
  no alignment brackets the thresholds.
- (c) Formulas: bounded single-feature floor((x+b)/k) over ten features - none
  fits; so none predicts a fourth record and no load could separate survivors.
- The saved-rows vs template-rows rival does not explain the split (76's
  template rows applied at level 20 only; 6's saved rows from level 10).
- Stop rule applied: no load, no port change. The per-record level requirement
  stays an unbound inference, the native structure unidentified, the interim
  port rule labelled contradicted below level 20.
- evidence/rl5-c620-hunt-negative-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2810, "iteration_id": "Iteration2810", "cycle_id": "RE-C620", "started_utc": "2026-12-21T05:57:00.353228+00:00"} -->

<!-- re-report {"iteration": 2810, "iteration_id": "Iteration2810", "cycle_id": "RE-C620", "outcome": "completed", "body_sha256": "61006bb45ff2f87a019356ef9dd43c450fa4ae97c1902a2eda1c8abc716e86ba"} -->
## Iteration2810 (RE-C620 r2/G3): raw-byte and two-feature hunt - negative

- Raw template bytes (runs/re-2810/hunt3.py): entire .itm record (155-byte common
  length) and the extracted native property words (76-byte common length) of refs
  6/76/297/265/381 at byte/short/dword alignment: 0 positions bracket the
  thresholds.
- Two-feature formulas (11 features, 5 form families, b in [-10,10]): 0
  survivors - nothing predicts a fourth record.
- Per the r2 plan the completed negative hunt requests an early review to close
  the leg as a boundary.
- evidence/rl5-c620-r2-hunt-negative-20261221.json.
<!-- /re-report -->
