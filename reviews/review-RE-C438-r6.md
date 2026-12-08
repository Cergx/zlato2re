# RE-C438 r6 review — CLOSED PARTIAL at8/10; select foreground-free ownership acceptance

**Decision: `close_partial` → RE-C439 r1/G1/N3.** Baseline2528; r6 review
baseline2535; final interval2536,1/1; cycle8/10. Canonical starts/reports2529–
2536 remain in RE-C438 with outcomes `partial`, `partial`, `completed`,
`partial`, `completed`, `completed`, `completed`, `completed`. No failed,
interrupted or unfinished start remains. The immutable2536 report stays
`completed`; the narrower r6 publication contract is incomplete. The two unused
ceiling starts do not transfer. No extension, rename or accounting reset.

## Actual behavior retained

The ordinary producer PID16504 and distinct fresh reader PID20656 share parent
16600 and both return0. Producer stdout contains the real P251 route through
`reply 13497`, `Page 9015`, `reply 13499`, close, later `open`, `Page 13503`,
dismiss and cave save. The earned schema23 checkpoint remains
`d77889d89cd57d4876eb0e2894038e2b5a383cfe0d1b84a00ed8549a31fbbbee`.
Independent reread confirms both retained stream-file digests, all eight source
hashes, the checkpoint digest and embedded stream text. Inspect counts are3/4.

Every current producer snapshot and the final reader snapshot contain one exact
root48 row with child56, no completed child55, empty registration pending, the
ordered `never_8`/`never_7` pair, empty Diary roots/pending/rows,
Hero532×1/812×995, recipient5, `L06=41` and retained unrelated scalars. The three
reader pre-Load snapshots are equal; both named refusals are present. All13
recorded booleans are true. This supports the calculated ordinary
reopen/checkpoint behavior, not the complete r6 byte-exact verifier contract.
PORT_ONLY limits are unchanged; r6 added no product behavior.

## First missing predicate

**The retained streams are not raw child bytes.** `launch()` uses
`subprocess.run(..., text=True)` and then encodes the newline-normalized strings.
The files are written with `write_bytes`, and their declared digests correctly
match those files, but child stdout/stderr were already decoded and universal-
newline translated before retention. Thus “capture stdout/stderr as bytes” and
“exact captured bytes” are not established. The r5 file-versus-text digest
mismatch is repaired; raw OS-stream provenance is not.

Additional acceptance gaps:

- `ordered_markers()` checks only `Page 13482` < `Page 9015` < `reply 13499` <
  `Page 13503`. It omits `reply 13497`, `Closed without a page`, the explicit
  later `open` command, `Dismissed` and `Saved` from the named predicate.
- `exact_state()` defaults missing registration/Diary objects to empty and
  directly indexes nested owner/scalar fields. It has no strict required-key/
  type checks; missing or wrong-typed data can raise instead of producing the
  required named false assertion.
- `refusals_preserve_state` proves only equality of three reader snapshots. It
  does not independently require the complete exact baseline before each
  refusal. The current values are correct, but the verifier underclaims them.
- The artifact has no declared digests for the derived wrong-entry/reordered
  checkpoint files required by the r6 plan.
- No focused P251/quest-registration/caller rerun is recorded after the final
  harness edit. The88 tests OK106.050s remain the2531 product-edit result.

The fresh reader proves the held ordinary cave Load/read path, not onward travel
from the cave. Native `0x1405A46C` absent-root allocation, full child55/Diary
installation, graphical parity and native parity remain UNOBSERVED/parked.
Optimization remains UNMEASURED. No user-only action is required.

## Operational decision and distinct successor

R3–r6 spent four starts revising the same acceptance publisher while the actual
P251 result remained stable. Another verifier-polish interval has no demonstrated
integration gain and would consume the ceiling without advancing a playable
consumer. Close honestly at8/10.

**RE-C439 r1/G1/N3** changes method and bounded target: prove the existing
production Journey Hero/recipient ownership window through a foreground-free
real-Tk child with programmatic widget events and a mocked mainloop. It does not
retry C436's physical pointer/focus/screenshot route and does not claim that
parked live graphical proof.

Baseline/review baseline2536; next2537; review by2539; N3:

1. **2537 — foreground-free paid/C301 consumer.** Invoke production
   `input_play` in a gated OS child with real Tk widgets, no physical input,
   focus forcing or desktop capture. Require one ownership Toplevel, exact paid
   Hero rows/recipient row and C301 carried rows, plus selector ordinal1 and
   invalid`9:9` refusal/same-control retry. A pre-spawn gate refusal is a skip,
   never acceptance.
2. **2538 — lifecycle and real reader refusal.** Exercise held Load/Restart view
   identity and exact failed-Load preservation. Inject one failure in the real
   packaged recipient-description reader, require whole-section atomic refusal
   with unchanged session/status/checkpoint bytes, then retry the same control.
   Repair only a product defect reached by this consumer; otherwise review early.
3. **2539 — fresh joined intended-consumer acceptance.** Repeat in a fresh OS
   child; retain PID/argv/return/streams, ordered widget actions, actual Toplevel
   widget-tree/geometry captures, exact rows/detail/total, source/resource and
   checkpoint hashes, refusal/retry state and focused caller results after the
   last edit.

No physical pointer/focus/screenshot or native parity claim, new viewer, owner
model, save schema, equipment/use/drop/transfer, commerce or P333 continuation.
Full P251 child55/Diary, native absent-root allocation and C436 live graphical
proof remain parked. G1 and `project_complete:false` remain PARTIAL/incomplete.

## Archives and default handoff

Verbatim final r6 plan and active reports are archived as
`reviews/archive/RE-C438/task-plan-r6.md` and
`reviews/archive/RE-C438/iteration-reports-r6.md`. `closure.json` declares
`cycle_closed:true`, outcome`partial`, range2529–2536 and count8/10. Reporter
inputs are `reviews/archive/RE-C438/reporter-inputs.json`. The ready close receipt
is `reviews/transitions/RE-C438-to-RE-C439.json`, written last after the new C439
report header is empty.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the pending review, runs `verify-transition`, aligns
factual STATE/NEXT without rewriting owner edits, then `activate`. Dispatch and
acknowledge one RE-C438 reporter before begin2537. This review performs no
activation, reporter dispatch, implementation, evidence edit or test.

Recommended sole Current NEXT: **RE-C439 r1/G1/N3 (baseline/review baseline2536;
next2537, review by2539): prove the production Journey ownership Toplevel through
a foreground-free real-Tk child with exact paid/C301 rows, selector refusal/retry,
Load/Restart identity and packaged-reader atomicity. PORT_ONLY; no physical
input/focus/screenshot/native parity. RE-C438 CLOSED PARTIAL at8/10;
activation/reporter gate before begin2537.**

Unresolved blocker: none user-only. The executable dependency is a pre-spawn
foreground-free consumer gate and actual production-widget invocation; repeated
physical desktop gating is explicitly excluded from this cycle.
