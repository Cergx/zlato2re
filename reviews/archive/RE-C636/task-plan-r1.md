<!-- re-plan {"cycle_id":"RE-C636","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence - RE-C635 closed PARTIAL with the container proven a sub-object at this+0x40 whose vtable address static scans cannot resolve, so read that vtable pointer from the live sheet instance at runtime (the C622 manager-entry capture binds that instance), decompile-bind its slot targets against the C621 container, then fix the implicated sheet-effect consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2882,"review_baseline":2882,"N":4,"latest_review":"reviews/review-RE-C635-r2.md"} -->
# RE-C636 r1/G3 - The level-4 worn-effect divergence: read the sub-object vtable pointer from the live sheet instance at runtime, then the consumer fix only on a bound rule

[Review C635 r2](reviews/review-RE-C635-r2.md) · [C635 closure](reviews/archive/RE-C635/closure.json) · [C635 r2 final plan](reviews/archive/RE-C635/task-plan-r2.md) · [C635 reports](reviews/archive/RE-C635/iteration-reports.md) · [Review C635 r1](reviews/review-RE-C635-r1.md) · [Review C634 r2](reviews/review-RE-C634-r2.md) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C635 closed PARTIAL at six starts (2877-2882,
all partial; four ceiling starts surrendered).** R1
ran the C634 intersection lead and it is EMPTY: 51
call SITES in 42 caller FUNCTIONS of FUN_14007fb0,
none a triple-field container writer (2877). The
manager's thiscall prologue proves the container
belongs to the caller-class object (2879), and
FUN_14007e20's dispatches - vtable+4(param_1),
vtable+0xc(), vtable+0x10(this+0x40) - prove the
container triple (this+0x44 base, this+0x48 count,
this+0x4c mask, stride 0x14, record[0] = modifier
id) is the body of a SUB-OBJECT at this+0x40 with
its own vtable at [this+0x40] (2880). But the
vtable ADDRESS is statically unresolvable in the
scanned forms: 2881's scan was superseded (wrong
pe_map tuple order), and the corrected 2882 scan
over .text+.text1 (sva is an RVA) finds control
686 disp-0 stores, 9 data-pointer stores to
[reg+0x40], and NONE with a code pointer at slot
0x10. No slot target was ever named, so the
decompile-bind leg had nothing to decompile and
the conditional fix was surrendered. The
population appender and its requirement/level
comparison remain unlocated; the 30->20 population
drop (C622) is unexplained; the L4 port divergence
stands shown (C634: base equals native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies
worn rows (8, 10, 22, 14, 11, 9, 11)). No port
change landed in C635. The worn-vs-backpack split
survives as description only. The 0x20 branch stays
PARKED per C630; the Training cross-record stage
stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per
C628; the capacity branch stays PARKED per C627 and
is not mixed into this divergence; product-level
clock-gated template rows stay PARKED per C633.
G3 and G4 remain PARTIAL (G4 untouched by C635 and
by this cycle).

## Outcome

The sanctioned runtime reopen the C634 r2 and C635
r1 reviews named: a writer/vtable named by runtime
evidence. 2880 proves a live dword at [this+0x40]
holds the sub-object vtable pointer, and the C622
manager-entry capture already binds that live sheet
instance with the sheet open (4832 hits, container
fields +0x44/+0x48/+0x4c dumped per hit, count 30 at
L20 base slot1 - 2821). Reading that pointer at
runtime resolves in one observation what four
static censuses could not, regardless of which
setter form (immediate, register-flow, struct copy,
computed pointer) installed it. Enumerate nothing
further statically: resolve the vtable, decompile-
bind its named slots against the C621 container
positive control, then, only on a bound rule, fix
the implicated port consumer at the named level
points. N=4 is shortened from the workflow default
6 for that concrete shape and this gate's
resistance history (C619-C623, C634's seven starts,
C635's six): three working legs plus one
contingency retry. If the runtime read binds no
instance/vtable after its bounded attempts, or no
named slot appends, the fix start is surrendered,
C636 closes PARTIAL at its review and the gate parks
- reopening then only on a writer named by other
runtime evidence or a population writer-watch whose
positive control fires during load, never on another
static setter-form census. No formula fits against
unrefuted rivals, no invented records, no direct
seeding as acceptance, no gate widening, and the
separate measured group-relocation gate
(`_group_gated_worn_mods`) is not conflated with
effect application.

- **Runtime vtable read (first start, 2883).**
  First check the retained C622/C623 captures
  (`runs/re-2821`, `runs/re-2822`, `runs/re-2823`
  observer dumps) for the sheet-object dwords at
  this+0x00 and this+0x40 on a hit whose container
  fields cross-check (+0x48 count 30 at L20, 20 at
  L4/L19). If absent: extend the existing C622
  custom-point observer minimally to dump the
  this+0x00..0x4c window (at least the +0x00 and
  +0x40 dwords plus slots 0x0-0x14 of the resolved
  table) and run ONE native session in the
  disposable runtime: load base slot1 (L20), open
  the sheet, manager-entry point firing with the
  same-hit container fields as the positive control
  (count 30, base/mask pointers sane), retain the
  sheet frame, clean detach, verified reset.
  Normalise the vtable pointer to a module RVA
  (Server.dll base from the retained session
  modules); a raw session address never identifies
  an object or table across runs. Record verbatim:
  the +0x00 and +0x40 dwords, the resolved vtable
  RVA, and slot dwords 0x0/0x4/0x8/0xc/0x10/0x14 as
  RVAs. Runtime scope derives afresh from AGENTS.md
  and the live STATE mode at begin (standing
  authorization, disposable work runtime, focus and
  cleanup rules per AGENTS.md); the planned native
  sessions are this leg's one read plus at most the
  contingency retry - no inherited launch cap or
  offline-only limit is carried as policy. If the
  instance or table cannot be bound, record exactly
  where the chain breaks - that is the leg's result,
  and the fix leg is surrendered.
- **Appender bind decompile (second start, 2884).**
  Resolve the named slot targets (slot 0x10 first -
  the dispatch FUN_14007e20 calls with (this+0x40) -
  then 0x8/0xc/0x14 as 2880 named) in the srv_p3
  project as in 2873-2882, and decompile each against
  the C621 positive control: does it append
  stride-0x14 records to the sub-object base
  (+0x44 relative the sheet object), increment
  +0x48, set +0x4c bits, and where (if anywhere)
  does it compare a requirement word against a
  displayed stat or a level (operand writers and
  level source named)? Record per candidate:
  appends or not, comparison operands and writers,
  level source. Exclusions claim only their
  decompiled scope with the positive control named.
  If exactly one appender binds with its comparison,
  proceed to the fix leg; if none binds, the fix leg
  is surrendered and review is requested on the
  boundary with the exclusion table. Client.dll
  only on a named xref from a named candidate,
  reason recorded.
- **Defect fix / acceptance (third start, 2885;
  conditional).** Only on a bound rule from leg
  2884: hand-compute the rule's predictions at the
  retained points first. If it shows the port
  mispredicting any retained point over the same
  produced rows, fix the implicated site only - the
  sheet-effect gate in `hero_card.py`
  (`effect_source_mods` and, only if the bound rule
  implicates the worn path, `_gated_worn_mods`;
  `_group_gated_worn_mods` untouched unless the
  bound rule proves the checks identical) - pinned
  by a failing-then-passing consumer test asserting
  the native tuple at the L4 exclusion point
  (8, 8, 20, 13, 9, 7, 11), the L20 inclusion
  control, the base slot1 sheet unchanged, and the
  L19 point (8, 12, 20, 14, 9, 9, 11) where the bound
  rule speaks to it. Hand computation from the bound
  rule is the basis; port output is the cross-check.
  If the port already matches the bound rule
  everywhere, no product change lands and the
  acceptance pin is the result.
- **Contingency (fourth start, 2886; only if
  needed).** One material-change retry of leg 2883
  or 2884 (e.g. an L4-instance confirmation read -
  same vtable RVA with count 20 - or a delivery
  retry with a changed method after a recorded
  failure). If unused, it is surrendered and review
  is requested early on the boundary instead of
  inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh
   from AGENTS.md and the live STATE mode: leg 2883
   is the one planned native read (plus at most the
   contingency retry); legs 2884-2885 are static /
   port-side. No inherited launch cap or
   offline-only limit from any earlier cycle is
   carried as policy.
2. Runtime read (2883); decompile bind (2884);
   conditional fix/acceptance (2885); contingency
   (2886) only on a material failure above. If leg
   2883 binds no vtable or leg 2884 binds no
   appender, do not spend the fix start inventing a
   rule - request review on the boundary.
3. Early review on acceptance or on the proven
   boundary; in any case after the fourth start
   above 2882 (2886). At that review this cycle
   closes honestly in every outcome. Unused starts
   surrendered.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins),
`python tests/test_item_stats.py` (template rows
and words), plus `python tools/validate_evidence.py`
and workflow status for the leg evidence. The
runtime read is a native observation of one live
instance; it identifies the vtable/appender and
supports no parity claim by itself, and static
decompiles claim only their decompiled scope. No
native draw, turn or frame beyond the retained
sheet frame of leg 2883 is claimed. Limits carried
stand: relocation trigger-time stays a named
boundary (C617 stop rule - effect application is
not relocation timing); exemplar-based class model
(classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records
remain sheet-vacuous; the capacity branch stays
PARKED per C627 and is not this divergence;
product-level clock-gated template rows stay PARKED
per C633; the 0x20 branch stays PARKED per C630;
the Training cross-record stage stays unobservable
per C629; the tick tail stays parked after C631;
trigger_11 stays PARKED per C628. G3 remains PARTIAL
after this cycle in every outcome; G4 remains
PARTIAL untouched (connected progression and ending
open; this cycle does not touch calculator/combat
scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay
parked. Withdraw root and children before updates.
No authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2882** (RE-C635 closed PARTIAL at
six starts, four ceiling starts surrendered).
Review baseline **2882** (factual STATE high-water
covered by the C635 r2 review). N = **4**, shortened
from the workflow default 6 for the concrete shape
above (one runtime-read start, one decompile-bind
start, one conditional fix/acceptance start, one
contingency retry) and this gate's resistance
through C619-C623, C634 and C635. First possible
start **2883**; review due when the fourth start
above 2882 is consumed (2886) or earlier on
acceptance/boundary. Cycle hard maximum 10 unique
starts; at the C636 review the cycle closes honestly
in every outcome.

## Close rule

At the C636 review this cycle closes honestly:
COMPLETED only if the runtime read names the
sub-object vtable and the decompile legs bind the
population appender and its requirement/level
comparison (or exclude every named slot inside
decompiled scope with the positive control named
AND the bound comparison nevertheless identified),
and the port consumer reproduces the hand rule at
named level points (the L4 exclusion point and the
L20 inclusion control, base sheet unchanged), with
a product fix at the implicated site only if a
shown divergence over the same produced rows
required it. PARTIAL if the runtime read binds no
instance/vtable after its bounded attempts, if no
named slot appends, if the comparison operands stay
unbound, or if the only route forward is a native
discriminant beyond the planned read - level
dependence then stays a named boundary with the
exclusion table recorded, and the gate parks
(reopening only per the Outcome paragraph). No
further gate hunt beyond the runtime vtable read
and the decompiles it names, no invented records, no
formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within
scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain
evidence, clean up, update STATE/NEXT, finish and
commit locally.
