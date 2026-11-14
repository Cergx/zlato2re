<!-- re-plan {"cycle_id":"RE-C231","revision":2,"status":"active","type":"native dialogue-state join via read-only sampling","global_milestone":"G2","baseline_iteration":1985,"review_baseline":1989,"N":3,"latest_review":"reviews/review-RE-C231-r1.md"} -->

# RE-C231 — Native dialogue-state join via read-only sampling

## Coherent outcome and budget

Bind the opened native Kotar dialogue to its exact packaged page/state
or document the join ABSENT with searched structures plus a positive
control, with zero debugger attach. R1 (1986–1989, 4/10) validated
the native opening text as packaged phrase16546 in memory (first
opening hit `0x3A6D308`, control52/negative0) but found no numeric
page-ID/state or reply key; full-memory text scans are exhausted and
forbidden to repeat. R2 works exclusively by ReadProcessMemory
pointer/state follow-up from the validated anchor. One observed
port-side consequence tied to the binding completes the cycle.

G2, baseline1985/review1989; cycle4/10; N3 permits1990–1992, review by1992/before1993.
N is a maximum, not a quota; all failed/research/interrupted starts count; hard10.
Begin BEFORE substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse C230 speaker binding (id2 284,68 `L1_3.P1_Kotar`,
`scripts\persons\l1_3.p1_kotar.scr`), C228 center rule (pixel==cell*[12,9]+[6,4],
9/9 + id22 40/40), C227 arrival (PID14368, arrival.json), 1982 slot1/RL_5
load identity, 1986 phrase16546 text binding, 1989 anchor
(`0x3A6D308`, 8 opening hits, control52/negative0, 155,516,928 bytes
scanned), C226–C228 packaged producer rows, C211r3 corrected Server
inputs as read-only reference, and C212/C222 retained negatives.
Forbid re-deriving any of them. Forbid debugger attach/INT3: the C229
64-bit Python/WOW64 path is blocked. Forbid repeating any full or
bounded memory text scan: the scan phase closed by result in1989.

## Dependent work/checkpoints

1. One owned-process native dialogue-open run reproducing the 1989
   anchor: disposable work runtime, foreground/idle gates, abort on
   operator activity; menu input only; target-window capture
   (PrintWindow/DXGI) plus ReadProcessMemory confirmation of the
   phrase16546 opening text with the same positive/negative controls;
   close owned processes, record residual state.
2. Pointer/state follow-up from the anchor: ReadProcessMemory-only
   reads within ±4KB of each opening hit — dword-aligned page-ID/state
   candidates, pointer chains toward the text, reply-key handles in
   the dialogue structure neighborhood; a positive control on every
   claimed read. Native page-ID/state bound to its exact packaged
   page/state, or documented ABSENT with the searched structures and
   positive control named. No invented records; ABSENT stays ABSENT.
3. One observed port-side consequence tied to the binding: a port
   consumer reflects the bound state, or a previously open join
   (page identity, reply list) now resolves — plus affected-scope tests with
   exact count/time. Full terminal file only if a red contract/regression appears.

## Observable acceptance — all required for COMPLETED

1. One anchor-reproducing native run exists in `runs/` with
   owned-process provenance, capture plus validated text-anchor
   evidence with positive/negative controls, and verified cleanup;
   no debugger attach occurred, and no memory text scan was run.
2. The native page-ID/state is bound to its exact packaged page/state
   (or documented ABSENT with searched structures and positive control),
   with no invented record.
3. One port-side consequence is observed on a live consumer route tied to
   the binding; a falsification ledger names every still-open join.

## Boundaries and review

Dynamic native RE under the operator envelope
(`runs/opencode-migration/operator-desktop-resumption-20261113.md`):
single primary; STOP/pending gates authoritative; authoritative/legacy
roots immutable; executable runtime only `runtime/disposable/work`;
active desktop work only while the operator is away — require target
foreground and stable GetLastInputInfo, abort before input/capture on any
user input, foreground change or cursor movement; no focus stealing while
operator active; prefer target-window capture; close owned processes. UAC
explicit; no persistence/security-policy changes. Project-root writes only.
No second autonomous process, no new driver/user gate. No debugger
attach/INT3/transient patches. No repeated memory text scan of any scope.
No new save schema; no unrelated subsystem deepening; no retrospective
C211/C212/C222/C226/C229/C230 acceptance; no proof-only interval or
count/pin-only finalizer.

System-delta framing: this cycle binds one native dialogue state to its
packaged page or closes one join, not an iteration/test count. Assert only
changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N or
achieved outcome, materially invalidated scope, protected-file need or
equivalent failures with no useful alternative; local repairs/dependencies
need no review. STOP/mode/owner/roles unchanged; operator alone clears
STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C231-r1.md; r1 revised (same outcome), cycle open.
