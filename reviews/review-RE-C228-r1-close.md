# RE-C228 r1 — close COMPLETED; cell-center spawn rule proven 9/9; reverse l2_2_1 unblocked; occupancy predicate remains open

## Decision and accounting

**close_completed; acceptance_met:true; cycle_closed:true; project_complete:false.**
One COMPLETED start1981 and canonical report preserved verbatim; final
r1/G2, baseline/review1980/N5, cycle1/10, interval1/5, nine ceiling starts
unused. Early review on achieved outcome at interval1/5. All three original
acceptance criteria met at the stated observed scope: native landing rule
with owned-process provenance; exact cell-center binding with no invented
record; one observed live port consequence (previously refusing reverse
now resolves) plus walk-scope tests and an explicit still-open ledger.
The +6,+4 is now a proven coordinate convention, not a one-off observation.
No occupancy/vtable predicate recovered.

## Real product and original acceptance

1. **Met (via reuse, no new 1981 desktop run).** `runs/iteration1981-c228/
   center-rule.json` proves `pixel == cell*[12,9]+[6,4]` on the first
   initialized spawn sample (t1068754.4741884, 9/9 entities match, ids
   0-7+22 with exact grid/position/expected). Player id22 stable 40/40
   at 3354,643. Source is C227 `runs/iteration1980-c227/arrival.json`
   from owned-process PID14368 (`runs/20261113T145709.838867Z-input-
   d33bb62f/`, status COMPLETED, cleanup_errors[], HKCU restored,
   disposable reset, screenshots step-000/001/002). No 1981 owned
   process, capture, or cleanup occurred; reuse is accepted here because
   the existing owned-process data already contained the spawn sample
   proving the rule. Forcing a redundant desktop run would add no
   information. Future predicate work still requires new observations.
2. **Met.** +6,+4 explained: packaged entries use top-left
   (cell*[12,9]), native spawn uses centers (+6,+4). Example: l2_2_1
   entry 32,94 top-left 384,846 (blocked) vs center 390,850 (accepted).
   No invented record; packaged pointers retained (L2_2_1_e_L2_1,
   tg_exit_L2_2_1.scr). This is a spawn/landing coordinate convention,
   explicitly NOT the occupancy/virtual-walkability predicate, actor
   descriptor, WD_LoadArea join, or Client transform — all remain unbound
   (see ledger). Manual WALK_ANCHORS stay legacy top-left.
3. **Met.** Port uses center pixels for packaged/resumed/travel
   (`replay/walk_admission.py`, `placed_terminal.py`, `travel.py`).
   Held `--level l2_1 --walk` reverse: `Travelled to l2_2_1
   entry=L2_2_1_e_L2_1 x=32 y=94` → Walker 390,850 blockedFalse →
   Route 91 steps to Zemfira → Page886/offers 892/6645/4391 →
   choose1 → closed_without_page (reverse.log lines20-23,
   reverse-play.log lines19-30). Producer l2_2_1 Zemfira now PACKAGED
   91 steps (admission.json); l10_1 fresh stays ABSENT; C222
   TDSC(-1,2380) stays out-of-frame. Walk scope 20/20 OK in88.831s
   (walk-tests-3.log lines29-34; two pre-existing ResourceWarnings,
   no failure). Ledger: occupancy/object bitmap, virt-predicate,
   descriptor/forbidden-id, WD_LoadArea→Server, Client pixel join
   unbound; manual anchors unmigrated; l10_1/C222 open. PORT_ONLY.

No product/test/game/debugger/desktop execution, agents or advisors.

## Bottleneck and independent successor

Bottleneck: none structural — reuse closed the +6,+4 question in one
start without new desktop work. `workflow-status.json` still carries
one unconfirmed `re-strategist` dispatch (C059ScaleReview1250, native
OMP task, no bridge receipt); this review is the fresh verified
dispatch and supersedes it. Remaining gap is the true native landing
adjustment: does travel use centers, and what happens when a center
is blocked (Server adjust, refuse, or Client-side rule)?

Select **RE-C229 r1/G2/N5 — native travel landing and blocked-cell
adjustment recovery**; baseline/review1981, next1982, review
by1986/before1987. Under the operator envelope, one owned-process
observation of native travel landing and/or blocked-cell placement
with capture/frame/memory evidence and verified cleanup; bind to
Server predicate/occupancy/descriptor inputs or document ABSENT with
the named missing join; one observed port consequence (blocked-center
handling or justified anchor migration). Reuse C228 center rule,
C211r3 corrections, C212/C222 negatives, C226-C228 producer rows;
forbid re-deriving. No narrow proof cycle; no desktop work while the
operator is active. Optimization UNMEASURED.

## Parent application and STATE alignment

Receipt: reviews/transitions/RE-C228-r1-to-RE-C229.receipt.json.
Reporter inputs: reviews/archive/RE-C228/reporter-inputs.json.
Verify actual bridge role/definition/success/usage/nonempty result, then
verify-transition; align factual STATE and activate NOT revise. ONE fresh
verified acknowledged @task C228 reporter (explicit AGENTS/workflow reads;
parent supplies fresh recorded_utc) must precede1982. Retain Iteration1981/
history/lessons/all starts; record C228 CLOSED COMPLETED (cell-center
9/9+40/40; reverse unblocked 390,850→91→Page886; occupancy predicate
open; reuse accepted with inherited provenance), and sole NEXT: C229
r1/G2/N5 baseline/review1981, cycle0/10, next1982, review by1986/
before1987, conditional on transition/reporting. No invented1982 start
or historical promotion. C227 reporter pending per STATE; older pendings
unchanged.

LOOP unchanged; charter accurate. STATE/status/RESULTS_RU/product/tests/
evidence/canonical bytes remain untouched by strategist. STOP/mode/owner/
roles unchanged; only the operator clears STOP. No user-only blocker.
UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled. Project incomplete.
