# RE-C109 r1 review — close PARTIAL; derived sheet transient at draw time, 51→47 transform unexplained

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. All THREE canonical COMPLETED starts/reports
1482–1484 remain COMPLETED. No failed/partial/interrupted/research-only/
unfinished IDs. Interval 3/3 spent exactly at the checkpoint; seven ceiling
starts intentionally unused. No r2.

## Accounting and independent inspection

Original/review baseline 1481; counted 3/10 (1482, 1483, 1484). The plan's
own close criterion is met in its partial form: one value, one computation
join, one bounded decision — the runs proved the derived sheet is nowhere
materialized and the stored base is never mutated in place, leaving the
transform honestly unbound. Extension is not warranted: 1482 closed the
materialization read, 1483 closed the in-place-transform read, 1484 closed
the neighbourhood-cache read. Same-mechanism memory rescans would be
equivalent failures with no useful in-plan alternative. COMPLETED is refused
on one ground: the reputation field is the same named field on both sides
(51 stored vs 47 displayed) with no mechanism, so the join is not closed —
accepting it as COMPLETED would contradict the plan's explicit
unbound-source-closes-partial rule and weaken the C104 zero-mismatch bar.

Explicitly read AGENTS, workflow protocol, STATE/NEXT, LOOP, active
plan/reports/status, assignment, all three canonical bodies and evidence
`product-iteration-1482/1483/1484.json`. Committed `9104037`/`c71e313`/
`bfb4d31` are trusted per assignment: no harness rerun, hash recompute or
pin re-verification. No product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
(1482 `41b22c7c…`, 1483 `378a65b9…`, 1484 `8fd90ca8…`; PIDs 18212/12396/9732
across the named run dirs) consistent with the evidence JSONs — no
provenance variance to reconcile. Zero product files changed in all three
starts per assignment and evidence counts (`product_files_changed:0`).
Unrelated working-tree modifications, if any, are preserved untouched and
unattributed to this cycle. `reporting:null` confirms no pending reporting
gate (C108 reporter acknowledged before 1482).

## Acceptance — blocker record supported, computation join partial, remainder supported

1. **SUPPORTED probe record in blocked form.** 1482's disposable-runtime run
   (pid 18212, 5 steps: slot load, character screen, `SAMPLE6`) names the
   exact blocker with screenshots, structured visible fields and read-only
   provenance: derived sheet 0 hits, base sheet at 4 addresses. No guessed
   fields.
2. **PARTIAL for the computation join.** Displayed 47 has no materialized
   counterpart (1482: 0 hits contiguous), no in-place mutation (1483: base
   byte-identical before/after the screen, 51 retained), and no
   neighbourhood cache (1484: 0x1800-byte windows hold only scattered small
   ints, no 47, no contiguous derived sequence). The displayed values are
   therefore transient at draw time — but the 51→47 transform mechanism is
   unexplained: same named field, deterministic gap, no source. No product
   defect is established (the port carries no derived-sheet field, per
   C107), so correctly no bounded defect and no product correction; but the
   join is not closed.
3. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; three read-only live scans; no pins and no observing
   regression due.
4. **SUPPORTED cleanup.** 1482–1484 `COMPLETED`, `hkcu_restored` +
   `disposable_reset_after` + `cleanup_errors:[]`; no GoldenLand/DXWnd
   process remains; `work` equals `base`. Outputs under `project_root/runs/`.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1482 materialization
  negative, the 1483 before/after identity and the 1484 neighbourhood
  census verbatim.
- One value, one join, one bounded decision: no fragmentation inside C109.
  Across cycles, C105–C109 is five cycles on the roster/sheet theme
  (container, portraits, screen, stability/source, live memory) with one
  COMPLETED (C104 overrides) and four PARTIALs. The −4 display delta has no
  port counterpart and no gameplay leverage; parking the read-only memory
  route after its bounded exhaustion is correct — a fourth scan would be
  fragmentation, not progress.
- Recurring harness note: the `WinError 299` reset path did not trigger
  here (1482–1484 resets clean); still an undiagnosed harness follow-up,
  not a product defect. Structural limit, not a tool failure: WOW64
  read-only scans cannot observe draw-time transients by construction —
  the negative trio is evidence about where the value is NOT, and it is
  complete for its method.
- Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.

## Distinct successor and handoff

Select **RE-C110 r1/G2/N3**, baseline/review 1484, zero starts/reports,
next 1485, review by 1488, hard ceiling 10. Outcome: static
character-screen derivation-site join — name the draw-time computation
site (function VA, caller chain, base-51/modifier input offsets) through
bounded section-mapped Ghidra queries with a positive control for every
zero-hit claim; no game launch, no input, no writes. Product change only on
a bounded defect with a stated visible contract (expected: none); an
unbound site after the bounded queries closes partial with the exact
reason. Grounded: C109 exhausted the read-only live-memory route (not
materialized, not mutated in place, not cached nearby), so the only
remaining mechanism for the parked unknown is the code site; C107's screen
join (derived values), C108's no-serialized-source proof and C109's base
addresses/11-dword layout are reused as producers, never recertified. The
1454 consumer acceptance and the C100 vicinity/differential, C101
detector/negatives, C102 onward/input contracts, C103 HUD map and the
C104/C105/C106/C107/C108/C109 joins stand and are not recertified.

Archive final r1 plan and ALL THREE reports BEFORE active replacement; no
prior revision closure exists for C109. Closure/reporter inputs under
`reviews/archive/RE-C109/`. Ready genuine-cycle receipt LAST:
`reviews/transitions/RE-C109-to-RE-C110.json`. Closed-cycle reporter
input: `reviews/archive/RE-C109/reporter-inputs.json`.

Default verifies authentic completed bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1484 (C109 CLOSED PARTIAL
finalr1 at 3/10: derived 11-dword sheet 0 hits in the live process, base
sheet at 4 addresses unchanged by the character screen, no 47 and no
derived sequence in the 0x1800-byte neighbourhoods — displayed values
transient at draw time, 51→47 transform unexplained; zero product change;
zero defects; seven ceiling starts unused; C110 r1/G2/N3 zero starts, first
1485/by 1488 after verified transition activation and one verified
closed-C109 reporter acknowledgement). Preserve 1482–1484 canonical
COMPLETED bodies, Iteration1411/history/136 lessons and all accounting.
C108 CLOSED PARTIAL finalr1 at 3/10 preserved; C107 CLOSED PARTIAL finalr1
at 3/10 preserved; C106 CLOSED PARTIAL finalr1 at 3/10 preserved; C105
CLOSED PARTIAL finalr1 at 3/10 preserved; C104 CLOSED COMPLETED; C103
CLOSED PARTIAL; C102 CLOSED COMPLETED; C101 CLOSED PARTIAL;
C100/C099/C098 CLOSED COMPLETED; C097/C096 CLOSED PARTIAL;
C095/C094/C093 CLOSED COMPLETED unchanged.

Why not extend (`extend_budget`/`revise_approach` rejected): C109's bounded
read-only route set is exhausted per the assignment's own join status —
pattern scan, before/after mutation check and neighbourhood scan all
returned exact negatives with no useful in-plan memory alternative, so
further same-mechanism probes would be equivalent failures. The static
derivation-site join changes the mechanism and the acceptance (code-site VA
plus input offsets instead of a memory-resident value) — it is a distinct
outcome needing its own bounded plan, not same-outcome work.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/
pause/mode/owner/input/protected roots. Only operator clears STOP; C089
clearance is not perpetual. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or
commit.
