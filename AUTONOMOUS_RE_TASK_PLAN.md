<!-- re-plan {"cycle_id":"RE-C237","revision":1,"status":"active","type":"native post-close trade-panel join via read-only sampling","global_milestone":"G1","baseline_iteration":2001,"review_baseline":2001,"N":3,"latest_review":"reviews/review-RE-C236-r1-close.md"} -->

# RE-C237 — Native post-close trade-panel join via read-only sampling

## Coherent outcome and budget

Re-enter the native trade/inventory panel after the Kotar
farewell close and sample the deterministic Server dialogue
state beside it. 2001 bound the re-entry as a panel route:
two world interactions retained generation4 with an empty
D_Say list and `retalk1.png` shows the panel, not a dialogue
page; the port pins NoDialoguePage after the exact close.
That binding holds only for the route identity; C237 tests
whether the panel route carries any dialogue-key/panel-state
signal (bound via Server keys if the list populates),
stays dialogue-silent (bound resting state beside the
visible panel), or yields a documented ABSENT — all equally
valid bound outcomes. One observed port-side trade-panel
join consequence tied to the binding completes the cycle.
The C236 third-point loss was a probe-scheduling defect:
the bounded panel probe MUST be sequenced and delivered
BEFORE menu cleanup, with the exact delivered-click count;
record the count, never the schedule.

G1, baseline/review2001; cycle0/10; N3 permits2002–2004, review
by2004/before2005. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C232/C233/C234/C235/C236 Server probe without
re-deriving it: `u32(0x14088DE8)` valid-during-dialogue,
`+0x2C4` D_Say/D_Answer key list (`{next:u32,key:u32}`,
16-node/seen-set walk bound), `+0x5528` close flag, `+0x2C0`
generation (0->4 = opening, two advances, farewell close),
0.5s sampling cadence, dialog-error-null control,
entity-channel OSError(299) distinguished, after-reads as
full `_dialog_state` (head+keys, not count-only), skill
`goldenland-server-dialog-state-probe`. Reuse the 1999
farewell-close route (branch300,665, close300,652, clicks
outside the sampler lock), the 2001 panel-route binding
(viewed `retalk1.png` coin rows 91/1000, retained gen4,
empty D_Say, `reopened` null), the 2001 port NoDialoguePage
pin, the C234 `[15151,13699]` and C233 `[12723,12724,15021]`
packaged bindings, the 1986/1989 phrase16546 text binding,
C230 speaker binding (id2 284,68 `L1_3.P1_Kotar`), the 1993
`kotar_initial_world_inputs` consumer, the C228 center rule
and the C227 arrival provenance. Forbid re-deriving any of
them. Forbid debugger attach/INT3 (C229 block stands).
Forbid any memory text scan of any scope (C231 scan phase
closed). Forbid raw heap-address reuse across processes
(1990 refuted it). Forbid a third close-route rerun that
only chases the C236 missing point.

## Dependent work/checkpoints

1. One owned-process native panel probe under the
   operator-away gate: close the farewell via the 1999 route
   (menu input only, clicks outside the sampler lock),
   target-window capture (PrintWindow/DXGI), foreground/idle
   gates with abort on operator activity; deliver the
   bounded panel probe BEFORE menu cleanup with fresh
   screenshot/state checks (stop at the first visible
   panel); then close owned processes, record residual
   state. Sample the deterministic Server state every 0.5s
   through the resting window and the panel: pointer,
   +0x2C0, +0x2C4 walk, +0x5528.
2. Attempt panel re-entry within bounded state-gated world
   input with fresh screenshot/state checks: cap attempts
   and record the delivered-click count (not the schedule).
   Bind the outcome via Server keys if the list populates,
   else the bound dialogue-silent resting state beside the
   visible panel, else documented ABSENT with searched
   structures and the generation control named. No invented
   records; ABSENT stays ABSENT. No panel-state memory
   model beyond what the probe reads.
3. One observed port-side consequence tied to the binding: a
   port consumer reflects the bound panel/silent state, or
   a previously open join (panel route, re-entry handle)
   now resolves — plus affected-scope tests with exact
   count/time. Full terminal file only if a red contract/regression
   appears.

## Observable acceptance — all required for COMPLETED

1. One owned-process native panel run exists in `runs/`
   with provenance, target-window capture, resting + panel
   Server samples with the generation control, bounded-probe
   evidence with the exact delivered-click count, and
   verified cleanup; probe delivered before cleanup; no
   debugger attach, no text scan, no heap-anchor reuse.
2. The panel/dialogue state is bound via Server keys, the
   bound dialogue-silent resting state beside the visible
   panel, or documented ABSENT with searched structures
   and the control, with no invented record.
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
driver/user gate. Bounded state-gated panel input only, sequenced
before cleanup; no dialogue-scroll burst to choose a reply. No new
save schema; no unrelated subsystem deepening; no retrospective
C211/C212/C222/C226/C229/C230/C231/C232/C233/C234/C235/C236
acceptance; no proof-only interval or count/pin-only finalizer.

System-delta framing: this cycle binds the panel/dialogue-state
join or closes it, not an iteration/test count.
Assert only changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C236-r1-close.md; C236 closed PARTIAL, cycle open.
