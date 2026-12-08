# RE-C438 r4 review — PARTIAL; correct the joined acceptance verifier

**Verdict: PARTIAL; `revise_approach` to RE-C438 r5/G4/N1.** Baseline2528;
r4 review baseline2533; final interval2534,1/1; cycle6/10. Starts/reports2529–2534
remain in the same open cycle with outcomes `partial`, `partial`, `completed`,
`partial`, `completed`, `completed`. No failed, interrupted or unfinished start
remains. The immutable2534 report stays `completed`; the narrower acceptance
artifact is incomplete. No cycle close, REPORTS reset, activation or reporter.

## Actual behavior and first missing predicate

The ordinary producer PID7604 and distinct fresh reader PID23664 share parent
21296, both return0, and retain embedded stdout with empty stderr. The earned
schema23 cave checkpoint remains
`d77889d89cd57d4876eb0e2894038e2b5a383cfe0d1b84a00ed8549a31fbbbee`; its bytes
match the declared digest. All eight declared source hashes match the current
files, including `replay/cs_dialogue.py` and `replay/placed_checkpoint.py`.
Producer snapshots contain the exact `never_8`/`never_7` pair, one full root48
row with child56, no completed child55, empty pending/Diary roots/pending/rows,
Hero532×1/812×995, recipient5 and `L06=41`. The reader retains both named refusal
messages, three equal pre-Load snapshots and exact final registration/Diary/
requests. All19 recorded booleans are true. This supports the narrow calculated
registration/checkpoint result, not the complete r4 publication contract.

**First missing predicate: retained stdout does not prove
13497→9015→13499→13503, because the run never reopens P251.** `SETUP` issues the
final `choose 1` (reply13499 closes the page), then immediately `inspect`/`diary`
and cave travel; it contains no later `open`. `Page 13503` is absent from stdout.
The verifier's `ordered_p251_pages` only finds `Page 9015` and checks that
`reply 13499` occurs later; it never checks13497 or13503. Its true result therefore
does not exercise the named ordered/reopen predicate.

Additional acceptance gaps:

- Stdout/stderr text is embedded, but no separate producer/reader stream files
  or stdout/stderr SHA-256 values are retained, contrary to the r4 file-plus-digest
  requirement. Embedded text alone is not the declared stream provenance.
- `producer_inspects_present`/`reader_inspects_present` use only `>=2`/`>=4`;
  they do not prove the exact inspect count declared by each command list.
- Exact requests, registration and Diary are asserted across producer snapshots,
  but owner/recipient/`L06` are checked only at `p_states[0]`. Reader pre-Load
  states are compared for equality, not independently required to contain the
  exact paid owner, recipient, scalars, registration, pending and Diary state.
  The valid reload checks registration/Diary/requests but not owner/recipient/
  scalars. Thus “every declared boundary” is not established.
- `exact_root` still obtains roots through a defaulting `.get(...);` a missing
  registration object fails the length check rather than passing vacuously, but
  missing nested fields can raise instead of producing a named false assertion.
  The artifact needs explicit required-key/type checks and exact snapshot counts.
- R4 reran no focused P251/quest-registration/caller tests after its harness edit.
  The88 tests OK106.050s remain the last product-edit result from2531; they are
  not r4 verification. No product source changed in r4.

The fresh reader proves the held ordinary cave Load/read path, not onward travel
from the cave. Native `0x1405A46C` absent-root allocation, full child55/Diary
installation, graphical parity and native parity remain UNOBSERVED/parked.
Optimization remains UNMEASURED. No user-only action is required.

## Decision and finite successor

Keep RE-C438 open and correct the acceptance method, not product behavior. N1
preserves all six starts and budgets2535 only; review by2535. Four ceiling starts
remain afterward. This is an in-cycle approach revision, not a rename, reset,
cycle close or reporter event.

**2535 — publish the exact ordinary P251 reopen/checkpoint/fresh-reader proof.**
Reuse the existing foreground-free `replay.placed_terminal` route and schema23
codec. In a new run directory, earn the paid2/P251 route, execute reply13497,
observe9015, execute13499 to close, then explicitly `open` and observe13503 before
cave travel. Retain separate raw stdout/stderr files for both actual children,
their SHA-256 values and embedded text or exact references. Record parent/child
PIDs, argv, return codes, ordered commands, all used source/packaged hashes,
checkpoint bytes/schema and every declared snapshot.

Assert increasing positions for all four ordered observations from the retained
stdout. Derive expected inspect counts from the command lists and require exact
counts. At every producer and reader snapshot require the complete root48 row,
children[56], completed/pending empty, exact request pair, empty Diary
roots/pending/rows, Hero532×1/812×995, recipient5, `L06=41` and retained unrelated
scalars. Missing objects/fields must yield named false assertions, not filtered
iterables or uncaught key errors. Prove wrong-entry and reordered-request refusals
preserve the complete exact prior state, then one identical valid Load succeeds
without duplication. Verify the reread artifact's required child/hash key sets,
stream digests and checkpoint digest against the retained files. Preserve2533
and2534 as superseded provenance; do not fabricate or rewrite their stdout.
Re-run the focused P251, quest-registration and directly affected caller checks
after the final harness edit.

No manual grant, seeded stage, synthetic valid checkpoint, l11 route, native arm,
new save schema, generalized quest VM, Diary-row fabrication or new travel is
needed. Negative checkpoints remain derived only from the newly earned valid
checkpoint. Full P251 child55/Diary, C436 live graphical proof and native parity
remain parked. G4 and `project_complete:false` remain PARTIAL/incomplete.

## Archives and default handoff

Verbatim r4 plan and pre-revision reports are archived as
`reviews/archive/RE-C438/task-plan-r4.md` and
`reviews/archive/RE-C438/iteration-reports-r4.md`. The revision disposition
`reviews/archive/RE-C438/revision-r4-to-r5.json` declares `cycle_closed:false`.
The recovery preimage is
`reviews/transitions/RE-C438-r4-to-r5.pre-revision.json`. The ready receipt
`reviews/transitions/RE-C438-r4-to-r5.json` is written last.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the pending review, runs `verify-revision`, aligns
factual STATE/NEXT without rewriting owner edits, then runs `revise`. Do not run
`verify-transition`/`activate`, reset REPORTS or dispatch a reporter.

Recommended sole Current NEXT: **RE-C438 r5/G4/N1 (baseline2528; review
baseline2534; starts2529–2534 preserved,6/10; next2535, review by2535): publish a
new ordinary P25113497→9015→13499→close→open13503/schema23/fresh-reader artifact
with separate raw streams and digests, exact inspect counts and complete exact
state at every boundary. Native absent-root allocation remains UNOBSERVED; no
native parity claim. PORT_ONLY. RE-C438 remains open; no activation/reporter.**

Unresolved blocker: none user-only. The executable dependency is an actual
reopen plus corrected stream/order/boundary verification; no product change is
currently indicated.
