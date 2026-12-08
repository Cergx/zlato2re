# RE-C438 r5 review — PARTIAL; finish byte-exact and all-boundary acceptance

**Verdict: PARTIAL; `revise_approach` to RE-C438 r6/G4/N1.** Baseline2528;
r5 review baseline2534; final interval2535,1/1; cycle7/10. Starts/reports2529–2535
remain in the same open cycle with outcomes `partial`, `partial`, `completed`,
`partial`, `completed`, `completed`, `completed`. No failed, interrupted or
unfinished start remains. The immutable2535 report stays `completed`; the narrow
r5 publication contract is incomplete. No cycle close, REPORTS reset, activation
or reporter.

## Actual behavior retained

The ordinary producer PID21440 and distinct fresh reader PID18608 share parent
10716 and both return0. Producer stdout now contains the real sequence
`reply 13497` → `Page 9015` → `reply 13499` → `Closed without a page` →
`Page 13503` → `Dismissed` → `Saved 3225 bytes`, with a later `open` in the
recorded command list. The existing schema23 palace-cave checkpoint remains
`d77889d89cd57d4876eb0e2894038e2b5a383cfe0d1b84a00ed8549a31fbbbee`; its retained
bytes match. All eight source hashes match current files. Producer inspect count
is3 and reader count4, matching their command lists.

Every retained snapshot currently contains one complete root48 row with child56,
no completed child55, empty registration pending, the exact ordered
`never_8`/`never_7` pair, empty Diary roots/pending/rows, Hero532×1/812×995,
recipient5 and `L06=41` with the other retained scalars. Both named refusals and
three equal reader pre-Load states are retained; the valid reload has no duplicate
root/child/request/row. All19 booleans are true. This supports the calculated
ordinary reopen/checkpoint behavior, not the complete r5 verifier/publication
contract. PORT_ONLY limits are unchanged.

## First missing predicate

**The declared stdout digests do not match the retained stdout files as bytes.**
`producer.stdout` has raw SHA-256
`47a1321420e5ec1df68e5c23bbbc9666eb3a01d01cb5bf93003f939864d2ba1a`, while the
artifact declares
`ff153acf31e04703ede5d5b2f57ebd0c3027259499d8c3aa93d108a1f2fb4280`.
`reader.stdout` has raw SHA-256
`9eb837d1c4bd7fc7df59fa4ca6f141b5a6e8542a4a12a534921cfcb360415b43`, while the
artifact declares
`34711ada644f1a6dd7804743f410885d04a61b8c96e1c75163c898ef90f8c149`.
The files contain99/34 CRLF pairs; their LF-normalized text hashes equal the
declared values. `write_text` performed Windows newline translation after
`subprocess.run(text=True)`. The reread checks hash `read_text(...).encode(...)`,
not retained bytes, and do not verify stderr files. Thus the claimed raw-stream
digest join is false even though the text content is equivalent.

Additional acceptance gaps:

- `ordered_p251_pages` checks only `Page 9015` < `reply 13499` < `Page 13503`.
  It omits `reply 13497`, the explicit close, dismiss and save ordering. The
  retained stdout supports the fuller sequence, but the named assertion does not
  exercise it.
- `exact_inspect_counts` hardcodes3/4 instead of deriving expected counts from
  each command list. The current values match, but the declared derivation is not
  implemented.
- Exact registration/Diary/requests are asserted for all producer snapshots, but
  owner/recipient/scalars only for producer state0. Reader pre-Load states are
  only mutually equal, not independently required to equal the complete exact
  baseline. Final reader owner/recipient/scalars/pending are not asserted.
  Current snapshots contain the expected values; the verifier underclaims them.
- `registration()` defaults missing objects to empty and `exact_root`/`diary_empty`
  index nested keys directly. Missing or wrong-typed fields can raise or fail an
  unrelated length assertion instead of producing the required named false result.
- Reread validation checks source-hash key sets but not source values, stdout byte
  digests, stderr digests or the checkpoint digest against retained files. The
  independent review found source values and checkpoint digest matching, but the
  artifact does not mechanically enforce those joins.
- R5 records no focused P251/quest-registration/caller rerun after the harness
  edit. The88 tests OK106.050s remain the2531 product-edit result.

The fresh reader proves the held ordinary cave Load/read path, not onward travel
from the cave. Native `0x1405A46C` absent-root allocation, full child55/Diary
installation, graphical parity and native parity remain UNOBSERVED/parked.
Optimization remains UNMEASURED. No user-only action is required.

## Decision and finite successor

Keep RE-C438 open and correct only the acceptance method. N1 preserves all seven
starts and budgets2536 only; review by2536. Two ceiling starts remain afterward.
This is an in-cycle approach revision, not a rename, reset, cycle close or
reporter event.

**2536 — publish byte-exact, non-vacuous all-boundary acceptance.** Preserve2535
as superseded provenance. In a new run directory, use new ordinary producer and
fresh-reader children with byte capture; write stdout/stderr with `write_bytes`
and declare SHA-256 over those exact bytes. Decode a separate text copy only for
parsing. Reread and mechanically verify both children's stdout/stderr byte
digests, source key sets and values, checkpoint bytes/digest and derived negative
checkpoint digests.

Derive inspect expectations from each command list. Assert delimiter-anchored
`13497→9015→13499→closed→open13503→dismiss→save` ordering, including the later
`open` command. At every producer and reader snapshot, use strict required-key/
type checks and named false assertions for the complete root48/child56 row,
completed/pending emptiness, exact request pair, empty Diary roots/pending/rows,
Hero532×1/812×995, recipient5, `L06=41` and the full retained scalar map.
Independently require the exact reader baseline before each refusal, complete
state preservation for wrong-entry/reordered requests, and exact valid-retry
state without duplication. Re-run the focused P251, quest-registration and
directly affected caller checks after the final harness edit; verifier-only
corrections must read retained child evidence rather than rerun children merely
to make a predicate pass.

No manual grant, seeded stage, synthetic valid checkpoint, l11 route, native arm,
new save schema, generalized quest VM, Diary-row fabrication or new travel is
needed. Full P251 child55/Diary, C436 live graphical proof and native parity remain
parked. G4 and `project_complete:false` remain PARTIAL/incomplete.

## Archives and default handoff

Verbatim r5 plan and pre-revision reports are archived as
`reviews/archive/RE-C438/task-plan-r5.md` and
`reviews/archive/RE-C438/iteration-reports-r5.md`. The revision disposition
`reviews/archive/RE-C438/revision-r5-to-r6.json` declares `cycle_closed:false`.
The recovery preimage is
`reviews/transitions/RE-C438-r5-to-r6.pre-revision.json`. The ready receipt
`reviews/transitions/RE-C438-r5-to-r6.json` is written last.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the pending review, runs `verify-revision`, aligns
factual STATE/NEXT without rewriting owner edits, then runs `revise`. Do not run
`verify-transition`/`activate`, reset REPORTS or dispatch a reporter.

Recommended sole Current NEXT: **RE-C438 r6/G4/N1 (baseline2528; review
baseline2535; starts2529–2535 preserved,7/10; next2536, review by2536): publish
byte-exact stream/source/checkpoint joins and strict complete-state assertions
for the ordinary P25113497→9015→13499→close→open13503/schema23/fresh-reader
route. Native absent-root allocation remains UNOBSERVED; no native parity claim.
PORT_ONLY. RE-C438 remains open; no activation/reporter.**

Unresolved blocker: none user-only. The executable dependency is corrected
byte capture and verifier coverage; no product behavior change is indicated.
