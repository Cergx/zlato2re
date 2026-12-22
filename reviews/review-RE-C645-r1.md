# Review RE-C645 r1 - the static leg named no paired scan and the pre-registered X1/X2 cells refuted the worn-normal, current-port and paired-shift readings (297's row enters iff 381 is worn, 381's own rows never), so no mechanism bound and no fix landed: close RE-C645 PARTIAL at one counted start (2956; nine ceiling starts surrendered at this early boundary review) and open successor RE-C646/G3 on a generalization discriminator (a second paired-kind pair by census, or a cell swap at an L20 base), N=4

**Verdict: ACCEPT 2956 as executed and recorded within its stated scope,
with the qualifications below (the static-leg record was written before
crafting/loading and names aggregators plus presentation-side candidates
but binds no scan semantics; the X cells were pre-registered before
loading with rival tuples computed by the port's readers, each ran as a
fresh load with the sheet gate verified, and the retained sample tuples
match the evidence cells exactly on the reviewer's independent re-read).
Decide close_partial: RE-C645 closes PARTIAL at revision 1 (one unique
counted start 2956; nine ceiling starts surrendered at this early
boundary review, which the r1 plan pre-registered on
acceptance/boundary). The r1 COMPLETED branch fails on every conjunct -
no scan was named, X1 matches none of the three rival predictions, X2
refutes both remaining readings, and no fix with consumer acceptance
exists. The PARTIAL branch fires on the plan's own terms: "the scan
unnamed, X1/X2 refuting the shift reading" - the mechanism then stays
a named boundary and the gate parks, reopening only on a native
structure named by other static/runtime evidence. Continuing unchanged
through 2961 was rejected: the r1 contingency starts authorize only
material-change completion and a static deepening of the narrowed
candidates, and X1/X2's own F5 readings show both cells collapsed
post-load onto the already-bound Q2/E2 configurations (297 re-bagged
by the native in both), so further same-pair cells would re-test
placement-normalized shapes, not the mechanism. An in-cycle r2
(revise_approach) was considered and rejected for this decision, as in
the C644 r1 review: the remaining useful route replaces the method
(generalization/cell-following discrimination, not scan naming) and
the plan's close rule pre-registers exactly this park shape. G3 as a
milestone remains PARTIAL; G4 remains PARTIAL untouched.**

## What is actually achieved (2956)

- Static leg (`runs/re-2956/static-leg-record.json`, recorded before
  any crafting or loading): the modifier manager `FUN_14007fb0`
  aggregates a ctx record list per effect id and the Server summation
  `FUN_14057cf0` sums 0x14 records - both consume an already-built
  list, neither selects. Client candidates are doll draw loops
  (`FUN_1202d53c`/`FUN_1202d984`), a paired-item price adder
  (`FUN_1201c8dc`) and six-cell equipment scans
  (`FUN_120683a8`/`FUN_12079d60`), plus bitmask selections
  (`FUN_120688f0`/`FUN_1207a2a8`). No loop was found walking
  worn/backpack groups for paired kinds with a one-record index shift:
  scan semantics NOT bound, narrowed candidate set recorded
  (FUN_120683a8, FUN_12079d60, FUN_1202d984, FUN_120688f0,
  FUN_1207a2a8). No data flow from any named candidate into the sheet
  summation was established.
- Pre-registered X cells (`runs/re-2956/r1-preregistration-X.json`):
  X1 (297 and 381 crafted worn, displayed con 14, fresh load, sheet
  gate verified) read native [8,14,20,14,7,11,11] - worn 297's int+2
  applied (11), worn 381's dex+2 did not (20). That matches **none**
  of the three predictions: worn-normal/current-port predicted dex 22,
  paired-shift predicted int 9. X2 (297 crafted worn, 381 bagged,
  displayed con 14) read [8,14,20,14,7,9,11] - neither applied,
  refuting worn-normal (int 11) and the corrected paired-shift
  prediction (bagged partner's dex 22). Qualification: the recorded
  R3 X2 tuple in the pre-registration was built from worn rows only
  and omits the bagged partner's dex+2; the evidence file discloses
  this erratum itself, and the X2 refutation of the shift reading
  rests on the corrected R3 prediction (dex 22, int 9), not the
  recorded tuple (which the native tuple happens to equal).
- F5 placement readings (evidence-recorded; screenshots
  `runs/re-2956/f5-X1.png`/`f5-X2.png` retained): the native returns
  crafted-worn 297 to the backpack in both cells, so post-load X1 is
  the Q2 configuration (297 bagged + 381 worn) and X2 is the E2
  configuration (both bagged). The joined rule over every retained
  point is therefore unchanged and still record-specific: 297's row
  enters iff 381 is worn (con gate passing), regardless of 297's own
  group; 381's own rows never enter. No effect-path change landed,
  correctly: without a mechanism bind any fix would be exemplar
  fitting on the sole observed pair.
  `evidence/rl5-c645-r1-paired-scan-static-narrowed-20261222.json`
  (commit 1209aa29e7).

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle protocol), STATE header through
Iteration 2956 and its sole NEXT (2956 done line), LOOP, the r1
TASK_PLAN incl. its decision and close rules, REPORTS 2956 (archived
verbatim to `reviews/archive/RE-C645/iteration-reports.md`, sha256
recorded in the receipt, byte-identical to the pre-reset active file;
final r1 plan archived to `reviews/archive/RE-C645/task-plan-r1.md`,
likewise byte-identical - its sha256 also matches the C644 receipt's
recorded next-plan hash), GLOBAL_PLAN, USER_ACTIONS,
`reviews/workflow-status.json` and `re_workflow.py status` (RE-C645
r1, N=6, one counted start 2956, review pending on the early
boundary), the C644 r1 review and C644-to-C645 receipt/closure as
format precedent, the 2956 evidence file in full, the static-leg
record, the X pre-registration, and the retained samples in
`runs/re-2956/samples-2956.json` (both `attributes_08`/`attributes_c0`
tuples match the evidence X1/X2 cells exactly). Reviewer spot check
on the consumer: `hero_card.effect_source_mods` still implements the
failing-backpack arm and the worn path still applies worn 381 where
it passes the con word gate - the port therefore predicts dex 22 in
X1 where the native reads 20, and the measured A divergence stands
(port (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11)). Owner gate:
`runs/opencode-control/owner.json` names executing session
01a29631…; STOP absent (both verified by the reviewer). Limits: the
reviewer did not recount cell provenance hashes or F5 resave groups
(no resave files are retained in `runs/re-2956/` - only the F5
screenshots - so the placement readings are accepted as recorded),
did not re-run tests, game or builds; the sampler's proxy_level
(21 in these cells) is unreliable per the evidence's own limits.
The parent runs checks after the owners finish.

Discriminating-power note (why close rather than spend 2957-2961
here): on this pair the hypothesis space is now exhausted - every
named reading (worn-normal, current port, paired shift) is refuted,
and X1/X2 post-load shapes duplicate Q2/E2, so no further 297/381
cell without a changed factor can distinguish a generic kind scan
from pair-specific set logic or a cell-following artefact: 297/381
remain the only paired-kind records in these saves. The two
discriminators that could change the verdict - a *different* pair
(census-chosen, substituted into the proven crafted-save route) and
a cell-position swap at a base where 297 genuinely stays worn
(slot1-derived L20, where resaves keep both records worn at
con >= 13) - are a new outcome with a census kill criterion, scoped
as successor RE-C646 below, not r1 contingency starts.

## Labels

- Native/captured (proven, recorded scopes): the static-leg candidate
  narrowing with aggregator/selection roles as recorded (2956); the
  X1/X2 fresh-load tuples with sheet gate verified (2956); the joined
  record-specific rule over every retained V/E/W/P/Q/X point; worn
  381's own rows absent in every observed cell; crafted-worn 297
  re-bagged by the native at load in both X cells (F5 readings,
  recorded scope).
- Calculated/port: `effect_source_mods` unchanged; the port applies
  worn 381 where the native never does and failing bagged 297 where
  the native does not in the minimal-set cells. UNKNOWN: the
  mechanism (generic paired scan vs cell-following six-cell artefact
  vs pair-specific logic vs another stream condition), every
  generalization beyond the 297/381 pair, and why crafted-worn 297
  is re-bagged at L7/displayed 14 while slot1 resaves keep it worn
  at con >= 13.
- PORT_ONLY throughout for the port's sheet values; no parity claim
  for levels/classes the probe did not read.

## G4 and the successor direction

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C645: no calculator/combat scope. The parked neighbours stand as
recorded (0x20 status-record branch C630; Training cross-record
stage C629 with its consumer assertion landed in C631; tick tail
C631; trigger_11 C628; capacity branch C627, not mixed into this
question; product-level clock-gated template rows C633).

RE-C646/G3 (prepared in this dispatch; cycle baseline 2956, review
baseline 2956, **N=4**, first start 2957, review due after 2960 or
earlier on acceptance/boundary): test generality, not scan naming.
(0) Pre-begin gate: executing session equals `owner.json` session_id
before `begin`; mismatch consumes no start and launches nothing.
(1) Census leg bundled in the first start, before crafting: over all
item templates and retained saves, find other paired-kind records
(the 297 kind-12 / 381 kind-14 pairing family) with observable sheet
rows and group needs satisfiable at a craftable displayed-con point.
If none exists, that empty census is recorded and leg (2) falls back
to leg (3) only - the second-pair route is then closed, not retried.
(2) Second-pair cells, only if the census names a pair:
pre-register generic-kind vs pair-specific predictions (generic:
partner row enters iff the enabler record is worn, enabler's own
rows never; pair-specific: only 297/381 show the pattern), craft
E2-derived variants substituting the candidate pair for 297/381
(uid swaps re-read before loading), run each as a fresh load through
the proven route with sheet level/con confirmed and F5 placement
checked in the same start; a deviant but valid cell is repeated as a
fresh load inside the same start. (3) Cell-following discriminator
at an L20 slot1-derived base where 297 genuinely stays worn
post-load (verified by F5): swap the worn cells of 297 and 381
(pre-registered record-following vs cell-following predictions). If
post-load placement normalizes the swap away, the cell is INVALID as
designed - recorded as such, not evidence - and the mechanism gate
stays parked. (4) Fix only on a bind: generic replication on a
second pair (or cell-following behaviour plus a statically named
scan data flow) AND the joined rule reproducing every retained point
(2797, 2800, 2801, 2952 V, 2953 E, 2954 W, 2955 P/Q, 2956 X, slot1
L20) - then land the general kind-based (never uid) fenced
`hero_card` inclusion fix with consumer acceptance in the same pass
(A port tuple becomes native (8,10,20,14,9,7,11); Q2/X1/X2 and any
second-pair port tuples match native; slot1 L20 and V2 pins
unchanged; red-then-green through the intended consumer). A
pair-specific outcome lands no fix and strengthens the boundary: no
further same-branch successor without a named native structure.
N=4 (shortened from the default 6 for this concrete risk: the census
leg may empty the second-pair route, and 2956 precedent shows the
bundled census+craft+pre-register+loads+analysis fits one start;
contingencies are an invalid-cell repeat after a material method
change and fix completion only). No prep-only starts, no formula
fits, no invented records, no placement-path changes, capacity
branch not mixed in, no repeat of the 2954-2956 cells without a
changed factor. Runtime scope derives afresh from AGENTS.md and the
live STATE mode at begin; no inherited launch cap.

## User assistance

The owner record names the executing session (01a29631…) and STOP is
absent, so under standing authorization no operator action is
required for the successor's native leg. If at `begin` the executing
session differs from `owner.json`, the pre-begin gate consumes no
start and ownership transfer is the one named external dependency
(USER_ACTIONS); the gate is never bypassed. Optional user actions do
not block the successor, and `UA-C023-ATTACH` remains deferred and
optional.
