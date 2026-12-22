<!-- re-plan {"cycle_id":"RE-C645","revision":1,"status":"active","type":"product integration: identify the paired-cell scan mechanism behind the record-specific sheet-effect rule (bagged 297 enters iff worn 381 is present) statically in the Client.dll sheet summation, confirm it with pre-registered both-worn and swap fresh-load native cells, then land only the general fenced hero_card paired-scan fix on a mechanism bind - RE-C644 closed PARTIAL at revision 1 with two counted starts (2954-2955; eight ceiling starts surrendered at the early boundary review): 2954 audited the 2797 probe under canonical order and refuted level, raw con, displayed con and passing/failing as the bagged-297 discriminator, isolating the worn-set factor, and 2955 bracketed that factor to worn 381 exactly (381 alone present; 236/922 alone absent; worn 381 itself never contributes) - the paired-cell scan mechanism is named but not proven, so no fix landed and the port A divergence stands (port (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11))","global_milestone":"G3","baseline_iteration":2955,"review_baseline":2955,"N":6,"latest_review":"reviews/review-RE-C644-r1.md"} -->
# RE-C645/G3 r1 - The sheet-effect paired-scan mechanism: identify the scan statically, confirm with both-worn and swap cells, fix generally only on a mechanism bind

[Review C644 r1](reviews/review-RE-C644-r1.md) · [Review C643 r2](reviews/review-RE-C643-r2.md) · [C644 closure](reviews/archive/RE-C644/closure.json) · [C644 final plan](reviews/archive/RE-C644/task-plan-r1.md) · [C644 reports](reviews/archive/RE-C644/iteration-reports.md) · [2954 worn-set gates](evidence/rl5-c644-r1-worn-set-gates-bagged-inclusion-20261222.json) · [2955 381 enables 297](evidence/rl5-c644-r1-381-enables-bagged-297-20261222.json) · [Hero card](replay/hero_card.py) · [Save reader](replay/save_reader.py) · [Item stats](replay/item_stats.py)

**RE-C644 closed PARTIAL at revision 1 with two counted starts
(2954-2955, both completed legs; eight ceiling starts surrendered
at the early r1 boundary review the plan pre-registered on
acceptance/boundary).** 2954 audited the retained 2797 probe under
the canonical attribute order (the current port matches the 2797
frame exactly; factors vs the 2953 E2 base are level 20/7, raw con
8/10 at displayed 12 both, worn set 9 records/{6,76}), pre-registered
W1-W5 before loading, and ran six fresh loads: level, raw con,
displayed con and passing/failing are each refuted as the bagged-297
discriminator (W5 vs W1 at the same displayed 12; W3 passing at 14
and W5 failing at 12 both applied), the worn-set composition is
isolated, and a W5 F5 resave proves 297 stays bagged while its row
applied (placement and effects separate). 2955 bracketed the enabler
by fresh loads - worn {265,233,155,702} absent, {922,381,236}
present, then 236 alone absent, 381 alone PRESENT, 922 alone absent -
binding for every retained point the record-specific rule that
bagged 297's rows enter exactly when 381 is worn and the con gate
passes (V2 native [8,10,20,14,9,9,11] with 381 bagged; 2800 con 3
gate fails). Worn 381's own rows never entered natively. Two P2
attempts were delivery failures proven by F5 before a material
method change made the decisive cells valid. No fix landed: the
paired-cell scan mechanism (297 kind 12 and 381 kind 14 are paired
kinds; 922 kind 9 does not enable) is named but not proven, and a
297/381 special case would be exemplar fitting. The port diverges
in both directions meanwhile (failing-bagged arm applies 297 where
the native does not; worn path applies 381 where the native never
did); on A the measured divergence stands (port
(8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11)). RE-C643's
class-15 placement rule (minimum hero level = props[11]) stays
closed; the 0x20 status-record branch stays PARKED per C630;
Training cross-record stage unobservable per C629; tick tail parked
after C631; trigger_11 PARKED per C628; capacity branch PARKED per
C627, not mixed in; product-level clock-gated template rows PARKED
per C633. G3 and G4 remain PARTIAL (G4 untouched: no
calculator/combat scope).

## Outcome

Identify the mechanism behind the record-specific sheet-effect
rule - bagged 297's rows enter exactly when 381 is worn (con gate
passing), while worn 381's own rows never enter - by statically
identifying the paired-record scan in the native sheet summation,
confirming its predictions with pre-registered both-worn and swap
fresh-load native cells, and only on a mechanism bind landing the
general fenced `hero_card` paired-scan fix with consumer acceptance
in the same outcome. N=6 (workflow default min(6, 10) for a fresh
cycle); cycle baseline 2955 preserved, review baseline 2955. One
coherent outcome; no prep-only starts (the static identification,
variant crafting and pre-registration are legs of the first start,
which also loads); no placement-path changes (placement is closed
in C643); no uid/record-specific special case; no formula fits; no
invented records; placement (groups) and sheet-effects are never
conflated - post-load placement is verified by F5 resave where a
cell's reading depends on it.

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
- **Static leg (first start, before any load).** Identify the
  sheet-effect summation's paired-record scan in Client.dll: start
  from the modifier-manager cluster mapped in C634-C640
  (FUN_14007fb0 manager, FUN_1400dec0 gate, container appender
  FUN_14050dd0/FUN_1401792c) and locate the loop that walks
  worn/backpack groups for paired kinds (297 kind 12, 381 kind 14;
  922 kind 9 unpaired) and the index arithmetic that could shift
  the scan by one paired record when a paired record is worn.
  Record, before crafting or loading: the named function(s) and
  address ranges, the exact scan semantics if bound, and the rival
  predictions each reading makes for X1/X2 and for every retained
  point (2797, 2800, 2801, 2952 V-cells, 2953 E1-E3, 2954 W1-W5,
  2955 P/Q cells, slot1 L20). If no scan is named, record the
  narrowed candidate set and proceed - the confirmatory cells may
  still refute the shift reading for this pair, but no fix may land
  without the mechanism bind.
- **Confirmatory cells (same first start unless a leg materially
  cannot finish, then a contingency start).** Craft from the E2
  base (save_editor, re-read each crafted file before loading):
  X1 both-worn - 297 worn + 381 worn at displayed con >= 14 (both
  pass their group needs 13/12, so both stay worn post-placement;
  verify by F5 resave groups in the same start); X2 swap - 297 worn
  + 381 bagged at displayed con >= 14 (297 stays worn; verify by F5).
  Pre-register the decision table BEFORE any load: the paired-shift
  reading predicts X1 contributes neither pair row beyond the base
  tuple (int 9, dex 20 on the E2-derived base) and X2 contributes
  the bagged partner's row instead of the worn 297 row (dex 22,
  int 9); enabler/worn-normal readings predict the worn rows in
  both cells (int 11 in X1/X2, dex 22 in X1 only); the current port
  predicts its own tuples, computed by its readers at
  pre-registration. Run each as a FRESH load through the proven
  route (stage slot, picker load, sheet level/con confirmed on the
  frame before relying on the readout, full seven-stat tuple
  sampled, F5 placement check, WM_CLOSE, verified reset); two
  readouts of one load are not two loads. A cell whose sheet
  level/con or F5 placement mismatches intent is INVALID - recorded
  as a delivery failure, not evidence - and is repeated inside the
  same start only after a material method change; otherwise it
  defers to a contingency start. A deviant but valid cell is
  repeated as a fresh load inside the same start before the
  analysis concludes. The Q2 configuration (381 worn, 297 bagged)
  may be reloaded inside the same session only as a positive
  session control, never as a separate objective.
- **Decision rule (fixed before loading).** The mechanism binds
  only if (a) the static leg names the scan and its semantics, (b)
  X1/X2 match that reading's predictions, and (c) the reading
  reproduces every retained point it speaks to: 2797, 2800, 2801
  (L4 = base), 2952 V-cells, 2953 E1-E3, 2954 W1-W5, 2955 P/Q cells,
  slot1 L20. If X1/X2 refute the shift reading, or the static leg
  names no scan, no fix lands and the boundary is recorded with the
  discriminating cells and the narrowed static candidates joined -
  the record-specific rule then stands as a named boundary whose
  reopening needs a named native structure.
- **Conditional paired-scan fix (same outcome, only on a mechanism
  bind).** Fenced to `hero_card`'s sheet-effect inclusion
  (`effect_source_mods` and, only if the bound scan implicates it,
  the worn path in `_gated_worn_mods`/`effective_stats`), expressing
  the general paired-scan semantics by kind/pairing - never a
  297/381 or uid special case; `_group_gated_worn_mods` and the
  class-15 placement branch are untouched. Acceptance in the same
  pass: discriminating controls RED today through the intended
  consumer (A tuple: port (8,10,22,14,11,9,11) must become the
  native (8,10,20,14,9,7,11); Q2-configuration, X1- and
  X2-configuration port tuples must match their native tuples;
  slot1 L20 and V2's worn-76 wisdom 9 unchanged as non-change
  pins); `test_hero_card`, `test_save_corpus`, `test_item_stats`
  green.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start and
   launches nothing.
2. First start (bundled): static scan identification, X1/X2
   crafting + re-read, pre-registered decision table, fresh-load
   native cells with F5 placement checks, analysis, and - only on
   a mechanism bind - the fenced general fix with acceptance.
   Contingency starts: material-change completion only (a deferred
   invalid cell, a deviant-cell repeat that could not finish in the
   first start, a fix completion, or a static deepening the first
   start's narrowed candidate set specifically names). Script,
   harness and in-session fixes live inside the start that uses
   them. Legs may span starts when identification requires it;
   starts are not quotas per question, and the confirmatory loads
   are one leg of one outcome, not separate objectives. No
   prep-only starts and no offline-substitute starts while the
   native leg is pending.
3. Early review on acceptance (mechanism bound + fix landed, or the
   boundary proven with the static candidates and discriminating
   cells joined), on a delivery failure with no material method
   change left; in any case after the sixth start above 2955
   (2961). Unused starts are surrendered at acceptance/boundary.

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
PARTIAL after this cycle in every outcome short of a mechanism bind
landed with consumer acceptance; G4 remains PARTIAL untouched
(connected progression and ending open; this cycle does not touch
calculator/combat scope); G2 remains PARTIAL with trigger_11 parked.
RL_24/P55/Diary (C8) and the retaliation route stay parked. Withdraw
root and children before updates. No authoritative or legacy writes,
no push, no game data/PNGs/saves in commits. Protect unrelated
changes.

## Accounting

Cycle baseline **2955** (RE-C644 closed PARTIAL at two counted
starts 2954-2955; eight ceiling starts surrendered at the boundary
review). Review baseline **2955** (factual STATE high-water covered
by the C644 r1 review). N = **6** (workflow default for a fresh
cycle). First possible start **2956**; review due when the sixth
start above 2955 is consumed (2961) or earlier on
acceptance/boundary. Cycle hard maximum 10 unique starts.

## Close rule

COMPLETED only if the static leg names the paired scan, X1/X2 match
its predictions as fresh loads, the reading reproduces every
retained point it speaks to (2797, 2800, 2801, 2952 V-cells, 2953
E1-E3, 2954 W1-W5, 2955 P/Q cells, slot1 L20), and the general
fenced paired-scan fix lands with consumer acceptance at the named
points (A tuple becomes native (8,10,20,14,9,7,11); Q2/X1/X2 port
tuples match native; slot1 L20 and V2 worn-76 unchanged), with no
placement-path change and no uid special case. PARTIAL otherwise -
the scan unnamed, X1/X2 refuting the shift reading, or the only
route forward beyond them - the mechanism then stays a named
boundary with the static candidates and variant readouts recorded,
and the gate parks (reopening only on a native structure named by
other static/runtime evidence). No rival families beyond the named
scan and its retained rivals, no invented records, no formula
fits, capacity branch not mixed in, no repeat of the 2954/2955
cells without a changed factor.

Count failed and interrupted starts against the hard maximum. Repair
local problems and pivot within scope. Stop immediately for safety,
STOP or a pause.

Record `begin` before substantive work; retain evidence, clean up,
update STATE/NEXT, finish and commit locally.
