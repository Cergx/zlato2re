<!-- re-plan {"cycle_id":"RE-C635","revision":2,"status":"active","type":"product integration: the level-4 worn-effect divergence - the 51x35 caller-writer intersection is empty and the container is proven to belong to the caller-class object (thiscall provenance, 2879), so bind the population appender through that owner class's init/load path (starting with FUN_14007e20's vtable dispatches), then fix the implicated sheet-effect consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2876,"review_baseline":2879,"N":3,"latest_review":"reviews/review-RE-C635-r1.md"} -->
# RE-C635 r2/G3 - The level-4 worn-effect divergence: the owner class's init/load path, then the consumer fix only on a bound rule

[Review C635 r1](reviews/review-RE-C635-r1.md) · [C635 r1 final plan](reviews/archive/RE-C635/task-plan-r1.md) · [C635 pre-revision reports](reviews/archive/RE-C635/iteration-reports-before-revision.md) · [Review C634 r2](reviews/review-RE-C634-r2.md) · [C634 closure](reviews/archive/RE-C634/closure.json) · [C633 closure](reviews/archive/RE-C633/closure.json) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C635 r1 executed three starts (2877-2879, all
partial) and produced one positive structural result
and one exclusion.** The intersection of the modifier
manager FUN_14007fb0's callers with the 35 triple-field
container writers is EMPTY (2877, with the correction
that 2876's "51 callers" are 51 call SITES in 42 caller
FUNCTIONS): no caller of the manager writes its
container. The 42 callers are one dense family of small
methods (0x14009598-0x1400d6e0); the sampled caller
FUN_14009598 invokes FUN_14007e20(this, param_1) before
calling the manager with only (float, 0x19) visible
(2878). FUN_14007fb0's prologue is a thiscall (push ecx;
probe 0x2c8c; mov ecx,[esp+0x2c8c] restores this), so
`in_stack_00002c78` is a frame local derived from this:
the container belongs to the caller-class object (2879).
The retained decompile of FUN_14007e20
(`runs/re-2878-ghidra-7e20.log`, decompiled in 2878 by
mistake and correctly noted as a non-caller) shows an
init-shaped same-this method: it copies 0x47 dwords to
this+0x50, then dispatches vtable+0xc and vtable+0x10
with (this+0x40). That dispatch path is an untested
lead, not a bound appender. The population appender and
its requirement/level comparison remain unlocated
(sheet +0x44 base, +0x48 count, +0x4c mask, stride 0x14,
record[0] = modifier id - C621); the 30->20 population
drop (C622) is unexplained; the L4 port divergence
stands shown (C634: base equals native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn
rows (8, 10, 22, 14, 11, 9, 11)). No port change landed
in r1. The worn-vs-backpack split survives as
description only. The 0x20 branch stays PARKED per
C630; the Training cross-record stage stays
unobservable per C629; the tick tail stays parked after
C631; trigger_11 stays PARKED per C628; the capacity
branch stays PARKED per C627 and is not mixed into this
divergence; product-level clock-gated template rows
stay PARKED per C633. G3, G4 and G2 remain PARTIAL
(G4 untouched by C635 in both revisions).

## Outcome

The one lead r1 produced is run: the container-owner
class's init/load path. Enumerate it finitely (the
caller family's class vtable and the targets
FUN_14007e20's dispatches name), decompile-bind each
named candidate against the C621 container positive
control, then, only on a bound rule, fix the implicated
port consumer at the named level points. N=3 is
shortened from the workflow default min(6, 10-3)=6 for
that concrete shape and this gate's resistance history
(C619-C623, C634's seven starts, C635 r1's three): if
the enumeration names no candidate or the decompiles
bind nothing, the fix start is surrendered, C635 closes
PARTIAL at the r2 review and the gate parks - reopening
then only on a runtime writer-watch bound with the
sheet open (positive control firing) or a writer named
by other evidence, never on another elimination census.
No formula fits against unrefuted rivals, no invented
records, no direct seeding as acceptance, no gate
widening, and the separate measured group-relocation
gate (`_group_gated_worn_mods`) is not conflated with
effect application.

- **Owner-class init/load enumeration (first start,
  2880).** Derive the caller family's class identity
  from the retained evidence (42 caller functions in
  0x14009598-0x1400d6e0, manager FUN_14007fb0,
  init-shaped FUN_14007e20 at [14007e20, 14007faf] with
  its retained decompile `runs/re-2878-ghidra-7e20.log`):
  resolve the class vtable and, first, the targets of
  FUN_14007e20's two dispatches (vtable+0xc with no
  argument shown; vtable+0x10 with (this+0x40)). Record
  verbatim the finite named candidate list: those
  targets plus any same-class init/load-shaped methods
  the binding itself names (constructor/load vtable
  entries; methods the sampled callers invoke on the
  same this before the manager, FUN_14007e20 being the
  sampled instance). No name enters the list without
  the binding that names it; no displacement census, no
  address-range sweep beyond the named bindings. If the
  vtable or its slot targets cannot be resolved,
  record exactly where the chain breaks - that is the
  leg's result, and the fix leg is surrendered. Module
  scope is the srv_p3 project as in 2873-2879;
  Client.dll only on a named xref from a named
  candidate, reason recorded. Reuse the C621/C622
  bindings and the 2877-2879 evidence - do not re-derive
  them.
- **Appender bind decompile (second start, 2881).**
  Decompile each named candidate against the C621
  positive control: does it append stride-0x14 records
  to +0x44, increment +0x48, set +0x4c bits, and where
  (if anywhere) does it compare a requirement word
  against a displayed stat or a level (operand writers
  and level source named)? Record per candidate:
  appends or not, comparison operands and writers,
  level source. Exclusions claim only their decompiled
  scope with the positive control named. If exactly one
  appender binds with its comparison, proceed to the
  fix leg; if none binds, the fix leg is surrendered
  and review is requested on the boundary with the
  exclusion table.
- **Defect fix / acceptance (third start, 2882;
  conditional).** Only on a bound rule from leg 2881:
  hand-compute the rule's predictions at the retained
  points first. If it shows the port mispredicting any
  retained point over the same produced rows, fix the
  implicated site only - the sheet-effect gate in
  `hero_card.py` (`effect_source_mods` and, only if the
  bound rule implicates the worn path,
  `_gated_worn_mods`; `_group_gated_worn_mods` untouched
  unless the bound rule proves the checks identical) -
  pinned by a failing-then-passing consumer test
  asserting the native tuple at the L4 exclusion point
  (8, 8, 20, 13, 9, 7, 11), the L20 inclusion control,
  the base slot1 sheet unchanged, and the L19 point
  (8, 12, 20, 14, 9, 9, 11) where the bound rule speaks
  to it. Hand computation from the bound rule is the
  basis; port output is the cross-check. If the port
  already matches the bound rule everywhere, no product
  change lands and the acceptance pin is the result.
  No native discriminant leg is authorized by this
  plan: if leg 2881 leaves two rival readings that only
  a native point could separate, record them and
  request review on the boundary instead of spending
  the start inventing a session.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh from
   AGENTS.md and the live STATE mode: all r2 legs are
   static/offline (srv_p3 headless as in 2873-2879); no
   native session is authorized by this plan. No
   inherited launch cap or offline-only limit from any
   earlier cycle is carried as policy.
2. Enumeration (2880); decompile bind (2881);
   conditional fix/acceptance (2882). If leg 2880 names
   no candidate or leg 2881 binds nothing, do not spend
   the remaining start inventing a rule - request
   review on the boundary.
3. Early review on acceptance or on the proven
   boundary; in any case after the third start above
   2879 (2882). At that review this cycle closes
   honestly in every outcome. Unused starts surrendered.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (the crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the leg evidence. All legs are deterministic
PORT_ONLY sharing the retained native sheet points; no
native draw, turn or frame is claimed. Limits carried
stand: relocation trigger-time stays a named boundary
(C617 stop rule - effect application is not relocation
timing); exemplar-based class model (classes 9/15/17
and header 8 beyond 918 unmeasured);
dexterity/attention failing records remain
sheet-vacuous; the capacity branch stays PARKED per
C627 and is not this divergence; product-level
clock-gated template rows stay PARKED per C633; the
0x20 branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the
tick tail stays parked after C631; trigger_11 stays
PARKED per C628. G3 remains PARTIAL after this cycle in
every outcome; G4 remains PARTIAL (connected progression
and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with
trigger_11 parked. RL_24/P55/Diary (C8) and the
retaliation route stay parked. Withdraw root and
children before updates. No authoritative or legacy
writes, no push, no game data/PNGs/saves in commits.
Protect unrelated changes.

## Accounting

Cycle baseline **2876** (RE-C634 closed PARTIAL at
seven starts, three ceiling starts surrendered).
Review baseline **2879** (factual STATE high-water
covered by the C635 r1 review; starts 2877-2879
preserved verbatim). N = **3**, shortened from the
workflow default min(6, 10-3)=6 for the concrete shape
above (one enumeration start, one decompile-bind start,
one conditional fix/acceptance start) and this gate's
resistance through C619-C623, C634 and C635 r1. First
possible start **2880**; review due when the third
start above 2879 is consumed (2882) or earlier on
acceptance/boundary. Cycle hard maximum 10 unique
starts; at the r2 review the cycle closes honestly in
every outcome.

## Close rule

At the r2 review this cycle closes honestly: COMPLETED
only if the enumeration/decompile legs bind the
population appender and its requirement/level comparison
(or exclude every named candidate inside decompiled
scope with the positive control named AND the bound
comparison nevertheless identified), and the port
consumer reproduces the hand rule at named level points
(the L4 exclusion point and the L20 inclusion control,
base sheet unchanged), with a product fix at the
implicated site only if a shown divergence over the
same produced rows required it. PARTIAL if the
enumeration names no candidate, if no named candidate
appends, if the comparison operands stay unbound, or if
the only route forward is a native discriminant this
plan does not authorize - level dependence then stays a
named boundary with the exclusion table recorded, and
the gate parks (reopening only per the Outcome
paragraph). No further gate hunt beyond the owner-class
init/load path and the decompiles it names, no invented
records, no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within scope.
Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
