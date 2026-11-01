# RE-C107 r1 review — close PARTIAL; full 11-field hero join, derived sheet proven non-serialized, reputation gap unexplained

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. Three canonical COMPLETED starts/reports 1476–1478
remain COMPLETED. No failed/partial/interrupted/research-only IDs. Interval
3/3 spent exactly at the checkpoint; seven ceiling starts intentionally
unused. No r2.

## Accounting and independent inspection

Original baseline/review 1475; counted 3/10 (1476, 1477, 1478). The plan's
own close criterion is met in its partial form: one screen, one join, one
bounded decision — and the run joined the FULL named field set with read-only
provenance, then proved by static scan that the screen's derived attribute
values are not persisted. Extension is not warranted: 1477 exhausted the
visible-UI modifier route (no tooltip/description exists to break the gaps
down) and 1478 exhausted the static persistence route (derived values occur
nowhere in the hero body). Same-outcome retries would be equivalent failures
with no useful in-plan alternative. COMPLETED is refused on one ground: the
reputation field is the same named field on both sides (51 stored vs 47
displayed) with no explanation, so the join is not fully closed — accepting
it as COMPLETED would weaken the C104 zero-mismatch bar.

Explicitly read AGENTS, workflow protocol, STATE/NEXT, LOOP, active
plan/reports/status, assignment, all three canonical bodies and evidence
`product-iteration-1476/1477/1478.json`. Committed `afe4c88f`/`1ba3e0d8`/
`7c40cf43` are trusted per assignment: no harness rerun, hash recompute or
pin re-verification. No product/game/debugger/research, tests/builds,
formatters, other agents or advisor sessions, staging or commits by
reviewer. `git show --stat` on all three commits touches only
REPORTS/STATE/evidence — zero product files changed, verified. Cross-checked
PIDs/runs across REPORTS bodies and evidence JSONs (10260; 14288/11700;
no-process static scan) — consistent, no provenance variance to reconcile.
Run artifacts live under the three named `runs/20261101T12*/` dirs.
Unrelated working-tree modifications, if any, are preserved untouched and
unattributed to this cycle.

## Acceptance — join achieved, reputation field partial, remainder supported

1. **SUPPORTED probe record.** 1476's disposable-runtime run (pid 10260, 11
   steps, mouse-only: proven route to the 15088 close, then the character
   screen at (30,645)) names the observed screen with screenshots and
   structured visible fields: Cergx — Сила 8, Телосложение 15, Ловкость 22,
   Внимание 14, Мудрость 9, Интеллект 11, Удача 11, Уровень 20, Опыт
   19389/21000, Слава 47, Очки опыта 91, Жизнь 80/80. No guessed fields.
2. **PARTIAL for the hero-field join.** 5 of 11 fields MATCH
   (strength/luck/experience/person-points/life) against the port's
   serialized hero expectation (BT_INFO base sheet). The five attribute
   gaps (+1..+2/+4) are structurally dispositioned by 1478's read-only
   static scan of the BT_HERO body (51 359 B, same sha the port pins):
   base sequence at offset 12, reputation 51 at offset 40, and NONE of the
   derived screen values anywhere — so the serialized record holds only
   the base sheet and the screen sheet is computed at runtime. 1477's two
   bounded UI probes (hovers + armour-slot click, pids 14288/11700) prove
   the slots expose no tooltip/description, so the gaps cannot be broken
   down through the UI — recorded as a negative, not smoothed over. The
   port's field order is independently confirmed against its documented
   native writer (`FUN_1209D794`), so the pairing is correct. But the
   attribute mechanism (equipment/skill modifiers) is unproven and the
   reputation field mismatches 51-vs-47 with NO explanation — same named
   field, deterministic gap, no source. No product defect is established
   (the port carries no derived-sheet field), so correctly no bounded
   defect and no product correction; but the join is not closed.
3. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts (verified commit stats); mouse-only disposable runs, one
   no-process static scan. No pins and no observing regression due.
4. **SUPPORTED cleanup.** 1476/1477 `COMPLETED`, `hkcu_restored` +
   `disposable_reset_after` + `cleanup_errors:[]`; no GoldenLand/DXWnd
   process remains; `work` equals `base`. 1478 started no process; tree
   untouched. Outputs under `project_root/runs/`.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve the 1476 5-MATCH/6-mismatch
  join, the 1477 UI negative and the 1478 non-serialization proof verbatim.
  Cross-run note already in hand: 1475's feasibility capture showed Слава
  47, matching 1476's 47 in an independent process — the displayed
  reputation is stable 2/2 while the save holds 51, so the −4 gap is a
  deterministic base-vs-display difference, not run noise. It is still
  unexplained, hence PARTIAL, not a defect.
- One screen, one join, one bounded decision: no fragmentation. 1476 joined,
  1477 closed the UI-modifier route, 1478 closed the static route.
  Optimization UNMEASURED. No user-only blocker or new approval gate.
  UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.
- Recurring harness note (from C104/C105): the `WinError 299` reset path
  did not trigger here (1476/1477 resets clean); still undiagnosed as a
  harness follow-up, not a product defect.

Limit honestly kept: the attribute +1..+4 mechanism is unproven and the
reputation 51→47 transform is unexplained; the port has no derived-sheet
counterpart; policies/policy_flags and spatial fields have no byte decode;
no actor/AI/audio claim; G2/G5/G6 and the whole project remain incomplete.

## Distinct successor and handoff

Select **RE-C108 r1/G2/N3**, baseline/review 1478, zero starts/reports,
next 1479, review by 1482, hard ceiling 10. Outcome: join the reputation
field read-only — stability of the displayed 47 and the 51→47 gap across
independent runs from the SAME proven reunion checkpoint (1475/1476 already
2/2), plus a static read of the reputation bytes in the configured save's
non-root records (47 already seen at offsets 27284/31761) to bound whether
the display value is sourced or transformed; product change only on a
bounded defect with a stated visible contract, otherwise no product change.
Grounded: the gap is the single unexplained number of an otherwise
dispositioned join, with two stable observations in hand. The 1454
consumer acceptance, the C100 vicinity/differential, the C101
detector/negatives, the C102 onward leg plus keyboard/mouse contracts, the
C103 HUD map and the C104/C105/C106/C107 joins stand and are not
recertified; they are reused as producers.

Archive final r1 plan and ALL THREE reports BEFORE active replacement; no
prior revision closure exists for C107. Closure/reporter inputs under
`reviews/archive/RE-C107/`. Recovery:
`reviews/transitions/RE-C107-to-RE-C108.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C107-to-RE-C108.json`. Closed-cycle reporter
input: `reviews/archive/RE-C107/reporter-inputs.json`.

Default verifies authentic bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1478 (C107 CLOSED PARTIAL
finalr1 at 3/10: visible character screen joined field-by-field against
the serialized hero sheet — 5 MATCH, 5 attribute mismatches structurally
dispositioned as base-vs-derived (modifier mechanism unproven),
reputation 51-vs-47 unexplained; UI exposes no modifier breakdown;
static scan proves the derived sheet is not serialized, so no product
defect; zero product change; zero defects; seven ceiling starts unused;
C108 r1/G2/N3 zero starts, first 1479/by 1482 after verified transition
activation and one verified closed-C107 reporter acknowledgement).
Preserve 1476–1478 canonical COMPLETED bodies, Iteration1411/history/136
lessons and all accounting. C106 CLOSED PARTIAL finalr1 at 3/10 preserved;
C105 CLOSED PARTIAL finalr1 at 3/10 preserved; C104 CLOSED COMPLETED;
C103 CLOSED PARTIAL; C102 CLOSED COMPLETED; C101 CLOSED PARTIAL;
C100/C099/C098 CLOSED COMPLETED; C097/C096 CLOSED PARTIAL;
C095/C094/C093 CLOSED COMPLETED unchanged.

Why not extend (`extend_budget`/`revise_approach` rejected): C107's
bounded route set is exhausted per the assignment's own join status — the
UI exposes no modifier breakdown and the derived values are proven
non-serialized, so further same-mechanism probes would be equivalent
failures with no useful in-plan alternative. The reputation-stability join
changes the mechanism and the acceptance (multi-run display stability
plus non-root-record read instead of single-screen join) — it is a
distinct outcome needing its own bounded plan, not same-outcome work.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/
pause/mode/owner/input/protected roots. Only operator clears STOP; C089
clearance is not perpetual. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or
commit.
