<!-- re-plan {"cycle_id":"RE-C238","revision":2,"status":"active","type":"native farewell-close persistence join via read-only save diff","global_milestone":"G1","baseline_iteration":2004,"review_baseline":2007,"N":2,"latest_review":"reviews/review-RE-C238-r1.md"} -->

# RE-C238 — Native farewell-close persistence join via read-only save diff

## Coherent outcome and budget

Bind the native farewell-close persistence join or
close it: the opening-vs-first-reply reward edge
pinned by one generation1/opening save, plus one
observed port timing consequence. R1 (2005–2007, 3/10)
proved the post-close F5 save real, the close delta
ABSENT (2006 pre/post pair, both bracelet kind25/
ref1019/1 + MainQuest1) and the branch delta ABSENT
(2007 Page12711/Page15151 pair, both 159,522 bytes,
identical wallet/quest) — so the C235 port close-
commit is later than native persistence. R2 finishes
that same lead with the same method: one gen1 save to
resolve opening vs first reply, then the minimal port
timing consequence. Documented ABSENT (with searched
structures and the generation control named) is an
equally valid bound outcome.

G1, baseline2004/review2007; cycle3/10; N2 permits2008–2009, review
by2009/before2010. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C232/C233/C234/C235 close route (branch300,665,
close300,652, clicks outside the sampler lock), the C232–C237
Server probe (`u32(0x14088DE8)`, `+0x2C4` key list 16-node
bound, `+0x5528` close flag, `+0x2C0` generation, 0.5s
cadence, dialog-error-null control, entity OSError(299)
distinguished, full `_dialog_state` after-reads; skill
`goldenland-server-dialog-state-probe`), the 2005 F5-save
proof, the 2006 pre/post pair (close delta ABSENT), the
2007 Page12711/Page15151 pair (branch delta ABSENT),
existing BT_* decoders and the C235 bindings (visible
close, HUD bracelet, packaged placed_close, port mixed
reward+deferred fix).
Forbid deriving any new decoder unless an existing one
provably cannot parse the captured saves — and then only the
minimal field join, never a new save schema. Forbid debugger
attach/INT3 (C229 block stands). Forbid any memory text scan
(C231 scan phase closed). Forbid raw heap-address reuse
(1990 refuted it). Forbid any post-close world/panel input
chase (C237 closed it).

## Dependent work/checkpoints

1. One owned-process native run under the operator-away
   gate: reproduce the 2007 route, F5 and copy slot0 at
   the opening/generation1 state (wait for write-stable
   before copying, copy before menu cleanup), then the
   Page12711/Page15151 saves as controls; target-window
   capture (PrintWindow/DXGI), foreground/idle gates with
   abort on operator activity; then close owned processes,
   record residual state. Sample the deterministic Server
   state every 0.5s through the run: pointer, +0x2C0,
   +0x2C4 walk, +0x5528.
2. Diff the gen1 save against the 2007 pair through
   existing BT_* decoders, read-only: bind whether the
   reward (owner, quest flags, journal entries) persists
   at opening or on the first reply, or document ABSENT
   with searched structures/chunks and the generation
   control. No invented records; ABSENT stays ABSENT.
   No save-schema change.
3. One observed port-side timing consequence tied to the
   binding: the C235 close-commit moves earlier or is
   proven equivalent on a live consumer route — plus
   affected-scope tests with exact count/time. Full
   terminal file only if a red contract/regression
   appears. A falsification ledger names every still-
   open join.

## Observable acceptance — all required for COMPLETED

1. One owned-process native run exists in `runs/`
   with provenance, target-window capture, the gen1
   save plus Page12711/Page15151 controls, close-window
   Server samples with the generation control and
   verified cleanup; no debugger attach, no text
   scan, no heap-anchor reuse, no panel chase.
2. The opening-vs-first-reply persistence edge is bound
   via existing decoders, or documented ABSENT with
   searched structures and the control, with no
   invented record.
3. One port-side timing consequence is observed on a live
   consumer route tied to the binding; a falsification
   ledger names every still-open join.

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
driver/user gate. Bounded state-gated dialogue input only; no dialogue-scroll
burst to choose a reply. No new save schema; no unrelated subsystem deepening; no retrospective
C211/C212/C222/C226/C229/C230/C231/C232/C233/C234/C235/C236/C237
acceptance; no proof-only interval or count/pin-only finalizer. No
second extension for another edge: r2 closes honestly.

System-delta framing: this cycle binds the farewell-close
persistence join or closes it, not an iteration/test count.
Assert only changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C238-r1.md; r1 extended (same outcome/method), cycle open.
