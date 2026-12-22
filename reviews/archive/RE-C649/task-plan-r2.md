<!-- re-plan {"cycle_id":"RE-C649","revision":2,"status":"active","type":"product integration: take the factor-free dark_boiling_blood cast (IDSPEC_HEALTH_CURRENT, no factor_pct input) through its real combat consumer - bind its EP/AP debit and target LIFE delta from a retained native cast or one pre-registered fresh native cast on a materially changed slot method (native book memory-state learned list + offline spellbook-join audit, never icon-name probing against the refuted dword-42 mask join), then land staged simulate_battle(hero_spell='dark_boiling_blood') acceptance by max_rounds truncation, or prove the pair not bindable from any reachable hero that has the entry learned and park with join tables","global_milestone":"G4","baseline_iteration":2960,"review_baseline":2961,"N":3,"latest_review":"reviews/review-RE-C649-r1.md"} -->
# RE-C649/G4 r2 - The factor-free cast completes through its real combat consumer: bind the slot producer natively, then dark_boiling_blood's debit/delta pair, accept stage-by-stage through simulate_battle

[Review C649 r1](reviews/review-RE-C649-r1.md) · [C649 r1 revision disposition](reviews/archive/RE-C649/revision-r1-to-r2.json) · [C649 r1 final plan](reviews/archive/RE-C649/task-plan-r1.md) · [C649 r1 preserved reports](reviews/archive/RE-C649/iteration-reports-before-revision.md) · [2961 census/cast failure](evidence/rl5-c649-r1-boiling-blood-census-and-cast-failure-20261222.json) · [Cast end-to-end live](evidence/magic-cast-endtoend-live-20261215.json) · [Spell identity](evidence/cast-spell-identity-20261213.json) · [Spellbook](replay/spellbook.py) · [Spells](replay/spells.py) · [Magic entries](replay/magic_entries.py) · [Combat sim](replay/combat_sim.py)

**RE-C649 r1 executed one counted start (2961, completed
census/pre-registration leg with a recorded DELIVERY FAILURE on
the one authorized native cast) and stays open as r2
(revise_approach; cycle baseline 2960 preserved, review baseline
2961, N=3, first start 2962): the explicit-family census is empty
for dark_boiling_blood over the found families (capture71
dark_death_mirror pair re-found, positive control PASS; s29/s52
not found by name, counted absent - recorded limit); catalog
bound (DARK, base_ap 20/k_ep 12, IDSPEC_HEALTH_CURRENT -25
RELATIVE flags 129; port joins spellbook mask bit 0 to the
entry); pair pre-registered before any cast (priced (13, 20);
delta 25% of current LIFE - 20 at 80, 25 at 99 -> 74; staged
simulate_battle prediction). The cast leg probed eight occupied
dark/shadow/prepared slots by name (Зеркало боли, Огненные
спирали, Жгучая пыль, Объятия смерти, Запугивание, Щит ветров,
Огненный щит, Вдохновение) - none is boiling_blood (lit «Кипящая
кровь») - so no aim and no adjacent EP/AP/LIFE pair were read; no
pin, no product change. The r1 review refuted the searched slot
source: `replay/spellbook.py` treats sheet dword 42 (Cergx slot1:
8195 = bits {0,1,13}) as the known-spells mask joined via
`replay/spells` ids, but dark_death_mirror is spell id 2, was cast
natively by this same slot1 hero in capture71, and id 2 is absent
from bits {0,1,13} - dword 42 is not the native learned list, and
`known_spells` returns a wrong list for slot1. Closing PARTIAL
now is rejected (C647 precedent): the failure is ambiguous
between not-learned-for-this-hero and wrong-source/shape probing,
and the recorded material method change (slot from the book's
memory state) discriminates. Carried parked boundaries unchanged:
POISON_DMG factor branch PARKED per C648 (no return in any
outcome); sheet-effect mechanism gate parked per C646; 0x20
status-record branch PARKED per C630; Training cross-record stage
unobservable per C629 (consumer tick assertion landed in C631);
tick tail parked after C631; trigger_11 PARKED per C628; capacity
branch PARKED per C627, not mixed in; product-level clock-gated
template rows PARKED per C633. G3 remains PARTIAL; G4 remains
PARTIAL (connected progression and ending open).

## Outcome

Make the dark_boiling_blood cast complete through its real combat
consumer with a natively bound debit/delta pair, on a slot
identified from the native learned list - or prove no reachable
hero the audit finds has the entry learned, park the entry with
the join tables, and land the bound spellbook-join correction as
the start's product outcome. One coherent outcome; no prep-only
starts (offline spellbook audit, the one native session on the
new method, join and consumer acceptance are one bundled first
start); no invented values (the staged pin's expected EP/AP/delta
must be the bound native pair, not the existing test-fixture
values carried forward unexamined); no other entry is in scope
(dark_death_mirror stays parked per C648 except as the audit's
seed control; natr_acid_cloud's resolver pin and the C631 tick
points are non-change controls); placement path, sheet-effect
inclusion (`hero_card`) and the capacity branch are untouched and
never conflated with the cast chain.

- **Pre-begin gate (consumes no start).** Before `begin`, re-read
  STATE mode, STOP, owner and workflow status, and confirm the
  executing session id equals the corrected `session_id` in
  `runs/opencode-control/owner.json` (01a29631-a674-713f-b973-51fb33ade9af
  at review time). On mismatch: do not `begin`, do not launch,
  consume no start; the ownership transfer is the one named
  external dependency (USER_ACTIONS) and work pauses at the
  pending gate - never bypass the gate and never substitute
  launcher-direct steps for the owner-gated input route. The
  offline audit leg needs no game session; the gate binds every
  start of this cycle regardless, and the contingency cast runs
  only in the owner session. Runtime scope derives afresh from
  AGENTS.md and the live STATE mode at begin; no inherited launch
  cap or offline-only limit is carried as policy.
- **Offline spellbook audit leg (first start, before any
  session).** (i) Map the eight 2961 hovered names lit->tech via
  `replay/spells` and record the native slot1 book list by entry
  id. (ii) Census sheet dword 42 and neighbouring sheet fields
  across the save corpus against retained native book/cast
  evidence (seed point: capture71 casts id 2 natively while the
  slot1 mask {0,1,13} excludes it; slot0 Vertas mask 0 is the
  empty control), naming what dword 42 actually is and where a
  port-derivable learned-list source lives - or proving no such
  source exists in port-held save state. (iii) Fix
  `replay/spellbook.py` only on a bound source: RED before through
  the `known_spells` consumer (slot1 list must include
  dark_death_mirror and match the native eight), GREEN after;
  if no bound source exists, no fix and no invented mask - the
  audit table itself is the leg's result. (iv) Decide offline,
  and record before loading, which hero/save the native session
  loads: the audit's candidate that has dark_boiling_blood in
  its native learned list if one exists, else slot1 Cergx (whose
  list the memory read will settle). The r1 census stands as
  recorded (empty over found families; s29/s52 absent-by-name
  limit carried, not reopened as a new outcome).
- **Pre-registration (carried from r1, unchanged).** Predicted
  pair at the bound inputs (intel 11, skill17 1, school_skill 1,
  hero pools 50/38, scale 1.13): priced EP13/AP20; delta = 25%
  of the target's current LIFE (20 at LIFE 80, 25 at LIFE 99 ->
  74); staged simulate_battle prediction (casts rounds 1-3
  debiting EP 50->37->24->11 with per-turn AP recompute; round 4
  EP 11 < 13 refuses and falls back to arrows). Rivals: priced-arm
  reading (bound by the fresh native pair); fixture-wrong reading
  (resolver pin values are carried fixtures - correct only to a
  bound native pair, never to a fit); refusal-is-correct (already
  falsified at fight level by test_hero_spell_boiling_blood, kept
  as the refusal-before control); not-learned reading (native
  memory list lacks the entry for every reachable hero - the
  bound park outcome, with the spellbook audit as the landed
  correction).
- **Native cast leg (same first start, only on the new method).**
  Exactly one fresh cast, slot identified from the book's
  memory-state learned list (entry ids read from the native
  server-row/book structure the capture71 drivers use), never by
  icon-pixel name probing: book -> dark tab -> the memory-list
  boiling-blood slot -> CAST -> hover-verified click on Ilon
  (hit pointer equal to Ilon's placement pointer, the capture71
  gate), adjacent pre/post reads of hero EP/AP and Ilon LIFE with
  NO navigation between the reads (the capture71/72 first-cast AP
  excess in C647 is the contamination failure mode). Owner
  session only per the pre-begin gate; WM_CLOSE; verified reset
  with baseline hashes matching. If the memory list proves the
  entry unlearned for the loaded hero and no audit candidate has
  it learned, no cast is attempted: the missing observable is
  then a hero that has the entry learned, named exactly, and the
  entry parks. Two reads of one cast are not two casts; a second
  delivery failure (unverified aim, missing adjacent pair) is
  recorded as such and restarted only on a further recorded
  material method change.
- **Consumer acceptance leg (same bundled first start).** On a
  bound pair: join stage-by-stage against the fresh native
  observables, then land the staged pin through
  `simulate_battle(hero_spell='dark_boiling_blood')` by
  max_rounds truncation: refusal-before (hero EP < 13 falls back
  to arrows), priced cost (13, 20), per-cast debit with AP turn
  recompute, target LIFE write at 25% of current LIFE (first cast
  99->74), pools in the result, and no appended effect record (the
  HEALTH_CURRENT arm is a pool write, not a record append) - each
  stage asserted separately. RED before any consumer fix is
  recorded through the intended consumer whenever a fix is
  implicated; GREEN after, with test_magic_entries,
  test_magic_cost and test_combat_sim green and the
  dark_death_mirror chain pin, natr_acid_cloud pin and C631 tick
  points unchanged as non-change controls. Fix only the implicated
  site on a bound divergence; if the consumer already reproduces
  the bound pair, the staged pin itself is the acceptance (the
  C631 shape) and no product code changes beyond the spellbook
  leg. On the not-learned outcome: no pin, no fixture re-pin; the
  spellbook audit/fix acceptance (known_spells consumer) is the
  landed product result.
- **Decision rule (fixed before the cast).** The cycle is
  COMPLETED at the r2 review if the debit/delta pair is bound by
  the fresh native cast on the memory-list method AND the staged
  simulate_battle acceptance passes against the bound values with
  non-change controls intact (a refuted pre-registered prediction
  corrected to the bound pair still completes if the staged
  acceptance then passes; silently re-pinning fixture values does
  not). If the memory list bounds the entry as not learned in
  every reachable hero the audit found, the cycle closes PARTIAL
  at the review with the census/audit/join tables, the spellbook
  correction (or its proven absence), and the exact missing
  observable (a native EP/AP/LIFE pair from a hero that has
  dark_boiling_blood learned) named, and the entry parks. A
  second delivery failure on the new method likewise closes
  PARTIAL at the review unless a further material method change
  is recorded with a named discriminator. No second cast on
  icon-name probing; no same-branch return to the POISON_DMG
  factor in this cycle in any outcome.

## Work

1. Pre-begin gate (above) at every start of this cycle: owner
   session confirmed before `begin`; mismatch consumes no start
   and launches nothing.
2. First start (bundled): offline spellbook audit (name map,
   dword-42 census, bound-source fix or proof of none, session
   hero decided and recorded), then one native session on the
   memory-list method (cast only if the list carries the entry),
   stage-by-stage native join, and staged simulate_battle
   acceptance or the bound not-learned park - with non-change
   controls. Contingency starts: material-change completion only
   (a consumer-fix completion, a second-hero cast on a recorded
   material change, a rival-reading pivot recorded before the
   start). Script, harness and in-session fixes live inside the
   start that uses them. Legs may span starts when they
   materially cannot finish together; starts are not quotas per
   question, and the confirmatory cast is one leg of one outcome,
   not a separate objective. No prep-only starts and no
   offline-substitute starts while a verification leg is pending.
3. Early review on acceptance (bound pair with staged consumer
   acceptance, or the not-learned boundary bound by the memory
   list with audit tables recorded), on a second delivery failure
   with no further material method change; in any case after the
   third start of this interval (2964). Unused starts are
   surrendered at acceptance/boundary. N=3 (smaller than the
   workflow-default 6) is deliberate for the concrete risk of a
   second delivery failure: the bundled first start is expected
   to decide, and the two contingency starts exist only for
   recorded material-change completions.
