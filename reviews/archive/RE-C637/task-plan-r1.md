<!-- re-plan {"cycle_id":"RE-C637","revision":1,"status":"active","type":"product integration: the level-4 worn-effect divergence - C636 prepared everything for the live sheet-instance vtable read (built v0/v40 observer, prepared capture driver, refuted offline table candidate, pinned launcher CLI and picker recipe) but ran zero live sessions in eight starts, so C637 delivers the one missing tool - a staging orchestration joining launcher segments, save staging and the concurrent observer attach - and runs the live read through it in the same first start, then decompile-binds the named slots vs the C621 container and fixes the implicated consumer only on a bound rule","global_milestone":"G3","baseline_iteration":2890,"review_baseline":2890,"N":6,"latest_review":"reviews/review-RE-C636-r2.md"} -->
# RE-C637 r1/G3 - The level-4 worn-effect divergence: deliver the staging orchestration, run the live vtable read through it, then bind and fix only on a bound rule

[Review C636 r2](reviews/review-RE-C636-r2.md) · [Review C636 r1](reviews/review-RE-C636-r1.md) · [C636 closure](reviews/archive/RE-C636/closure.json) · [C636 r2 final plan](reviews/archive/RE-C636/task-plan-r2.md) · [C636 reports](reviews/archive/RE-C636/iteration-reports.md) · [Review C635 r2](reviews/review-RE-C635-r2.md) · [C635 closure](reviews/archive/RE-C635/closure.json) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C636 closed PARTIAL at eight starts (2883-2890, all
partial; two ceiling starts surrendered).** r1 proved the retained
C622 dumps lack [this]/[this+0x40] and left a built v0/v40 observer
(`runs/re-2885/ObservePump.exe`) plus a prepared capture driver
(`runs/re-2886/capture.py`, two substitutions from C622). r2 bound an
offline vtable candidate 0x14092ed8 whose slot 0x10 is FUN_140358d4
(2887), then REFUTED it: FUN_140358d4 takes four arguments against
FUN_14007e20's one-argument (this+0x40) dispatch, and its only 0x44
access is a stack local (2888). r2 pinned the launcher CLI
(`tools/_native_menu_input.py --steps`, `--interactive-seconds`;
2889) and the picker recipe (2890): menu (760,240) Играть ->
(175,720) Загрузить, picker page II rows pitch 88 at
y=142/230/318/406/494/582 (rows 5-6 unclickable), load (618,693),
variant saves staged into `runtime/disposable/work/game/Saves` AFTER
GAME_WINDOW_READY (a launch reset wipes them; stale extras deleted
between loads), sheet on a held I, close via WM_CLOSE. The v0/v40
VALUES were never captured: zero live sessions ran in eight starts,
no slot target was named, no decompile-bind ran, and the conditional
fix leg correctly never ran. The gate and the 30->20 population drop
remain unbound; the L4 port divergence stands shown (C634: base
equals native (8, 8, 20, 13, 9, 7, 11), `effective_stats` applies
worn rows (8, 10, 22, 14, 11, 9, 11)). The 0x20 branch stays PARKED
per C630; the Training cross-record stage stays unobservable per
C629; the tick tail stays parked after C631; trigger_11 stays PARKED
per C628; the capacity branch stays PARKED per C627 and is not mixed
into this divergence; product-level clock-gated template rows stay
PARKED per C633. G3 and G4 remain PARTIAL (G4 untouched by C636 and
by this cycle: no calculator/combat scope).

## Outcome

Deliver the staging orchestration C636 named as its remaining gap
and run the one finite runtime measurement C635 r2 scoped: read
[this] and [this+0x40] from the live sheet instance the C622
manager-entry capture already binds, with the same-hit container
fields (count 30 at L20) as the firing positive control. Normalise
both pointers to module RVAs, decompile-bind the named slot targets
against the C621 container positive control, then, only on a bound
rule, fix the implicated port consumer at the named level points.
N=6 is the workflow default for a new ordinary interval. The
orchestration and the live read are ONE leg in ONE start: writing
the script, staging the save between launcher clicks, attaching the
observer concurrently and fixing local harness/delivery problems are
inside the first start, never separate scoping/preparation starts.
If the live read (including its one materially changed retry) binds
no instance/vtable, or no named slot appends, the fix is surrendered,
review is requested early on the proven boundary, and the gate parks
- reopening only on a writer named by other runtime evidence or a
population writer-watch (a C622-observer extension) whose positive
control fires during population, never on another static
setter-form census or preparation/scoping-only cycle. No formula
fits against unrefuted rivals, no invented records, no direct
seeding as acceptance, no gate widening, and the separate measured
group-relocation gate (`_group_gated_worn_mods`) is not conflated
with effect application. The refuted 0x14092ed8 table is not
re-bound unless a live v40 RVA equals it, in which case its slots
are decompiled fresh inside their decompiled scope.

- **Orchestration + live vtable read (first start, 2891).**
  Write the orchestration script (new file; path recorded in the
  evidence - `runs/re-2891/` for the first working version, promoted
  only if a second start reuses it unchanged) joining:
  `tools/_native_menu_input.py --steps` segments with sleeps between
  them; staging the base slot1 (L20) save into
  `runtime/disposable/work/game/Saves` after GAME_WINDOW_READY and
  deleting stale extra slot files; the picker clicks from the 2890
  recipe, each verified against a live picker frame before the load
  click relies on it (the reviewer's session could not resolve the
  picker-navigation skill, so the coordinates are re-verified in-run,
  not trusted blind); the held-I sheet open; and a concurrent attach
  of `runs/re-2886/capture.py <pid> <seconds>` driving
  `runs/re-2885/ObservePump.exe` (entry 14007fb0). Run ONE bounded
  session in the disposable work runtime under standing
  authorization (AGENTS.md, live STATE mode at begin; focus,
  owned-process and cleanup rules per AGENTS.md; no inherited launch
  cap or offline-only limit carried as policy). Retain the hits and
  the sheet frame; clean detach, close only owned game/DXWnd
  processes (WM_CLOSE), verified reset. Acceptance for the read: a
  hit whose same-hit container fields cross-check (count 30 at L20,
  +0x44 base and +0x4c mask sane) also carries v0/v40. Record
  verbatim: the raw v0/v40 dwords, the session module bases, both
  pointers normalised to RVAs (a raw session address never
  identifies an object or table across runs), and slot dwords
  0x0/0x4/0x8/0xc/0x10/0x14 of the sub-object table as RVAs (read
  in-session if supported, else record the resolved table RVA for
  the bind leg). If the instance or table cannot be bound, record
  exactly where the chain breaks (script, staging, picker frame,
  attach, sheet-open, control mismatch) - that break point is the
  leg's result and selects the materially changed retry below.
- **Contingency live retry (second start, 2892; only if 2891 bound
  no vtable).** ONE retry with a materially changed method chosen
  from the recorded break point (e.g. two-phase launcher segments
  with the save staged between two `--interactive-seconds` windows,
  or attach-before-load timing), reusing or revising the
  orchestration inside the start. If 2891 bound the table, this
  start is the decompile-bind leg instead and the legs below shift
  up one. A second unbound live attempt ends live work: no third
  attempt, the fix leg is surrendered and review is requested early
  on the boundary.
- **Appender bind decompile (2892 on the success path; 2893 if the
  retry was spent).** Resolve the named slot targets in srv_p3 as
  in 2873-2882 (slot 0x10 first - the dispatch FUN_14007e20 calls
  with (this+0x40) - then 0x8/0xc/0x14) and decompile each against
  the C621 positive control: does it append stride-0x14 records to
  the sub-object base (+0x44 relative the sheet object), increment
  +0x48, set +0x4c bits, and where (if anywhere) does it compare a
  requirement word against a displayed stat or a level (operand
  writers and level source named)? Record per candidate: appends
  or not, comparison operands and writers, level source.
  Exclusions claim only their decompiled scope with the positive
  control named. Client.dll only on a named xref from a named
  candidate, reason recorded. If no named slot appends, record
  that as the leg's result; do not spend the fix start inventing a
  rule - the population writer-watch named in the Outcome is the
  reopening condition, not a leg of this cycle unless the bind
  names the writer.
- **Defect fix / acceptance (next start after the bind; conditional).**
  Only on a bound rule: hand-compute the rule's predictions at the
  retained points first. If it shows the port mispredicting any
  retained point over the same produced rows, fix the implicated
  site only - the sheet-effect gate in `hero_card.py`
  (`effect_source_mods` and, only if the bound rule implicates the
  worn path, `_gated_worn_mods`; `_group_gated_worn_mods` untouched
  unless the bound rule proves the checks identical) - pinned by a
  failing-then-passing consumer test asserting the native tuple at
  the L4 exclusion point (8, 8, 20, 13, 9, 7, 11), the L20 inclusion
  control, the base slot1 sheet unchanged, and the L19 point
  (8, 12, 20, 14, 9, 9, 11) where the bound rule speaks to it. Hand
  computation from the bound rule is the basis; port output is the
  cross-check. If the port already matches the bound rule
  everywhere, no product change lands and the acceptance pin is the
  result. A missing assertion, another window size or a quiet
  comparison is completed in this same acceptance pass, not
  deferred to a new start.
- **Contingency (remaining starts).** One material-change
  confirmation/retry only if needed (e.g. an L4-instance
  confirmation read - same vtable RVA with count 20 - or a
  changed-method retry of a recorded failed leg). If unused, the
  starts are surrendered and review is requested early on
  acceptance or on the proven boundary instead of inventing work.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and workflow status.
   Runtime scope derives afresh from AGENTS.md and the live STATE
   mode: 2891 is the one planned native read (plus at most the
   sequenced retry and one confirmation read); the bind and fix
   legs are static / port-side. No inherited launch cap or
   offline-only limit from any earlier cycle is carried as policy.
2. Orchestration + live read (2891); retry-or-bind (2892);
   bind-or-fix (2893); conditional fix/acceptance (2894); the
   remaining starts are contingency only, surrendered if unused.
   No preparation-only or scoping-only starts: script and harness
   fixes live inside the start that uses them.
3. Early review on acceptance or on the proven boundary (live leg
   bound nothing after its retry, or no named slot appends, or the
   bound rule needs no port change and the acceptance pin lands);
   in any case after the sixth start above 2890 (2896). Unused
   starts surrendered.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py`
(the crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the leg evidence. The runtime read is a
native observation of one live instance; it identifies the
vtable/appender and the orchestration is a project-local harness
script, and neither supports a parity claim by itself; static
decompiles claim only their decompiled scope. No native draw, turn
or frame beyond the retained sheet frame of the live leg is claimed.
Limits carried stand: relocation trigger-time stays a named boundary
(C617 stop rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records remain
sheet-vacuous; the capacity branch stays PARKED per C627 and is not
this divergence; product-level clock-gated template rows stay PARKED
per C633; the 0x20 branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of a bound rule
landed with consumer acceptance; G4 remains PARTIAL untouched
(connected progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2890** (RE-C636 closed PARTIAL at eight starts,
two ceiling starts surrendered). Review baseline **2890** (factual
STATE high-water covered by the C636 r2 review; starts 2883-2890
archived verbatim in the C636 closure, all partial). N = **6**, the
workflow default for a new ordinary interval (no shortening: the
shape is orchestration+live read, one sequenced retry, bind,
conditional fix/acceptance, contingency). First possible start
**2891**; review due when the sixth start above 2890 is consumed
(2896) or earlier on acceptance/boundary. Cycle hard maximum 10
unique starts.

## Close rule

At the C637 review the cycle closes honestly: COMPLETED only if
the live read names the sub-object vtable RVA, the decompile legs
bind the population appender and its requirement/level comparison
(or exclude every named slot inside decompiled scope with the
positive control named AND the bound comparison nevertheless
identified), and the port consumer reproduces the hand rule at
named level points (the L4 exclusion point and the L20 inclusion
control, base sheet unchanged), with a product fix at the implicated
site only if a shown divergence over the same produced rows
required it. PARTIAL if the live read binds no instance/vtable
after its bounded attempts including the retry, if no named slot
appends, if the comparison operands stay unbound, or if the only
route forward is a population writer-watch or other runtime
evidence beyond this cycle's legs - level dependence then stays a
named boundary with the exclusion table recorded, and the gate
parks (reopening only per the Outcome paragraph). No further gate
hunt beyond the orchestration, the live read and the decompiles it
names, no invented records, no formula fits, capacity branch not
mixed in.

Count failed and interrupted starts against the hard maximum.
Repair local problems and pivot within scope. Stop immediately for
safety, STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
