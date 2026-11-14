<!-- re-plan {"cycle_id":"RE-C238","revision":1,"status":"active","type":"native farewell-close persistence join via read-only save diff","global_milestone":"G1","baseline_iteration":2004,"review_baseline":2004,"N":3,"latest_review":"reviews/review-RE-C237-r1-close.md"} -->

# RE-C238 — Native farewell-close persistence join via read-only save diff

## Coherent outcome and budget

Capture native saves immediately before and after the Kotar
farewell close (the 1999 route) and diff the bracelet/quest
delta through EXISTING BT_* decoders, read-only. C235 bound
the visible close (HUD bracelet, gen0->4, empty D_Say,
+0x5528 stayed0) and the port commits Hero bracelet +
MainQuest + 2 road requests on the authored close — but the
native owner/quest persistence is unobserved. C237 closed
the panel chase: the C236 panel never reproduced in three
probed runs, so no further panel-point input is in scope.
One observed port-side persistence consequence tied to the
binding completes the cycle; documented ABSENT (with
searched structures and the generation control named) is an
equally valid bound outcome.

G1, baseline/review2004; cycle0/10; N3 permits2005–2007, review
by2007/before2008. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C232/C233/C234/C235 close route (branch300,665,
close300,652, clicks outside the sampler lock), the C232–C237
Server probe (`u32(0x14088DE8)`, `+0x2C4` key list 16-node
bound, `+0x5528` close flag, `+0x2C0` generation, 0.5s
cadence, dialog-error-null control, entity OSError(299)
distinguished, full `_dialog_state` after-reads; skill
`goldenland-server-dialog-state-probe`), existing BT_*
decoders and the C235 bindings (visible close, HUD bracelet,
packaged placed_close, port mixed reward+deferred fix).
Forbid deriving any new decoder unless an existing one
provably cannot parse the captured saves — and then only the
minimal field join, never a new save schema. Forbid debugger
attach/INT3 (C229 block stands). Forbid any memory text scan
(C231 scan phase closed). Forbid raw heap-address reuse
(1990 refuted it). Forbid any post-close world/panel input
chase (C237 closed it).

## Dependent work/checkpoints

1. One owned-process native close run under the operator-away
   gate: reach the farewell state, capture a pre-close save,
   execute the 1999 close (menu input only, clicks outside
   the sampler lock), capture a post-close save; target-window
   capture (PrintWindow/DXGI), foreground/idle gates with
   abort on operator activity; then close owned processes,
   record residual state. Sample the deterministic Server
   state every 0.5s through the close: pointer, +0x2C0,
   +0x2C4 walk, +0x5528.
2. Diff pre/post saves through existing BT_* decoders,
   read-only: bind the bracelet/quest delta (owner, quest
   flags, journal entries) or document ABSENT with searched
   structures/chunks and the generation control. No invented
   records; ABSENT stays ABSENT. No save-schema change.
3. One observed port-side consequence tied to the binding: a
   port consumer reflects the bound persistence delta, or
   a previously open join (native owner/quest internals)
   now resolves — plus affected-scope tests with exact
   count/time. Full terminal file only if a red contract/regression
   appears.

## Observable acceptance — all required for COMPLETED

1. One owned-process native close run exists in `runs/`
   with provenance, target-window capture, pre/post-close
   saves, close-window Server samples with the generation
   control and verified cleanup; no debugger attach, no text
   scan, no heap-anchor reuse, no panel chase.
2. The bracelet/quest persistence delta is bound via existing
   decoders, or documented ABSENT with searched structures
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
driver/user gate. Bounded state-gated close input only; no dialogue-scroll
burst to choose a reply. No new save schema; no unrelated subsystem deepening; no retrospective
C211/C212/C222/C226/C229/C230/C231/C232/C233/C234/C235/C236/C237
acceptance; no proof-only interval or count/pin-only finalizer.

System-delta framing: this cycle binds the farewell-close
persistence join or closes it, not an iteration/test count.
Assert only changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C237-r1-close.md; C237 closed PARTIAL, cycle open.
