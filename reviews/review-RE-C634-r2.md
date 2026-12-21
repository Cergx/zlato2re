# Review RE-C634 r2 - seven starts executed (2870-2876, all partial): three rival families refuted and the L4 port divergence shown, but the population appender is UNLOCATED (candidate excluded qualified, 35-function writer shortlist and 51 manager callers never intersected), so the pre-registered r2 close rule fires - close RE-C634 PARTIAL (7 of 10 cycle starts used, 3 surrendered) and select RE-C635/G3 on the one unrun intersection lead

**Verdict: ACCEPT 2874-2876 as executed and recorded within
their stated scopes, with the 2875 qualification of 2874
accepted. Decide close_partial: RE-C634 closes PARTIAL at
revision 2 (7 unique starts: r1 2870-2873 partial, r2
2874-2876 partial; no completed, failed, interrupted or
unfinished starts; the remaining three ceiling starts are
surrendered with the cycle, not transferred). The r2
plan's own close rule fires in every outcome and its
PARTIAL branch applies - the legs bind no candidate:
FUN_140017e0 is excluded qualified, the sheet-anchored
writer census narrows to 35 triple-field functions without
anchoring, and the 51-caller set does not anchor either;
the intersection of the two sets was not run. No native
discriminant ran (the static legs never left two named
rivals in discriminable form) and no fix is justified: the
port is unchanged and the L4 divergence stands shown but
unbound. G3 stays PARTIAL; G4 stays PARTIAL unchanged -
this cycle never touched calculator/combat scope. No user
action required.**

This is the end-of-interval review the r2 plan
pre-registers ("review due when the third start above
2873 is consumed (2876)"; "at the r2 review this cycle
closes honestly in every outcome"). The r1 review kept
r1 open as r2 only because two specific unchecked edges
stood (FUN_140017e0, sheet-anchored writers); r2 checked
both within their stated scopes and bound neither, so
the close the cycle promised itself now executes instead
of another in-cycle extension. The one genuinely new
static lead the r2 legs produced - the unrun intersection
of the 51 manager callers (2876) with the 35 triple-field
writers (2875) - is scoped as the successor's opening
leg, which is the r2 close rule's own reopening condition
("only on a genuinely new static lead, never on another
elimination round").

## What is actually achieved

r1 interval (2870-2873, accepted at the r1 review,
preserved verbatim):

- Iteration 2870 (partial, offline; start recorded late,
  disclosed in place): rejoin of the retained level
  points - worn ref 6 applies from [5,10], worn ref 76
  (header 15, con words 13/3) only from 19, backpack
  297/381 from 20. Level-scaled word (`word + level//4`)
  REFUTED at L4; single per-record word threshold
  REFUTED; worn-vs-backpack split survives as description
  only. `evidence/rl5-c634-rejoin-table-20261221.json`.
- Iteration 2871 (partial, offline): clock rival REFUTED
  for the sheet-effect gate - all seven retained level
  saves share BT_INFO clock 1125-09-11 21:14 while
  application tracks level. `evidence/rl5-c634-clock-constant-20261221.json`.
- Iteration 2872 (partial, offline): shown divergence at
  L4 - port base equals the native sheet
  (8, 8, 20, 13, 9, 7, 11) while `effective_stats`
  applies worn rows (8, 10, 22, 14, 11, 9, 11); the
  port gate is the refuted rival, so the fix leg is
  triggered but the replacement rule is unbound.
  `evidence/rl5-c634-port-vs-native-l4-20261221.json`.
- Iteration 2873 (partial, static): manager FUN_14007fb0
  iterates its container ([0x11]/[0x12]/[0x13]) gating by
  FUN_1400dec0(manager, record) with NO level argument;
  only four calls in the whole function - manager
  excluded as gate site. `evidence/rl5-c634-manager-static-20261221.json`.

r2 interval (2874-2876, this review):

- Iteration 2874 (partial, static): the manager only
  READS its container ([0x11]/[0x12]/[0x13], no writes in
  the decompiled body); FUN_140017e0 (body
  [140017e0, 14001fd2]) writes no container field - its
  0x44/0x48 mentions read as stack-buffer terminators;
  the +0x48 census (679 references / 135 stores) is too
  noisy to bind without the sheet anchor. Appender
  UNLOCATED; the 30->20 population drop unexplained.
  Disclosed: `runs/re-2874-ghidra.log` predates the
  start. `evidence/rl5-c634-appender-bind-bounded-20261221.json`.
- Iteration 2875 (partial, static): intersecting the
  store-filtered +0x48 census with +0x44 and +0x4c
  references narrows 135 raw stores to 43
  store-functions, then 35 triple-field functions
  (shortlist head incl. FUN_14047284/FUN_14047784, the
  item-generation hypothesis). Correction in place:
  FUN_140017e0 does store to [EDX+0x48] three times, but
  decompilation shows stack-buffer targets (local_13c),
  so the 2874 exclusion stands qualified.
  `evidence/rl5-c634-container-writer-shortlist-20261221.json`.
- Iteration 2876 (partial, static): FUN_14007fb0 has 51
  callers in Server.dll - the caller set alone cannot
  anchor the sheet object; no caller also reading the
  hero stat array was identified in the bounded step.
  The intersection of the 51 callers with the
  35-function shortlist was not run (context budget)
  and is named as the next step.
  `evidence/rl5-c634-sheet-anchor-attempt-20261221.json`.

Rival accounting after r2: level-scaled word REFUTED,
single per-record threshold REFUTED, clock REFUTED for
the sheet-effect gate, manager-aggregation site EXCLUDED,
candidate FUN_140017e0 EXCLUDED (qualified), worn-vs-
backpack split SURVIVES as description only (not a bound
rule). The population seat (C622: count 30 at L20 vs 20
at L4/L19, exactly the gated rows missing) remains the
only structural location standing, with its appender
unlocated. The conditional native discriminant leg was
not spent: the static legs left no two named rivals in a
form a single pre-registered point could separate, and
the plan forbids inventing a session; the fix leg
likewise had no bound rule to implement. Three starts,
three partials, no port change - the boundary branch of
the r2 close rule, executed as written.

## Independent check performed

Workflow status (RE-C634 r2, review pending on the
three-start interval, reporting null), REPORTS
2870-2876 (seven starts, seven partial reports,
accounting consistent), the r2 plan, STATE through
Iteration 2876, GLOBAL_PLAN, USER_ACTIONS, LOOP head,
the r1 review, and all three r2 evidence records re-read
against their disclosed scopes (2874 census counts and
stack-buffer qualification; 2875 counts 679/135 -> 43 ->
35 with the shortlist head; 2876 caller count 51 with
the unrun intersection stated). Static reads by the
reviewer: `replay/hero_card.py` - the two
`word + level // 4` sites are `_gated_worn_mods`
(load-time clothing con gate, lines 164-190) and
`effect_source_mods` (backpack sheet-effect input,
lines 229-267, incl. "the same check the worn gate
applies"), while `_group_gated_worn_mods` (line 268+,
explicit template requirement) is the separate measured
group-relocation gate this divergence must not
conflate with effect application - consistent with the
r1 review and unchanged in r2. Cross-checks: the 2873
manager dword indices [0x11]/[0x12]/[0x13] are exactly
the C621 byte offsets 0x44/0x48/0x4c used by the 2875
triple-field predicate, and 2875's correction narrows
(rather than contradicts) 2874: excluded as a container
writer, not as a +0x48 store. No tests, game or builds
run by the reviewer; the parent runs checks after the
owners finish.

## Corrections and fragmentation assessment

- One executed claim is qualified in place and the
  qualification is accepted: 2874's "no +0x48 stores of
  consequence" reading of FUN_140017e0 is narrowed by
  2875 to stack-buffer targets; the exclusion (not the
  manager container appender) stands. 2874's disclosed
  pre-start artifact (`runs/re-2874-ghidra.log`) stands
  in place. No other claim is corrected.
- Fragmentation is now the binding constraint, stated
  plainly: this gate resisted the C619/C620 field hunts,
  the C621/C622 appender and operand routes
  (vtable-by-dword negative, writer-watch window
  negative), C623's timing route, and C634's seven
  starts of eliminations. Those eliminations are real -
  three rival families, one site and one candidate are
  excluded with named evidence, and the population seat
  is pinned - but another elimination census would not
  be progress. This review therefore does not extend
  the cycle in-cycle (contrast the r1 review, which
  kept the cycle open for two specific unchecked edges
  the r1 legs themselves had named): it closes per the
  r2 pre-registration and gives the successor exactly
  one finite, named computation - the 51x35 intersection
  and decompile of whatever it names - with a park, not
  a further hunt, if that binds nothing.

## What is NOT established (labels)

- Product level (port, calculated): at L4 the port
  applies worn rows the native sheet excludes
  (effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11)); at L20 the port matches the
  retained native points (2800). No port change landed
  in r1 or r2.
- Native level (captured/admitted sheets): the seven
  retained level points stand; the thresholds (6 from
  [5,10], 76 from 19, 297/381 from 20) are reproduced in
  the runtime record-list population (C622), not only on
  the sheets.
- Static level: the appender/population step and every
  operand writer for the sheet-effect comparison remain
  unbound; the 35-function shortlist and the 51-caller
  set are census populations, not identifications, and
  their intersection is unrun.
- PORT_ONLY: every comparison in this cycle is offline
  PORT_ONLY sharing the retained native sheet points;
  no native session ran in r1 or r2, and the conditional
  discriminant was surrendered unspent, not failed.

## Boundary and reopening condition

The boundary this cycle establishes: the sheet-effect
gate acts at record-list POPULATION (not in the manager
aggregation, not by clock operands, not by the port's
level-scaled word), and neither named r2 candidate class
- FUN_140017e0 nor the unanchored triple-field writer
census - binds the appender. Reopening the gate beyond
the successor below requires a genuinely new static
lead: a named appender function bound by decompile
against the C621 container, or a runtime writer-watch
capture bound with the sheet open (the C622/C623 watches
bound the field but caught no write; a rebind must show
its positive control firing). A further displacement
census without an anchor does not reopen it.

## Successor RE-C635/G3 (baseline/review baseline 2876, N=3)

Run the one lead r2 produced and explicitly left unrun:
intersect the 51 FUN_14007fb0 callers (2876,
`runs/re-2876-callers.log`) with the 35 triple-field
writer functions (2875). Whatever the intersection names
is decompiled against the C621 container positive control
(stride-0x14 append, +0x48 increment, +0x4c bits,
requirement-word vs level/displayed-stat comparison
operands and their writers); the item-generation family
FUN_14047284/FUN_14047784 is tested only if the
intersection names it. Only on a bound rule does the
third leg fix the implicated `hero_card.py` site
(`effect_source_mods`, and `_gated_worn_mods` only if the
rule implicates the worn path; `_group_gated_worn_mods`
untouched unless identity of the checks is proven),
pinned by a consumer test asserting the L4 exclusion
point (8, 8, 20, 13, 9, 7, 11), the L20 inclusion control
and the unchanged base sheet, with the L19 point
(8, 12, 20, 14, 9, 9, 11) where the rule speaks to it.
N=3 is shortened from the workflow default 6 for the
concrete three-leg shape and this gate's resistance
history; if the intersection and decompiles bind
nothing, C635 closes PARTIAL at its review and the gate
parks under the reopening condition above - no native
discriminant is authorized by C635's own legs, and no
formula fits, no invented records, capacity branch not
mixed in. Runtime scope derives afresh from AGENTS.md
and the live STATE mode at begin; the C635 legs are
static (srv_p3 as in 2873-2876; Client.dll only on a
named xref from an intersected candidate).

## Close rule

COMPLETED (for C635) only if the intersection/decompile
legs bind the appender and its comparison and the port
consumer reproduces the hand rule at the named level
points above, with a product fix only on a shown
divergence over the same produced rows. PARTIAL if the
intersection is empty or non-discriminating, if no
intersected candidate appends, or if the comparison
operands stay unbound - level dependence then stays a
named boundary with the exclusion table recorded.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the legs above. All C635 legs are deterministic
static PORT_ONLY sharing the retained native sheet
points; no native session is claimed or authorized by
the plan. Limits carried stand: relocation trigger-time
stays a named boundary (C617 stop rule); exemplar-based
class model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records remain
sheet-vacuous; capacity branch PARKED per C627;
product-level clock-gated template rows PARKED per
C633; 0x20 branch PARKED per C630; Training cross-record
stage unobservable per C629; tick tail parked after
C631; trigger_11 PARKED per C628. G3 remains PARTIAL
after this cycle; G4 remains PARTIAL unchanged; G2
remains PARTIAL with trigger_11 parked. RL_24/P55/Diary
(C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or
legacy writes, no push, no game data/PNGs/saves in
commits. Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.

## RESULTS_RU content for the reporter (RE-C634)

"C634, старты 2870–2876, закрыт частично (PARTIAL).
Цель: объяснить давнее расхождение листа героя — на
уровне 4 игра не применяет надетые и рюкзачные записи,
которые порт применяет, хотя на уровне 20 оба совпадают.
Итог: три объяснения опровергнуты (формула с уровнем,
единый порог записи, часы — они у всех сохранений
одинаковые), расхождение показано точно, а место отбора
записей найдено при заполнении списка, а не при подсчёте.
Но сама функция, заполняющая список, так и не связана:
один кандидат исключён, перебор по трём полям сузил поле
до 35 функций, а 51 вызывающий функцию подсчёта не
даёт якоря; их пересечение не успели посчитать. Порт не
менялся. Следующий цикл начинает именно с этого
пересечения."
