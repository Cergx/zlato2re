# Review RE-C635 r2 - six starts executed (2877-2882, all partial): the container is proven a sub-object at this+0x40 with its own vtable, but the corrected static scan resolves no vtable address and names no slot target, so the decompile-bind and fix legs never ran - close RE-C635 PARTIAL (6 of 10 cycle starts used, 4 surrendered) per the pre-registered r2 close rule, and select RE-C636/G3 on the sanctioned runtime reopen: read the sub-object vtable pointer from the live sheet instance

**Verdict: ACCEPT 2880-2882 as executed and recorded
within their stated scopes, with the 2881 supersession
accepted. Decide close_partial: RE-C635 closes PARTIAL
at revision 2 (6 unique starts: r1 2877-2879 partial,
r2 2880-2882 partial; no completed, failed, interrupted
or unfinished starts; the remaining four ceiling starts
are surrendered with the cycle, not transferred). The
r2 plan's pre-registered close rule fires in every
outcome and its PARTIAL branch applies: the enumeration
leg established the sub-object structure but named no
concrete candidate - the vtable address is unknown and
no slot 0x10 target exists among the 9 data-pointer
stores to [reg+0x40] in the corrected scan - so the
decompile-bind leg had nothing to decompile and the
conditional fix leg was correctly surrendered. No port
change landed in either revision. G3 stays PARTIAL; G4
stays PARTIAL unchanged - this cycle never touched
calculator/combat scope. No user action required.**

This is the end-of-interval review the r2 plan
pre-registers ("review due when the third start above
2879 is consumed (2882)"; "at the r2 review RE-C635
closes honestly in every outcome"). The r1 review
kept the cycle open as r2 only for the one positive
lead r1 produced (the owner class's init/load path,
starting from FUN_14007e20's dispatches); r2 ran that
lead within its stated scope and it broke at exactly
the named place - the vtable address cannot be
resolved statically in the forms scanned. The close
the cycle promised itself therefore executes instead
of an in-cycle r3: there is no new positive lead
comparable to r1's, and the remaining static forms
(struct copy, computed-pointer constructor) are a
continuation of the same elimination-census family
the C634 r2 and C635 r1 reviews explicitly refused to
reopen on. The one genuinely new route the r2
evidence itself identifies is runtime: 2880 proves a
live dword at [this+0x40] holding the sub-object
vtable pointer, and the C622 manager-entry capture
already binds that live instance with the sheet open.
RE-C636 scopes exactly that read.

## What is actually achieved

r1 interval (2877-2879, accepted at the r1 review,
preserved verbatim):

- Iteration 2877 (partial, offline): the intersection
  of the modifier manager FUN_14007fb0's callers with
  the 35 triple-field container writers is EMPTY
  (correction accepted: 51 call SITES in 42 caller
  FUNCTIONS). No manager caller writes its container.
  `evidence/rl5-c635-caller-writer-intersection-20261221.json`.
- Iteration 2878 (partial, static): the 42 callers are
  one dense family of small methods
  (0x14009598-0x1400d6e0); the sampled caller invokes
  FUN_14007e20(this, param_1) before the manager, and
  FUN_14007e20's retained decompile is init-shaped
  with dispatches vtable+4(param_1), vtable+0xc() and
  vtable+0x10(this+0x40) - a lead, not a bound
  appender. `evidence/rl5-c635-container-owner-leg-20261221.json`.
- Iteration 2879 (partial, static): FUN_14007fb0's
  prologue is a thiscall, so `in_stack_00002c78` is a
  frame local derived from this - the container
  belongs to the caller-class object.
  `evidence/rl5-c635-container-provenance-20261221.json`.

r2 interval (2880-2882, this review):

- Iteration 2880 (partial, structural, from the
  retained FUN_14007e20 decompile): the dispatches
  are vtable+4(param_1) returning a record pointer,
  vtable+0xc(), and vtable+0x10(this+0x40). The
  container triple [0x11]/[0x12]/[0x13] =
  this+0x44/+0x48/+0x4c is therefore the body of a
  SUB-OBJECT at this+0x40 with its own vtable at
  [this+0x40]: the population appender is a method of
  that sub-object's class, reached through
  vtable+0x10. Named step-2 candidates were abstract
  (the +0x40 vtable's slot 0x10 target and its other
  slots); the vtable ADDRESS was not known, so no
  target function was named.
  `evidence/rl5-c635-owner-subobject-20261221.json`.
- Iteration 2881 (partial): SUPERSEDED in place by
  2882 - its scan used the wrong pe_map section tuple
  order, so both its 0-hit result and its 7-hit
  control are invalid. The supersession is disclosed
  in both records and accepted; nothing in this
  review relies on 2881.
  `evidence/rl5-c635-vtable-scan-negative-20261221.json`.
- Iteration 2882 (partial, static, corrected and
  superseding): pe_map sections are
  (name, vsize, sva, rsize, raw) with sva an RVA.
  Re-scanning BOTH code sections (.text, .text1) of
  Server.dll: positive control 686 disp-0 immediate
  stores; 9 stores of a data-section pointer to
  [reg+0x40]; NONE of those tables has a code pointer
  at slot 0x10 - no sub-object vtable among them.
  Struct-copy/memcpy and computed-pointer constructor
  forms are explicitly NOT excluded.
  `evidence/rl5-c635-vtable-scan-corrected-20261221.json`.

Rival accounting after r2: manager-caller-as-writer
EXCLUDED (2877); stack-argument container reading
SUPERSEDED by the thiscall provenance (2879);
immediate/register-flow vtable installation in
.text/.text1 EXCLUDED within the scanned forms
(2882, control firing at 686). Appender, comparison
operands and level source remain unbound; the
30->20 population drop (C622) is unexplained. The
decompile-bind leg (2881 as planned) never ran
because the enumeration named no addressable target,
and the fix leg was surrendered as the plan directs
when no candidate binds - both correct executions of
the plan, not omissions. Three starts, three
partials, no port change, no native session - the
boundary branch of the r2 close rule, executed as
written.

## Independent check performed

Workflow status (RE-C635 r2, review pending on the
three-start interval, reporting null), REPORTS
2877-2882 (six starts, six partial reports,
accounting consistent), the r2 plan, STATE through
Iteration 2882, GLOBAL_PLAN, USER_ACTIONS, LOOP head,
the C635 r1 and C634 r2 reviews, and all three r2
evidence records re-read against their disclosed
scopes (2880 dispatch list and sub-object layout;
2881 superseded tuple order stated; 2882 counts
686 / 9 / 0 with the supersession named). Static
reads by the reviewer: `replay/hero_card.py` - the
two `word + level // 4` sites are `_gated_worn_mods`
(site line 185) and `effect_source_mods` (site line
262), while `_group_gated_worn_mods` is the separate
measured group-relocation gate - unchanged through
r2, consistent with prior reviews. Runtime precedent
re-read: `evidence/rl5-c622-first-runtime-capture-20261221.json`
- the custom point at FUN_14007fb0 entry captured
4832 hits with the sheet open on base slot1 (L20),
binding the sheet instance, its +0x44/+0x48/+0x4c
container fields and the count-30 record list. That
capture is the concrete basis for RE-C636's first
leg: the instance whose [this+0x40] dword 2880
identifies as the sub-object vtable pointer is
already bindable at runtime, and its container
fields on the same hit are the positive control. No
tests, game or builds run by the reviewer; the parent
runs checks after the owners finish.

## Corrections and fragmentation assessment

- One executed claim is superseded in place and the
  supersession is accepted: 2881's vtable-scan
  negative (wrong pe_map tuple order) is invalid in
  both its result and its control; 2882's corrected
  scan over .text+.text1 replaces it. No other claim
  is corrected. 2880's abstract candidate naming
  ("the +0x40 vtable's slot 0x10 target") is recorded
  as what it was - a structural form, not a named
  target - and this review does not credit it as a
  binding.
- Fragmentation remains the binding constraint,
  stated plainly: this gate has now consumed the
  C619/C620 hunts, C621/C622 routes, C623 timing,
  C634's seven starts, C635 r1's three and r2's
  three - fourteen starts across four cycles on one
  comparison. The eliminations are real and each
  narrowed the seat (population, not aggregation;
  owner sub-object, not manager callers; not the
  scanned static installation forms). But a fourth
  static census of the remaining setter forms would
  be exactly the repetition the prior reviews
  forbade, and even success would only yield an
  address the runtime read obtains directly. This
  review therefore closes C635 per its pre-registration
  and gives the successor one finite runtime
  measurement - read [this+0x40] (and the caller-class
  vtable at [this]) from the live instance the C622
  capture already binds, with the same-hit container
  fields as firing positive control - then the
  decompile-bind of whatever slots it names. If that
  binds nothing, the gate parks for real; it does not
  get another cycle.

## What is NOT established (labels)

- Product level (port, calculated): at L4 the port
  applies worn rows the native sheet excludes
  (effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11), shown in C634); at L20 the
  port matches the retained native points (2800). No
  port change landed in r1 or r2.
- Native level (captured/admitted sheets): the seven
  retained level points stand; the thresholds (6 from
  [5,10], 76 from 19, 297/381 from 20) are reproduced
  in the runtime record-list population (C622), not
  only on the sheets.
- Static level: the appender/population step and
  every operand writer for the sheet-effect
  comparison remain unbound. Proven statically: the
  manager only reads its container (C634), no manager
  caller is a triple-field writer (2877), the
  container is a sub-object at this+0x40 with its own
  vtable reached via vtable+0x10(this+0x40) (2880),
  and no scanned static form installs such a vtable
  in .text/.text1 (2882). The vtable address and every
  slot target remain unknown statically.
- PORT_ONLY: every comparison in this cycle is
  offline PORT_ONLY sharing the retained native sheet
  points; no native session ran in r1 or r2.

## Boundary and reopening condition

The boundary this cycle establishes: the sheet-effect
gate acts at record-list POPULATION by the container
owner sub-object at this+0x40 (not by the manager's
callers as writers, not in the manager aggregation,
not by clock operands, not by the port's level-scaled
word), and its vtable is not installed by any scanned
immediate/register-flow form in Server.dll's code
sections. Reopening beyond RE-C636 requires a
genuinely new lead of the kind the prior reviews
named: a writer/vtable named by runtime evidence
(the live-instance read below, or a writer-watch
whose positive control fires during population), or
an appender bound by decompile against the C621
container. Further static setter-form censuses do
not reopen it.

## Successor RE-C636/G3 (baseline/review baseline 2882, N=4)

Read the sub-object vtable pointer from the live
sheet instance. First start (2883): check the
retained C622/C623 captures (runs/re-2821, re-2822,
re-2823 observer dumps) for the sheet-object dwords
at this+0x00 and this+0x40 on a hit whose
+0x44/+0x48/+0x4c cross-check (count 30 at L20, 20 at
L4/L19); if absent, extend the existing custom-point
observer minimally to dump that window and run one
native disposable session (load base slot1 L20, open
the sheet, manager-entry hits firing, count 30 as
the positive control, clean detach and verified
reset). Normalise the vtable pointer to a module
RVA - a raw session address never identifies an
object across runs - and record slots 0x0-0x14.
Runtime scope derives afresh from AGENTS.md and the
live STATE mode at begin (standing authorization);
no inherited launch cap and no offline-only limit is
carried as policy - the planned native sessions are
this leg's bounded read (one attempt, plus the
contingency retry below). Second start (2884):
decompile-bind the named slot targets (slot 0x10
first, then 0x8/0xc/0x14 as 2880 named) in srv_p3
against the C621 positive control - stride-0x14
append to the sub-object base, +0x48 increment,
+0x4c bits, requirement-word vs level/displayed-stat
comparison operands, their writers and the level
source - bind or exclude in decompiled scope only.
Third start (2885, conditional): only on a bound
rule, hand-compute its predictions at the retained
points and fix the implicated `hero_card.py` site
only (`effect_source_mods`, and `_gated_worn_mods`
only if the rule implicates the worn path;
`_group_gated_worn_mods` untouched unless identity
of the checks is proven), pinned by a
failing-then-passing consumer test at the L4
exclusion point (8, 8, 20, 13, 9, 7, 11), the L20
inclusion control, the unchanged base sheet, and
the L19 point (8, 12, 20, 14, 9, 9, 11) where the
bound rule speaks to it. Fourth start (2886,
contingency): one material-change retry of the
runtime read or the bind (e.g. an L4-instance
confirmation read - same vtable RVA, count 20 - or a
delivery retry with a changed method); if unused it
is surrendered and review is requested early on the
boundary. N=4 is shortened from the workflow default
min(6, 10)=6 for this concrete shape and the gate's
resistance history (C619-C623, C634, C635: fourteen
starts). No static setter-form census leg is
included - the runtime pointer read dominates it -
and no formula fits, no invented records, capacity
branch not mixed in. Module scope is srv_p3 as in
2873-2882; Client.dll only on a named xref from a
named candidate, reason recorded.

## Close rule

At the RE-C636 review (after 2886, or earlier on
acceptance/boundary) the cycle closes honestly in
every outcome. COMPLETED only if the runtime read
names the sub-object vtable and the decompile legs
bind the population appender and its
requirement/level comparison (or exclude every named
slot inside decompiled scope with the positive
control named AND the bound comparison nevertheless
identified), and the port consumer reproduces the
hand rule at the named level points, with a product
fix only on a shown divergence over the same
produced rows. PARTIAL if the runtime read binds no
instance/vtable after its bounded attempts, if no
named slot appends, or if the comparison operands
stay unbound - level dependence then stays a named
boundary with the exclusion table recorded, and the
gate parks under the reopening condition above. No
further gate hunt beyond the runtime vtable read and
the decompiles it names.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow
status for the legs above. The runtime read leg is
a native observation of one live instance; it
supports identification of the vtable/appender, not
a parity claim by itself. Limits carried stand:
relocation trigger-time stays a named boundary
(C617 stop rule - effect application is not
relocation timing); exemplar-based class model
(classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records
remain sheet-vacuous; capacity branch PARKED per
C627 and not this divergence; product-level
clock-gated template rows PARKED per C633; the 0x20
branch PARKED per C630; Training cross-record stage
unobservable per C629; tick tail parked after C631;
trigger_11 PARKED per C628. G3 remains PARTIAL after
this cycle in every outcome; G4 remains PARTIAL
unchanged (connected progression and ending open;
C635/C636 do not touch calculator/combat scope);
G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay
parked. Withdraw root and children before updates.
No authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated
changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.

## RESULTS_RU content for the reporter (RE-C635)

"C635, старты 2877–2882, закрыт частично (PARTIAL).
Цель: объяснить расхождение листа героя на низком
уровне — на уровне 4 игра не применяет надетые и
рюкзачные записи, которые порт применяет, хотя на
уровне 20 оба совпадают. Итог: вызывающие функцию
подсчёта записи не заполняют её список (пересечение
пусто), сам список принадлежит под-объекту класса
по адресу +0x40 со своей таблицей вызовов, но найти
адрес этой таблицы статическим перебором кода не
удалось — значит, и саму заполняющую функцию
декомпилировать нечего, а правило отбора не связано.
Порт не менялся. Следующий цикл прочитает адрес
этой таблицы прямо из живой игры при открытом листе
героя."
