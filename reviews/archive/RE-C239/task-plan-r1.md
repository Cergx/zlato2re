<!-- re-plan {"cycle_id":"RE-C239","revision":1,"status":"active","type":"port native-authored save-schema discipline","global_milestone":"G5","baseline_iteration":2008,"review_baseline":2008,"N":3,"latest_review":"reviews/review-RE-C238-r2-close.md"} -->

# RE-C239 — Port native-authored save-schema discipline

## Coherent outcome and budget

No native-authored save enters the port without a
capture-source equality control: every fixture pins the
native capture point, baseline contamination is refused
with a named reason, invalid headers refuse with a
stable-copy retry, and the two real native writes
(2005 post 159,305 valid + 2006 post 159,586
mid-write-invalid) become regression fixtures. C238
proved in-dialogue F5 never writes, so the port must
never again treat a baseline copy as a native state.

G5, baseline/review2008; cycle0/10; N3 permits2009–2011,
review by2011/before2012. N is a maximum, not a quota;
all failed/research/interrupted starts count; hard10.
Begin BEFORE substantive work. Whole project incomplete.

## Required inputs and reuse

Reuse the C238 finding (2008 triple baseline-equal,
only post-close F5 native), the 2005-post valid and
2006-post mid-write native pair, existing BT_* decoders
and schema fixtures, and the C224/C225 saved-inspection
read-only contract. Forbid deriving any new save schema
or decoder unless an existing one provably cannot parse
a captured fixture — and then only the minimal field
join. Forbid any in-dialogue F5 acquisition rerun. Forbid
debugger attach/INT3 (C229 block stands). Forbid any
memory text scan (C231 scan phase closed). Forbid raw
heap-address reuse (1990 refuted it). Forbid any
post-close world/panel input chase (C237 closed it).

## Dependent work/checkpoints

1. Pin the 2005-post and 2006-post native writes as
   read-only regression fixtures with capture-point
   provenance (page, generation, HUD state) and exact
   byte digests; add the 2008 baseline-equal triple as
   the contamination negative.
2. Add the capture-source equality control on the live
   consumer route: a native-authored save that equals
   the baseline at an in-dialogue capture point is
   refused with a named reason and no partial install;
   an invalid-header save refuses, and a stable-copy
   retry succeeds on the same route.
3. Affected-scope tests with exact count/time for the
   refusal, the retry and the two fixtures; full
   terminal file only if a red contract/regression
   appears. A falsification ledger names every
   still-open save join.

## Observable acceptance — all required for COMPLETED

1. The two native post-close fixtures and the 2008
   contamination negative exist with provenance and
   exact digests; no invented record.
2. The live consumer refuses baseline contamination
   with a named reason and no partial install, and
   recovers from an invalid header via stable-copy
   retry on the same route.
3. Affected-scope tests pass with exact count/time;
   a falsification ledger names every still-open join.

## Boundaries and review

PORT_ONLY fixtures and consumer; no new native
acquisition in the first interval except the explicit
menu-save-vs-dialogue-save discriminator if it stays
cheap (one owned run, away gate, verified cleanup).
Project-root writes only. No second autonomous process,
no new driver/user gate. No new save schema; no
unrelated subsystem deepening; no retrospective
C211/C212/C222/C226/C229/C230/C231/C232/C233/C234/C235/
C236/C237/C238 acceptance; no proof-only interval or
count/pin-only finalizer.

System-delta framing: this cycle binds save-schema
discipline for native-authored saves or closes it, not
an iteration/test count. Assert only changed behavior
plus its intended consumer.

Optimization UNMEASURED absent a like-for-like baseline.
Review at N or achieved outcome, materially invalidated
scope, protected-file need or equivalent failures with
no useful alternative; local repairs/dependencies need
no review. STOP/mode/owner/roles unchanged; operator
alone clears STOP.
No user-only blocker. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Latest review: reviews/review-RE-C238-r2-close.md; C238 closed PARTIAL, successor active.
