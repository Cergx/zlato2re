# Review RE-C638 r2 - four starts executed (2904-2907, all partial): the recorded 2904/2905/2906 conclusions do not survive an independent re-read of the retained decompile - FUN_14050dd0 DOES append stride-0x14 records into the inline container through the dispatch argument (param_1 = this+0x40, so param_1+4/+8/+0xc are owner +0x44/+0x48/+0x4c), and 2907's captured L4 list confirms ref 76's row is populated yet excluded downstream - so the appender is bound, the requirement/level comparison is not, no port change landed, and the cycle closes PARTIAL at the hard maximum (10 counted starts) with successor RE-C639/G3 taking the downstream predicate bind (not an F9 writer-watch)

**Verdict: ACCEPT 2904-2907 as executed and recorded within their stated
scopes, with the material CORRECTION below to the conclusions drawn in
2904-2906. Decide close_partial: RE-C638 closes PARTIAL at revision 2
(10 unique counted starts: 2897-2902 r1 + 2904-2907 r2, all partial; no
completed, failed, interrupted or unfinished starts; disclosed
outside-ledger 2903 is not counted). The r2 plan pre-registered this
review as the cycle close in every outcome, the hard maximum is now
reached, and the close rule's PARTIAL branch fires: the downstream
requirement/level comparison remains unbound and no port consumer fix
landed. No in-cycle extension is available (`counted_iterations < 10`
fails); a rename would escape the ceiling. G3 stays PARTIAL; G4 stays
PARTIAL untouched (no calculator/combat scope in this cycle). No user
action required.**

## Material correction (independent re-read, 2904-2906)

- 2904 executed the planned decompile of FUN_14050dd0 (owner vtable
  0x140928c0 slot 0x10, body [14050dd0, 14050f9a]) and drew the
  conclusion "does NOT touch the inline container fields
  +0x40/+0x44/+0x48/+0x4c at all - the dispatch is not the container's
  method", by grepping the decompiled body for those owner-relative
  offsets. The retained log (`runs/re-2904-ghidra.log`, re-read by the
  reviewer) shows the function instead works through its explicit
  argument `param_1`: it reads the count at `param_1+8`, the byte mask
  at `param_1+0xc`, grows via `FUN_14058654(param_1, ...)` when full,
  sets mask bits, and writes five dwords per record at stride 0x14
  into the array at `param_1+4`, iterating a source record list
  (stride 0x14, fields +0/+4/+8/+0xc/+0x10). The retained 2880 record
  (`evidence/rl5-c635-owner-subobject-20261221.json`) gives the
  dispatch form verbatim: `(**(code **)(*(int *)this + 0x10))((int)this + 0x40)`
  - the argument is the ADDRESS `this+0x40`, not the value at
  `this+0x40`. Therefore param_1+4/+8/+0xc are exactly owner
  +0x44/+0x48/+0x4c (base/count/mask), and FUN_14050dd0 IS a population
  appender into the inline container. The led plan leg asked for
  appends "or the same fields relative to the base the decompile shows
  it using"; the executed grep checked only owner-relative literals
  on the function's own `this` and missed the alias. The append loop
  also has a skip branch the successor must characterize: source
  records with field+8 bit 0x20 set are appended only when source
  field+0xc low 16 bits are non-zero (2907's captured 76 row,
  flags 68 = 0x44, window field 0, is the append-through case).
- 2905's census (none of the first 40 dwords of 0x140928c0 is one of
  the 35 triple-field container writers; the table ends in non-code
  data) is definitionally true for direct owner-relative triple-field
  writers, but the inference "the filler is not a virtual method of
  the owner / must be a direct load-time writer" does not follow:
  FUN_14050dd0 sits at dword 4 of that very table and writes through
  the param_1 alias, so it was never in the writer set the census
  intersected. The reviewer re-read the table dwords from
  `runtime/disposable/base/game/Server.dll` (section-aware VA->offset):
  slots 0x0-0x24 reproduce the 2903 recorded values exactly
  (slot 0x10 = 0x14050dd0), code pointers run to 0x58, dword 23 is 0,
  and from 0x60 the bytes are string data (`_0.` = 0x2e304c5f at 0x9c) -
  confirming the recorded table shape and the located table, while
  the "not virtual" conclusion is withdrawn.
- 2906's boundary ("conditional legs exhausted; the filler is a
  load-time direct writer catchable only by a watch armed before a
  load; the gate parks") therefore rests on the two flawed reads
  above, and its leg-(a) remaining-slot decompiles were in fact
  executed as the 2905 census rather than literal decompiles. The
  park outcome for this cycle stands (no comparison bound, no port
  change, hard maximum reached), but the stated reopen condition -
  "a writer named by other runtime evidence or a firing population
  writer-watch" - is overtaken: the writer is now named statically.
  What remains open is the downstream predicate, not the appender.
  An F9-reload writer-watch would now only re-confirm a bound
  appender; it is demoted in the successor to a contingent
  discriminator (below).

## What is actually achieved (2904-2907)

- Iteration 2904 (partial, slot-0x10 decompile executed): the
  decompile exists and is retained (`runs/re-2904-ghidra.log`); as
  recorded it contains no owner-relative +0x40/+0x44/+0x48/+0x4c
  accesses. Per the correction above, the same decompile binds
  FUN_14050dd0 as an appender into the param_1 container.
  `evidence/rl5-c638-slot10-no-container-20261221.json` (title
  conclusion superseded by this review; method and body range stand).
- Iteration 2905 (partial, owner-vtable census executed): the first
  40 dwords hold no direct triple-field writer and the table ends in
  string data before 0x9c (reviewer-confirmed shape above; the
  reviewer's independent intersection covered the 20 writers named
  in the 2875 evidence head plus the full recorded table read).
  `evidence/rl5-c638-owner-vtable-census-20261221.json` (population
  named: first 40 dwords vs the 35-writer C634 set; the
  not-virtual/load-time inference is withdrawn per above).
- Iteration 2906 (partial, boundary synthesis): correctly recorded
  that the r2 conditional legs as executed bound no comparison and
  made no port change. Its load-time-writer characterization is
  superseded per above.
  `evidence/rl5-c638-boundary-park-20261221.json`.
- Iteration 2907 (partial, runtime discriminator from the captured
  L4 list): reviewer-confirmed from `runs/re-2886/observer/hits.jsonl`
  line 55: count 20, record r14 = `15:50:68:0:4294967295` - ref 76's
  row IS in the container at level 4 while the native sheet excludes
  its effect. For ref 76 the exclusion is downstream of population
  (predicate/consumer), refuting the population rival C622's L19
  297-absence had suggested for a different ref. This is consistent
  with the corrected 2904 reading (the appender appends it; exclusion
  happens later). The same parse also shows r6 `7:2:...` and
  r7 `8:1:...` present at L4.
  `evidence/rl5-c638-ref76-row-present-20261221.json`.

What is NOT achieved: the downstream requirement/level comparison is
unbound (where ref 76 is excluded at L4, and which refs are instead
absent from the populated list, e.g. 297 at L19 and the 30->20
composition change), the source-list provenance and skip branch of
FUN_14050dd0 are characterized only at decompile-read level by this
review, and the conditional fix leg correctly never ran. The L4 port
divergence stands shown (C634: base equals native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11)); `replay/hero_card.py` still carries both
`word + level // 4` sites (lines 185, 262) - port unchanged.

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2907 and its sole NEXT, LOOP, GLOBAL_PLAN, the r2 TASK_PLAN
(whole, incl. close rule), REPORTS 2897-2907, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C638 r2, review pending), the C638
r1 review, the C637 closure/transition as format precedent, and the
2880 dispatch record. Reviewer spot checks: `runs/re-2904-ghidra.log`
re-read in full (param_1-relative append loop, FUN_14058654 grow call,
skip branch; zero owner-relative container offsets - the grep result
is real, its interpretation was not); first PUMP record of
`runs/re-2886/observer/hits.jsonl` (line 55, count 20, r14 15:50
present; tag census 8979 PUMP hits corroborates 2903); owner-vtable
dwords re-read from the disposable-base Server.dll (slots 0x0-0x24
match 2903 exactly, table tail is string data); `hero_card.py`
`word + level // 4` sites at lines 185/262 confirm no port change.
Limits: the reviewer did not re-run Ghidra (the retained 2904 log and
2880 record were re-read; the param_1 = this+0x40 identification
rests on the retained 2880 dispatch form, which the successor's
first leg re-verifies in srv_p3 before building on it); the 2905
full-35 intersection is accepted from its recorded method (reviewer's
own intersection covered the published 20-writer head and the table
shape). No tests, game or builds run by the reviewer; the parent
runs checks after the owners finish.

## Labels

- Native/captured: L4 list count 20 with ref 76's row present (2907,
  reviewer-confirmed); C622 counts (30 at L20, 20 at L4/L19) and the
  L19 297-absence stand for their recorded scopes.
- Static: FUN_14050dd0 appends stride-0x14 records into the
  param_1(=owner+0x40) container - qualified by the retained-log
  re-read above, pending the successor's in-srv_p3 re-verification;
  the 2881-2882 setter scans and 2888 refutation stand only for their
  executed (retired sub-object) scopes and are not re-run.
- Port (calculated): unchanged; the L4 divergence stands shown and
  unbound. No parity claim anywhere in r2.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C638 in both revisions: no calculator/combat scope, no combat
consumer and no Training behaviour is in this cycle, and nothing here
should be read as G4 progress or regression. The parked neighbours
stand as recorded (0x20 branch C630 - note the source-record 0x20
test inside FUN_14050dd0 is a different site and does not reopen it;
Training cross-record stage C629; tick tail C631; trigger_11 C628;
capacity branch C627, not mixed into this divergence; product-level
clock-gated template rows C633).

Successor RE-C639/G3 (prepared in this dispatch; baseline/review
baseline 2907, N=6, workflow default): bind the DOWNSTREAM predicate
that excludes ref 76 at L4 despite its row being populated, and
separate population-excluded refs (297 at L19; the 30->20 composition
change) from downstream-excluded ones. Legs: (1) re-verify and fully
characterize FUN_14050dd0 in srv_p3 (dispatch argument form, source
list provenance via the DAT_14088dc4 tables and the this+0x14 index,
the 0x20/with-word skip branch, count/mask semantics, the
FUN_14058654 grow helper only if named); (2) bind the consumer-side
comparison - the manager FUN_14007fb0 iteration and FUN_1400dec0
operands/writers/level source (C621: sheet +0x2c/+0x30/+0x3c), or the
site the decompiles actually name - hand-computed against the
retained points L1/L4/L10/L15/L18/L19/L20 before any fit; (3) one
bounded native discriminator ONLY if static legs leave a material
rival (e.g. same-session L20/L4 list captures, or an F9-reload
writer-watch armed before a load confirming population timing) under
standing authorization derived afresh at begin - the F9 session the
assignment floated is retained here as that contingent tool, demoted
because the appender it was meant to catch is now bound statically;
(4) fix the implicated `hero_card.py` site only on a bound rule, with
consumer acceptance at L4 (8, 8, 20, 13, 9, 7, 11), the L20 inclusion
control with base slot1 unchanged, and L19 (8, 12, 20, 14, 9, 9, 11)
where the rule speaks. No formula fits against unrefuted rivals, no
further static setter-form census, no preparation-only starts.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block the successor legs, which run under standing
disposable-runtime authorization with focus/cleanup rules per
AGENTS.md.
