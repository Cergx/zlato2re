<!-- re-plan {"cycle_id":"RE-C459","revision":5,"status":"active","type":"Physical production-Tk post-terminal checkpoint consumer acceptance","global_milestone":"G5","baseline_iteration":2592,"review_baseline":2597,"N":1,"latest_review":"reviews/review-RE-C459-r4.md"} -->
# RE-C459 r5 — Qualify live input, then finish the physical terminal lifecycle

## Outcome and accounting

Same PORT_ONLY G5 consumer outcome. Baseline 2592; review baseline 2597;
**N1: next 2598, review by 2598**. Cycle 5/10, five ceiling starts
remain, one authorized. Preserve 2593 `completed`, 2594–2597 `partial`;
no failed, interrupted, unfinished or unreported IDs. R4 used 1/2:
the retained driver's STOP/session check is preflight-only, its held
Inventory return handoff lacks a fresh guard, and its gate-only negative
probe is caught and delivery proceeds. Do not execute it unchanged.
2597's late start reconciliation is disclosed in the review; preserve
its canonical markers/body. Record a durable begin before 2598 work.

## Inputs and retained results

- Exact earned C458 schema26 `terminal_closed`, branch7634,
  terminal_reply7637:
  `runs/iteration2592-c458/branch7634/saved-as-terminal.journey`,
  SHA-256 `c1c67b5225a6867d7d97b07082d362bbe1cce90c56bc0b99dca853e4e52c066e`.
  Hero 812×995/532×2, carried total 40 native units; L06=41/L11=2/L12=1/L13=1,
  ordered P251 requests, sole P543 MON_1_0_1×5, walker `(2454,1186)`.
  `bad-terminal.journey` in that directory differs only in terminal_reply4526;
  SHA-256 `621cbcea227c60adce0784565fdf97ee89546fa1fbcff9d9e3c18e541d986a98`.
  Leave both immutable.
- R2597 observed physical Entry/Load refusal/retry and visible Save As (4398
  identical bytes) without closing Inventory, in a manually driven Tk
  callback. The held view was not fully joined; no physical Commander or
  Dismiss. Retained ordinary CLI shows `inspect`/`inventory`/`owners`, not
  exact item detail or Commander reopen. Separate programmatic production Tk
  shows full inventory observations and 7644 with 7645/7646, no regrant.

## 2598 — dependent work in one bounded start

1. Qualify `tests/c459_physical_reader.py` before live use. Require explicit
   live opt-in, mode/away authorization, exact active OMP session, no STOP
   and 120s idle before Tk. Reuse `automation.control_state` and
   `automation.input_gate`. Qualify physical activity via the existing
   `OperatorActivityMonitor`, correcting the actual Win32 hook layouts and
   checking monitor readiness/health; do not blind the monitor around
   injected events or rely on resetting a last-input tick after delivery.
   Before every live focus/handoff, pointer/key gesture or capture, verify
   live STOP/owner/session, activity, exact expected foreground HWND/PID,
   and focused Entry or widget hit as applicable. For a verified owned
   handoff guard the current source, confirm destination ownership and
   recheck its foreground before continuing. Refusal is terminal: cease
   delivery/capture and safely tear down only owned resources. No forced
   foreground recovery.
2. Through the actual driver effect entry points use background-safe sinks
   for pre-Tk wrong session/no opt-in, mid-run STOP/owner change, foreground
   and physical-activity refusals, plus an admitted call. Show named
   refusal before any effect, zero focus/input/capture calls after
   refusal, and no later delivery after eligibility is restored in that
   same attempt. Prove physical versus injected classification with
   discriminating hook records; record actual requests and sink calls,
   not a test-local latch or a bare `gate(0)` check. If qualification or
   the live preflight refuses, do not launch/retry the desktop route.
3. Once qualified and admitted, use one existing production Tk child
   with the real mainloop, scheduling a bounded driver through callbacks.
   Use genuine pointer/key events for visible controls; no direct invoke,
   generated GUI event, patched state, or nested manual event pump for
   acceptance. Open and populate the Inventory sword view through its
   controls before the Load pair. Assert the same mapped Toplevel/HWND,
   rows/selection/selector/recipient/detail/total, full session and both
   input hashes at named before/refusal/retry boundaries. Capture the
   exact bad path from the Load Entry, the named branch refusal, then the
   exact original path and same-button successful retry with held-view
   restoration. Do not close/reopen or substitute a programmatic result.
4. In that child, close Inventory through its control and physically
   select the read-only Commander `L10.P540_Turbernian_Commander (210,125)`
   combobox row. Read back the exact selection; click `Go to selected
   actor`, wait for settled arrival, and click `Open / nearest speaker`
   only if still page-free. Require rendered 7644 and exactly 7645/7646,
   zero reply selections, and unchanged owner/scalars/requests/ledger.
   Dismiss visibly and verify page-free, terminal_reply7637 and unchanged
   serialized walker; type/read back a fresh Save As path and prove the
   post-Dismiss 4398-byte output equals the earned bytes. Do not rewrite a
   walker or patch a checkpoint to obtain equality.
5. Pin driver/gate/production files, consumed resource and input hashes
   before launch. Bind the actual ordered actions, window/view/session
   observations, raw streams, PID/argv/cwd/return and named captures to
   the output digest and each reader's exact input. A distinct ordinary
   CLI `--walk --resume-checkpoint` reads the actual Save As with
   `inspect`, `inventory`, `item 0 532`, `owners`, and the supported
   settled walk/open route; observe page-free restore, Commander7644
   with exactly 7645/7646 and conservation without choosing a reply.
   A distinct background-safe C386 `reward-fresh` graphical reader
   checks the same byte/state/no-regrant join; label it programmatic.
   No `checkpoint-info` or startup-only substitute. Run focused gate,
   C458/schema26 and directly affected Commander checks, not a whole suite.

## Acceptance and limits

Full acceptance requires the named delivery/refusal/latch controls and
one joined held physical Load → Commander7644/Dismiss → exact visible Save
As → distinct ordinary CLI and programmatic Tk readers. A denied attempt
retains the named boundary and reachable background-safe observations;
review after 2598 without repeat attempts to fill budget. No new gameplay,
schema, launcher/owner model, seeded reward, relaxed validator, side
branch, native/captured parity, protected-root write or new user gate.
Optimization unmeasured. G1/G3/G5/G6 remain PARTIAL; `project_complete:false`.

## Default handoff

Entry status `execute`, `review:null`. Independently verify the completed
bridge receipt/result, record the material early safety review and bind
its run ID without redispatch. Run `verify-revision` for
`reviews/transitions/RE-C459-r4-to-r5.json`, align factual STATE/NEXT
at 2597, and run `revise`. Preserve all five starts/reports and previous
archives. No `activate`, REPORTS reset or reporter.
Review: `reviews/review-RE-C459-r4.md`.
