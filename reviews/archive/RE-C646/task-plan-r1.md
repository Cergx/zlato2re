<!-- re-plan {"cycle_id":"RE-C646","revision":1,"status":"active","type":"product integration: test whether the record-specific sheet-effect rule (297's row enters iff 381 is worn; 381's own rows never) generalizes beyond the sole observed pair - offline census for a second paired-kind pair with observable rows, pre-registered fresh-load substitution cells if one exists, a cell-position swap at an L20 base where 297 genuinely stays worn, and only the general kind-based fenced hero_card fix on a generality bind - RE-C645 closed PARTIAL at revision 1 with one counted start (2956; nine ceiling starts surrendered at the early boundary review): the static leg named no paired scan, X1/X2 refuted the worn-normal, current-port and paired-shift readings, no fix landed","global_milestone":"G3","baseline_iteration":2956,"review_baseline":2956,"N":4,"latest_review":"reviews/review-RE-C645-r1.md"} -->
# RE-C646/G3 r1 - Generality of the paired sheet-effect rule: census a second pair, substitute it into the proven route, swap cells at L20, fix by kind only on a bind

[Review C645 r1](reviews/review-RE-C645-r1.md) · [Review C644 r1](reviews/review-RE-C644-r1.md) · [C645 closure](reviews/archive/RE-C645/closure.json) · [C645 final plan](reviews/archive/RE-C645/task-plan-r1.md) · [C645 reports](reviews/archive/RE-C645/iteration-reports.md) · [2956 paired-scan boundary](evidence/rl5-c645-r1-paired-scan-static-narrowed-20261222.json) · [2955 381 enables 297](evidence/rl5-c644-r1-381-enables-bagged-297-20261222.json) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py)

**RE-C645 closed PARTIAL at revision 1 with one counted start
(2956, completed leg; nine ceiling starts surrendered at the early
r1 boundary review the plan pre-registered on acceptance/boundary).**
The static leg, recorded before any crafting or loading, named the
modifier manager `FUN_14007fb0` and the Server summation
`FUN_14057cf0` as aggregators of an already-built list, and the
Client doll draw loops, paired-item price adder, six-cell equipment
scans and bitmask selections as candidates - but no loop walking
worn/backpack groups for paired kinds with a one-record index shift,
so the scan semantics stayed NOT bound and only a narrowed candidate
set (FUN_120683a8, FUN_12079d60, FUN_1202d984, FUN_120688f0,
FUN_1207a2a8) was recorded, with no data flow into the sheet
summation established. The pre-registered X cells (fresh loads,
sheet gate verified; recorded R3 X2 tuple erratum disclosed in the
evidence - the corrected paired-shift X2 prediction is dex 22/int 9)
read X1 [8,14,20,14,7,11,11] (297 and 381 crafted worn at displayed
con 14: 297's int row applied, 381's dex row did not - matching
neither worn-normal/port dex 22 nor shift int 9) and X2
[8,14,20,14,7,9,11] (297 crafted worn, 381 bagged: neither applied).
F5 readings show the native re-bags crafted-worn 297 in both cells,
so post-load X1/X2 collapse onto the Q2/E2 configurations already
bound in C644. Joined rule unchanged: 297's row enters iff 381 is
worn (con gate passing), whatever 297's own group; 381's own rows
never enter. No fix landed (no mechanism bind); the port divergence
on A stands (port (8,10,22,14,11,9,11) vs native
(8,10,20,14,9,7,11)), and the port still applies worn 381 where the
native never does. RE-C643's class-15 placement rule (minimum hero
level = props[11]) stays closed; the 0x20 status-record branch stays
PARKED per C630; Training cross-record stage unobservable per C629
(consumer tick assertion landed in C631); tick tail parked after
C631; trigger_11 PARKED per C628; capacity branch PARKED per C627,
not mixed in; product-level clock-gated template rows PARKED per
C633. G3 and G4 remain PARTIAL (G4 untouched: no calculator/combat
scope).

## Outcome

Test whether the record-specific sheet-effect rule generalizes
beyond the sole observed pair (297/381) - by an offline census for a
second paired-kind pair with observable rows, pre-registered
fresh-load substitution cells on that pair if one exists, and a
cell-position swap at an L20 base where 297 genuinely stays worn -
and only on a generality bind land the general kind-based fenced
`hero_card` inclusion fix with consumer acceptance in the same
outcome. N=4 (shortened from the workflow default 6 for a concrete
risk stated here: the census leg may find no second pair, closing
that route by its own kill criterion; 2956 precedent shows
census+craft+pre-register+loads+analysis bundles into one start).
Cycle baseline 2956 preserved, review baseline 2956. One coherent
outcome; no prep-only starts (census, crafting and pre-registration
are legs of the first start, which also loads); no placement-path
changes (placement is closed in C643); no uid/record-specific
special case in any fix; no formula fits; no invented records; no
repeat of the 2954-2956 cells without a changed factor (substituted
records or swapped cells are the changed factors); placement
(groups) and sheet-effects are never conflated - post-load placement
is verified by F5 resave where a cell's reading depends on it.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status, and confirm the
  executing session id equals `session_id` in
  `runs/opencode-control/owner.json`. On mismatch: do not `begin`,
  do not launch, consume no start; the ownership transfer is the one
  named external dependency (USER_ACTIONS) and work pauses at the
  pending gate - never bypass the gate and never substitute
  launcher-direct steps for the owner-gated input route. Runtime
  scope derives afresh from AGENTS.md and the live STATE mode at
  begin; no inherited launch cap or offline-only limit is carried
  as policy.
- **Census leg (first start, before crafting or loading).** Over all
  item templates (the `load_item_stats` census route used in
  C633/C642) and retained saves, enumerate records in the paired-kind
  family of 297 (kind/header 12) and 381 (kind/header 14) - including
  the 11/13 clothing neighbours if their requirement/row structure
  makes them pairing candidates - carrying observable sheet rows
  (a row that moves a displayed stat distinctively) with group needs
  satisfiable at a craftable displayed-con point. Record before
  crafting: the candidate second pair(s) with kind, rows, needs and
  save presence, or an empty census. An empty census closes the
  substitution leg with its kill criterion spent; the cell-swap leg
  is then the only native leg, and no further same-branch successor
  follows a pair-specific/inconclusive outcome without a named
  native structure.
- **Substitution cells (same first start, only if the census names a
  pair).** Craft from the E2 base (save_editor, re-read each crafted
  file before loading) variants substituting the candidate pair for
  297/381 in the two discriminating configurations: enabler worn +
  partner bagged, and enabler bagged + partner bagged (positive
  session control: the Q2 configuration may be reloaded only as
  that control, never as a separate objective). Pre-register BEFORE
  any load: the generic-kind prediction (partner row enters iff the
  enabler record is worn and the con gate passes; the enabler's own
  rows never enter) vs the pair-specific prediction (no substituted
  record row enters in either configuration), with rival tuples
  computed by the port's readers at pre-registration - any recorded
  tuple must include every row its reading predicts, bagged partners
  included (the 2956 R3 X2 erratum must not recur). Run each as a
  FRESH load through the proven route (stage slot, picker load,
  sheet level/con confirmed on the frame before relying on the
  readout, full seven-stat tuple sampled, F5 placement check,
  WM_CLOSE, verified reset); two readouts of one load are not two
  loads. A cell whose sheet level/con or F5 placement mismatches
  intent is INVALID - recorded as a delivery failure, not evidence -
  and is repeated inside the same start only after a material
  method change; otherwise it defers to a contingency start. A
  deviant but valid cell is repeated as a fresh load inside the
  same start before the analysis concludes.
- **Cell-swap leg (same first start if legs finish, else the next
  start).** At an L20 slot1-derived base where F5 resaves keep both
  297 and 381 worn at displayed con >= 13, swap their worn cells
  (381 into 297's cell and vice versa), pre-registering before any
  load the record-following prediction (the joined rule tracks the
  records: 297's row behaviour unchanged, 381's rows still never
  enter) vs the cell-following prediction (behaviour tracks cell
  positions). Verify post-load groups by F5 in the same start: if
  placement normalizes the swap away, the cell is INVALID as
  designed and recorded as such - the mechanism gate then stays
  parked on its named reopening conditions. This leg uses the L20
  base precisely because crafted-worn 297 is re-bagged at the 2956
  L7 points; a cell whose placement does not stick decides nothing.
- **Decision rule (fixed before loading).** A generality bind
  requires (a) the generic-kind prediction reproduced on a
  substituted second pair by fresh loads (or cell-following
  behaviour with the six-cell scan's data flow statically named),
  and (b) the resulting reading reproducing every retained point it
  speaks to: 2797, 2800, 2801, 2952 V-cells, 2953 E1-E3, 2954 W1-W5,
  2955 P/Q cells, 2956 X1/X2, slot1 L20. A pair-specific outcome (no
  substituted row enters, census empty with an inconclusive or
  invalid cell leg, or record-following with no scan named) lands
  no fix: the boundary is recorded with the census, discriminating
  cells and narrowed static candidates joined, and the mechanism
  gate parks until a named native structure (the modifier-list
  builder's selection inputs, or a candidate scan's data flow into
  the Server summation) is identified by other evidence. No further
  same-branch successor is scoped on a pair-specific outcome.
- **Conditional kind-based fix (same outcome, only on a generality
  bind).** Fenced to `hero_card`'s sheet-effect inclusion
  (`effect_source_mods` and, only if the bound reading implicates
  it, the worn path in `_gated_worn_mods`/`effective_stats`),
  expressing the paired inclusion by kind/pairing - never a 297/381
  or uid special case; `_group_gated_worn_mods` and the class-15
  placement branch are untouched. Acceptance in the same pass:
  discriminating controls RED today through the intended consumer
  (A tuple: port (8,10,22,14,11,9,11) must become the native
  (8,10,20,14,9,7,11); Q2/X1/X2-configuration and any second-pair
  port tuples must match their native tuples; slot1 L20 and V2's
  worn-76 wisdom 9 unchanged as non-change pins); `test_hero_card`,
  `test_save_corpus`, `test_item_stats` green.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start and
   launches nothing.
2. First start (bundled): census leg, variant crafting + re-read,
   cell-swap crafting at the L20 base, pre-registered decision
   tables, fresh-load native cells with F5 placement checks,
   analysis, and - only on a generality bind - the fenced general
   fix with acceptance. Contingency starts (3 remain after the
   first): material-change completion only (a deferred invalid
   cell, a deviant-cell repeat that could not finish, a fix
   completion, or the cell-swap leg deferred from the first start).
   Script, harness and in-session fixes live inside the start that
   uses them. Legs may span starts when they materially cannot
   finish together; starts are not quotas per question, and the
   confirmatory loads are one leg of one outcome, not separate
   objectives. No prep-only starts and no offline-substitute starts
   while a native leg is pending; the census is offline by design
   and bundled, never a standalone start.
3. Early review on acceptance (generality bound + fix landed, or
   the boundary proven pair-specific/cell-inconclusive with the
   census and discriminating cells joined), on a delivery failure
   with no material method change left; in any case after the
   fourth start above 2956 (2960). Unused starts are surrendered
   at acceptance/boundary.

## Verification and limits

`python tests/test_hero_card.py` (sheet points, worn/backpack
application, template join), `python tests/test_save_corpus.py` (the
crafted-fixture sheet/gate pins), `python tests/test_item_stats.py`
(template rows and words), plus `python tools/validate_evidence.py`
and workflow status for the probe evidence. Crafted-variant readouts
claim only the native sheet behaviour of those retained saves at
their levels/con points; they do not by themselves prove fresh-hero
parity, and no parity claim is made for levels, classes or headers
the probe does not read (header 17 accessories share the placement
parser branch but are unmeasured natively). The withdrawn 30->20
composition premise and the 2946 resaves support nothing. Limits
carried stand: relocation trigger-time stays a named boundary (C617
stop rule - effect application is not relocation timing);
exemplar-based class model (classes 9/15/17 and header 8 beyond 918
unmeasured); dexterity/attention failing records remain
sheet-vacuous on the effect layer unless the probe reads them; the
capacity branch stays PARKED per C627 and is not this question;
product-level clock-gated template rows stay PARKED per C633; the
0x20 status-record branch stays PARKED per C630; the Training
cross-record stage stays unobservable per C629; the tick tail stays
parked after C631; trigger_11 stays PARKED per C628. G3 remains
PARTIAL after this cycle in every outcome short of a generality
bind landed with consumer acceptance; G4 remains PARTIAL untouched
(connected progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2956** (RE-C645 closed PARTIAL at one counted
start 2956; nine ceiling starts surrendered at the boundary
review). Review baseline **2956** (factual STATE high-water covered
by the C645 r1 review). N = **4** (shortened from the default
min(6, 10) for the concrete census-kill risk stated in Outcome).
First possible start **2957**; review due when the fourth start
above 2956 is consumed (2960) or earlier on acceptance/boundary.
Cycle hard maximum 10 unique starts.

## Close rule

COMPLETED only if a generality bind lands (generic-kind replication
on a substituted second pair by fresh loads, or cell-following
behaviour with the scan data flow statically named), the reading
reproduces every retained point it speaks to (2797, 2800, 2801,
2952 V-cells, 2953 E1-E3, 2954 W1-W5, 2955 P/Q cells, 2956 X1/X2,
slot1 L20), and the general kind-based fenced fix lands with
consumer acceptance at the named points (A tuple becomes native
(8,10,20,14,9,7,11); Q2/X1/X2 and second-pair port tuples match
native; slot1 L20 and V2 worn-76 unchanged), with no placement-path
change and no uid special case. PARTIAL otherwise - census empty
with the cell leg inconclusive/invalid, substitution refuting the
generic reading (pair-specific boundary), or the only route forward
beyond them - the mechanism then stays a named boundary with the
census, static candidates and variant readouts recorded, the gate
parks (reopening only on a native structure named by other
static/runtime evidence), and no further same-branch successor is
scoped. No rival families beyond the named paired kinds and their
retained rivals, no invented records, no formula fits, capacity
branch not mixed in, no repeat of the 2954-2956 cells without a
changed factor.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
