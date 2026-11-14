# RE-C231 r2 close review — decision: close_partial; successor RE-C232

## Verdict

Close RE-C231 PARTIAL at 6/10 starts (1986–1991, all partial; final
r2/G2). Criterion2 met in ABSENT form; criteria1/3 unmet. No product,
test or canonical change in any of the six starts. Successor RE-C232
r1/G2/N3: native reply-driven Server dialogue join via read-only
sampling; no debugger, no memory text scan, no raw heap-anchor reuse.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 1986 | r1 | partial | Native opening screenshot text bound to packaged phrase16546; port Page10443 is a different authored page |
| 1987 | r1 | partial | Full-space text scan null (scanner-limited, not evidence); no join |
| 1988 | r1 | partial | Bounded Client/heap scan null (scanner-limited); no join |
| 1989 | r1 | partial | Standalone scan: phrase16546 text at 8 addresses, control52/negative0, first 0x3A6D308; no page-ID within ±512, no reply key |
| 1990 | r2 | partial | Targeted 32KB read at the 1989 window: no text, no control; heap anchor process-specific, route invalidated |
| 1991 | r2 | partial | Deterministic Server pointer valid, +0x2C4 list empty, +0x5528=0, +0x2C0 0->1 across 41 samples: controlled ABSENT; phrase16546 is Client-side/intro |

Cycle 6/10; r2 interval 2/3; four ceiling starts unused. Early review:
1991 is a decisive ABSENT and 1990 materially invalidated the
heap-anchor method; no useful in-plan third start exists (a repeat
would re-sample 1991 or scan — both forbidden/pointless). Canonical
reports preserved verbatim in
`reviews/archive/RE-C231/iteration-reports.md`.

## Actual behavior and limits

Real: the native Kotar opening text is packaged phrase16546 in
`sdb\dialogs\dialogsphrases.sdb`, proven twice — 1986 screenshot-text
match and 1989 native memory presence (8 opening hits, control52/
negative0). The deterministic Server dialogue pointer `[0x14088DE8]`
is valid through the opening; its `+0x2C4` D_Say key list is genuinely
empty (`head=0`, `keys=[]`) with close flag 0 while generation `+0x2C0`
transitions 0->1 — the positive control that distinguishes a real empty
list from a failed read. The opening page is therefore Client-side/
intro, not Server D_Say-backed. Five owned-process native runs
(PID18400/15788/23740/10116/7484) all completed with disposable reset
true and no owned process left; no debugger attach at any point; no
scan in r2.

Not real: no native page-ID/state field, no reply-key handle, no port-
side consequence. The 1989 heap anchor `0x3A6D308` is not reusable
across processes (1990). Port Page10443/13617 remains an unrelated
authored page. PORT_ONLY; optimization UNMEASURED.

Falsification ledger: (1) native page-ID/state field — ABSENT for the
Server D_Say list at the opening route (controlled); Client-side intro
state unlocated; (2) native-text vs packaged-page join — RESOLVED to
phrase16546 text (not Page10443); (3) native reply-choice execution
and post-reply Server state — unobserved, owned by C232.

## Acceptance — 1 of 3

1. Unmet: no anchor-reproducing run — 1990's targeted read found
   neither text nor control in the 1989 window. The miss is a method
   refutation (heap instability), not a repro.
2. Met (ABSENT): the Server page-list join is documented ABSENT with
   the searched structure (`+0x2C4` key list) and positive control
   (valid pointer, generation 0->1) named; no invented record.
3. Unmet: no port-side consequence on any consumer route; no product
   change.

## Repeat note

1987/1988 were equivalent null scans; the r1 revision closed the scan
phase by result. 1990 is not a repeat — it refutes cross-process heap-
anchor reuse with a clean targeted read. 1991's deterministic Server
probe is new capability: C232 reuses it without re-deriving.

## Successor

**RE-C232 r1/G2/N3**, baseline/review1991, cycle0/10, next1992, review
by1994/before1995: drive the native Kotar opening exactly one reply
forward (single state-gated click on reply1, then a fresh page check),
sampling the deterministic Server state before and after the advance.
Bind the second page via Server D_Say keys if the list populates, else
packaged text with controls, else documented ABSENT; one observed
port-side consequence tied to the binding. Reuses the C231 Server probe
addresses, 1991 ABSENT, 1989 text binding, C230 speaker binding, C228
center, C227 arrival; forbids re-deriving them, debugger attach, any
memory text scan, and raw heap-address reuse.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C231 CLOSED PARTIAL** at 1986–1991/6 starts (final r2);
  preserve all canonical reports; retain the ledger (phrase16546 text
  bound; Server D_Say list controlled-ABSENT at opening; heap anchors
  process-specific; Page10443 unrelated; no product).
- NEXT: RE-C232 r1/G2/N3 reply-driven Server dialogue join,
  baseline/review1991, next1992 only after verified activation and ONE
  acknowledged C231 reporter; no debugger/scans/heap-anchor reuse;
  PORT_ONLY; optimization UNMEASURED.

## Paths

- Review: `reviews/review-RE-C231-r2-close.md`
- Closure: `reviews/archive/RE-C231/closure.json`
- Reporter inputs: `reviews/archive/RE-C231/reporter-inputs.json`
- Verification: `reviews/archive/RE-C231/reviewer-verification-r2.json`
- Archives: `reviews/archive/RE-C231/task-plan-r2.md`,
  `reviews/archive/RE-C231/iteration-reports.md` (byte-verbatim, verified
  by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C231-r2-to-RE-C232.receipt.json`
