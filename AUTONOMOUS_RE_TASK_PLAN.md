<!-- re-plan {"cycle_id":"RE-C234","revision":1,"status":"active","type":"native reply1-branch dialogue continuation via read-only sampling","global_milestone":"G2","baseline_iteration":1996,"review_baseline":1996,"N":3,"latest_review":"reviews/review-RE-C233-r1-close.md"} -->

# RE-C234 — Native reply1-branch dialogue continuation via read-only sampling

## Coherent outcome and budget

Drive the native Kotar continuation exactly one reply1-branch step
forward and sample the deterministic Server dialogue state before
and after the advance. 1996 proved the reply2 route list-free:
`[0x14088DE8]` valid (`0x3F00000`), `+0x2C4` empty, generation
`+0x2C0` 0->1->2->3 across75 samples, with the visible
continuation bound to packaged `[12723,12724,15021]`. That ABSENT
holds only for the reply2 route; C234 tests whether the list
populates after the reply1 branch (`Нет, не очень...`) is chosen,
or whether the branch closes the dialogue (a `+0x5528` close
transition with the generation control is an equally valid bound
outcome). One observed port-side consequence tied to the bound
state completes the cycle.

G2, baseline/review1996; cycle0/10; N3 permits1997–1999, review
by1999/before2000. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C232/C233 Server probe without re-deriving it:
`u32(0x14088DE8)` valid-during-dialogue, `+0x2C4` D_Say/D_Answer
key list (`{next:u32,key:u32}`, 16-node/seen-set walk bound),
`+0x5528` close flag, `+0x2C0` generation (0->3 = active through
two advances), 0.5s sampling cadence, skill
`goldenland-server-dialog-state-probe`. Reuse the 1996 reply2
ABSENT and packaged `[12723,12724,15021]` continuation binding,
the 1994 reply1-route ABSENT and `[12711,15021,12717]` binding,
the 1986/1989 phrase16546 text binding (screenshot + 8 hits,
control52/negative0), C230 speaker binding (id2 284,68
`L1_3.P1_Kotar`, `scripts\persons\l1_3.p1_kotar.scr`), the 1993
`kotar_initial_world_inputs` packaged-initials consumer, the C228
center rule and the C227 arrival provenance. Forbid re-deriving
any of them. Forbid debugger attach/INT3 (C229 block stands).
Forbid any memory text scan of any scope (C231 scan phase
closed). Forbid raw heap-address reuse across processes (1990
refuted it; 1996 evidence server-value transcription corrected).

## Dependent work/checkpoints

1. One owned-process native Kotar continuation run under the
   operator-away gate: menu input only, target-window capture
   (PrintWindow/DXGI), foreground/idle gates with abort on operator
   activity; close owned processes, record residual state. Sample
   the deterministic Server state every 0.5s from continuation
   appearance: pointer, +0x2C0, +0x2C4 walk, +0x5528. Reproduce
   the 1996 pre-click control (valid pointer, empty list,
   generation active) on the reply2 continuation page.
2. Advance the continuation exactly once: one state-gated click on
   reply1 (`Нет, не очень...`), then a fresh page check — no
   burst, no second click without a new state read. The click must
   run outside the sampler lock (1995 deadlock fix retained). Keep
   sampling before and after the advance. Bind the post-click
   state via Server D_Say keys if the list populates, else
   packaged text identity with positive/negative controls for a
   page, else the +0x5528 close transition with the generation
   control for a close, else documented ABSENT with searched
   structures and the generation control named. No invented
   records; ABSENT stays ABSENT.
3. One observed port-side consequence tied to the binding: a port
   consumer reflects the bound reply1/page/close state, or a
   previously open join (reply1-page identity, reply handle, close
   flag) now resolves — plus affected-scope tests with exact
   count/time. Full terminal file only if a red contract/regression
   appears.

## Observable acceptance — all required for COMPLETED

1. One owned-process native reply1-branch run exists in `runs/`
   with provenance, target-window capture, pre/post Server samples
   with the generation control, single-click evidence and verified
   cleanup; no debugger attach, no text scan, no heap-anchor reuse.
2. The post-click page/close/reply state is bound via Server keys
   or packaged identity with controls (or documented ABSENT with
   searched structures and the control), with no invented record.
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
driver/user gate. One state-gated reply click only; no dialogue-scroll
burst to choose a reply. No new save schema; no unrelated subsystem
deepening; no retrospective C211/C212/C222/C226/C229/C230/C231/C232/C233
acceptance; no proof-only interval or count/pin-only finalizer.

System-delta framing: this cycle binds the reply1-branch native
dialogue state or closes the join, not an iteration/test count.
Assert only changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C233-r1-close.md; C233 closed COMPLETED, cycle open.
