# Review RE-C646 r1 - the census named the second pair 380/330 and the pre-registered S1/S2 fresh loads refuted the generic-kind reading (330's row never enters with the enabler 380 worn), proving the 297/381 rule pair-specific on the only two candidate pairs the saves offer, so no fix landed and the mechanism gate parks: close RE-C646 PARTIAL at one counted start (2957; starts 2958-2960 surrendered at this early boundary review) and open successor RE-C647/G4 on a genuinely different direction (one admitted spell entry's cast-to-effect-to-pool-write chain through its real consumer, census-selected with a kill criterion), N=4

**Verdict: ACCEPT 2957 as executed and recorded within its stated scope,
with the qualifications below (the crafted cells use slot2.sav as base
rather than the planned E2 base - a deviation recorded before loading,
forced by the pair's absence from E2, with no records invented; the
predicted tuples in the evidence/preregistration are in port canonical
order while `attributes_08` is in sheet-draw order, wisdom before
intelligence per the 2954 audit - under the correct ordering the native
S1/S2 tuples equal the base unchanged, and the S1=S2 equality itself is
order-independent evidence that wearing the enabler changed nothing).
Decide close_partial: RE-C646 closes PARTIAL at revision 1 (one unique
counted start 2957; interval starts 2958-2960 surrendered at this early
boundary review, which the r1 plan pre-registered on
acceptance/boundary). The r1 COMPLETED branch fails on every conjunct -
no generic replication on a second pair (S1 refutes it), no
cell-following bind (the leg was not run and its bind path needed a
statically named scan data flow that the C645 static leg did not
produce), and no fix with consumer acceptance exists. The PARTIAL
branch fires on the plan's own terms: "substitution refuting the
generic reading (pair-specific boundary)" - the mechanism then stays
a named boundary and the gate parks, reopening only on a named native
structure. Continuing 2958-2960 unchanged was rejected: every remaining
same-branch cell either re-tests the refuted generic reading or refines
the parked boundary without a fix path. An in-cycle r2
(revise_approach/extend_budget) was considered and rejected, as in the
C644/C645 r1 reviews: the useful remaining work replaces the outcome
(a different G3 gap or a G4 direction), and the plan's close rule
pre-registers exactly this park shape with no further same-branch
successor. G3 as a milestone remains PARTIAL; G4 remains PARTIAL
untouched by C646.**

## What is actually achieved (2957)

- Census (`runs/re-2957/census-output.txt`, script
  `runs/re-2957/census-paired-family.py`) over the paired family
  (kinds 11/12/13/14, base slots 0-9) named exactly one second pair:
  enabler 380 (kind 14, no sheet rows, need con 11) + partner 330
  (kind 13, wisdom +2 row (11,2), need con 9), both present in slot2
  (level 14, displayed con 12). The pair is absent from the E2 base
  (only 265/297/381 there), so the cells were crafted from slot2.sav,
  which natively contains the pair - recorded deviation, no records
  invented. No other candidate pair with an observable row exists in
  these saves (330 is the sole kind-13 record; 371 is the only other
  rowless kind-14 enabler and has no partner).
- Pre-registered S cells (`runs/re-2957/r1-preregistration-S.json`,
  written before loading, rival tuples by the port's readers):
  S1 (380 worn, 330 bagged, fresh load, sheet gate verified, F5
  placement verified 380 worn/330 bagged) read native
  [8,12,19,14,7,9,11] in sheet-draw order - 330's wisdom row never
  entered with the enabler worn, so the generic-kind prediction
  (partner row enters iff the enabler is worn, wisdom 9) is REFUTED.
  S2 (both bagged) read the identical tuple, the predicted control.
  The current port already predicts both cells (passing bagged 330
  is excluded by `effect_source_mods`; worn 380 is rowless), so this
  pair shows no port divergence - the divergence remains confined to
  the 297/381 pair (A fixture).
- The cell-swap leg was not run. That is accepted, not a gap in the
  execution: the r1 decision rule makes a generality bind require
  cell-following behaviour PLUS the six-cell scan's data flow
  statically named into the Server summation, and the C645 static leg
  named aggregators and candidates (FUN_120683a8, FUN_12079d60,
  FUN_1202d984, FUN_120688f0, FUN_1207a2a8) but no data flow. No swap
  outcome obtainable without that named flow could complete the cycle
  (record-following is PARTIAL by the rule; cell-following without
  the named flow does not meet conjunct (a)). The swap parks with the
  mechanism gate on the same reopening condition.
  `evidence/rl5-c646-r1-second-pair-pair-specific-20261222.json`
  (commit 49257734b2).

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle protocol), STATE header through
Iteration 2957 and its sole NEXT (2957 done line), LOOP, the r1
TASK_PLAN incl. its decision and close rules, REPORTS 2957 (archived
verbatim to `reviews/archive/RE-C646/iteration-reports.md`, sha256
recorded in the receipt, byte-identical to the pre-reset active file;
final r1 plan archived to `reviews/archive/RE-C646/task-plan-r1.md`,
likewise byte-identical - its sha256 020090dc… matches the C645
receipt's recorded next-plan hash), GLOBAL_PLAN, USER_ACTIONS,
`reviews/workflow-status.json` and `re_workflow.py status` (RE-C646
r1, N=4, one counted start 2957, review pending on the early
boundary), the C645 r1 review and C645-to-C646 receipt/closure as
format precedent, the 2957 evidence file in full, the census output,
the S pre-registration, and the retained samples in
`runs/re-2957/samples-2957.json` (both `attributes_08`/`attributes_c0`
tuples independently re-read: S1 = S2 = [8,12,19,14,7,9,11]).
Reviewer spot check on the consumer: `hero_card.effect_source_mods`
admits a backpack record only when it fails its group requirement
and passes its own con word; 330 bagged at displayed con 12 passes
its need (9) and is excluded, worn 380 contributes no rows - so the
port predicts the native S1/S2 tuples, while on the A fixture it
still applies worn 381 where the native never does (port
(8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11)). Tuple-order
qualification: `attributes_08` is sheet-draw order (wisdom before
intelligence, 2954 audit of `replay/hero_attributes.py`
ATTRIBUTE_TAGS); the evidence's predicted tuples are in port
canonical order, so value-by-value comparison must use the sheet
ordering - the refutation (wisdom stays 7 with the enabler worn) and
the S1=S2 equality hold under either ordering. Owner gate:
`runs/opencode-control/owner.json` names session 01a29631…; STOP
absent (both verified by the reviewer). Limits: the reviewer did not
recount cell provenance hashes or re-run the F5 placement readings
beyond the evidence record and retained screenshots list, did not
re-run tests, game or builds. The parent runs checks after the
owners finish.

Discriminating-power note (why close rather than spend 2958-2960
here): the hypothesis the cycle existed to test - that the paired
rule generalizes by kind - is now refuted on the only second pair
the saves contain, with a pre-registered rival table, fresh loads,
sheet gate verified and F5 placement verified. The remaining
same-branch discriminators (cell swap, further 297/381 cells) cannot
change the fix verdict without a statically named scan data flow,
which is a different evidence type than another native cell: the
gate parks until a named native structure appears, and the next
outcome must be genuinely new work, not a seventh sheet-effect cycle
(C644-C646 spent ten starts refining this one boundary).

## Labels

- Native/captured (proven, recorded scopes): the census naming
  380/330 as the sole second paired-family pair in base slots 0-9
  (2957); the S1/S2 fresh-load tuples with sheet gate and F5
  placement verified (2957); the joined pair-specific boundary over
  every retained point (2797, 2800, 2801, 2952 V, 2953 E, 2954 W,
  2955 P/Q, 2956 X, 2957 S).
- Calculated/port: `effect_source_mods` unchanged; the port matches
  native on the 380/330 cells and still diverges on the A fixture
  (applies worn 381 where the native never does). UNKNOWN: the
  mechanism (pair-specific set logic vs an unnamed stream condition),
  any generalization beyond the two tested pairs, and the cell-vs-
  record following question, which parks with the named-flow
  reopening condition.
- PORT_ONLY throughout for the port's sheet values; no parity claim
  for levels/classes the probe did not read.

## G4 and the successor direction

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C646: no calculator/combat scope. The parked neighbours stand as
recorded (0x20 status-record branch C630; Training cross-record
stage C629 with its consumer assertion landed in C631; tick tail
C631; trigger_11 C628; capacity branch C627, not mixed into the sheet
divergence; product-level clock-gated template rows C633).

RE-C647/G4 (prepared in this dispatch; cycle baseline 2957, review
baseline 2957, **N=4**, first start 2958, review due after 2961 or
earlier on acceptance/boundary): a genuinely different direction -
verify ONE admitted spell entry's full cast-to-effect-to-pool-write
chain end-to-end through its real consumer, instead of another
sheet-effect census. (0) Pre-begin gate: executing session equals
`owner.json` session_id before `begin`; mismatch consumes no start
and launches nothing. (1) Census leg bundled in the first start,
before any native load: join the `load_magic_entries` catalog, the
retained native fight/cast samples (formula-100 and C631 observer
records), and the two real consumers (`combat_sim` hero_spell path,
`input_play` demo-cast path) to select exactly one spell entry that
is admitted and parses, has a retained native cast sample with
observable EP/AP debit and appended effect record (effect, amount,
flags, duration), reaches a consumer path that executes it without
seeding, and is NOT already chain-pinned (the C631 tick-pinned
dark_imbecility/gods_ice_blood points are excluded as the objective;
they may serve only as non-change controls). If no entry meets every
criterion, the empty census is recorded and the cycle closes PARTIAL
at review - no same-branch successor without a new retained native
cast structure. (2) Pre-register, before any load, the predicted
chain for the selected entry computed by the port's readers (pools
before/after, appended record fields, active totals). (3) Verify:
join the retained native sample stage-by-stage (cast debit ->
effect append -> pool write -> sheet/combat totals); run one fresh
native cast through the proven owner-session route only if a needed
observable stage is missing from retained samples (sheet/pool gate
verified on the frame, WM_CLOSE, verified reset); two readouts of
one load are not two loads. (4) Land only the implicated fenced fix
(`magic_cost.resolve_cast`, `magic_entries.resolve_entry_cast`, the
combat_sim cast debit/append site, or the input_play demo-cast site -
exactly the site the divergence indicts) with red-then-green
consumer acceptance in the same pass; if the chain already verifies,
land the named-stage consumer pin (debit + append + totals for the
selected entry) instead of a change. N=4 (shortened from the default
6 for this concrete risk: the census leg may empty the selection,
and C646 precedent shows census+pre-register+verify bundles into one
start; contingencies are a material-change completion of the native
cast leg and fix/pin completion only). No prep-only starts, no
seeded records, no invented entries, no 0x20 re-apply (C630 parked:
no admitted producer), no clock-gated template rows (C633 parked),
capacity branch not mixed in, no repeat of C629-C631 tick cells
without a changed factor (the selected entry and the pool-write
stage are the changed factors). Runtime scope derives afresh from
AGENTS.md and the live STATE mode at begin; no inherited launch cap.

## User assistance

The owner record names the executing session (01a29631…) and STOP is
absent, so under standing authorization no operator action is
required for the successor's native leg. If at `begin` the executing
session differs from `owner.json`, the pre-begin gate consumes no
start and ownership transfer is the one named external dependency
(USER_ACTIONS); the gate is never bypassed. Optional user actions do
not block the successor, and `UA-C023-ATTACH` remains deferred and
optional.
