# RE-C118 r2 review — placement entry proven and pinned; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C118`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All SIX canonical
COMPLETED starts/reports 1530–1535 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1529, final
review baseline 1535, counted 6/10 (r1 1530–1532, r2 1533–1535). Four
ceiling starts intentionally unused. No r3.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r2
plan/REPORTS/status, assignment and all six canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the six body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate. Evidence files
`evidence/product-iteration-1530.json` through
`evidence/product-iteration-1535.json` exist; `tests/test_dialogue_placement.py`
holds 5 checks, `tests/test_zemfira_entry.py` holds 18 checks;
`replay/dialogue_entry.py` carries the Zemfira-scoped entry.

## What the r2 interval actually did (versus the r2 plan)

1. 1533 SUPPORTED the redefined entry candidate plus the key/position
   census. The candidate is the level SEF person row keyed by position
   (`l2_2_1`, Земфира, `zlato_czen_1\l2_1.p143_zemfira.d143.age`,
   (110, 63)/DOWN_LEFT, unique key in the level). Census: 261 levels
   with person rows, **91** with a duplicated dialogue key, **197**
   duplicate-key groups, **0** duplicate-position groups; `l2_2_1` alone
   puts `l9_1\inter_rouge2.age` on five persons. Reading: a dialogue key
   is not a speaker identity; positions are unique in every level.
2. 1533 did NOT execute the written r2 producer in its literal form: no
   `RS_AddPerson_2`/`add_person` spawn line scanned, no `l2_2_1`
   `core.scr`/`init.scr` trigger context read, no person-id/display-name
   collision half for the one person, and no anchor-scoped absence
   statement (which scripts read, scan coverage, why no call site can
   name the entry). The deferred item is therefore delivered by
   substitution, not as written.
3. 1534 SUPPORTED the pin: `tests/test_dialogue_placement.py` 3 → 5
   checks (position-identity rule with `dup_groups > 0` control; Zemfira
   row identified by position). Suite 703 → 705 OK.
4. 1535 SUPPORTED the missing coverage: `authored_dialogue` had no test;
   two checks added (`test_zemfira_entry.py` 16 → 18): the entry is the
   placed level row (id + key + shared key rule + constructor agreement)
   and a level that does not place her (`l10_1`) raises
   `DialogueEntryError`. Suite 705 → **707 OK**.
5. Bounds kept: static reads plus packaged-data scans and in-tree tests
   only; zero product files changed across r2 (tests plus `run_all.py`
   registration only), same as r1.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all six verbatim.
- No fragmentation: registry → surface → pin → candidate → rule → entry
  is one dependent chain across two revisions.
- Method note: the script-scan half of the plan was not executed, but the
  registry negative (1530: 20 commands, `scripts\dialogs` xrefs only in
  `cache_all_dialogs`/`kill_person`, no per-NPC start command) already
  answers the trigger half at the registry level — there is no start
  command for a script call site to invoke. The interval's substitution
  (position census + placed-row join) is drift with evidence value, not
  scope escape, but the written acceptance item 1 (spawn line / trigger
  context / exact recorded absence) is honestly unmet in its written
  form. Hence PARTIAL, not COMPLETED.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

Why not extend: four starts remain, but no lever in the same outcome has
a real product consumer. The bare-key unique-match fallback (10 of 20)
still has no consumer (`authored_dialogue` stays Zemfira-scoped); wiring
it into `dialogue_member_for_key` without a generic entry would change
constructor behavior with no caller. The literal script scan has no
consumer either — the registry already rules out the command it would
look for. A third interval on the same outcome would re-scan the same
corpora or add test-only pins with no product surface: repeated
equivalent work with no useful in-plan alternative.
Why not revise: the remaining question — a generic position-keyed entry
for a second placed person, proving keys do not identify speakers — is a
replaced outcome with its own anchor, implementation and consumer
contract (a second NPC entry path), not the same single-NPC join. It
deserves its own cycle ID, baseline and acceptance rather than a renamed
r3 that escapes the spent interval.
Decision: close PARTIAL at 6/10 with four ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C119 r1)

RE-C119 r1/G2/N3, baseline 1535, review baseline 1535, interval 0/3,
next 1536, review by 1538 (then 3/10), hard ceiling 10. Generic
position-keyed placement entry: bind ONE second placed person (not
Zemfira) by (level, position) to its packaged dialogue member through a
generic port entry function — a duplicated-key person in `l2_2_1` (e.g.
the five-person `inter_rouge2` group) with a scene-qualified key is
preferred so no fallback is required; the bare-key dancer stays out of
scope unless the chosen person needs the fallback in-plan. One person
only; a third person or surface is a next-interval producer. Static
reads plus one bounded product correction: the generic entry lands in
the port with an observing regression that fails before and passes after
(or a stated reason it cannot), consumed by a named port surface (generic
entry API plus one wired caller); the existing Zemfira entry is
unchanged. Acceptance: ONE second placed row by (level, position)
resolved to the packaged member, duplicate-key control (the same key on
sibling rows does not divert the entry), absent placement fails closed;
no guessed addresses. No game launch, no input, no debugger, no memory
writes; no authoritative/legacy writes; run outputs under
`project_root/runs/`. Only operator clears STOP. The C104–C118 joins are
not recertified here.

## Handoff

Final r2 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C118/task-plan-r2.md`. ALL SIX reports BEFORE reset:
`reviews/archive/RE-C118/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C118/closure.json`. Reporter
inputs: `reviews/archive/RE-C118/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C118-to-RE-C119.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C118-to-RE-C119.json`. ONE verified existing
@task C118 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1536. No reporter for a superseded revision (resolved,
cycle_closed:false).

Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1530–1535 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1535, then activates successor RE-C119 r1/G2/N3. New review baseline
1535, interval 0/3, next 1536, review by 1538. C117 CLOSED PARTIAL finalr2
preserved; C116 CLOSED COMPLETED finalr1 preserved; C115 CLOSED PARTIAL
finalr2; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112
CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL
finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL;
C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved.
Reviewer does not edit STATE/status/RESULTS_RU/product/evidence, dispatch,
activate, stage or commit.
