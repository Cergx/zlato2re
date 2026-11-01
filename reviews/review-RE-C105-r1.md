# RE-C105 r1 review — close PARTIAL; roster container undecodable, override join reproduced

Decision: `close_partial`; `cycle_closed:true`; `acceptance_met:false`;
`project_complete:false`. Three canonical COMPLETED starts/reports 1470–1472
remain COMPLETED. No failed/partial/interrupted/research-only IDs. Interval
3/3 spent exactly at the checkpoint; seven ceiling starts intentionally
unused. No r2.

## Accounting and independent inspection

Original baseline/review 1469; counted 3/10 (1470, 1471, 1472). The plan's
own close criterion is met in its partial form: one bounded memory route to
the roster/person container, one roster-field join, product change only on a
bounded defect — and the run decoded no new roster field while reproducing
the C104 override join in an independent process. Extension is not
warranted: the assignment records the bounded route set as exhausted
(name-anchored scan, pointer decode of the session overrides now
reproduced, container and pointer-map observation) and none of those routes
located the party list. Same-outcome retries would be a renamed hunt, not
new work.

Explicitly read AGENTS, workflow protocol, STATE/NEXT, LOOP, active
plan/reports/status, assignment, all three canonical bodies and evidence
`product-iteration-1470/1471/1472.json`. Committed `703667a`/`2b0c8eb`/
`8f7fc35` are trusted per assignment: no harness rerun, hash recompute or
pin re-verification. No product/game/debugger/research, tests/builds,
formatters, other agents or advisor sessions, staging or commits by
reviewer. Cross-checked PIDs/runs across REPORTS bodies and evidence JSONs
(9772; 7192/8700; 2764/11 steps) — consistent, no provenance variance to
reconcile. Run artifacts live under the three named `runs/20261101T11*/`
dirs. Unrelated working-tree modifications, if any, are preserved untouched
and unattributed to this cycle.

## Acceptance — roster decode unmet, remainder supported

1. **SUPPORTED in blocked form.** The disposable-runtime probe record names
   the exact blocker instead of a decoded container, with read-only
   provenance and no guessed values: 1470's two-level follow
   (`L2_1.P143_Zemfira` → record `0x3f1f108` → container `0x3f0b648`, 64-byte
   window holding heap pointers including the record at +32, no count/size);
   1471's widened 256-byte window (same structure at `0x3ddb648`: eleven
   pointers separated by zeros, no small integer anywhere; `Hero` occurs 4
   times with zero referencing records). The container behaves like a
   name-keyed registry, not a party array; the party list itself is not
   located.
2. **BLOCKED for the roster field; overrides MATCH reproduced.** Roster
   membership stays UNOBSERVABLE against the port Save#2 expectation
   `[L2_1.P143_Zemfira]` with the exact stated reason. The two session
   overrides still MATCH (`L23_zevfira_povtor = 10.0`, `HeroHasParty = 2.0`)
   and 1472 reproduces the 1468 pointer-follow decode in an independent
   process (pid 2764, same layout offset 24, 36/12 string hits) — stable,
   not a one-off. Policies/flags/spatial remain UNOBSERVABLE. Zero
   mismatches, so correctly no bounded defect and no product correction.
3. **SUPPORTED no-product-change rule.** Zero product files changed in all
   three starts; only disposable-runtime/tool gains
   (`tools/_native_menu_input.py` SAMPLE4/SAMPLE5 steps). No pins and no
   observing regression due.
4. **SUPPORTED cleanup with recorded deviation.** All sampled runs
   `COMPLETED`; 1470/1471 `hkcu_restored` + `disposable_reset_after` +
   `cleanup_errors:[]`. 1472's harness reset failure (same `WinError 299`
   as 1469, after the SAMPLE step) was repaired by an explicit
   `automation.disposable.reset()` (`reset:true`,
   `baseline_hashes_match:true`, `work==base` byte-for-byte with equal
   mtime, zero processes left) — deviation and repair recorded, not
   smoothed over. The harness reset path itself is still undiagnosed; that
   is a harness-level follow-up, not a product defect. Outputs under
   `project_root/runs/`.
5. **SUPPORTED pins.** Standing 1454 pins referenced, none recomputed —
   correct with zero product change. No new observer framework.

## Corrections and operational assessment

- No corrections to canonical bodies; no detector supersession this cycle.
- One container, one join, one bounded decision: no fragmentation. 1470
  located the container, 1471 characterized it (plus fixed the 12-dword
  dump truncation), 1472 proved the override decode reproduces. Tool-only
  changes; optimization UNMEASURED. No user-only blocker or new approval
  gate. UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled.
  Captured/admitted/PORT_ONLY labels unchanged: calculated port only, no
  native Save/world parity, actor/AI/audio, or G2/G5/G6 claim.
- Recurring harness note: `WinError 299` on the harness's own reset at
  both 1469 and 1472 (repaired explicitly each time, `work == base`). The
  reset path needs diagnosis outside any product cycle.

Limit honestly kept: party roster membership, policies/policy_flags and
spatial fields have no byte decode; no actor/AI/audio claim; G2/G5/G6 and
the whole project remain incomplete.

## Distinct successor and handoff

Select **RE-C106 r1/G2/N3**, baseline/review 1472, zero starts/reports,
next 1473, review by 1476, hard ceiling 10. Outcome: join the port Save#2
roster field against the **visible post-close party panel** read-only in
the disposable runtime (screenshots + structured visible fields from the
SAME proven reunion checkpoint), instead of retrying the exhausted
memory-map route; product change only on a bounded defect with a stated
native contract; an unobservable panel closes partial with the exact
reason, not a renamed continuation. Grounded: C102 already recorded the
post-close panel (hero + Zemfira) and C103 mapped the HUD; consumer-facing
(player-observable membership) where C105's container was not. The 1454
consumer acceptance, the C100 vicinity/differential, the C101
detector/loop/negatives, the C102 onward leg plus keyboard/mouse contracts,
the C103 HUD map and the C104/C105 memory joins stand and are not
recertified; they are reused as producers.

Archive final r1 plan and ALL THREE reports BEFORE active replacement; no
prior revision closure exists for C105. Closure/reporter inputs under
`reviews/archive/RE-C105/`. Recovery:
`reviews/transitions/RE-C105-to-RE-C106.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C105-to-RE-C106.json`. Closed-cycle reporter
input: `reviews/archive/RE-C105/reporter-inputs.json`.

Default verifies authentic bridge/actual agent_id, runs
verify-transition, aligns sole STATE/NEXT at 1472 (C105 CLOSED PARTIAL
finalr1 at 3/10: container located and characterized as a name-keyed
pointer map with no count/flag, party list not located, roster membership
UNOBSERVABLE; both session overrides reproduced MATCH in an independent
process; zero product change; zero mismatches; seven ceiling starts
unused; C106 r1/G2/N3 zero starts, first 1473/by 1476 after verified
transition activation and one verified closed-C105 reporter
acknowledgement). Preserve 1470–1472 canonical COMPLETED bodies,
Iteration1411/history/136 lessons and all accounting. C104 CLOSED
COMPLETED finalr1 at 3/10 preserved; C103 CLOSED PARTIAL; C102 CLOSED
COMPLETED; C101 CLOSED PARTIAL; C100/C099/C098 CLOSED COMPLETED; C097/C096
CLOSED PARTIAL; C095/C094/C093 CLOSED COMPLETED unchanged.

Why not extend (`extend_budget`/`revise_approach` rejected): C105's bounded
route set is exhausted per the assignment's own join status — the roster
cannot be decoded without identifying the party list, which none of the
in-plan routes located. Further memory-map retries would be equivalent
failures with no useful in-plan alternative. The visible-panel roster join
changes the mechanism and the acceptance (player-observable membership vs
memory-container decode) — it is a distinct outcome needing its own
bounded plan, not same-outcome work.

LOOP is not stale: intentionally unchanged, as are roles/drivers/STOP/
pause/mode/owner/input/protected roots. Only operator clears STOP; C089
clearance is not perpetual. Reviewer does not edit STATE/status/
RESULTS_RU/implementation/tests/evidence, dispatch, activate, stage or
commit.
