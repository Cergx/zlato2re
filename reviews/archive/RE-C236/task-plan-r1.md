<!-- re-plan {"cycle_id":"RE-C236","revision":1,"status":"active","type":"native Kotar post-close re-entry dialogue state via read-only sampling","global_milestone":"G1","baseline_iteration":1999,"review_baseline":1999,"N":3,"latest_review":"reviews/review-RE-C235-r1-close.md"} -->

# RE-C236 — Native Kotar post-close re-entry dialogue state via read-only sampling

## Coherent outcome and budget

Talk to Kotar again after the 1999 farewell close and sample
the deterministic Server dialogue state across the resting
post-close window and the re-entry. 1999 closed the farewell
exactly once: `[0x14088DE8]` valid (`66322432`), `+0x2C4`
empty, `+0x5528` stayed0, generation `+0x2C0` 0->1->2->3->4
across65 samples, visible close + HUD bracelet bound to the
packaged placed_close. That binding holds only for the close;
C236 tests whether a bounded re-talk re-opens (bound via
Server keys if the list populates, else packaged text with
controls), stays closed (bound resting state), or yields a
documented ABSENT — all equally valid bound outcomes. One
observed port-side consequence tied to the bound state
completes the cycle.

G1, baseline/review1999; cycle0/10; N3 permits2000–2002, review
by2002/before2003. N is a maximum, not a quota; all
failed/research/interrupted starts count; hard10. Begin BEFORE
substantive work. Whole project remains incomplete.

## Required inputs and reuse

Reuse the C232/C233/C234/C235 Server probe without re-deriving
it: `u32(0x14088DE8)` valid-during-dialogue, `+0x2C4`
D_Say/D_Answer key list (`{next:u32,key:u32}`, 16-node/seen-set
walk bound), `+0x5528` close flag, `+0x2C0` generation (0->4 =
opening, two advances, farewell close), 0.5s sampling cadence,
dialog-error-null control, entity-channel OSError(299)
distinguished, skill `goldenland-server-dialog-state-probe`.
Reuse the 1999 farewell-close binding (visible close + HUD
bracelet + packaged placed_close; D_Say and close-flag joins
controlled ABSENT), the 1998 reply1-branch ABSENT and packaged
`[15151,13699]` farewell binding, the 1996 reply2 ABSENT and
packaged `[12723,12724,15021]` continuation binding, the 1994
reply1-route ABSENT and `[12711,15021,12717]` binding, the
1986/1989 phrase16546 text binding (screenshot + 8 hits,
control52/negative0), C230 speaker binding (id2 284,68
`L1_3.P1_Kotar`, `scripts\persons\l1_3.p1_kotar.scr`), the 1993
`kotar_initial_world_inputs` packaged-initials consumer, the
1999 port mixed reward+deferred close, the C228 center rule and
the C227 arrival provenance. Forbid re-deriving any of them.
Forbid debugger attach/INT3 (C229 block stands). Forbid any
memory text scan of any scope (C231 scan phase closed). Forbid
raw heap-address reuse across processes (1990 refuted it).

## Dependent work/checkpoints

1. One owned-process native Kotar re-entry run under the
   operator-away gate: close the farewell via the 1999 route
   (menu input only, clicks outside the sampler lock),
   target-window capture (PrintWindow/DXGI), foreground/idle
   gates with abort on operator activity; close owned processes,
   record residual state. Sample the deterministic Server state
   every 0.5s through the resting window and the re-talk: pointer,
   +0x2C0, +0x2C4 walk, +0x5528.
2. Attempt re-talk within bounded state-gated world clicks with
   fresh screenshot/state checks: stop at the first visible
   re-open; cap attempts and record the attempt count. Bind the
   outcome via Server keys if the list populates, else packaged
   text identity with positive/negative controls for a re-opened
   page, else the bound resting state or documented ABSENT with
   searched structures and the generation control named. If the
   re-talk input itself proves unsupported after bounded
   attempts, record that input block honestly — a failed input
   route is a route fact, not an ABSENT page join. No invented
   records; ABSENT stays ABSENT.
3. One observed port-side consequence tied to the binding: a
   port consumer reflects the bound re-open/resting state, or a
   previously open join (re-open identity, re-entry handle)
   now resolves — plus affected-scope tests with exact
   count/time. Full terminal file only if a red contract/regression
   appears.

## Observable acceptance — all required for COMPLETED

1. One owned-process native re-entry run exists in `runs/`
   with provenance, target-window capture, resting + re-talk
   Server samples with the generation control, bounded-click
   evidence with attempt count, and verified cleanup; no
   debugger attach, no text scan, no heap-anchor reuse.
2. The re-entry/resting state is bound via Server keys,
   packaged identity with controls (or the bound resting state,
   or documented ABSENT with searched structures and the
   control), with no invented record; an unsupported-input
   outcome names the attempt bound and the observed block.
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
driver/user gate. Bounded state-gated re-talk clicks only; no dialogue-scroll
burst to choose a reply. No new save schema; no unrelated subsystem
deepening; no retrospective C211/C212/C222/C226/C229/C230/C231/C232/C233/C234/C235
acceptance; no proof-only interval or count/pin-only finalizer.

System-delta framing: this cycle binds the post-close re-entry
native state or closes the join, not an iteration/test count.
Assert only changed behavior plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline. Review at N
or achieved outcome, materially invalidated scope, protected-file need
or equivalent failures with no useful alternative; local
repairs/dependencies need no review. STOP/mode/owner/roles unchanged;
operator alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C235-r1-close.md; C235 closed COMPLETED, cycle open.
