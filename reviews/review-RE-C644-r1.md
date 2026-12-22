# Review RE-C644 r1 - the single-factor route bound a record-specific rule (bagged 297 enters iff worn 381 is present) and refuted level/con/passing, but the paired-scan mechanism is unproven so no fix landed: close RE-C644 PARTIAL at two counted starts (2954-2955; eight ceiling starts surrendered at this early boundary review) and open successor RE-C645/G3 on static mechanism identification plus pre-registered both-worn/swap confirmatory cells, N=6

**Verdict: ACCEPT 2954-2955 as executed and recorded within their stated
scopes, with the qualifications below (2954 pre-registered W1-W4 before
loading, ran six fresh loads through the proven route with sheet
level/con confirmed per cell, repeated W3 identically, and F5-proved
in W5 that 297 stays bagged while its row applied; 2955's two failed
P2 attempts are correctly recorded as delivery failures proven by a
verified F5 - the retained samples show those attempts still read the
old W5 state - and after a material method change the decisive cells
P2/P3/Q2 are frame-verified). Decide close_partial: RE-C644 closes
PARTIAL at revision 1 (two unique counted starts 2954-2955; eight
ceiling starts surrendered at this early review, which the r1 plan
pre-registered on acceptance/boundary). The r1 COMPLETED branch is
not met: no exact general rule landed and no fenced fix with consumer
acceptance exists. The PARTIAL branch fires on the plan's own terms -
the discriminating cells exhausted the named single factors (level,
raw/displayed con, passing/failing, worn-set membership down to the
single record 381) without a general bind, and the only route forward
identifying the paired-cell scan mechanism lies beyond those cells.
Continuing unchanged through 2959 was rejected: the r1 contingency
starts authorize only deferred-invalid/deviant-repeat/fix completion,
and no fix is landable on the current bind. An in-cycle r2
(revise_approach) was considered and rejected for this decision: the
remaining work replaces the method (static identification of the
sheet-summation scan) and the target (mechanism, not further
single-factor cells), which is the r1 close rule's park/reopen shape -
the gate parks and reopens on a native structure named by static
evidence, taken up by successor RE-C645/G3 below with a fresh budget.
G3 as a milestone remains PARTIAL; G4 remains PARTIAL untouched.**

## What is actually achieved (2954-2955)

- Iteration 2954 (completed, bundled audit + discriminators): the
  retained 2797 frame re-read under the canonical attribute order
  (`replay/hero_attributes.py`) matches the current port exactly
  ([8,12,20,14,9,11,11] sheet order); factors vs the 2953 E2 base are
  level 20/7, raw con 8/10 (displayed 12 both) and worn set 9
  records/{6,76}, 297 bagged in both. W1-W5 pre-registered
  (`runs/re-2952/r1-2954-preregistration.json`, rival tuples computed
  by the port's readers) before loading; six fresh loads (proven
  picker route, sheet level/con confirmed before each readout, W3
  repeated as a fresh load with identical result): W1 (L20)
  [8,12,20,14,9,9,11], W2 (con 8) [8,10,20,14,7,9,11], W3 (full set)
  [8,14,20,14,7,11,11], W4 (con 13) [8,15,20,14,7,9,11], W5 (full set,
  con 8, displayed 12) [8,12,20,14,7,11,11]. Level, raw con,
  displayed-con point and passing/failing are each refuted as the
  discriminator (W5 vs W1 at the same displayed 12 separates them;
  W3 passing at 14 and W5 failing at 12 both applied). The W5 F5
  resave proves 297 stays bagged while its row applied - placement
  and sheet effects are separate, never conflated. No effect-path
  change. `evidence/rl5-c644-r1-worn-set-gates-bagged-inclusion-20261222.json`
  (commit 47cd64bded).
- Iteration 2955 (completed, enabler bracketing): fresh loads shrink
  the worn-set factor to one record - worn {265,233,155,702} -> 297
  absent; {922,381,236} -> present; then 236 alone absent, 381 alone
  PRESENT, 922 alone absent. Joined rule for every retained point:
  bagged 297's rows appear exactly when 381 is worn (and the con gate
  passes) - 2797/W3/W5/P3/Q2 present with 381 worn; E1-E3/V1-V7/
  W1/W2/W4/P2/Q1/Q3 absent with 381 bagged (V2 native
  [8,10,20,14,9,9,11]); 2800 absent at displayed con 3 regardless.
  Worn 381's own rows (dex +2) never appeared natively in any cell.
  The paired-cell scan hypothesis (297 kind 12 and 381 kind 14 are
  paired kinds; 922 kind 9 does not enable) is named but not proven,
  so no fix landed: a 297/381 special case would be exemplar fitting.
  `evidence/rl5-c644-r1-381-enables-bagged-297-20261222.json`
  (commit debf0507e7).

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle protocol), STATE header through
Iteration 2955 and its sole NEXT (2954/2955 done lines), LOOP, the
r1 TASK_PLAN incl. its close rule, REPORTS 2954-2955 (archived
verbatim to `reviews/archive/RE-C644/iteration-reports.md`, sha256
recorded in the receipt, byte-identical to the pre-reset active
file; final r1 plan archived to
`reviews/archive/RE-C644/task-plan-r1.md`, likewise byte-identical),
GLOBAL_PLAN, USER_ACTIONS, `reviews/workflow-status.json` (RE-C644
r1, N=6, counted starts 2954-2955, review pending on the early
boundary), the C643 r2 review and C643-to-C644 receipt/closure as
format precedent, both 2954/2955 evidence files in full, the
2954 pre-registration, and the retained sample tuples in
`runs/re-2952/samples-2954.json` / `samples-2955.json` (the two
invalid P2 attempts read the old W5 tuple exactly, corroborating
their delivery-failure recording; the final P2/P3/Q1/Q2/Q3 tuples
match the evidence cells). Reviewer spot check on the consumer:
`hero_card.effect_source_mods` still implements the refuted
failing-bagged arm (worn + failing backpack records passing the
word + level//4 con gate) and the worn path still applies worn 381 -
the port is therefore wrong in both directions against the r1 cells
(applies 297 where the native does not in E2/W1/W2/W4; applies 381
where the native never did), and the measured A divergence stands
(port (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11)). Owner
gate: `runs/opencode-control/owner.json` names executing session
01a29631… (corrected in 2946); STOP absent. Limits: the reviewer did
not recount cell provenance hashes, re-run tests, game or builds;
the parent runs checks after the owners finish.

Discriminating-power note (why close rather than spend 2956-2959
here): both-worn and swap cells on this pair (297 worn + 381 worn;
297 worn + 381 bagged at displayed con >= 14) can separate a
paired-index-shift from a 381-enables-297 set logic *for this pair*,
but 297 and 381 are the only paired-kind records in these saves, so
no behavioral cell on them can distinguish a generic paired scan
from pair-specific set logic or prove the mechanism - only static
identification of the sheet summation can. Those cells therefore
belong in the successor, pre-registered against the static reading,
not spent as further r1 contingency starts.

## Labels

- Native/captured (proven, recorded scopes): the W1-W5 single-factor
  cells and W3 fresh-load repeat (2954); the W5 F5 placement/effects
  separation (2954); the P2/P3/Q1/Q2/Q3 bracketing cells with
  P2/P3/Q2 frame-verified (2955); the joined record-specific rule
  over every retained V/E/W/P/Q point; worn 381's own rows absent in
  every observed cell.
- Calculated/port: `effect_source_mods` unchanged; the port applies
  failing bagged 297/381 and worn 381 where the native applies
  neither in the minimal-set cells, and the worn-only arm is refuted
  in the 381-worn cells. UNKNOWN: the mechanism (paired-cell scan
  index shift vs pair-specific logic vs another stream condition)
  and every generalization beyond the 297/381 pair.
- PORT_ONLY throughout for the port's sheet values; no parity claim
  for levels/classes the probe did not read.

## G4 and the successor direction

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C644: no calculator/combat scope. The parked neighbours stand as
recorded (0x20 status-record branch C630; Training cross-record
stage C629; tick tail C631; trigger_11 C628; capacity branch C627,
not mixed into this question; product-level clock-gated template
rows C633).

RE-C645/G3 (prepared in this dispatch; cycle baseline 2955, review
baseline 2955, N=6, first start 2956, review due after 2961 or
earlier on acceptance/boundary): identify the mechanism behind the
record-specific rule, then confirm it natively, then fix generally
only on a mechanism bind. (0) Pre-begin gate: executing session
equals `owner.json` session_id before `begin`; mismatch consumes no
start and launches nothing. (1) Static leg bundled in the first
start: identify the sheet-effect summation's paired-record scan in
Client.dll (the modifier-manager cluster mapped in C634-C640) -
the loop over worn/backpack groups for paired kinds and its index
arithmetic - by decompilation/dsm, naming the exact rival
predictions before any load. (2) Confirmatory native cells,
pre-registered before loading against those predictions and the
retained rivals: X1 both-worn (297 worn + 381 worn at displayed
con >= 14, both passing their group needs, post-load placement
verified by F5 in the same start) and X2 swap (297 worn + 381
bagged at displayed con >= 14), each a fresh load through the
proven route with sheet level/con confirmed, a deviant valid cell
repeated as a fresh load in the same start; a paired-shift reading
predicts X1 contributes neither pair row beyond the base tuple and
X2 contributes the bagged partner's row (dex) instead of the worn
297 row (int), while enabler/worn-normal readings predict the worn
rows in both cells. (3) Only on a mechanism bind (static scan
identified AND X1/X2 matching its predictions AND every retained
point reproduced), land the general fenced `hero_card` paired-scan
fix - never a uid special case - with consumer acceptance in the
same outcome (A port tuple becomes native (8,10,20,14,9,7,11);
Q2-configuration, X1- and X2-configuration port tuples match their
native tuples; slot1 L20 unchanged pin; red-then-green
discriminating control through the intended consumer). If the static
leg cannot name a scan, X1/X2 may still refute the shift reading for
this pair; either way no fix lands without the mechanism bind and
the boundary is recorded with the discriminating cells joined. No
prep-only starts, no formula fits, no invented records, no
placement-path changes, capacity branch not mixed in. Runtime scope
derives afresh from AGENTS.md and the live STATE mode at begin; no
inherited launch cap.

## User assistance

The owner record names the executing session (01a29631…) and STOP is
absent, so under standing authorization no operator action is
required for the successor's native leg. If at `begin` the executing
session differs from `owner.json`, the pre-begin gate consumes no
start and ownership transfer is the one named external dependency
(USER_ACTIONS); the gate is never bypassed. Optional user actions do
not block the successor, and `UA-C023-ATTACH` remains deferred and
optional.
