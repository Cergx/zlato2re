# Review RE-C635 r1 - three starts executed (2877-2879, all partial): the 51x35 caller-writer intersection is EMPTY, and the container is proven to belong to the caller-class object (thiscall prologue), so the population site is that class's init/load path - revise_approach to RE-C635 r2 in-cycle (3 of 10 cycle starts consumed, starts preserved)

**Verdict: ACCEPT 2877-2879 as executed and recorded
within their stated scopes, with the 2877 correction
accepted. Decide revise_approach: RE-C634's successor
RE-C635 does NOT close at this review. It stays open as
r2 with N=3 (shortened from the workflow default
min(6, 10-3)=6 for the concrete remaining shape: one
owner-class init/load enumeration start, one
decompile-bind start on whatever it names, one
conditional defect-fix/acceptance start), review
baseline 2879 (the factual STATE high-water), cycle
baseline 2876 preserved, starts 2877-2879 preserved
verbatim, no reporter and no cycle close. Early review
on acceptance or on a proven boundary; at the r2 review
RE-C635 closes honestly in every outcome (6 of 10
starts if every r2 leg runs, four ceiling starts
surrendered with the cycle). G3 stays PARTIAL; G4 stays
PARTIAL unchanged - this cycle never touched
calculator/combat scope. No user action required.**

This is the end-of-interval review the r1 plan
pre-registers ("review due when the third start above
2876 is consumed (2879)"; "the cycle closes at this
review in every outcome unless you extend it for
specific unchecked edges"). The exception the plan
itself allows is exercised once, for the reasons under
"Cycle disposition": the r1 legs produced a positive
structural result the plan did not anticipate (the
container belongs to a named owner-class object), and
that class's init/load path is a specific, finite,
unchecked edge - not another displacement census. The
r1 outcome is neither achieved (no appender bound, no
fix) nor replaced (same L4 divergence, same consumer
site), so closing here would only rename the same
outcome into a successor with reset accounting, which
the workflow forbids.

## What is actually achieved (r1 interval, three starts)

- Iteration 2877 (partial, offline): the intersection
  of the modifier manager FUN_14007fb0's callers with
  the 35 triple-field container writers is EMPTY.
  Correction recorded in place: the 2876 "51 callers"
  are 51 call SITES in 42 distinct caller FUNCTIONS.
  No caller of the manager writes its container, so
  the population site does not belong to the manager's
  caller set as writers - it belongs to the object
  that supplies the container.
  `evidence/rl5-c635-caller-writer-intersection-20261221.json`.
- Iteration 2878 (partial, static, bounded): the 42
  caller functions are one dense family of small
  methods (0x14009598-0x1400d6e0). The sampled caller
  FUN_14009598 (body [14009598, 1400967c]) invokes
  FUN_14007e20(this, param_1) when its index changes,
  then calls the manager with only (float expression,
  0x19) visible; the container pointer arrives as a
  hidden this/stack value (`in_stack_00002c78`) whose
  provenance the decompilation does not establish.
  FUN_14007e20 was decompiled first by mistake - it
  is not a manager caller - and that retained
  decompile (`runs/re-2878-ghidra-7e20.log`) shows an
  init-shaped same-this method: copy 0x47 dwords from
  a vtable-call result to this+0x50, then dispatch
  vtable+0xc (no argument shown) and vtable+0x10
  with (this+0x40).
  `evidence/rl5-c635-container-owner-leg-20261221.json`.
- Iteration 2879 (partial, static): FUN_14007fb0's
  prologue (capstone via pe_map) is a thiscall -
  `push ecx`; stack probe 0x2c8c; `mov ecx,[esp+0x2c8c]`
  restores this. The decompiler's `in_stack_00002c78`
  sits at frame offset 0x2c78, below the saved slot at
  0x2c8c, so it is a frame LOCAL derived from this, not
  an extra stack argument: the container belongs to
  the caller-class object.
  `evidence/rl5-c635-container-provenance-20261221.json`.

Rival accounting after r1: the manager-caller-as-writer
route is EXCLUDED (empty intersection over the caller
set, 2877); the stack-argument reading of the container
pointer is SUPERSEDED by the thiscall provenance (2879)
- the container's owner is the caller-class object
itself. Appender, comparison operands and level source
remain unbound; the 30->20 population drop (C622) is
unexplained. Three starts, three partials, no port
change, no native session - the r1 plan's legs executed
as written, and the intersection leg's empty result is
the leg's result, not a reason to census further.

## Independent check performed

Workflow status (RE-C635 r1, review pending on the
three-start interval, reporting null), REPORTS
2877-2879 (three starts, three partial reports,
accounting consistent), the r1 plan, STATE through
Iteration 2879, GLOBAL_PLAN, USER_ACTIONS, LOOP head,
the C634 r2 review, and all three r1 evidence records
re-read against their disclosed scopes (2877 counts
51 sites / 42 functions / 35 writers / intersection 0;
2878 family range and sampled-caller body; 2879
prologue bytes and frame-offset reading). Static reads
by the reviewer: `replay/hero_card.py` - the two
`word + level // 4` sites are `_gated_worn_mods`
(line 164, site line 185) and `effect_source_mods`
(line 229, site line 262), while `_group_gated_worn_mods`
(line 268) is the separate measured group-relocation
gate this divergence must not conflate with effect
application - unchanged from C634. Retained raw logs
re-read: `runs/re-2876-callers.log` (the 42 caller
functions in the dense 0x14009598-0x1400d6e0 cluster)
and `runs/re-2878-ghidra-7e20.log` (FUN_14007e20's
init-shaped body and its two vtable dispatches - the
specific unchecked edge r2 scopes; this reviewer names
it as a lead to test, not as a bound appender). No
tests, game or builds run by the reviewer; the parent
runs checks after the owners finish.

## Corrections and fragmentation assessment

- One executed claim is corrected in place and the
  correction is accepted: 2876's "51 callers" are 51
  call sites in 42 caller functions (2877). 2878's
  disclosed mistaken decompile of FUN_14007e20 stands
  in place; its retained log is evidence, its
  "not a caller" note is correct. No other claim is
  corrected.
- Fragmentation is the binding constraint, stated
  plainly: this gate resisted the C619/C620 field
  hunts, the C621/C622 appender and operand routes,
  C623's timing route, C634's seven starts and now
  C635 r1's three. Those eliminations are real - the
  manager site, the level-scaled word, the single
  threshold, the clock reading and the caller-as-writer
  route are excluded with named evidence, and the
  container owner is now proven. But a further
  elimination census would not be progress. This review
  therefore extends the cycle once, in-cycle, only for
  the one positive lead the r1 legs themselves produced
  (owner-class init/load, starting from FUN_14007e20's
  vtable dispatches), with N=3, and binds the r2 review
  to close the cycle in every outcome. If r2 binds
  nothing, the gate parks under the reopening condition
  below and the project moves on; it does not get
  another cycle, another census or another rename.

## What is NOT established (labels)

- Product level (port, calculated): at L4 the port
  applies worn rows the native sheet excludes
  (effective (8, 10, 22, 14, 11, 9, 11) vs native/base
  (8, 8, 20, 13, 9, 7, 11), shown in C634); at L20 the
  port matches the retained native points (2800). No
  port change landed in r1.
- Native level (captured/admitted sheets): the seven
  retained level points stand; the thresholds (6 from
  [5,10], 76 from 19, 297/381 from 20) are reproduced
  in the runtime record-list population (C622), not
  only on the sheets.
- Static level: the appender/population step and every
  operand writer for the sheet-effect comparison remain
  unbound. Proven statically: the manager only reads
  its container (C634), no manager caller is a
  triple-field writer (2877), and the container belongs
  to the caller-class object (2879). FUN_14007e20's
  dispatches are an untested lead, not an identification.
- PORT_ONLY: every comparison in this cycle is offline
  PORT_ONLY sharing the retained native sheet points;
  no native session ran in r1.

## Boundary and reopening condition

The boundary this cycle establishes: the sheet-effect
gate acts at record-list POPULATION by the container's
owner (not by the manager's callers as writers, not in
the manager aggregation, not by clock operands, not by
the port's level-scaled word). Reopening the gate
beyond r2 requires a genuinely new lead: an appender
bound by decompile against the C621 container, or a
runtime writer-watch bound with the sheet open (the
C622/C623 watches bound the field but caught no write;
a rebind must show its positive control firing). A
further displacement census without an anchor does not
reopen it.

## Successor RE-C635 r2/G3 (baseline 2876 preserved, review baseline 2879, N=3)

Run the one lead r1 produced: the container-owner
class's init/load path. First start (2880) enumerates
that path finitely and verbatim - resolve the caller
family's class vtable, the targets of FUN_14007e20's
dispatches (vtable+0xc, and vtable+0x10 with this+0x40),
and any same-class init/load-shaped methods named by
those bindings (constructor/load vtable entries, methods
the sampled callers invoke on the same this before the
manager); record the named list before decompiling any
of it. Second start (2881) decompiles each named
candidate against the C621 positive control (stride-0x14
append to +0x44, +0x48 increment, +0x4c bits set,
requirement-word vs level/displayed-stat comparison
operands and their writers) - bind or exclude in
decompiled scope only. Third start (2882, conditional):
only on a bound rule, hand-compute its predictions at
the retained points and fix the implicated
`hero_card.py` site only (`effect_source_mods`, and
`_gated_worn_mods` only if the rule implicates the worn
path; `_group_gated_worn_mods` untouched unless identity
of the checks is proven), pinned by a consumer test at
the L4 exclusion point (8, 8, 20, 13, 9, 7, 11), the L20
inclusion control and the unchanged base sheet, with
the L19 point (8, 12, 20, 14, 9, 9, 11) where the rule
speaks to it. N=3 is shortened from the workflow
default min(6, 7)=6 for this concrete three-leg shape
and the gate's resistance history. If the enumeration
names no candidate or the decompiles bind nothing, the
fix start is surrendered, review is requested on the
boundary, and at the r2 review the cycle closes PARTIAL
and the gate parks under the reopening condition above.
No native session is authorized by r2's own legs (the
question is statically identifiable or it is parked);
runtime scope otherwise derives afresh from AGENTS.md
and the live STATE mode at begin, with no inherited
launch cap or offline-only limit carried as policy.
Module scope is srv_p3 as in 2873-2879; Client.dll only
on a named xref from a named candidate, reason recorded.

## Close rule

At the r2 review RE-C635 closes honestly in every
outcome. COMPLETED only if the init/load legs bind the
population appender and its requirement/level comparison
(or exclude every named candidate inside decompiled
scope with the positive control named AND the bound
comparison nevertheless identified), and the port
consumer reproduces the hand rule at the named level
points above, with a product fix only on a shown
divergence over the same produced rows. PARTIAL if the
enumeration names no candidate, if no named candidate
appends, or if the comparison operands stay unbound -
level dependence then stays a named boundary with the
exclusion table recorded, and the gate parks. No
further gate hunt beyond the owner-class init/load path
and the decompiles it names, no invented records, no
formula fits, capacity branch not mixed in.

## Verification and limits

`python tests/test_hero_card.py` (sheet points,
worn/backpack application, template join),
`python tests/test_save_corpus.py` (crafted-fixture
sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus
`python tools/validate_evidence.py` and workflow status
for the legs above. All r2 legs are deterministic
static PORT_ONLY sharing the retained native sheet
points; no native session is claimed or authorized by
the plan. Limits carried stand: relocation trigger-time
stays a named boundary (C617 stop rule - effect
application is not relocation timing); exemplar-based
class model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records remain
sheet-vacuous; capacity branch PARKED per C627;
product-level clock-gated template rows PARKED per
C633; 0x20 branch PARKED per C630; Training cross-record
stage unobservable per C629; tick tail parked after
C631; trigger_11 PARKED per C628. G3 remains PARTIAL
after this cycle in every outcome; G4 remains PARTIAL
unchanged; G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay
parked. Withdraw root and children before updates. No
authoritative or legacy writes, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.
