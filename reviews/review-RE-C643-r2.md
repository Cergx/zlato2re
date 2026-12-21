# Review RE-C643 r2 - the class-15 placement rule is bound as minimum hero level = props[11] and the fenced relocation fix landed with consumer acceptance (2952); the contingent effect leg recorded its boundary with the 2797 contradiction joined and the effect path unchanged (2953) - the r2 close rule's COMPLETED branch fires: close RE-C643 COMPLETED at eight counted starts (2946-2953, two ceiling starts surrendered on acceptance) and open successor RE-C644/G3 on the sheet-effect inclusion rule, N=6

**Verdict: ACCEPT 2952-2953 as executed and recorded within their stated
scopes, with the qualifications below (2952's V1-V7 are all valid
through the proven 2951 F5 oracle - fresh picker load per cell, sheet
level confirmed on the frame, slot0 checked against its state
immediately before each F5, every resave differing from its variant
input - and the fix landed in the same start behind a control proven
RED under a narrow reintroduction and green after; 2953 pre-registered
E1/E2/E3 before any load, repeated the non-reproducing E2 cell as a
fresh load, and correctly left `hero_card`'s effect path unchanged
because the simple worn-only rule is contradicted by one retained
point). Decide close_completed: RE-C643 closes COMPLETED at revision
2 (eight unique counted starts 2946-2951 r1 + 2952-2953 r2; two
ceiling starts surrendered on acceptance under the r2 plan, which
pre-registered this review on acceptance and the close in every
outcome). The r2 close rule's COMPLETED branch is met element by
element: (1) the V1-V7 table binds a stated placement rule -
per-item minimum hero level = props[11] for class 15 - reproducing
every placement point it speaks to over the raw groups (L7 keep-6/
bag-76, slot1 L20 both worn, all seven valid V-cells); (2) the
fenced port fix landed with consumer acceptance at the named points
(L6/L7/L18 drop, L19 keep, L20 non-change); (3) the contingent
effect leg's boundary is recorded with the retained contradictions
joined (2797 joined as a non-reproducing point, 2800 control, 2951
bagged-76 absence). Closing PARTIAL would deny (1) and (2), which are
proven; the effect-layer divergence that remains is a genuinely
different outcome (which records contribute sheet effects), taken up
by successor RE-C644/G3 below - G3 as a milestone remains PARTIAL.
An in-cycle r3 was rejected: the placement outcome is closed, and
the effect rule needs its own probe-plus-fix outcome with a fresh
budget, not the two ceiling starts left here. G4 remains PARTIAL
untouched (no calculator/combat scope in this cycle).**

## What is actually achieved (2952-2953, on the r1 base 2946-2951)

- Iteration 2952 (completed, bundled placement leg): V1-V7 through
  the proven F5 oracle. V1 A at L18 -> 6 worn, 76 bag; V2 A at L19 ->
  both worn; V3 76-only at L7 -> 76 bag; V4 [76, 6] order at L7 ->
  76 bag, 6 worn; V5 A again as a fresh load -> [6], 76 bag (2951
  repeated); V6 A at L7 with displayed attention 20 -> 76 bag; V7
  item 6 only at L6 -> 6 bag. The bound rule: class-15 placement =
  minimum hero level = props[11] (76: word 19, relocated at L18 and
  kept at L19; 6: word 7, relocated at L6 and kept at L7). The
  attention rival (props[11] as attention requirement) is refuted
  by V2, V6 and V7 jointly; alone/order/pair do not change it. The
  fenced fix landed in the same start: `replay/item_stats.py`
  exposes `min_level` for header 15 from the ONE parser;
  `hero_card._group_gated_worn_mods` gains the hero level as an
  explicit class-15 branch via `_class15_min_level`
  (`_group_requirement` stays None for class 15, sheet-effect
  inclusion unchanged); `save_reader._relocate_wear_gate` supplies
  `xp_to_level(core['xp'])`. Acceptance: the new control
  (`test_load_time_class15_min_level_gate`) is RED under a narrow
  reintroduction (`set() != {76}`) and green after; `test_hero_card`
  18 OK, `test_item_stats` 7 OK, `test_save_corpus` 25 OK;
  `load_hero_inventory(A)` now worn [6] with 76 bagged (was
  [6, 76]), `hero_card(A)` unchanged, slot1 L20 keeps both
  accessories. `evidence/rl5-c643-r2-class15-placement-bind-20261221.json`
  (commit 03880f4fb5).
- Iteration 2953 (completed, contingent effect leg): E1/E2/E3
  pre-registered in `runs/re-2952/preregistration-effect-leg-2953.json`
  before any load, joining 2797 / 2800 / 2951. Native readouts
  (display order str, con, dex, attn, wis, int, luck): E1 (L20,
  76 bagged) -> no wisdom effect, native = port (8,10,20,14,7,9,11),
  so the level term does not reach bagged 76; E2 (displayed con 12,
  failing backpack 297) -> no int+2, repeated as a fresh load with
  the same result - the retained 2797 point (file-edit-bagged 297
  contributes int+2 at displayed con 12) did NOT reproduce twice;
  E3 (displayed con 3) -> no effects, matching the 2800 control.
  The simple rule "sheet effects come only from records that remain
  worn after the placement gate" fits every r2 cell (including V2:
  worn 76 gives wisdom 9 at L19) but is contradicted by the one
  retained 2797 point, so it is NOT exactly bound; `hero_card`'s
  effect path is unchanged and the boundary is recorded with the
  contradiction joined, as the plan allows. Measured product
  divergence on A stays: port (8,10,22,14,11,9,11) vs native
  (8,10,20,14,9,7,11). E4-con13 was crafted but not loaded
  (non-discriminating). Session closed, disposable reset verified
  (`baseline_hashes_match: true`).
  `evidence/rl5-c643-r2-effect-leg-boundary-20261221.json`
  (commit 059f7f5077).

Carried from r1 without change (accepted in the r1 review): the
0x08 gate ported, edge-corrected and aligned at every consumer
(2947/2949/2950 - correct, inert on real data); 2946's resave sweep
INVALID as input copies; 2948's failed vtable attempt,
research-only, late starts in 2948/2950 disclosed; 2951's F5 oracle
proven. No 0x08 work ran in r2, as ordered.

What is NOT achieved: the sheet-effect inclusion rule is not bound.
Whether a load-relocated or file-bagged failing record contributes
sheet effects is unresolved: every r2 cell says no contribution,
one retained point (2797, on its own base save at L20 with 297
moved worn->backpack by file edit) says int+2 at displayed con 12,
and 2953's E2 did not reproduce it on the A-derived base.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle protocol), STATE header through
Iteration 2953 and its sole NEXT (2952/2953 entries), LOOP, the r2
TASK_PLAN incl. its close rule, REPORTS 2946-2953 (archived verbatim
to `reviews/archive/RE-C643/iteration-reports.md`, sha256 recorded in
the receipt, byte-identical to the pre-reset active file; final r2
plan archived to `reviews/archive/RE-C643/task-plan-r2.md`, likewise
byte-identical), GLOBAL_PLAN, USER_ACTIONS,
`reviews/workflow-status.json` (RE-C643 revision 2, N=4, counted
starts 2946-2953, review pending on acceptance), the C643 r1 review
and the C642-to-C643 receipt/closure as format precedent, both
2952/2953 evidence files in full, and the 2797 evidence
(`evidence/rl5-c618-effect-source-census-and-probe-20261221.json`).
Reviewer spot checks on the port (commit 03880f4fb5):
`item_stats.load_item_stats` exposes `min_level` only for header 15
(props[11]); `hero_card._class15_min_level` /
`_group_gated_worn_mods(..., level)` has the explicit class-15
branch and `_group_requirement` stays None for class 15;
`save_reader._relocate_wear_gate` supplies `xp_to_level(core['xp'])`
inside its fail-open wrapper, with the discriminating test calling
directly so the wrapper cannot mask rule errors. Owner gate:
`runs/opencode-control/owner.json` names the executing session
01a29631… (corrected in 2946); STOP absent. Limits: the reviewer did
not recount V-cell provenance hashes, re-run tests, game or builds;
the parent runs checks after the owners finish.

## Labels

- Native/captured (proven, recorded scopes): the class-15 placement
  table V1-V7 over raw groups through the F5 oracle (2952); slot1
  (L20) wears both 6 and 76 (retained native save); the r2
  sheet-effect cells E1/E2/E3 and V2's worn-76 wisdom 9 (2952/2953);
  the 2797 probe point retained as recorded, not reproduced (2953).
- Calculated/port: the placement fix is in the port and inherits to
  every `load_hero_inventory` consumer; the effect path is
  unchanged, so the measured A divergence stands - port
  (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11): the port
  applies raw-worn 76 and failing backpack 297/381 where the native
  applies only item 6's worn rows. UNKNOWN: the exact sheet-effect
  inclusion rule for bagged/failing records (the 2797 contradiction
  and what distinguishes its base/configuration from E2).
- PORT_ONLY throughout for the port's sheet values; no parity claim
  for levels/classes the V-table did not read (header 17 shares the
  parser branch but is unmeasured natively).

## G4 and the successor direction

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C643: no calculator/combat scope. The parked neighbours stand as
recorded (0x20 status-record branch C630; Training cross-record
stage C629; tick tail C631; trigger_11 C628; capacity branch C627,
not mixed into this question; product-level clock-gated template
rows C633).

RE-C644/G3 (prepared in this dispatch; cycle baseline 2953, review
baseline 2953, N=6, first start 2954, review due after 2959 or
earlier on acceptance/boundary): bind the sheet-effect inclusion
rule for records that do not stay worn - load-relocated class-15
records and failing backpack records generally. (0) Pre-begin gate:
executing session equals `owner.json` session_id before `begin`;
mismatch consumes no start and launches nothing. (1) First start,
bundled: audit the retained 2797 probe offline (its base save,
file-edit move, sheet sampler and points in `runs/re-2797/`), craft
single-factor variants that differ from the 2953 E2 configuration in
exactly one named factor (base save / worn set carried into the
load, file-bagged vs load-relocated origin of 297, displayed-con
point), pre-register the decision table before any load, and run
each variant as a fresh load through the proven route in the same
start; a deviant cell is repeated as a fresh load inside the start
before analysis concludes. (2) Only on an exact bind reproducing
every retained point the rule speaks to (2797 as reproduced or as
explained-refuted by the single-factor cells, 2800, 2801 L4 = base,
2952 V-cells, 2953 E1-E3, slot1 L20), land the fenced `hero_card`
effect-path fix in the same outcome with consumer acceptance
(A's port tuple becomes the native (8,10,20,14,9,7,11); slot1 L20
and V2's worn-76 wisdom 9 unchanged; red-then-green discriminating
control through the intended consumer). No prep-only starts, no
formula fits, no invented records, no placement-path changes (the
placement rule is closed), capacity branch not mixed in. Runtime
scope derives afresh from AGENTS.md and the live STATE mode at
begin; no inherited launch cap.

## User assistance

The owner record names the executing session (01a29631…) and STOP is
absent, so under standing authorization no operator action is
required for the successor's native leg. If at `begin` the executing
session differs from `owner.json`, the pre-begin gate consumes no
start and ownership transfer is the one named external dependency
(USER_ACTIONS); the gate is never bypassed. Optional user actions do
not block the successor, and `UA-C023-ATTACH` remains deferred and
optional.