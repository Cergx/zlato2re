# RE-C108 r1 review — close PARTIAL; displayed 47 stable and runtime-computed, 51→47 transform unexplained

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. Three canonical COMPLETED starts/reports 1479–1481
remain COMPLETED. No failed/partial/interrupted/research-only IDs. Interval
3/3 spent exactly at the checkpoint; seven ceiling starts intentionally
unused. No r2.

## Accounting and independent inspection

Original baseline/review 1478; counted 3/10 (1479, 1480, 1481). The plan's
own close criterion is met in its partial form: one field, one join, one
bounded decision — and the runs proved display stability, route-independence
and the absence of any serialized source, leaving the transform honestly
unbound. Extension is not warranted: 1479 closed the stability +
non-root-source read, 1480 closed the route-cause read, 1481 closed the
all-saves read. Same-mechanism static retries would be equivalent failures
with no useful in-plan alternative. COMPLETED is refused on one ground: the
reputation field is the same named field on both sides (51 stored vs 47
displayed) with no mechanism, so the join is not closed — accepting it as
COMPLETED would weaken the C104 zero-mismatch bar and contradict the plan's
explicit unbound-source-closes-partial rule.

Explicitly read AGENTS, workflow protocol, STATE/NEXT, LOOP, active
plan/reports/status, assignment, all three canonical bodies and evidence
`product-iteration-1479/1480/1481.json`. Committed `d0bb099`/`df010ae`/
`03d8594` are trusted per assignment: no harness rerun, hash recompute or
pin re-verification. No product/game/debugger/research, tests/builds,
formatters, other agents or advisor sessions, staging or commits by
reviewer. `git show --stat` on all three commits touches only
REPORTS/STATE/evidence — zero product files changed, verified. Cross-checked
PIDs/runs across REPORTS bodies and evidence JSONs (17644 post-close; 16520
at-load; no-process all-saves scan) — consistent, no provenance variance to
reconcile. Run artifacts live under the two named `runs/20261101T13*/` dirs.
Unrelated working-tree modifications, if any, are preserved untouched and
unattributed to this cycle.

## Acceptance — stability and runtime-only verdict supported, source partial, remainder supported

1. **SUPPORTED probe record.** 1479's disposable-runtime run (pid 17644,
   proven route to the 15088 close, then the character screen) confirms
   Слава 47 with screenshot and structured visible fields; 1480 (pid 16520,
   4 steps: menu → load slot1 → activate → character screen at (30,645),
   before any dialogue) records the identical sheet including Слава 47. No
   guessed fields.
2. **PARTIAL for the reputation join.** Displayed 47 is stable 3/3 across
   independent processes (1475 pid 2348, 1476 pid 10260, 1479 pid 17644),
   4/4 counting 1480's at-load read. The serialized root is 51 at body
   offset 40 (dword 7); the save's only 47s sit inside repeating
   `[-1, v, n, 65, 0]` list values in non-root records (13-dword
   `0xFFFFFFFF` markers at 29717/32283) — not the reputation field. 1481's
   all-ten-saves scan finds no 47 in any hero root's first 120 dwords. The
   displayed value therefore has no serialized counterpart: it is computed
   at runtime. But the 51→47 transform mechanism is unexplained — same named
   field, deterministic gap, no source. No product defect is established
   (the port carries no derived-sheet field, per C107), so correctly no
   bounded defect and no product correction; but the join is not closed.
3. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts (verified commit stats); two mouse-only disposable runs, one
   no-process static scan. No pins and no observing regression due.
4. **SUPPORTED cleanup.** 1479/1480 `COMPLETED`, `hkcu_restored` +
   `disposable_reset_after` + `cleanup_errors:[]`; no GoldenLand/DXWnd
   process remains; `work` equals `base`. 1481 started no process; tree
   untouched. Outputs under `project_root/runs/`.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1479 stability/source
  join, the 1480 at-load route negative and the 1481 all-saves scan
  verbatim.
- One field, one join, one bounded decision: no fragmentation. 1479 joined
  stability against static reads, 1480 eliminated the reunion route as
  cause, 1481 eliminated every configured save as source. Optimization
  UNMEASURED. No user-only blocker or new approval gate. UA-C023-ATTACH
  optional/dormant; UA-OMO-VERSION fulfilled. Captured/admitted/PORT_ONLY
  labels unchanged: calculated port only, no native Save/world parity,
  actor/AI/audio, or G2/G5/G6 claim.
- Recurring harness note (from C104/C105): the `WinError 299` reset path
  did not trigger here (1479/1480 resets clean); still undiagnosed as a
  harness follow-up, not a product defect.

Limit honestly kept: the reputation 51→47 transform mechanism is unexplained
and the port has no derived-sheet counterpart; policies/policy_flags and
spatial fields have no byte decode; no actor/AI/audio claim; G2/G5/G6 and
the whole project remain incomplete.

## Distinct successor and handoff

Select **RE-C109 r1/G2/N3**, baseline/review 1481, zero starts/reports,
next 1482, review by 1485, hard ceiling 10. Outcome: join the live
derived-sheet computation read-only — from the 4-step load state that
already shows Слава 47 (1480), locate the displayed reputation value in
process memory and join it against its computation inputs (base 51 plus
modifiers), bounding whether the −4 is an arithmetic transform of the stored
field; product change only on a bounded defect with a stated visible
contract, otherwise no product change. Grounded: C108 proved no serialized
source exists anywhere in the ten configured saves, so the only remaining
source is live process memory; C104's pointer-follow override decode and
C105's container work are the proven producers; 1480's 4-step load state
makes the value capturable without the dialogue route. The 1454 consumer
acceptance, the C100 vicinity/differential, the C101 detector/negatives, the
C102 onward leg plus keyboard/mouse contracts, the C103 HUD map and the
C104/C105/C106/C107/C108 joins stand and are not recertified; they are
reused as producers.

Archive final r1 plan and ALL THREE reports BEFORE active replacement; no
prior revision closure exists for C108. Closure/reporter inputs under
`reviews/archive/RE-C108/`. Recovery:
`reviews/transitions/RE-C108-to-RE-C109.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C108-to-RE-C109.json`. Closed-cycle reporter
input: `reviews/archive/RE-C108/reporter-inputs.json`.

Default verifies authentic bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1481 (C108 CLOSED PARTIAL
finalr1 at 3/10: displayed Слава 47 stable 3/3 across independent runs and
present already at load, serialized root 51, non-root 47s are unrelated
list values, no configured save stores 47 in the hero root — display value
runtime-computed, 51→47 transform unexplained; zero product change; zero
defects; seven ceiling starts unused; C109 r1/G2/N3 zero starts, first
1482/by 1485 after verified transition activation and one verified
closed-C108 reporter acknowledgement). Preserve 1479–1481 canonical
COMPLETED bodies, Iteration1411/history/136 lessons and all accounting.
C107 CLOSED PARTIAL finalr1 at 3/10 preserved; C106 CLOSED PARTIAL finalr1
at 3/10 preserved; C105 CLOSED PARTIAL finalr1 at 3/10 preserved; C104
CLOSED COMPLETED; C103 CLOSED PARTIAL; C102 CLOSED COMPLETED; C101 CLOSED
PARTIAL; C100/C099/C098 CLOSED COMPLETED; C097/C096 CLOSED PARTIAL;
C095/C094/C093 CLOSED COMPLETED unchanged.

Why not extend (`extend_budget`/`revise_approach` rejected): C108's bounded
static+stability route set is exhausted per the assignment's own join status
— stability proven 3/3, route-cause eliminated, all ten saves scanned with
zero root 47s, so further same-mechanism probes would be equivalent failures
with no useful in-plan alternative. The live-memory computation join changes
the mechanism and the acceptance (process-memory value plus computation
inputs instead of display-vs-save join) — it is a distinct outcome needing
its own bounded plan, not same-outcome work.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/
pause/mode/owner/input/protected roots. Only operator clears STOP; C089
clearance is not perpetual. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or
commit.
