# RE-C432 r1 review — PARTIAL; select exact recipient/session and artifact completion C433

**Verdict: close RE-C432 PARTIAL and select RE-C433 r1/G3/N2.** Canonical
starts/reports2504–2505 both exist and both have final outcome `partial`;
2505's body SHA-256 is
`4dd09c9d036392d17041c91ab8be4a94b2fab5ea2e3fed7965a72c423067ea0d`.
The earlier unfinished-2505 blocker is obsolete. Do not overwrite that report.
`status` now reports two counted starts, no unfinished IDs and `review_due`.
The first unmet planned predicate is independent exact recipient detail and
complete carried-total acceptance; the C432 wrapper artifact also overwrote
the historical C431 manifest path.

## Actual behavior retained

- The ordinary production Journey caller still plays Commander7807→8390, the
  exact l10_1→l10_2 handoff, P5437741→7750, and observes Hero812=995, sword532=1
  and recipient `L10.P543_Anarchists_Agent/MON_1_0_1=5`.
- The narrow atomicity outcome is met. The test selects recipient detail, fails
  the actual `packaged_item_description` callable once, observes the named
  recipient-section refusal, no stale P543 row, empty shared Text detail,
  unchanged Journey status/`print_inspect` snapshot/checkpoint SHA-256, retained
  Hero x995/x1 rows, and same-control retry with the exact prior rows and two
  real reader calls (`tests/test_tk_journey_panel.py:2384-2430`).
- The stale recipient-status assertion now reads the recipient Listbox rather
  than Journey status (`tests/test_tk_journey_panel.py:8827-8832`). The old
  `ZLATO2RE_TEST_RECIPIENT_READ_FAULT` hook remains because a schema26 consumer
  still uses it; the plan only required retirement if no consumer remained.
- The wrapper's old `digest(path)==digest(path)` tautology is gone. It now checks
  the declared required-source key set and recomputes all four current hashes
  (`tests/test_c431_joined_artifact.py:53-60`).
- Recorded, not rerun: Commander 1 OK63.126s; wrapper 1 OK63.003s. The current
  wrapper manifest records child PID9948, argv, returncode0, stdout/stderr and
  a 62.532s child; its four hashes match the current files. Evidence2505 records
  review dispatch and a pre-dispatch validator pass, not new product acceptance.

## First unmet planned predicate

**Independent exact recipient detail and complete carried-total acceptance is
still absent.** The detail assertion searches the shared Text for the same
Listbox string copied there by `recipient_select`; it does not independently
resolve the packaged person/item/reference/amount/name/description line
(`tests/test_tk_journey_panel.py:2371-2376`). The total assertion is numeric
substring membership, not equality of the complete `Carried total` label
(`2377-2383`). The C431 gap therefore remains open despite the completed
refusal-time detail/checkpoint assertions.

Further acceptance remains open:

- Every ordinary recipient action force-refreshes. No controlled recipient-only
  live-session change proves automatic signature refresh with Hero rows equal.
- Held Load restores the paid checkpoint and Restart clears rows, but no distinct
  Load/Restart identity is recorded and selected recipient detail is not proven
  unable to cross those identities.
- The joined artifact still lacks parent/nested PID joins, control actions,
  before/refusal/retry/Load/Restart/re-entry snapshots, resource/checkpoint hashes
  and exact ownership rows/details/total. `08-owners.png` captures the Journey
  panel, not the ownership Toplevel.
- The wrapper still defaults to `runs/iteration2503-c431`; the C432 run overwrote
  the historical C431 manifest path. The current PID9948 manifest is a C432
  artifact, while C431's archived reporter inputs pin the older manifest hash.
  C433 must use a fresh cycle-specific output and must not overwrite prior runs.

## Operational assessment and successor

No repeated equivalent failure or measured performance regression occurred.
The two focused runs are about63 seconds; no comparative baseline exists, so
optimization remains UNMEASURED. The recurring operational miss is verifier and
artifact selection, not the owner model or payment route. Keep the existing
shared Toplevel and production caller.

Select **RE-C433 r1/G3/N2**:

1. **2506 — exact recipient/session acceptance.** Independently resolve and
   compare the complete packaged recipient Listbox/detail line and complete
   carried-total label. Drive one controlled recipient-only live change through
   the production signature path with Hero rows unchanged. Record distinct held
   Load/Restart identities and prove row/selection/detail isolation.
2. **2507 — complete joined consumer artifact.** Join parent/child/nested
   PID/argv/return/streams, actual control actions, current source/test/resource
   hashes, checkpoint hashes, exact rows/details/total and all required boundary
   snapshots. Capture the ownership Toplevel itself into a fresh C433 path;
   required missing keys must fail by name. Run the ordinary paid caller and
   directly affected inventory, owner-reader and lifecycle checks after the
   final edit; no aggregate suite is required.

Acceptance remains production-Tk PORT_ONLY with real widgets, programmatic events
and mocked mainloop. No new viewer, owner model, transfer action, route, save
schema, equipment/use/drop/commerce, P333 work, native/captured/physical parity or
speculative optimization. C301/C426/C422–C425 proof tails and native parity stay
parked. G1/G2/G3/G5 and `project_complete:false` remain unchanged. User assistance
is not required.

## Accounting closure

Canonical starts/reports2504–2505 are both final `partial` outcomes. The
recorded2505 body is review-dispatch/accounting-recovery work, not new product
or runtime acceptance; its final marker must remain unchanged. No failed,
interrupted or unfinished start remains. The eight unused C432 ceiling starts
do not transfer.

Archive the final plan and reports verbatim, write the corrected closure and
reporter inputs, reset REPORTS to the C433 header, and issue the ready
C432→C433 receipt last. Default independently verifies the bridge receipt,
runs `verify-transition`, aligns factual STATE/NEXT, activates C433 and
dispatches/acknowledges one C432 reporter before begin2506. This review session
performs no activation, reporter dispatch or implementation.
