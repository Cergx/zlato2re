<!-- re-plan {"cycle_id":"RE-C488","revision":1,"status":"active","type":"static analysis","global_milestone":"G3","baseline_iteration":2629,"review_baseline":2629,"N":1,"latest_review":"reviews/review-RE-C487.md","execution_status":"bounded","authorized_starts":1} -->
# RE-C488 r1/G3 — Trace the no-row event magnitude from retained Kotar attempt 8

Both baselines 2629; N1, sole authorized start and review deadline **2630**.
No carry-over. RE-C487 was superseded before iteration with zero starts
and no reporter. Default verifies the specialist result and activates the
transition before any start; `ready` is not activation.

## Outcome and acceptance

Produce a static report that independently checks the retained
same-invocation calculator→consumer join, then traces how the pinned
`Server.dll` computes `aux` on the observed no-row path and writes it
to the event magnitude. Acceptance requires both the join and either
an expected magnitude derived from saved inputs **without using the
observed `aux`, event magnitude or LIFE delta as inputs**, or the
first missing operand/condition and the precise point to capture it.
The report must distinguish observed values, decoded dataflow and
any inference; no gameplay or product acceptance is claimed.

## Inputs and checkpoints for 2630

- Use `runs/20261201T232211.365503Z-kotar-hwbp-attempt8-hit/hits.jsonl`
  (SHA-256 `ca4e4c3eff59a38996a4d1369e1b6b90ae88874ebafb9a234183bdbb2e2f549c`)
  and that run's `ready.json` for probe addresses and the Server pin.
  Resolve the read-only binary through `automation.host_paths`; require
  SHA-256 `418e256063748f2e90db35ae7c6abe6eac401fb86908cb5f27ebf565a21cc837`.
  Reuse C482/C486 (`evidence/product-iteration-2627.json` and
  `evidence/product-iteration-2629.json`) as static leads, not inputs for
  this invocation. C486's earlier five-point event is a separate hit.
- Join `CALL_CALC` → `PRE_OR` → `RET_CALC` → `CONSUMER_CALL` →
  `CONSUMER_RET` by order, thread and captured keys/addresses where
  available: input `[22,2,64]`, output/event buffer `0x1af1a8`, target
  `0x10846fc0`/key 2, the five dwords `[22,2,1089,2,0]`, and immediate
  LIFE `92→90`/ENERGY `782→782`. Use the later sample only for target
  stat stability, not the reused event buffer.
- Starting from `PRE_OR` (`0x14056a71`, `row_index=0xffffffff`,
  `row_ptr=0`), decode the branch predicate and reaching `aux` write.
  Separate source actor row index 44 from the resolved row sentinel.
  Trace operand producers, helper/branch conditions as needed, and the
  final event store with instruction addresses, operand widths and
  signedness. Map required inputs to fields actually captured; treat
  sampled `low`, `high`, `aux` and the output dword according to their
  decoded roles, not assumed semantics. If data are insufficient, give
  the first missing value/decision, instruction VA, register or memory
  location, and when/how to bind it to the same invocation. Do not
  acquire it in this cycle.
- Default records the static report body in
  `runs/iteration2630-c488/iteration-report.md`, finishes into
  `AUTONOMOUS_RE_REPORTS.md`, and requests review at 2630. Stop early
  for a safety gate or materially invalidated provenance; preserve any
  durable start and report the limit honestly. No second start under r1.

## Boundaries

Static binary/evidence analysis only. No game launch, debugger,
runtime input or capture, product code or implementation, or `/loop`.
Keep mode, STOP, owner and roles unchanged; follow live gates before
the durable `begin`. RL_24, P55 and Diary stay parked. No user
prerequisite; `UA-C023-ATTACH` stays optional. G3/G4 remain PARTIAL;
`project_complete:false`. Latest review: `reviews/review-RE-C487.md`.
