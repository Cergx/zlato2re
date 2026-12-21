<!-- re-plan {"cycle_id":"RE-C636","revision":2,"status":"active","type":"product integration: the level-4 worn-effect divergence - r1 proved the retained C622 dumps lack [this]/[this+0x40] and left a built v0/v40 observer plus prepared capture driver with zero live attempts, so r2 runs the live sheet-instance vtable read itself (same-hit count-30 positive control, pointers normalised to RVA), decompile-binds the named slots vs the C621 container, then fixes the implicated sheet-effect consumer only on a bound rule; the cycle closes at the r2 review in every outcome","global_milestone":"G3","baseline_iteration":2882,"review_baseline":2886,"N":4,"latest_review":"reviews/review-RE-C636-r1.md"} -->
# RE-C636 r2/G3 - The level-4 worn-effect divergence: run the live vtable read, then the consumer fix only on a bound rule

[Review C636 r1](reviews/review-RE-C636-r1.md) · [C636 r1 final plan](reviews/archive/RE-C636/task-plan-r1.md) · [C636 pre-revision reports](reviews/archive/RE-C636/iteration-reports-before-revision.md) · [C636 r1-to-r2 disposition](reviews/archive/RE-C636/revision-r1-to-r2.json) · [Review C635 r2](reviews/review-RE-C635-r2.md) · [C635 closure](reviews/archive/RE-C635/closure.json) · [Item stats](replay/item_stats.py) · [Hero card](replay/hero_card.py) · [Effect rows](replay/effect_rows.py) · [Hero card tests](tests/test_hero_card.py)

**RE-C636 r1 executed four starts (2883-2886, all
partial) and made no port change.** The retained
C622 hit log (`runs/re-2821/observer/hits.jsonl`,
4832 PUMP records) carries ecx, +0x2c/+0x30/+0x3c,
count, array, mask and r0-r19 but NOT [this] or
[this+0x40], so the sub-object vtable (proven a
sub-object at this+0x40 with its own vtable,
C635 r2/2880) cannot be read from retained data
(2883). r1 then prepared the plan's named fallback
without running it: the C622 observer extended by
one edit emitting v0=[obj] and v40=[obj+0x40]
(`runs/re-2884/ObservePump.cs`, line 355; 2884),
built cleanly as x86 csc to
`runs/re-2885/ObservePump.exe` 51.5K (2885), and the
capture driver prepared with exactly two
substitutions - exe and output dir - at
`runs/re-2886/capture.py`, points file and
`<pid> <seconds>` CLI unchanged (2886). The v0/v40
VALUES were never captured: zero live sessions
ran, no slot target was named, no decompile-bind
ran, and the conditional fix leg correctly never
ran. The gate and the 30->20 population drop remain
unbound; the L4 port divergence stands shown
(C634: base equals native (8, 8, 20, 13, 9, 7, 11),
`effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11)). The r1 review keeps
the cycle open as r2 for exactly the unattempted
live read: preparation is not a failed measurement,
the C622 delivery route at this point is proven in
kind, and standing authorization covers the bounded
disposable session. The 0x20 branch stays PARKED
per C630; the Training cross-record stage stays
unobservable per C629; the tick tail stays parked
after C631; trigger_11 stays PARKED per C628; the
capacity branch stays PARKED per C627 and is not
mixed into this divergence; product-level
clock-gated template rows stay PARKED per C633.
G3 and G4 remain PARTIAL (G4 untouched by C636 in
both revisions).

## Outcome

Run the one finite runtime measurement C635 r2
scoped and r1 prepared: read [this] and
[this+0x40] from the live sheet instance the C622
manager-entry capture already binds, with the
same-hit container fields (count 30 at L20) as the
firing positive control. Normalise both pointers
to module RVAs, decompile-bind the named slot
targets against the C621 container positive
control, then, only on a bound rule, fix the
implicated port consumer at the named level
points. N=4 is shortened from the workflow default
min(6, 10-4)=6 for that concrete shape and this
gate's resistance history (C619-C623, C634's seven
starts, C635's six, C636 r1's four preparation
starts): live session, decompile-bind, conditional
fix/acceptance, one contingency. Preparation does
not get its own starts in r2: re-reading the C622
launch recipe and fixing local harness/delivery
problems are inside the live start. If the live
read binds no instance/vtable after its bounded
attempts including the contingency, or no named
slot appends, the fix is surrendered, C636 closes
PARTIAL at the r2 review and the gate parks -
reopening only on a writer named by other runtime
evidence or a population writer-watch whose
positive control fires during population, never on
another static setter-form census or
preparation-only cycle. No formula fits against
unrefuted rivals, no invented records, no direct
seeding as acceptance, no gate widening, and the
separate measured group-relocation gate
(`_group_gated_worn_mods`) is not conflated with
effect application.

- **Live vtable read (first start, 2887).**
  Re-read the C622 launch recipe first, within this
  start (`evidence/rl5-c622-first-runtime-capture-20261221.json`,
  `runs/re-2821/capture.py` / points). Run ONE
  bounded session in the disposable work runtime
  under standing authorization (AGENTS.md, live
  STATE mode at begin; focus, owned-process and
  cleanup rules per AGENTS.md; no inherited launch
  cap or offline-only limit carried as policy):
  launch, load base slot1 (L20), open the sheet,
  attach `runs/re-2886/capture.py <pid> <seconds>`
  driving `runs/re-2885/ObservePump.exe` (entry
  14007fb0). Retain the hits and the sheet frame;
  clean detach, close only owned game/DXWnd
  processes, verified reset. Acceptance for the
  read: a hit whose same-hit container fields
  cross-check (count 30 at L20, +0x44 base and
  +0x4c mask sane) also carries v0/v40. Record
  verbatim: the raw v0/v40 dwords, the session
  module bases, both pointers normalised to RVAs
  (Server.dll base from the retained session
  modules; a raw session address never identifies
  an object or table across runs), and slot dwords
  0x0/0x4/0x8/0xc/0x10/0x14 of the sub-object table
  as RVAs (read in-session if supported, else
  record the resolved table RVA for the bind leg).
  If the instance or table cannot be bound, record
  exactly where the chain breaks (delivery, attach,
  sheet-open, control mismatch) - that is the leg's
  result and triggers the contingency sequencing
  below, not a fix invention.
- **Appender bind decompile (second start, 2888;
  shifts on contingency).** If 2887 names the
  table: resolve the named slot targets in srv_p3
  as in 2873-2882 (slot 0x10 first - the dispatch
  FUN_14007e20 calls with (this+0x40) - then
  0x8/0xc/0x14 as 2880 named) and decompile each
  against the C621 positive control: does it append
  stride-0x14 records to the sub-object base
  (+0x44 relative the sheet object), increment
  +0x48, set +0x4c bits, and where (if anywhere)
  does it compare a requirement word against a
  displayed stat or a level (operand writers and
  level source named)? Record per candidate:
  appends or not, comparison operands and writers,
  level source. Exclusions claim only their
  decompiled scope with the positive control named.
  Client.dll only on a named xref from a named
  candidate, reason recorded. If 2887 bound no
  vtable, this start is instead the ONE contingency
  live retry with a materially changed method
  (changed after the recorded break point), and the
  legs shift: bind at 2889, fix/acceptance at 2890.
- **Defect fix / acceptance (third start, 2889 on
  the success path; 2890 if legs shifted;
  conditional).** Only on a bound rule: hand-compute
  the rule's predictions at the retained points
  first. If it shows the port mispredicting any
  retained point over the same produced rows, fix
  the implicated site only - the sheet-effect gate
  in `hero_card.py` (`effect_source_mods` and, only
  if the bound rule implicates the worn path,
  `_gated_worn_mods`; `_group_gated_worn_mods`
  untouched unless the bound rule proves the checks
  identical) - pinned by a failing-then-passing
  consumer test asserting the native tuple at the
  L4 exclusion point (8, 8, 20, 13, 9, 7, 11), the
  L20 inclusion control, the base slot1 sheet
  unchanged, and the L19 point (8, 12, 20, 14, 9, 9,
  11) where the bound rule speaks to it. Hand
  computation from the bound rule is the basis;
  port output is the cross-check. If the port
  already matches the bound rule everywhere, no
  product change lands and the acceptance pin is
  the result. A missing assertion, another window
  size or a quiet comparison is completed in this
  same acceptance pass, not deferred to a new start.
- **Contingency (fourth start, 2890 on the success
  path; consumed as the retry at 2888 otherwise).**
  On the success path: one material-change
  confirmation/retry only if needed (e.g. an
  L4-instance confirmation read - same vtable RVA
  with count 20 - or a changed-method retry of a
  recorded failed leg). If unused, it is surrendered
  and review is requested early on acceptance
  instead of inventing work. On the shifted path
  there is no second retry: a second unbound live
  attempt closes the cycle PARTIAL at the r2 review.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Runtime scope derives afresh
   from AGENTS.md and the live STATE mode: 2887 is
   the one planned native read (plus at most the
   contingency retry under the sequencing above);
   the bind and fix legs are static / port-side.
   No inherited launch cap or offline-only limit
   from any earlier cycle is carried as policy.
2. Live read (2887); decompile bind (2888);
   conditional fix/acceptance (2889); contingency
   (2890) only as sequenced above. If the live read
   (incl. contingency) binds no vtable or the bind
   binds no appender, do not spend the fix start
   inventing a rule - request review on the boundary.
3. Early review on acceptance or on the proven
   boundary; in any case after the fourth start
   above 2886 (2890). At that review this cycle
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
sheet frame of the live leg is claimed. Limits
carried stand: relocation trigger-time stays a
named boundary (C617 stop rule - effect application
is not relocation timing); exemplar-based class
model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records
remain sheet-vacuous; the capacity branch stays
PARKED per C627 and is not this divergence;
product-level clock-gated template rows stay PARKED
per C633; the 0x20 branch stays PARKED per C630;
the Training cross-record stage stays unobservable
per C629; the tick tail stays parked after C631;
trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of
the close rule's COMPLETED; G4 remains PARTIAL
untouched (connected progression and ending open;
this cycle does not touch calculator/combat scope);
G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay
parked. Withdraw root and children before updates.
No authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2882** (RE-C635 closed PARTIAL at
six starts, four ceiling starts surrendered).
Review baseline **2886** (factual STATE high-water
covered by the C636 r1 review; starts 2883-2886
preserved verbatim, all partial). N = **4**,
shortened from the workflow default min(6, 10-4)=6
for the concrete shape above (one live-session
start, one decompile-bind start, one conditional
fix/acceptance start, one sequenced contingency)
and this gate's resistance through C619-C623,
C634, C635 and C636 r1. First possible start
**2887**; review due when the fourth start above
2886 is consumed (2890) or earlier on
acceptance/boundary. Cycle hard maximum 10 unique
starts (at most 8 used); at the C636 r2 review the
cycle closes honestly in every outcome.

## Close rule

At the C636 r2 review this cycle closes honestly:
COMPLETED only if the live read names the
sub-object vtable RVA and the decompile legs bind
the population appender and its requirement/level
comparison (or exclude every named slot inside
decompiled scope with the positive control named
AND the bound comparison nevertheless identified),
and the port consumer reproduces the hand rule at
named level points (the L4 exclusion point and the
L20 inclusion control, base sheet unchanged), with
a product fix at the implicated site only if a
shown divergence over the same produced rows
required it. PARTIAL if the live read binds no
instance/vtable after its bounded attempts, if no
named slot appends, if the comparison operands stay
unbound, or if the only route forward is a native
discriminant beyond the planned read - level
dependence then stays a named boundary with the
exclusion table recorded, and the gate parks
(reopening only per the Outcome paragraph). No
further gate hunt beyond the runtime vtable read
and the decompiles it names, no invented records,
no formula fits, capacity branch not mixed in.

Count failed and interrupted starts against the hard
maximum. Repair local problems and pivot within
scope. Stop immediately for safety, STOP or a pause.

Record `begin` before substantive work; retain
evidence, clean up, update STATE/NEXT, finish and
commit locally.
