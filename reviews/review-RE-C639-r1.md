# Review RE-C639 r1 - six starts executed (2908-2913, all partial): the appender bind stands on the param_1 accesses, the level-independent group requirement and the whole `word + level // k` family are refuted for ref 76 / the backpack refs, the 15:50 row is level-invariant in the captured first records, and the C622 "30 at L20" premise is withdrawn as unsupported by any retained log (205109 PUMP records, count always 20) - so the surviving rule shape is a direct per-record level threshold whose source is still unbound, no port change landed, and the cycle stays open as r2 (`revise_approach`, N=4, the full remaining ceiling) to execute the decompile legs r1 never ran and bind that source statically

**Verdict: ACCEPT 2908-2913 as executed and recorded within their stated
scopes, with the qualifications below (2909's displayed-con approximation,
2911's first-record scope, 2908's incomplete characterization, and the
withdrawal of the 30->20 premise in 2912-2913). Decide `revise_approach`:
RE-C639 does NOT close; it stays open as r2 with N=4 (min(6, 10-6),
review baseline 2913 = the factual STATE high-water, cycle baseline 2907
preserved, starts 2908-2913 preserved verbatim, all partial, no port
change, no other outcomes). The r1 plan's downstream-bind, conditional
discriminator and fix legs were never executed - the six starts were
spent on the appender re-read and offline rival refutations - so closing
now would park untried planned legs as if refuted and rename the
identical outcome into a fresh cycle and a fresh ceiling. That rename
escape is refused: same outcome, revision in-cycle.
At the r2 review the cycle closes honestly in every outcome (hard
maximum 10 reached if all four starts are used). G3 stays PARTIAL;
G4 stays PARTIAL untouched (no calculator/combat scope in C639). No
user action required.**

## What is actually achieved (2908-2913)

- Iteration 2908 (partial, appender re-verified by retained-log re-read):
  `runs/re-2904-ghidra.log` lines 95/101/120/122/124 access the container
  through `param_1` - count `param_1+8`, byte table `param_1+0xc`, grow
  via `FUN_14058654(param_1, count+10)`, mask write, base `param_1+4` -
  and the five-dword stride-0x14 writes follow at lines 125-129. The
  2904 "never touches the container" conclusion stays WITHDRAWN; the
  appender bind (C638 r2 correction) stands. Qualification: the plan
  asked for a fresh srv_p3 decompile and full characterization; 2908
  re-read the retained log and recorded only the append lines. The
  same retained body also carries the uncharacterized provenance the
  r2 first leg must complete (reviewer re-read: `this+0x14` index with
  the `DAT_14088dc4+0x2564` pointer table, the `+0x2568` bitmap bit
  test and `+0x256c` bound at lines 71-85; source array at record
  `+0x110c`, count at `+0x14f4`; source `+0x14 & 2` gate returning
  before any append; and the skip branch at lines 90-99/130-135:
  append unless field+8 bit 0x20 is set AND field+0xc low16 != 0).
  `evidence/rl5-c639-appender-reverified-20261221.json`.
- Iteration 2909 (partial, group-requirement rival refuted for ref 76):
  the port's effective constitution (tuple index 1) is constant 12 on
  the retained L10/L15/L18/L19 saves while the native applies ref 76
  only from level 19, so a level-independent displayed-con requirement
  cannot produce the flip; the level itself must enter the rule.
  Qualification recorded in the evidence and carried into r2: displayed
  con was approximated by effective index 1, not the exact
  `_displayed_con(..., exclude_reference=76)` of `replay/hero_card.py`
  (lines 160-161), and the refuted shape is the level-independent
  requirement - the port's measured relocation gate
  (`_group_gated_worn_mods`, headers 11-14/3-4/5) stands for its
  measured scope and is not touched by this refutation (it does not
  even apply to header-15 ref 76). r2 recomputes the exact value.
  `evidence/rl5-c639-group-requirement-refuted-20261221.json`.
- Iteration 2910 (partial, `word + level // k` family refuted): the
  reviewer's independent arithmetic agrees with the recorded census -
  a flip at 19 needs `k | 19`, i.e. k=19 (19 is prime); a flip at 20
  needs k in {2,4,5,10,20}; the intersection for k>=2 is empty, so no
  single-k `level // k` term (the port's current `word + level // 4`
  shape at `hero_card.py` lines 185/262) can produce both the ref-76
  flip at 19 and the backpack flip at 20. Scope is the stated family
  (one shared k, k>=2); the surviving shape is a direct per-record
  level threshold, source unbound.
  `evidence/rl5-c639-level-division-family-refuted-20261221.json`.
- Iteration 2911 (partial, record identity): the 15:50 row
  (`15:50:68:0:4294967295`) is identical in the first PUMP record of
  every retained capture parsed (re-2821/2823/2826-2830/2886), so the
  level-dependent exclusion is not encoded in that row's saved fields;
  the threshold value is held elsewhere (id table, template field, or
  the comparison). Scope is the first record per log, not all hits;
  the reviewer's spot check of `runs/re-2886/observer/hits.jsonl`
  line 55 (count 20, r14 = the same 15:50 row) agrees.
  `evidence/rl5-c639-record-identity-20261221.json`.
- Iterations 2912-2913 (partial, self-correction and count audit): the
  retained logs show one sheet object per log with count 20 throughout
  at both L20 (re-2821) and L4 (re-2886), weakening the 2907 same-hit
  control (count 20 is not L4-unique); the full audit over every
  retained `runs/*/observer/hits.jsonl` (population named in the
  evidence: 205109 PUMP records) finds count ALWAYS 20 - no retained
  log shows 30. Consequence, accepted by this review: the C622
  "30 at L20 -> 20" composition premise is unverified and is REMOVED
  as a premise from r2. The 2907 core that matters survives the
  correction (ref 76's row is present at L4 in re-2886, reviewer
  spot-checked; its exclusion is downstream of population), but no
  population-composition claim may be built on the count-30 figure
  until a retained artifact shows it. Any present-vs-absent separation
  in r2 must be re-derived from retained rows with the population
  named. `evidence/rl5-c639-count-control-corrected-20261221.json`,
  `evidence/rl5-c639-count-audit-20261221.json`.

What is NOT achieved: the downstream comparison is still unbound where
it matters (the r1 leg-2 decompiles of `FUN_14007fb0`/`FUN_1400dec0`
with ctx operand writers, and any worn-path copier such as
`FUN_14050a38`, never ran); the per-record required-level source is
unidentified (no field/table reading 19 for ref 76, 20 for 297/381 and
<=5 for worn 6 has been named); the exact `_displayed_con` recomputation
owed by 2909's approximation is outstanding; and the conditional fix
leg correctly never ran. The L4 port divergence stands shown and
unbound (C634: base = native (8, 8, 20, 13, 9, 7, 11),
`effective_stats` applies worn rows (8, 10, 22, 14, 11, 9, 11));
`replay/hero_card.py` still carries both `word + level // 4` sites -
port unchanged. Fragmentation note: six starts narrowed the rule shape
honestly, but none executed the planned bind legs; r2 forbids further
offline rival families and spends its four starts on the named
decompiles, the source bind, and (only on a bound rule) the fix with
consumer acceptance. No optimization is claimed or needed from this
cycle: the demonstrated bottleneck was interval spent on narrowing
instead of the planned characterization, which the r2 legs remove
structurally (one coherent bind pass, no new harness or census).

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2913 and its sole NEXT, LOOP, GLOBAL_PLAN, the r1 TASK_PLAN
(whole incl. close rule), REPORTS 2908-2913, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C639 r1, review pending), the C638
r2 review, all six r1 evidence records, and the 2910 arithmetic by
hand. Reviewer spot checks: `runs/re-2904-ghidra.log` re-read in full
(function header, provenance lines 71-85, param_1 append block, skip
branch polarity); `runs/re-2886/observer/hits.jsonl` line 55 (count 20,
r14 15:50 row present); `hero_card.py` lines 160-185 and 229-268
(`_displayed_con` exclusion form, both `word + level // 4` sites at
185/262, group-gate scope) confirming no port change and the exact
recomputation r2 owes. Limits: the reviewer did not re-run Ghidra or
the 205109-record audit (a broad re-grep timed out and was not
retried; the audit is accepted for its named population and method,
spot-checked at two logs); no tests, game or builds run by the
reviewer; the parent runs checks after the owners finish.

## Labels

- Native/captured: ref 76's row present at L4 with count 20 (2907,
  reviewer spot-checked); native sheet points L1/L4/L10/L15/L18/L19/L20
  and the flip brackets (76 from 19, 297/381 from 20, worn 6 from
  [5,10]) stand for their recorded scopes (C619/C634).
- Static: FUN_14050dd0 appends stride-0x14 records through
  param_1 (= owner +0x40) - reviewer-confirmed from the retained
  decompile; its source-provenance/skip characterization above is a
  reviewer re-read, pending r2's fresh-decompile completion. The
  group-requirement and `level // k` refutations stand within their
  stated scopes (2910 arithmetic reviewer-checked; 2909 pending the
  exact displayed-con recomputation).
- Port (calculated): unchanged; the L4 divergence stands shown and
  unbound. The withdrawn 30->20 premise supports no claim. No parity
  anywhere in r1.

## G4 and the r2 lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C639 in both revisions: no calculator/combat scope, no combat consumer
and no Training behaviour is in this cycle, and nothing here should be
read as G4 progress or regression. The parked neighbours stand as
recorded (0x20 status-record branch C630 - the source-record 0x20 skip
inside FUN_14050dd0 is a different site and does not reopen it;
Training cross-record stage C629; tick tail C631; trigger_11 C628;
capacity branch C627, not mixed into this divergence; product-level
clock-gated template rows C633).

Successor lead (the r2 work, prepared in this dispatch; cycle baseline
2907 preserved, review baseline 2913, N=4 = min(6, 10-6), first start
2914, review due after 2917 or earlier on acceptance/boundary, cycle
closes at the r2 review in every outcome): bind the per-record level
source statically and complete the unexecuted decompile legs. (1) One
coherent static bind pass: fresh srv_p3 characterization of
FUN_14050dd0 (dispatch argument, DAT_14088dc4 tables, this+0x14 index,
source `+0x14 & 2` gate, +0x110c/+0x14f4 source list, 0x20 skip
polarity, count/mask semantics) plus fresh FUN_14007fb0/FUN_1400dec0
decompiles with ctx +0x2c/+0x30/+0x3c writers and FUN_14050a38 only if
the decompiles name it as the worn path - hand-computed at the retained
points BEFORE any fit, with the exact `_displayed_con` recomputation
closing 2909's approximation and present-vs-absent separation derived
from retained rows (no count-30 premise). (2) Bind the required-level
source: a named template field, id-table entry, or source-record field
that reads 19 for ref 76, 20 for 297/381 and <=5 for worn 6 with named
positive controls, reproducing every retained point over the same
produced rows. (3) CONDITIONAL: only on a bound rule, fix the implicated
`hero_card.py` site with failing-then-passing consumer acceptance at
L4 (8, 8, 20, 13, 9, 7, 11), L19 (8, 12, 20, 14, 9, 9, 11) and the L20
inclusion control, base slot1 unchanged; only if a material rival
survives the static legs, one bounded native discriminator under
standing authorization derived afresh at begin. (4) Contingency only.
No preparation-only starts, no new rival families, no formula fits
against unrefuted rivals.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block r2, which runs statically first under standing authorization.
