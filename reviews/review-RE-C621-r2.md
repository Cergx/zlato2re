# Review RE-C621 r2 - executed in its stated scope, outcome NOT met: the completed anchored census binds the record container and the predicate's float constants but identifies no appender, operand writer or cache provider, and no classified path reproduces the retained readouts; close RE-C621 PARTIAL at eight starts and select RE-C622, a runtime-capture successor (2815-2818; 8 of 10 cycle starts consumed, 2 surrendered)

**Verdict: ACCEPT 2815-2818 as executed and recorded within
their stated scopes, but the r2 outcome is NOT met - no
reader was identified in the plan's sense (a classified
path whose compares reproduce every retained readout,
verified by offline replay), no discriminating load ran,
and no port change was made. Decide close: RE-C621 closes
PARTIAL at eight completed starts (2811-2818; r1 2811-2814
preserved, r2 2815-2818 executed) as a named boundary,
with the per-record level requirement left an unbound
INFERENCE (req(76)=19, req(297)=20, req(6) in [5,10] only
under that shape), the native effect-source structure
unidentified, and the interim port rule (word +
level//4 in `effect_source_mods`, unchanged since 2800)
labelled contradicted below level 20. This closure does
not certify an exhaustive A1-A3 census: A1 bound only the
predicate's two float globals, A2 bound the record
container layout but not its appender, and A3 (the
FUN_14007e20 cache provider) was not executed as a
separate slice - its static route is the same class
vtable the dword-run route failed to locate. It closes
because the r2 revision pre-committed this exact
outcome: "its review closes RE-C621 honestly in every
outcome - this revision grants no r3 census extension",
and every executed static route to the remaining
anchors proved non-discriminating in the same way (the
displacement censuses are not class-anchored; the class
vtable is not stored as a plain dword run) while bound
progress (container layout, float constants) narrowed
the unknowns to writer identities that executed static
forms cannot reach. A third static slice would repeat
the r1-to-r2 pattern of renaming the missing edge. Any
future attempt on this leg needs a new evidence type,
selected as RE-C622: runtime capture of the sheet object
at modifier-manager/predicate entry (operands, record
array, cache dwords) across the level-4/19/20 points,
with writer watchpoints only on the anchored object -
the discriminating native observation the static routes
cannot supply. G3 stays PARTIAL.**

## What is actually achieved (r2 interval, four starts)

- Iteration 2815 (completed): A1 partial
  (`evidence/rl5-c621-operand-constants-20261221.json`).
  The predicate's float globals are _DAT_1408dc68 = 1.0f
  and _DAT_1408dc64 = 0.0f, so flag bits 2/4 require
  sheet-object +0x3c (a float state, not a level) to
  equal 1.0/0.0. FindDispRefs 0x3c returned no
  sheet-anchored writer. +0x2c/+0x30 and the +0x3c
  writers stayed unbound; A2/A3 not started here.
- Iteration 2816 (completed): A2 in progress - the
  record container is bound
  (`evidence/rl5-c621-record-container-bound-20261221.json`).
  FUN_14007fb0 reads the sheet object as array base
  +0x44, count +0x48, active bitmask +0x4c, walking
  stride-0x14 records whose first dword is the modifier
  id. The 0x44 displacement has hundreds of references;
  write-shaped hits in FUN_140017e0 look like a generic
  container helper, not the sheet appender. XrefDump of
  a getter yields only code calls (no analysed vtable).
- Iteration 2817 (completed): the 0x2c/0x30 displacement
  census is not class-anchored
  (`evidence/rl5-c621-operand-census-not-anchored-20261221.json`).
  Its peak hit FUN_1400ffd4 dereferences +0x48 as a
  pointer (`**(int **)((int)this + 0x48)`) while the
  sheet object's +0x48 is the plain record count - a
  different class, proving nothing about the sheet
  object. Structural note [INFERENCE]: with a ctx value
  above 15 every 4-bit nibble comparison accepts, so
  the window cannot be what rejects refs 76/297 at
  levels 15/18/19.
- Iteration 2818 (completed): the vtable-by-dword-run
  route is negative
  (`evidence/rl5-c621-vtable-route-negative-20261221.json`).
  The nineteen getters calling FUN_14007fb0 occur zero
  times as dwords in Server.dll, Client.dll and
  GoldenLand.exe, with the positive control 0x1408dc68
  firing in Server.dll, so the scan works. No static
  vtable stores them (runtime-built or another form
  remains possible); neither appender nor operand
  writers are identified. No offline replay ran in r2.

## Independent check performed

I re-read the four evidence records, REPORTS (starts
2811-2818 completed, no failed/interrupted starts),
workflow status (review pending for RE-C621 r2 at N=4;
8 counted starts), the r2 plan, the r1 review and
STATE through Iteration 2818. I verified the decisive
claims in the retained logs: the FUN_14007fb0
decompilation (`runs/re-2811/q-console-0x14007fb0.log`)
walks count entries at stride 0x14 over the +0x44 base
with the +0x4c mask and calls FUN_1400dec0 per record;
FUN_1400ffd4 (`runs/re-2817-console-ffd4.log`, line 90)
dereferences +0x48 as a pointer, confirming the
different-class reading. Git history confirms commits
1d5a0c7d73, 39cf9b2e83, 23dc6a69c6, 81c86cbc55 touch
only REPORTS, STATE and the evidence records -
`replay/hero_card.py` was last touched at Iteration2800
and still carries word + level//4, as reported. No
playable behaviour changed in r2: the port matches
every measured level-20 point and stays contradicted
below level 20, unchanged since 2800.

Two qualifications from re-reading the retained logs,
recorded plainly rather than repeated from the
evidence summaries:

- **The 2815 census population is larger than stated.**
  The evidence record and STATE summarise FindDispRefs
  0x3c as "five unrelated stack refs", but the retained
  log (`runs/re-2815-console-3c.log`) lists 459
  displacement hits across many functions and classes.
  The material conclusion is unchanged and in fact
  stronger - the census is non-discriminating at scale
  and no hit is class-anchored to the sheet object -
  but the population behind the number is the full
  459-hit census, not five. The 0x2c census log
  likewise lists 878 hits. Future citations should
  name these populations.
- **2818's scan script is not retained.** The evidence
  record describes an inline scan with a firing
  positive control (0x1408dc68 in Server.dll); no scan
  script or log sits under `runs/re-2818/`. Accepted
  within its stated scope (zero getter dwords under a
  firing control); not upgraded beyond it.

- **Progress is real but bounded, and the remaining
  unknowns are writer identities.** r2 bound the two
  float constants (2815) and the container layout
  (2816) - genuine narrowing. What stays unbound is
  exactly what a displacement census cannot anchor:
  who appends the records, who writes +0x2c/+0x30/+0x3c,
  and who fills the cached base dwords. The executed
  routes to those writers all failed for class-anchoring
  reasons (2817: peak hit is another class; 2818: no
  static vtable dword run), not for lack of trying a
  named route. That is the executed negative the r2
  plan's close rule was written for.
- **The replay gate was never reached, honestly.**
  No candidate path exists to replay: no classified
  container source, operand semantics or provider.
  The plan's identification test (a classified path
  reproducing worn 6 from level 10, worn 76 first at
  19, bag 297 only at 20, all excluded at level 4,
  the 2796/2797 level-20 controls and base slot1,
  verified offline over retained tuples) is unmet,
  and no load and no port change were justified.
- **Cost discipline.** This leg has now consumed
  C619 (10) + C620 (2) + C621 (8) = 20 starts on one
  fidelity defect, against a port rule correct at
  every measured level-20 point. C621 surrenders its
  2 unused ceiling starts; they are not transferred.
  RE-C622 is justified only as a different evidence
  type (runtime capture), bounded by its own stop
  rule below - not as a third census slice.

## Qualifications

- Leg (a) (passing backpack wearables do not
  contribute, decided 2799) and leg (b)
  (dexterity/attention failing records sheet-vacuous
  in all 24 saves - unobservable boundary) stand as
  closed in C619 r1; C621 re-opened neither. The
  bag-side con conjunct (word+5 vs displayed>=12)
  remains indistinguishable from the corpus and was
  not discriminated.
- A3 (FUN_14007e20 cache provider) was not executed
  as a separate r2 slice; its static vtable route is
  the route 2818 found negative. Recorded as
  unexecuted-via-static-route, not as a negative
  result about the provider itself. The RE-C622
  runtime capture reads the cached dwords directly
  on the anchored object, which covers the provider
  question observationally.
- Crafted sheet constitution/xp and file-edited saves
  behind the retained readouts are artificial, not
  admitted game states; no load happened in C621
  (all eight starts static/offline). PORT_ONLY on
  the port side; the native structure behind the
  effect rule stays unidentified - predicate, getter,
  ctx identity and container layout are PROVEN_STATIC
  structure, not yet shown to be the worn-item
  aggregation input. Trigger time stays a named
  boundary (2786, 2790, 2796 stand). The class model
  stays exemplar-based (classes 9/15/17 and header 8
  beyond 918 unmeasured); packer code not recovered.
- The clothing load-time relocation gate
  (`word + level//4` against the ac_con frames) is a
  separate measured check and stays unchanged;
  nothing in r2 implicates it.
- No user action was ever required.

## Cycle disposition

RE-C621 closes PARTIAL at eight completed starts
(2811-2818) under its hard maximum of 10, as its r2
plan pre-committed. Verbatim archives of the final r2
plan revision and the active reports (all eight
starts) are written before any live-file edit under
`reviews/archive/RE-C621/` with a closure record;
only then is REPORTS reset to the successor header.
Two unused ceiling starts are surrendered with the
cycle, not transferred. The successor is RE-C622
(baseline/review baseline 2818), selected below.

## Next coherent outcome (RE-C622 r1/G3, N=6, baseline/review baseline 2818)

Runtime capture of the sheet object at the modifier
manager - a new evidence type, not a third census
slice:

1. **Anchor first, with a positive control.** Using
   the established breakpoint-observer pattern,
   capture the sheet object at FUN_14007fb0 entry
   (ECX=this, requested modifier id) on a disposable
   base-slot1 load. Verify the captured object
   against 2816's layout (+0x44 array, +0x48 count,
   +0x4c mask) and that the record array and the
   0x47 cached dwords at +0x50 are readable. If
   anchoring fails after bounded harness repairs
   within the start, record the exact blocker - no
   invented second route, no broad memory scan.
2. **Capture operands and records across the retained
   points.** At manager/predicate calls on base
   slot1 (level 20) and crafted level-4 (all
   excluded) and level-19 split (76 applied, 297
   not) saves, capture sheet +0x2c/+0x30/+0x3c, the
   record array (id, value, flags, window per
   record) and the mask. Join captured records to
   the same save's worn/backpack/status lists to
   classify the container source observationally.
   Runtime scope derives afresh from AGENTS.md and
   the live STATE mode at `begin` under standing
   authorization; session counts are estimates, not
   authorization. No level-only sweep beyond these
   named points; no UI hunt (2786 stands); trigger
   time is not re-opened.
3. **Writers, only on the anchored object.** If the
   captures show the operands/records are the
   discriminating quantities, hardware-write-watch
   sheet +0x2c/+0x30/+0x3c and the +0x44 array during
   load/reload on the level-4 and level-20 saves and
   capture writer EIP/stack and values. A failed
   watch anchor is recorded as the boundary; no
   escalation beyond the anchored object.
4. **Replay gate.** A reader counts as identified
   only if the captured path (operand semantics,
   record source, admission compares) reproduces
   every retained readout offline: worn 6 from
   level 10, worn 76 first at 19, bag 297 only at
   20, all excluded at level 4 (2800-2808), the
   2796/2797 level-20 controls, base slot1 at level
   20. Rival readings are pre-registered before any
   further load; at most one additional
   discriminating load only if bound rivals survive
   and disagree about a sheet tuple.
5. **Correct only the bound mechanism.** Apply it as
   one rule over record fields in `effect_source_mods`
   (worn-row application only where implicated; no
   per-reference constants, no bracket/threshold
   table for refs 6/76/297; relocation gate unchanged
   unless implicated; bag side keeps its labelled
   form unless its con conjunct is discriminated).
   Re-pin fixtures/tests and execute the saved-view
   consumer at both sizes on a save where the
   correction changes the sheet: totals equal an
   independent `hero_card` call, base slot1 at
   level 20 unchanged. If capture contradicts every
   pre-registered reading, or the completed runtime
   census binds nothing fitting all points, make no
   port change and request early review to close
   RE-C622 PARTIAL - this leg then closes as a
   boundary with no further method slice named
   without a new evidence type. Early review on
   acceptance likewise; unused starts are
   surrendered at closure, not transferred.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.
