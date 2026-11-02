# RE-C119 r1 review — generic entry proven, evaluation widened; close PARTIAL

Decision: `close_partial`; `cycle_id` `RE-C119`; `cycle_closed:true`;
`acceptance_met:false`; `project_complete:false`. All THREE canonical
COMPLETED starts/reports 1536–1538 remain COMPLETED. No failed/partial/
interrupted/research-only/unfinished IDs. Original baseline 1535, final
review baseline 1538, counted 3/10 (interval 3/3). Seven ceiling starts
intentionally unused. No r2.

## Accounting and independent inspection

Explicitly read AGENTS.md, workflow protocol, STATE/NEXT, LOOP, active r1
plan/REPORTS/status, assignment and all three canonical bodies. No harness
reruns, no re-analysis, no product/game/debugger/research, tests/builds/
formatters, other agents or advisor sessions, staging or commits by
reviewer. REPORTS markers carry the three body_sha256/started_utc values
consistent with the assignment facts — no provenance variance to
reconcile. `reporting:null`: no pending reporting gate. Evidence files
`evidence/product-iteration-1536.json` through
`evidence/product-iteration-1538.json` exist; `tests/test_zemfira_entry.py`
holds 22 checks; `tests/test_dialogue_placement.py` holds 7 checks;
`replay/dialogue_entry.py` carries the generic `placed_person_entry`, and
`replay/cs_dialogue.py` no longer defines `SUPPORTED_STATE` while
`WRITABLE_STATE` remains.

## What the r1 interval actually did (versus the r1 plan)

1. 1536 SUPPORTED the generic entry producer: new
   `placed_person_entry(pak_levels, pak_scripts, level, position=None,
   display_name=None)` with position as identity (exactly one required),
   `authored_dialogue` recast as that core plus Zemfira's two pinned
   identities (cutover, not fork — the 18 pre-existing checks pass
   unchanged), dead `ZEMFIRA_PERSON_SCRIPT` removed. Second person proven
   in the same level: `l2_2_1` (39, 18) → `L2_2.P72_Alfey` (Алфей), key
   `l2_1\l2_2.p72_alfey.d72.age`, member
   `scripts\dialogs\l2_1\l2_2.p72_alfey.d72.age.cs`, appearance
   `L0.P1175_Peasants_Male01`, Tier-A graph closing at 26920 bytes. Four
   checks added, suite 707 → **711 OK**.
2. 1537 SUPPORTED the entry-coverage producer: 1,427 rows, **863** accepted,
   863/863 a loadable Tier-A graph closing exactly; refusals 382 bare-key
   and 182 no-key with **0** member-missing/parse-error/other. New
   `test_every_entry_the_constructor_accepts_has_a_loadable_graph` pins the
   counts, the tier map, and the zero-unexplained condition; suite 711 →
   **712 OK**. So 863 is a real capability limit of the key rule.
3. 1538 SUPPORTED a product correction beyond the written entry scope but
   inside the cycle outcome: the actual multi-NPC gate was the evaluator's
   seven-name `SUPPORTED_STATE` read allowlist — Алфей's Tier-A graph was
   refused with `unsupported or absent state variable
   'L23_alfey_povtor'` although all ten saves carry it. Reads are now
   governed by presence in the save-derived state (`name not in state`),
   writes stay narrow (`WRITABLE_STATE` untouched), `SUPPORTED_STATE`
   deleted (no remaining references in product code). Effect: **252 of
   358** placed graphs and **730 of 863** person rows evaluate to a page
   (Алфей: phrase 13762, replies 13763/13764); named hold-outs 57/22/17/7
   (`slava`/`money`/`item`/`dlg2` call-result targets and write sides),
   8 unsupported predicate operands, 5 neither-D_Say-nor-close. New
   `test_most_placed_graphs_evaluate_a_page` pins 358/252/730 and the
   dominant `slava` hold-out; the 22 Zemfira entry and 35 terminal checks
   pass unchanged; suite 712 → **713 OK**.
4. Bounds kept: static reads plus packaged-data scans and in-tree tests
   only; no game launch, input, debugger, memory writes, authoritative/
   legacy writes, or unrelated process changes.

Drift note: the r1 plan budgeted a bounded entry correction; 1538's
evaluator read-rule fix is product code one caller hop past the entry but
is the same-cycle multi-NPC gate the entry exposed — same outcome (a
second placed person evaluates through the shared path), not a silent
second campaign. Recorded here rather than forced into an r2.

## Corrections and operational assessment

- No corrections to canonical bodies; preserve all three verbatim.
- No fragmentation: entry → coverage → evaluation gate is one dependent
  chain across one interval.
- Captured/admitted/PORT_ONLY labels unchanged. No user-only blocker, no
  new approval gate. LOOP not stale.
- Optimization UNMEASURED (no matched baseline/proxy) — assessed, not
  speculated.

## Why close rather than extend or revise

Why not extend: the cycle outcome (ONE second placed person through the
port's shared entry with a named consumer and observing regression) is
met for entry and evaluation — the hold-outs are enumerated evaluator
subset gaps (largest: `slava` call-result target, 57 rows), each a
replaced outcome with its own anchor (what value the call assigns to a
named variable), implementation, and consumer contract. A fourth interval
on the same outcome would pick one evaluator arm without a per-arm
acceptance — unbounded subset widening under a spent N.
Why not revise: the remaining question — what the native call-result
assignment means for the port's state — is a distinct outcome (evaluator
semantics), not the same entry join with a new method. It deserves its
own cycle ID, baseline and acceptance rather than a renamed r2 that
escapes the spent interval.
Decision: close PARTIAL at 3/10 with seven ceiling starts intentionally
unused, and reselect one coherent successor below.

## Next slice (RE-C120 r1)

RE-C120 r1/G2/N3, baseline 1538, review baseline 1538, interval 0/3,
next 1539, review by 1541 (then 3/10), hard ceiling 10. Bind ONE
call-result target arm: `slava` (57 rows, largest named hold-out) — join
what the native call assigns to the target variable against the port's
evaluator state, with a bounded product correction only on a stated
visible contract (one named target, named caller commands, observing
regression). Successor alternatives in order: `money` 22, `item` 17,
`dlg2` 7. Out of scope: unsupported predicate operands, neither-D_Say
hold-outs, bare-key fallback, third person, C104–C119 recertification
beyond reuse. No game launch, no input, no debugger, no memory writes;
no authoritative/legacy writes; run outputs under `project_root/runs/`.
Only operator clears STOP.

## Handoff

Final r1 plan BEFORE the genuine-cycle close:
`reviews/archive/RE-C119/task-plan-r1.md`. ALL THREE reports BEFORE reset:
`reviews/archive/RE-C119/iteration-reports.md`. Disposition
(cycle_closed:true): `reviews/archive/RE-C119/closure.json`. Reporter
inputs: `reviews/archive/RE-C119/reporter-inputs.json`. Recovery:
`reviews/transitions/RE-C119-to-RE-C120.pre-transition.json`. Ready
genuine-cycle receipt LAST:
`reviews/transitions/RE-C119-to-RE-C120.json`. ONE verified existing
@task C119 reporter with fresh parent-clock UTC/unique complete result/
ack BEFORE 1539. No reporter for a superseded revision (none exists;
cycle_closed:false, resolved).
Default verifies authentic completed bridge/actual agent_id and
verify-transition, preserves 1536–1538 canonical COMPLETED bodies,
Iteration1411/history/lessons and all accounting, aligns sole STATE/NEXT
at 1538, then activates successor RE-C120 r1/G2/N3. New review baseline
1538, interval 0/3, next 1539, review by 1541. C118 CLOSED PARTIAL finalr2
preserved; C117 CLOSED PARTIAL finalr2 preserved; C116 CLOSED COMPLETED
finalr1 preserved; C115 CLOSED PARTIAL finalr2; C114 CLOSED PARTIAL finalr2;
C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED
PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105
PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL;
C100/C099/C098 COMPLETED preserved. Reviewer does not edit STATE/status/
RESULTS_RU/product/evidence, dispatch, activate, stage or commit.
