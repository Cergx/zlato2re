# RE-C226 r2 — close PARTIAL; packaged producer + one held consumer; fault scope and ABSENT ledger incomplete

## Decision and accounting

**close_partial; acceptance_met:false; cycle_closed:true; project_complete:false.**
Two COMPLETED starts1978–1979 and canonical reports preserved verbatim; final
r2/G2, baseline/review1977/N4, cycle2/10, interval2/4, eight ceiling starts
unused. Early review on achieved core outcome at interval2/4. Criterion1 met;
criterion2 supported at the exercised l10_2 P552 scope with a regression
limitation; criterion3 only method-scope, so honest PARTIAL, never an
acceptance-promotion interval.

## Real product and original acceptance

1. **Met.** `replay/walk_admission.py` (1978) emits exact-origin rows for five
   exercised contexts from packaged sources (`load_exits`, packaged entry
   points, `level_inhabitants`, footprint BFS): l10_2 P552 PACKAGED via
   `L10_2_e_L10_1` (26,277)/`tg_exit_L10_2.scr`, 321 steps; l10_2 P543 same
   entry, 126 steps; l2_1 P55 via `L2_1_e_L2_2_1` (49,83)/
   `tg_exit_L2_1.scr`, 228 steps; fresh-l10-1-commander ABSENT (no incoming
   edge); l2_2_1 Zemfira ABSENT (`L2_2_1_e_L2_1` 32,94 blocked under port
   footprint). The required ≥1 ABSENT row is present (two), no packaged
   record was invented (`runs/iteration1978-c226/admission.json/.tsv`,
   evidence1978). Product is read-only; no consumer changed in1978.
2. **Supported at exercised scope.** `walk_enable` (1979, +24/−1, commit
   843bb2d60) resolves fresh non-anchor contexts through
   `producer_rows` and refuses ambiguous admissions instead of guessing.
   The held CLI (`--level l10_2 --x 247 --y 129 --walk`, consumer.log)
   starts at packaged (312,2493)/cell26,277, walks 321 footprint steps to
   `L10.P552_Debtor`, opens Page1620/reply3285, consumes choice1 and closes
   with `last_reply=3285`; live state (321-step route, page, reply, closed
   view) discriminates the route. Pins: `test_walk_l10_2_uses_the_packaged_
   admission_producer`; walk scope 19/19 OK in79.491s. The producer-derived
   claim is method-visible: resolution happens only when
   `origin_level not in WALK_ANCHORS`, and l10_1/l2_2_1 manual anchors plus
   the `REACH+24` offset remain for anchor contexts, so "producer-derived
   admission" covers only the one exercised non-anchor context. l2_1 P55
   and l10_2 P543 rows have no held consumer here (disclosed).
3. **Not met — method-scope only.** The injected `producer_rows`
   `ValueError` fault and identical retry run only inside
   `walk_enable` (`test_walk_packaged_admission_fault_preserves_no_
   fallback_and_retries`, direct session calls, no held-CLI
   commands): first call raises before install (no `walk_mode`/walker/
   fallback), second enables with the same packaged entry and 321-step
   plan. It proves no-fallback restoration of the producer binding, not
   the acceptance-route one-fault recovery "on the acceptance route":
   the held consumer.log route was never faulted mid-route, and the
   falsification ledger for every remaining gap (anchor contexts, P543/
   P55 unconsumed rows, ABSENT origins' missing packaged inputs) is the
   disclosed limit list, not a named-input ledger.

No product/test/game/debugger/desktop execution, agents or advisor sessions.

## Bottleneck and independent successor

Bottleneck: two 900s `re-strategist` timeouts preceded this review (STATE
NEXT); no review file was written, so no unverified close text needs repair —
only two untracked byte-identical snapshot copies exist
(`reviews/archive/RE-C226/{task-plan-r2,iteration-reports}.md`, matching live
digests, uncommitted, not a close). Optimization UNMEASURED.

Operator binding authorization 2026-11-13
(`runs/opencode-migration/operator-desktop-resumption-20261113.md`) resumes
full dynamic native RE and supersedes the old desktop-pause plan text. The
safety envelope is authoritative: single primary, STOP/pending-gate remain,
authoritative/legacy roots immutable, executable runtime only
`runtime/disposable/work`, active desktop work only while the operator is
away (foreground/idle gates, abort on user input/focus/cursor change),
target-window capture preferred, transient patches restored, no persistence
or policy changes.

Select **RE-C227 r1/G2/N5 — native actor/world admission plus landing/
occupancy recovery**; baseline/review1979, next1980, review by1984/
before1985. First native mechanism under the resumed envelope: bind one
observed native arrival (actor spawn/placement or area-entry landing) to its
exact producer — packaged record, Server landing predicate inputs
(FUN_1400fccc/FUN_1400fb6c joins, occupancy/virt-pred/descriptor), or
documented absence — with owned-process capture/frame/memory evidence and an
observed port-side consequence. Reuse C211r3 corrections, C212/C222
negatives, C226 producer rows; forbid re-deriving them. No narrow
schema/proof cycle; no desktop work while the operator is active.

## Parent application and STATE alignment

Receipt: reviews/transitions/RE-C226-r2-to-RE-C227.receipt.json.
Reporter inputs: reviews/archive/RE-C226/reporter-inputs.json.
Verify actual bridge role/definition/success/usage/nonempty result, then
verify-transition; align factual STATE and activate NOT revise. ONE fresh
verified acknowledged @task C226 reporter (explicit AGENTS/workflow reads;
parent supplies fresh recorded_utc) must precede1980. Retain Iteration1979/
history/lessons/all starts; record C226 CLOSED PARTIAL (criterion1 met,
criterion2 exercised-scope, criterion3 method-scope-only), the desktop-
resumption envelope, and sole NEXT: C227 r1/G2/N5 baseline/review1979,
cycle0/10, next1980, review by1984/before1985, conditional on transition/
reporting. No invented1980 start or historical promotion. C224/C225
reporters remain pending; no fabricated acknowledgement.

LOOP unchanged; charter accurate. STATE/status/RESULTS_RU/product/tests/
evidence/canonical bytes remain untouched by strategist. STOP/mode/owner/
roles unchanged; only the operator clears STOP. Desktop envelope replaces
pause text in owned plan documents. No user-only blocker. UA-C023-ATTACH
optional/deferred; UA-OMO-VERSION fulfilled. Project incomplete.
