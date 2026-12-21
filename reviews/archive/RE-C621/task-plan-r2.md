<!-- re-plan {"cycle_id":"RE-C621","revision":2,"status":"active","type":"completion of the anchored static census (predicate operands, record appender, cache provider) + offline replay gate + conditional discriminating load + conditional port correction + consumer acceptance","global_milestone":"G3","baseline_iteration":2810,"review_baseline":2814,"N":4,"latest_review":"reviews/review-RE-C621-r1.md","cycle_hard_max":10,"next_iteration":2815,"review_by_iteration":2819,"review_by_exclusive":true,"review_due_after_iteration":2818,"planned_game_sessions":1,"game_sessions_max":2,"game_launches_max":6} -->
# RE-C621 r2/G3 - Complete the census anchors, then bind or close the level leg

[Review C621 r1](reviews/review-RE-C621-r1.md) · [C621 r1 final plan](reviews/archive/RE-C621/task-plan-r1.md) · [C621 r1 reports](reviews/archive/RE-C621/iteration-reports-r1.md) · [C620 r2 review](reviews/review-RE-C620-r2.md) · [C620 closure](reviews/archive/RE-C620/closure.json)

**RE-C621 r1 accepted as executed, outcome NOT met; the
stop rule is not yet earned.** The anchored census made
converging progress in four starts (2811-2814): the
sheet cache reload FUN_14007e20, the status merge
FUN_14050dd0 (not worn/backpack), the modifier manager
FUN_14007fb0 and the displayed-constitution getter
FUN_1400d610 classified; the manager's per-record
admission predicate FUN_1400dec0 identified (flag bits
at record+8; a packed nibble-pair window at record+0xc
compared lexicographically against ctx+0x2c/+0x30;
bit 0x200 rejects); and the predicate's ctx proved to
be the sheet object itself (ECX=this at the FUN_1400d5a8
call site). But no classified path reproduces the
retained readouts: the container appending the
stride-0x14 modifier records is unlocated, the operand
semantics (+0x2c/+0x30 pair, +0x3c float, the two float
globals) are unbound, the cache provider behind
FUN_14007e20 is unresolved, and the plan's offline
replay was never performed. The 4-bit window fields
cannot directly carry the inferred 19/20 thresholds,
refuting only the unscaled reading. No load, no port
change: the word + level//4 rule is unchanged since
2800, matches every level-20 point, and stays
contradicted below level 20; the per-record level
requirement (req(76)=19, req(297)=20, req(6) in [5,10])
stays an unbound inference. Closing now would certify
a completed negative census that was not run (see the
r1 review, following the C620 r1 precedent). r2 is the
last census extension for this leg: its review closes
RE-C621 PARTIAL as a boundary if the completed census
binds nothing, with no third static slice.

## Outcome

One bounded pass: complete the census's own named
anchors, replay any candidate against every retained
point, and only then load/correct if a mechanism binds.

- **A1 - operand semantics first.** Writers of
  sheet-object +0x2c/+0x30 (the window pair) and +0x3c
  (the float), plus the values of _DAT_1408dc64 and
  _DAT_1408dc68 (the two float constants the predicate
  compares +0x3c against). Start from the sheet getter
  family's neighbourhood (the 1400a000-1400e000 dumps
  already retained) and any writer census that reaches
  those fields. Classify what quantities the pair and
  the float carry - clock/date pair, scaled level
  quantities, or other - from the writer paths. A1 can
  by itself kill the predicate-as-level-gate reading
  (e.g. a temporal pair) or supply the scaled operands
  a replay needs.
- **A2 - record appender.** Writers of the manager's
  record list (stride 0x14: id +0, value +4, flags +8,
  window +0xc, behind the this+0x44/+0x48/+0x4c
  array/count/mask the FUN_14007fb0 iteration reads),
  and classification of FUN_1404c048 (the manager's
  list-grow helper). Classify the container source
  from the appending paths: worn, backpack, both,
  status/ctx only, or spell-origin. Row source
  (saved records, template rows, ctx list) stated for
  the located path.
- **A3 - cache provider.** Resolve the FUN_14007e20
  provider: vtable slot +4 of the this+0x40 object
  for sheet objects, and what fills the 0x47 dwords
  cached at this+0x50. State whether any path there
  consumes worn/backpack containers or compares
  against hero level or a constitution word, since
  the cached base could itself already include or
  exclude item effects.
- **Replay gate.** A reader counts as identified only
  if a classified path's compares reproduce every
  retained readout - worn 6 applied from level 10,
  worn 76 first at 19, bag 297 only at 20, all
  excluded at level 4 (2800-2808 readouts), the
  2796/2797 level-20 controls, and base slot1 at
  level 20 - verified by offline replay over the
  retained sheet tuples, not by resemblance. If A1-A3
  complete and no candidate fits all points, record
  that verbatim, make no port change, and request
  early review so the r2 review closes C621 PARTIAL
  as a boundary. No fallback to a level sweep, a
  bracket table, a per-reference special case,
  another formula slice, or a further static slice.
- **At most one discriminating native load**, only if
  the replay leaves bound rival readings that disagree
  about a record's application or a staging of one:
  predictions for every live reading written before
  the load, one variable changed, sheet captured
  after load and before any save, picker world clock
  verified by the established method. No level-only
  sweep on refs 6/76/297 (thresholds settled under the
  inference; re-measuring binds nothing). No
  debugger/memory escalation beyond the established
  sheet-load route, no wear-check static re-search
  (2790 stands), no UI hunt (2786 stands); trigger
  time (2786/2790/2796) is not re-opened.
- **Correct only the bound mechanism.** If a reader
  binds - identified statically, fits every retained
  point offline, and confirmed by the load where a
  load was needed - apply it as one rule over record
  fields in `effect_source_mods`, and in the worn-row
  application only where implicated: no per-reference
  constants and no bracket/threshold table for refs
  6/76/297. The clothing load-time relocation gate
  (`_gated_worn_mods`, word + level//4 against the
  ac_con frames) is a separate measured check and
  stays unchanged unless the load implicates it. A
  worn-side-only binding corrects the worn side only;
  the bag side keeps its current form, labelled, until
  its con conjunct (word+5 vs displayed>=12,
  indistinguishable in the corpus) is discriminated.
  Re-pin affected fixtures/tests and execute the
  saved-view consumer at both window sizes on a save
  where the correction changes the sheet: totals equal
  an independent `hero_card` call, base slot1 at level
  20 unchanged. If nothing binds, or a needed load
  contradicts every pre-registered reading, make no
  port change on that leg; the r2 review closes the
  cycle PARTIAL with the per-record level requirement
  an unbound inference, the native effect-source
  structure unidentified, and the interim port rule
  labelled contradicted below level 20. The file-group
  worn/backpack lists and the load-time relocation
  stay unchanged in every outcome. A mechanism bound
  but not yet corrected inside r2 becomes the
  successor outcome on the cited binding evidence,
  not a renamed census.

## Work

1. At `begin`, re-read STATE mode, STOP, owner and
   workflow status. Stage any crafted saves under
   `runs/<id>/` only.
2. A1+A3 (expected first start): operand writers and
   float globals; cache-provider resolution. Then A2:
   record appender and FUN_1404c048 classification.
   Each anchor recorded with its writer/caller paths
   in the evidence record; decompiler-hidden offsets
   named as such, never promoted past the listing.
3. Offline replay of any candidate path against every
   retained point; rival readings named with the
   discriminating record/staging, if any, and expected
   sheet tuples pre-registered before any load.
4. Conditional merged load + correction + consumer
   acceptance (step "Correct only the bound
   mechanism"). Request early review on acceptance
   (bound, corrected, verified) or on the
   completed-negative census blocker; unused starts
   are not spent once either is reached, and are
   surrendered at closure, not transferred.

## Verification and limits

Focused checks (only if the port changes):
`python tests/test_save_corpus.py`,
`python tests/test_hero_card.py`,
`python tests/test_skirmish_viewer_path.py -k saved_gate`;
adjacent saved-sheet/worn-effect tests if the sheet
reader changes (`test_effect_rows.py` if the gate
reader changes). If no port change: the census script
or static record named in the evidence record,
`python tools/validate_evidence.py`, and workflow
status.

Crafted sheet values, xp and moved placements are
artificial, not admitted game states. PORT_ONLY
hidden-Tk sampling on the port side. G3 remains PARTIAL
after this cycle in every outcome: trigger time stays a
named boundary, the native structure behind the effect
rule stays unidentified unless a bound reader is also
shown to be the native aggregation input, the class
model stays exemplar-based (packer code not recovered
in C616), classes 9/15/17 and header 8 beyond 918 stay
unmeasured and out of scope, the companion bindings are
read from no field, equip/use beyond the measured
transfer/swap remains open, leg (a) (passing backpack
wearables do not contribute, decided in 2799) and leg
(b) (dexterity/attention failing backpack records
sheet-vacuous in all 24 saves) stay as C619 closed
them, and the bag con conjunct stays unresolved unless
the load discriminates it. C620's recorded qualification
stands: the unexecuted large-k formula space is
unclaimed, not negative, and is not re-entered here.

Withdraw root and children before updates. Runtime
mutations only under `runtime/disposable/work`; staged
saves and run artifacts only under `runs/<id>/`. Verify
focus on the disposable game window before any input;
never input to another window. No authoritative or
legacy writes, no visible-window work outside the
disposable game, no legacy access, no push, no game
data/PNGs/saves in commits. Protect unrelated changes.

Runtime scope is derived afresh from `AGENTS.md` and
the live STATE mode at `begin` (standing
authorization), not inherited from any earlier session;
the game-session counts above are a work estimate, not
the authorization. If a probe leg is needed but the
live mode at `begin` forbids the native route, record
the blocker and finish the static leg rather than
launching anyway. Stop immediately for safety, STOP
or a pause.

## Accounting

Cycle baseline **2810**; review baseline **2814** (the
factual STATE high-water at this transition; starts
2811-2814 belong to r1 and are preserved, not
recounted). N = **4** - below the default
min(6, remaining)=6 for the concrete risk proven in r1
and in 2790 before it: decompiler-hidden, pointer-
behind writers can make a writer census
non-discriminating, and four starts already cover the
A1-A3 completion plus replay (expected two) and the
conditionally merged load + correction + acceptance
(two). First possible start **2815**; review due when
the fourth start above 2814 is consumed (2818) or
earlier on acceptance or on the completed-negative
blocker. At that review the cycle closes honestly in
every outcome - this revision grants no r3 census
extension; ten starts under the hard maximum of 10 is
a ceiling, not a quota, and surrendered starts are
never transferred to a successor.

Count failed and interrupted starts against the hard
maximum. These are dependencies, not a quota. Repair
local problems and pivot within scope. Stop immediately
for safety, STOP or a pause.

Record `begin` before substantive work; retain evidence,
clean up, update STATE/NEXT, finish and commit locally.
