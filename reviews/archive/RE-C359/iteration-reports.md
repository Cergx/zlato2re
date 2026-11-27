<!-- re-reports {"cycle_id":"RE-C359","revision":1,"review_baseline":2251,"N":3} -->

# Active autonomous RE iteration reports

RE-C359 r1/G5/N3 — Earned Ketil repayment Save/Load.
Cycle/review baseline 2251; first 2252, review by 2254/before 2255.
Closed C358 reports: `reviews/archive/RE-C358/iteration-reports.md`.

<!-- re-start {"iteration": 2252, "iteration_id": "Iteration2252", "cycle_id": "RE-C359", "started_utc": "2026-11-27T02:31:49.571275+00:00"} -->

<!-- re-report {"iteration": 2252, "iteration_id": "Iteration2252", "cycle_id": "RE-C359", "outcome": "completed", "body_sha256": "b79b46af25a3485365ebf656ee5aae04523dc2abcfb86e2e0146d898415b5b32"} -->
## RE-C359 r1 / Iteration 2252 — COMPLETED (PORT_ONLY; late durable start)

### Result

The closed repaid P552 visit now has one strict saved state, restorable through held `load` and an independent CLI startup, with the source-backed continuation played once and no re-grant. A premature review request was cleared locally before any dispatch while the admission gap was repaired; no reviewer ran.

### Implementation

- Added schema24 `calculated-placed-debt-repaid-closed-progress-v1`: exact `l10_2(247,129)` / `L10_2_e_L10_1_4` entry, `L11_Turbern=1.0` + `L11_Kredit=3.0`, Hero `812×1495 + 532×1`, sole P543 recipient `MON_1_0_1=5`, exact ordered `L10_money` requests, and strict resource/evaluation/session fingerprints.
- Tightened admission: reader rebinds the stored identity through `reconstructed_journey_identity`, requires the nonwalking `allow_journey` consumer, refuses walk mode and any extra script-owner population. Writer and both readers share the same bounded codec; existing schema5/schema9/spatial profiles are unchanged.

### Observed

- Post-2129 Save wrote 2417 bytes with exact bounded state; Save while page16934 was open refused and left the file unchanged.
- From the live accepted/no-collection Kredit2/owner995 control, wrong-request and wrong-entry documents refused with full state/path/bytes retained; an extra synthetic script owner also refused. A valid held Load restored Kredit3/owner1495 and published 16934 `[16935]`; 16935 closed without another grant.
- Fresh `--resume-checkpoint` restored the same document, auto-opened 16934, played 16935 once, and kept owner/ledger/requests and both input files byte-identical.
- Negative receiver tests: walk-mode state is not admitted as repaid; a consumer without `allow_journey` refuses the Load.

### Verification

- `tests.test_placed_terminal` + `tests.test_placed_travel_script`: 224 tests OK 655.346s after tightening.
- Focused held/fresh lifecycle with negative receiver/ledger/entry cases OK 8.777s; evidence validator 0 failures.

### Artifacts

- `runs/iteration2252-c359/repaid.json` SHA `a4b3372a5b58d3ef4fa8e7064ad92c1db43ab228e34ba05589d961ae48f17bda`
- `runs/iteration2252-c359/bad-requests.json` SHA `4e601e4696c13ecef1568730eeb5957339b956ead78a789a244e1ed18342881a`
- `runs/iteration2252-c359/c359-lifecycle.json` SHA `1e36964744940a62a9383cfbe5e4a120ea30e3417d7728cd54d9f3372367758d`
- `runs/iteration2252-c359/regression-tightened.log` SHA `7244bd7f97a19fac6590df22f30931a73776682a0db0678941d972f7b1a1ab59`

### Limits

PORT_ONLY calculated terminal. No native/captured/graphical, report-back, installed Diary/quest VM, generalized commerce, walking/Tk or full-game completion. Optimization UNMEASURED.
<!-- /re-report -->
