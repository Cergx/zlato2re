<!-- re-plan {"cycle_id":"RE-C232","revision":1,"status":"active","type":"reply-driven Server dialogue join via read-only sampling","global_milestone":"G2","baseline_iteration":1991,"review_baseline":1991,"N":3,"latest_review":"reviews/review-RE-C231-r2-close.md"} -->

# RE-C232 — Reply-driven Server dialogue join via read-only sampling

## Coherent outcome and budget

Drive the opened native Kotar dialogue exactly one reply forward and
sample the deterministic Server dialogue state before and after the
advance. 1991 proved the opening route list-free: `[0x14088DE8]`
valid, `+0x2C4` empty, generation `+0x2C0` 0->1. That ABSENT holds only
for the pre-reply route; C232 tests whether the list populates after
reply1. One observed port-side consequence tied to the bound page
completes the cycle.

G2, baseline/review1991; cycle0/10; N3 permits1992–1994, review
by1994/before1995. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C231 Server probe without re-deriving it: `u32(0x14088DE8)`
valid-during-dialogue, `+0x2C4` D_Say/D_Answer key list
(`{next:u32,key:u32}`, 16-node/seen-set walk bound), `+0x5528` close
flag, `+0x2C0` generation (0->1 = active), 0.5s sampling cadence,
skill `goldenland-server-dialog-state-probe`. Reuse the 1991 opening
ABSENT, the 1986/1989 phrase16546 text binding (screenshot + 8 hits,
control52/negative0), C230 speaker binding (id2 284,68
`L1_3.P1_Kotar`, `scripts\persons\l1_3.p1_kotar.scr`), the C228 center
rule and the C227 arrival provenance. Forbid re-deriving any of them.
Forbid debugger attach/INT3 (C229 block stands). Forbid any memory
text scan of any scope (C231 scan phase closed). Forbid raw
heap-address reuse across processes (1990 refuted it).

## Dependent work/checkpoints

1. One owned-process native Kotar opening run under the operator-away
   gate: menu input only, target-window capture (PrintWindow/DXGI),
   foreground/idle gates with abort on operator activity; close owned
   processes, record residual state. Sample the deterministic Server
   state every 0.5s from page appearance: pointer, +0x2C0, +0x2C4
   walk, +0x5528. Reproduce the 1991 pre-reply control (valid pointer,
   empty list, generation active).
2. Advance the dialogue exactly once: one state-gated click on reply1,
   then a fresh page check — no burst, no second click without a new
   state read. Keep sampling before and after the advance. Bind the
   second page via Server D_Say keys if the list populates, else
   packaged text identity with positive/negative controls, else
   documented ABSENT with searched structures and the generation
   control named. No invented records; ABSENT stays ABSENT.
3. One observed port-side consequence tied to the binding: a port
   consumer reflects the bound reply/page state, or a previously open
   join (second-page identity, reply handle) now resolves — plus
   affected-scope tests with exact count/time. Full terminal file only
   if a red contract/regression appears.

## Observable acceptance — all required for COMPLETED

1. One owned-process native reply-advance run exists in `runs/` with
   provenance, target-window capture, pre/post Server samples with
   the generation control, single-click evidence and verified cleanup;
   no debugger attach, no text scan, no heap-anchor reuse.
2. The second page/reply state is bound via Server keys or packaged
   identity with controls (or documented ABSENT with searched
   structures and the control), with no invented record.
3. One port-side consequence is observed on a live consumer route tied
   to the binding; a falsification ledger names every still-open join.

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
deepening; no retrospective C211/C212/C222/C226/C229/C230/C231
acceptance; no proof-only interval or count/pin-only finalizer.

System-delta framing: this cycle binds the post-reply native dialogue
state or closes the join, not an iteration/test count. Assert only
changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C231-r2-close.md; C231 closed PARTIAL, cycle open.
