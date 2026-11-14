<!-- re-plan {"cycle_id":"RE-C235","revision":1,"status":"active","type":"native Kotar farewell-page closure transition via read-only sampling","global_milestone":"G2","baseline_iteration":1998,"review_baseline":1998,"N":3,"latest_review":"reviews/review-RE-C234-r1-close.md"} -->

# RE-C235 — Native Kotar farewell-page closure transition via read-only sampling

## Coherent outcome and budget

Close the native Kotar farewell page exactly once and sample
the deterministic Server dialogue state before and after the
close. 1998 proved the reply1-branch route list-free:
`[0x14088DE8]` valid (`66519040`), `+0x2C4` empty, generation
`+0x2C0` 0->1->2->3 across75 samples, with the visible farewell
bound to packaged `[15151,13699]`. That ABSENT holds only for
the page advance; C235 tests whether the farewell `1. Прощайте.`
click produces the `+0x5528` close transition with the
generation control, or a further page (bound via Server keys if
the list populates, else packaged text with controls), or a
documented ABSENT — all equally valid bound outcomes. One
observed port-side consequence tied to the bound state
completes the cycle.

G2, baseline/review1998; cycle0/10; N3 permits1999–2001, review
by2001/before2002. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C232/C233/C234 Server probe without re-deriving it:
`u32(0x14088DE8)` valid-during-dialogue, `+0x2C4` D_Say/D_Answer
key list (`{next:u32,key:u32}`, 16-node/seen-set walk bound),
`+0x5528` close flag, `+0x2C0` generation (0->3 = active through
two advances), 0.5s sampling cadence, dialog-error-null control,
entity-channel OSError(299) distinguished, skill
`goldenland-server-dialog-state-probe`. Reuse the 1998
reply1-branch ABSENT and packaged `[15151,13699]` farewell
binding, the 1996 reply2 ABSENT and packaged
`[12723,12724,15021]` continuation binding, the 1994 reply1-route
ABSENT and `[12711,15021,12717]` binding, the 1986/1989
phrase16546 text binding (screenshot + 8 hits,
control52/negative0), C230 speaker binding (id2 284,68
`L1_3.P1_Kotar`, `scripts\persons\l1_3.p1_kotar.scr`), the 1993
`kotar_initial_world_inputs` packaged-initials consumer, the C228
center rule and the C227 arrival provenance. Forbid re-deriving
any of them. Forbid debugger attach/INT3 (C229 block stands).
Forbid any memory text scan of any scope (C231 scan phase
closed). Forbid raw heap-address reuse across processes (1990
refuted it).

## Dependent work/checkpoints

1. One owned-process native Kotar farewell run under the
   operator-away gate: menu input only, target-window capture
   (PrintWindow/DXGI), foreground/idle gates with abort on operator
   activity; close owned processes, record residual state. Sample
   the deterministic Server state every 0.5s from farewell
   appearance: pointer, +0x2C0, +0x2C4 walk, +0x5528. Reproduce
   the 1998 pre-click control (valid pointer, empty list,
   generation active) on the farewell page.
2. Close the farewell exactly once: one state-gated click on the
   farewell reply row (`1. Прощайте.`), then a fresh state check —
   no burst, no second click without a new state read. The click
   must run outside the sampler lock (1995 deadlock fix retained).
   Keep sampling before and after the close. Bind the post-click
   state via the +0x5528 close transition with the generation
   control for a close, else Server D_Say keys if the list
   populates, else packaged text identity with positive/negative
   controls for a further page, else documented ABSENT with
   searched structures and the generation control named. No
   invented records; ABSENT stays ABSENT.
3. One observed port-side consequence tied to the binding: a port
   consumer reflects the bound close/page state, or a previously
   open join (farewell-close identity, close handle, close flag)
   now resolves — plus affected-scope tests with exact
   count/time. Full terminal file only if a red contract/regression
   appears.

## Observable acceptance — all required for COMPLETED

1. One owned-process native farewell-close run exists in `runs/`
   with provenance, target-window capture, pre/post Server samples
   with the generation control, single-click evidence and verified
   cleanup; no debugger attach, no text scan, no heap-anchor reuse.
2. The post-click close/page/reply state is bound via the close
   flag with control, Server keys, or packaged identity with
   controls (or documented ABSENT with searched structures and
   the control), with no invented record.
3. One port-side consequence is observed on a live consumer route
   tied to the binding; a falsification ledger names every
   still-open join.

## Boundaries and review

Dynamic native RE under the operator envelope
(`runs/opencode-migration/operator-desktop-resumption-20261113.md`):
single primary; STOP/pending gates authoritative; authoritative/legacy
roots immutable; executable runtime only `runtime/disposable/work`;
active desktop work only while the operator is away — require target
foreground and stable GetLastInputInfo, abort before input/capture on
any user input, foreground change or cursor movement; no focus stealing
while operator active; prefer target-window capture; close owned
processes. UAC explicit; no persistence/security-policy changes.
Project-root writes only. No second autonomous process, no new
driver/user gate. One state-gated farewell click only; no dialogue-scroll
burst to choose a reply. No new save schema; no unrelated subsystem
deepening; no retrospective C211/C212/C222/C226/C229/C230/C231/C232/C233/C234
acceptance; no proof-only interval or count/pin-only finalizer.

System-delta framing: this cycle binds the farewell-page native
close state or closes the join, not an iteration/test count.
Assert only changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C234-r1-close.md; C234 closed COMPLETED, cycle open.
