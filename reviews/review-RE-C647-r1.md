# Review RE-C647 r1 - start 2958 recorded an EMPTY census by its kill criterion, but the census enumeration omitted the retained live-formula70-73 native cast captures, which carry both the EP/AP debit and the appended effect record for dark_death_mirror (attempt71: EP 50->45, Zemfira record [0,2,80,8,-1], hover-verified aim; attempt72 second cast: clean EP-5/AP-10), an admitted catalog entry the combat_sim hero_spell consumer executes by name and no consumer test pins yet - so the kill premise is false on the full retained corpus and the honest decision is revise_approach in-cycle (r2, 2958 preserved verbatim, review baseline 2958, N=6), not a PARTIAL close on a false boundary

**Verdict: ACCEPT 2958 as executed and recorded within the sample families
it enumerated, with the material qualification that its EMPTY-census
conclusion does not survive the full retained corpus. Decide
revise_approach: RE-C647 does NOT close; it stays open as r2 with the
same outcome (one admitted entry's cast-to-effect-to-pool-write chain
verified end-to-end through its real consumer), the corrected census
selecting dark_death_mirror, cycle baseline 2957 preserved, review
baseline 2958, N=6 (workflow default min(6, 10-1 counted)), first
start 2959, starts 2958 preserved verbatim, no reporter, no close.
The r1 PARTIAL kill branch ("census empty") is rejected because its
premise is refuted below by retained raw captures: closing PARTIAL
would record a false boundary and surrender feasible verification
work. Continuing 2959-2961 unchanged was also rejected: the unchanged
r1 census definition is what produced the omission, so the plan must
be revised to name the corrected sample family and the selected
entry before any further start. An extend_budget-only revision was
rejected for the same reason - the budget was never the problem; the
census enumeration was.

## What 2958 actually established

- Catalog join is sound: 97 entries, 78 with school and base AP, all
  admitted and parsing (`replay/magic_entries.load_magic_entries`;
  reviewer re-ran the load: dict of 97, `dark_death_mirror` present
  with school DARK(5), base_ap 10, k_ap 0, base_ep 0, k_ep 5,
  aimed_cast 1, first special IDSPEC_POISON_DMG idspec_id 0,
  base_value 0, k_value 10, flags 65
  [SPECF_TIME_PERMANENT|SPECF_VALUE_CHANGE_ABSOLUTE]).
- Consumer joins are sound: `replay/combat_sim.py` hero_spell
  (lines 339-355) executes a catalog entry via
  `resolve_entry_cast`, writes pools and target effect records, and
  `simulate_battle(hero_spell='dark_boiling_blood')` proves the
  by-name, no-seeding route in tests (test_combat_sim.py:353);
  `replay/input_play.py` run_demo_cast (4973) appends via
  `demo_cast_effects`/`active_totals` (5035-5043).
- Within the three families 2958 enumerated (0x100 damage captures in
  verify-0x100-live/branch-cause/mask-origin, s55 AP-debit writer,
  C630/C631 port simulations), the EMPTY reading is correct: none of
  those families carries both observables for one entry.

## The discriminating observation the census missed

The r1 plan's census leg (b) names "the formula-100 live captures"
as a retained sample source. The formula-100 tree contains cast
captures the 2958 join table never enumerated:
`runs/formula-100/live-formula70..73/captureNN.json`, read directly
from actor effect arrays (count +0x14f4, records +0x110c stride
0x14) by drivers orchestrate70-73. Reviewer re-read the raw captures:

- Attempt71 (capture71.json, status effect_appended, hover-verified
  aim, hit pointer equal to the Zemfira placement pointer): hero
  EP/AP/LIFE 50/38/80 -> 45/13/80 (EP delta -5, the exact priced
  cost at scale 1.13, intel 11); Zemfira effn 0->1 with record
  [0, 2, 80, 8, -1]; Ilon unchanged. The identity of the spell is
  bound independently (`evidence/cast-spell-identity-20261213.json`:
  record field0=0 is IDSPEC_POISON_DMG, debits EP5/AP10 match
  dark_death_mirror's (base_AP10, k_EP5) profile, ruling out
  boiling_blood/plotnostup) and the end-to-end reading is recorded
  in `evidence/magic-cast-endtoend-live-20261215.json`.
- Attempt72 second cast (capture72.json post_final): hero EP/AP
  45/13 -> 40/3 (clean EP-5/AP-10), Ilon effn 0->1 record
  [0, 2, 80, 8, -1] - the clean AP priced-cost delta on the same
  driver pattern.
- Attempt73 (capture73.json): same first-cast shape ([0,5,80,8,-1]
  on Zemfira, EP 50->45), then the walk/combat clock trajectory
  (record decays only while the game clock runs) - a tick leg,
  not needed for selection.
- Attempt70 is the aim control: without hover verification the
  identical record landed on the hero himself (EP 50->40 for two
  debits) - proving the aim-verification requirement the r2
  fresh-cast contingency must keep.

Qualification carried into r2, not smoothed over: attempt71's
first-cast AP delta is 38->13 (-25), not the priced -10. The
pre-read (AP38) is the turn-start recompute value and the driver
sequence between pre/post reads includes book/mode navigation;
the clean priced AP deltas are attempt72's second cast (-10) and
the s29/s52 sessions (AP 23->13, EP 50->45;
`evidence/cast-cost-effective-inputs-20261213.json`). r2 must name
this as the AP-stage limit and either bind it from those retained
deltas or run the one contingency fresh cast with adjacent
pre/post reads. It does not rescue the EMPTY conclusion: an
observable EP debit (exact) plus an observable appended record on
the intended target is present in retained native samples.

Selection criteria re-checked for dark_death_mirror: admitted and
parses (above); retained native sample with observable EP/AP debit
AND appended record (attempt71/72/73); a consumer executes it
without seeding (combat_sim hero_spell by name, precedent
boiling_blood test at test_combat_sim.py:353); full chain not
already pinned end-to-end at a consumer (the resolver-level
POISON test at test_magic_entries.py:315 selects the FIRST POISON
entry, which the reviewer verified is natr_acid_cloud, not
dark_death_mirror; combat_sim pins cover boiling_blood,
gods_ice_blood and dark_imbecility - the two C631 tick points are
controls only here too). No product test names dark_death_mirror.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the closed-cycle/in-cycle revision protocols), STATE
header through its sole NEXT (2958 done line, Iteration: 2958), LOOP,
the r1 TASK_PLAN incl. census/close rules, REPORTS 2958 (archived
verbatim to `reviews/archive/RE-C647/iteration-reports-before-revision.md`,
sha256 aab85ec2..., byte-identical by cmp; final r1 plan archived to
`reviews/archive/RE-C647/task-plan-r1.md`, sha256 5a170740...,
byte-identical and matching the C646 receipt's next-plan hash),
GLOBAL_PLAN, USER_ACTIONS, `reviews/workflow-status.json` and
`re_workflow.py status` (RE-C647 r1, N=4, one counted start 2958,
review pending on the early boundary), the C646 r1 review and
C646-to-C647 receipt as close precedent, the C643 r1-to-r2 receipt
and disposition as revision precedent, the 2958 evidence file, the
2958 consumer code ranges, the catalog load (97 entries;
dark_death_mirror fields above), and the raw capture70-73 JSONs
(pre/post pools and records re-read by the reviewer, not taken from
evidence summaries). Owner gate: `runs/opencode-control/owner.json`
names session 01a29631...; STOP absent (both verified by the
reviewer). Limits: the reviewer did not re-run the native casts,
tests, game or builds, and did not recount the 97-entry catalog
beyond the load above; the parent runs checks after the owners
finish. Discriminating-power note: stale output or an unchanged
input would NOT explain attempt71 - the record appears on the
hover-verified target only, with the caster-side EP debit in the
same capture; the omission is in the census enumeration, which is
exactly what a revision receipt can correct without discarding the
2958 start.

## Labels

- Native/captured (proven, recorded scopes): attempt71's EP debit
  and appended record on the hover-verified target (2026-12-14
  capture, evidence 2026-12-15); attempt72's second-cast clean
  EP-5/AP-10 deltas; attempt73's clock-gated decay trajectory;
  s29/s52 clean EP5/AP10 debits for the same entry.
- Calculated/port: consumers unchanged; `resolve_entry_cast` POISON
  arm pinned at resolver level on natr_acid_cloud only. UNKNOWN:
  the attempt71 first-cast AP delta composition (-25 observed vs
  -10 priced; retained clean deltas bind the priced cost, the
  first-cast excess is driver-sequence contamination until r2's
  join or its contingency fresh cast binds it), spellbook grid
  geometry for the entry (open minor since 2026-12-13), and any
  chain behaviour for other entries/schools.
- PORT_ONLY throughout for port pool/record values; no parity claim
  for entries the corrected census did not select.

## G4 and the r2 direction

G4 (travel, combat, quests, ending) remains PARTIAL. RE-C647 stays
open as r2 (prepared in this dispatch; cycle baseline 2957 preserved,
review baseline 2958, **N=6**, first start 2959, review due after
2964 or earlier on acceptance/boundary): (0) pre-begin owner-session
gate as in r1. (1) Corrected census record (bundled in the first
start, before any load): the selected entry is dark_death_mirror
per the retained attempt71 sample above - recorded with catalog
fields, sample pointers (capture70-73, cast-spell-identity,
cast-cost-effective-inputs, magic-cast-endtoend-live) and the
consumer path (combat_sim hero_spell by name; input_play demo-cast
only if the divergence indicts that site). No re-census of other
entries; natr_acid_cloud's resolver pin and the C631 tick points
are non-change controls. (2) Pre-register, before any load, the
predicted chain from the port's readers (cast_costs at intel 11:
EP5/AP10; pools 50/38 -> 45/28 for a first cast from the attempt71
pre-state; appended record [0, roll(1,11), 0x50, 8, -1] on the
target; consumer totals), with rival readings named (no-debit,
debit-without-append, append-without-pool-write, AP-first-cast
contamination tuple). (3) Verify offline against the retained
captures stage-by-stage (debit -> append -> pool write -> consumer
totals via `simulate_battle(hero_spell='dark_death_mirror')`
staged with max_rounds so each stage can fail independently);
run ONE contingency fresh native cast only if the AP stage cannot
be bound from the retained clean deltas - hover-verified aim,
adjacent pre/post reads with no intervening navigation, owner
session only, WM_CLOSE, verified reset. (4) Land only the
implicated fenced fix (exactly one of magic_cost.resolve_cast,
magic_entries.resolve_entry_cast, the combat_sim cast site, or the
input_play demo-cast site) with red-then-green consumer acceptance
in the same pass; if the chain verifies, land the named-stage
consumer pin for dark_death_mirror instead. N=6 is the workflow
default min(6, 10-1 counted); unused starts surrender on
acceptance/boundary. No seeded records, no invented entries, no
0x20 re-apply (C630 parked), no clock-gated template rows (C633
parked), capacity branch not mixed in, sheet-effect mechanism gate
parked per C646. Runtime scope derives afresh from AGENTS.md and
the live STATE mode at begin; no inherited launch cap.

## User assistance

The owner record names session 01a29631... and STOP is absent, so
under standing authorization no operator action is required; the r2
offline legs need no session at all, and the contingency fresh cast
is gated by the pre-begin owner check (mismatch consumes no start).
Optional user actions do not block the revision, and UA-C023-ATTACH
remains deferred and optional.
