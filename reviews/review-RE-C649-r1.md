# Review RE-C649 r1 - start 2961 completed the census and pre-registration legs but its one authorized native cast was a recorded DELIVERY FAILURE (eight dark slots probed by name, none boiling_blood, no EP/AP/LIFE pair read); the review refutes the slot source the leg searched by - the port's spellbook dword-42 mask join excludes dark_death_mirror (spell id 2), which this same hero cast natively in capture71 - so the failure is ambiguous and a recorded material method change distinguishes it: revise in-cycle to r2 (N=3, first start 2962), no close, no second cast on the old method

**Verdict: ACCEPT 2961 as executed and recorded, with one material
correction below. Decide revise_approach: RE-C649 stays open as r2
(cycle baseline 2960 preserved, review baseline 2961, N=3, counted
start 2961 preserved verbatim; first start 2962, review due after
2964 or earlier on acceptance/boundary). Closing PARTIAL now is
rejected: the r1 decision rule closes on "a delivery failure with
no material method change left", and one is left - recorded in the
2961 evidence itself before this review ("locate the slot from the
book's memory state or prepare the spell into a quick slot first,
instead of probing icon pixels") - and it discriminates live
hypotheses the current evidence cannot (below). Continuing under
the unchanged r1 plan is rejected: its cast leg names the
census-verified slot from the port spellbook join, and that join is
refuted as the learned-list source, so the route as written would
repeat the failed probe. No pin landed and no product code changed
in 2961, correctly: with no bound native pair there was nothing to
pin against, and the pre-registered prediction was recorded before
the cast, not fitted after it.

## What 2961 actually established

- Census (explicit families, capture71 positive control PASS): the
  0x100 captures 70-73 carry dark_death_mirror casts and no
  boiling_blood EP/AP + LIFE pair; the s54/s55 AP-debit evidence,
  the endtoend-live evidence and the cost-inputs evidence carry no
  boiling_blood pair. The census is therefore empty for this entry
  over the found families, and the control proves the census can
  see a retained pair when one exists (the C647 r1 omission guard).
  Limit, recorded by 2961 and not hidden: s29/s52 were not found by
  name under runs/ or evidence/ and count as absent families, so
  the emptiness claim covers the found families only; the reviewer
  likewise found no s29/s52 artifact. This does not weaken the
  decision below, which does not depend on reopening the census.
- Catalog and pre-registration stand and are reused by r2 unchanged:
  DARK, base_ap 20/k_ep 12, aimed, special IDSPEC_HEALTH_CURRENT
  -25 RELATIVE (flags 129); priced (13, 20) at the bound inputs
  (intel 11, skill17 1, school_skill 1, pools 50/38, scale 1.13);
  delta = 25% of current LIFE (20 at 80, 25 at 99 -> 74); staged
  simulate_battle prediction (casts rounds 1-3, EP 50->37->24->11,
  round 4 EP 11 < 13 refuses to arrows). The fight-level execution
  of this prediction already exists as a test
  (`test_hero_spell_boiling_blood`: first cast dmg 25, Ilon
  99->74, pools (11, 26)); what is missing is the native bound pair
  underneath it and the staged pin, exactly as the plan said.
- The cast leg is a delivery failure, honestly recorded as such and
  not evidence: book opened in a slot1 combat session, eight
  occupied slots probed by name (Зеркало боли, Огненные спирали,
  Жгучая пыль, Объятия смерти, Запугивание, Щит ветров, Огненный
  щит, Вдохновение) - none is boiling_blood - so no CAST, no aim,
  no adjacent EP/AP/LIFE reads. Session closed (WM_CLOSE), tree
  reset verified against baseline.

## Correction: the searched slot source is refuted (reviewer check)

2961's spellbook note reads: port joins Cergx slot1 sheet dword 42
= 8195 = bits {0,1,13} via `replay/spells` id to dark_boiling_blood,
and the native book did not corroborate it. The reviewer re-read
the consumer and the spell table: `replay/spellbook.py` treats
dword 42 as the known-spells bitmask, joining bit -> spell id ->
`replay/spells` entry. Id 0 = dark_boiling_blood (lit «Кипящая
кровь»), id 1 = dark_control_last, id 13 = elem_brick_wall - and
id 2 = dark_death_mirror (lit «Зеркало боли»). Capture71 is this
same slot1 hero casting dark_death_mirror natively (hero EP
50->45, Zemfira record appended, aim hover-verified). A known-list
mask of bits {0,1,13} excludes id 2, which the native book plainly
holds and casts; so dword 42 is not the native learned list (it
may be a prepared/today subset or another sheet field), and
`known_spells` as ported returns a wrong list for slot1. Two
consequences the delivery failure cannot separate: (a) Cergx has
not learned boiling_blood, so no verified slot exists for this
hero; (b) the entry is learned but the mask-guided icon probing
was looking in the wrong source/shape (prepared row, another
page, memory list). The name probe itself was discriminating for
display names - «Кипящая кровь» is not among the eight hovered
names - so (b) would need a placement the probe never reached,
not a misread name. Only a memory-state read of the native
learned list (entry ids, the server-row structure the capture71
drivers already read) distinguishes (a) from (b); icon pixels
cannot, and a stale mask or a different field order would pass
the 2961 probe exactly as observed.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the in-cycle revision protocol), STATE header
through its sole NEXT (Iteration: 2961, 2961 done line), LOOP,
the RE-C649 r1 TASK_PLAN (outcome, decision rule, bundled first
start), REPORTS 2961 (archived verbatim to
`reviews/archive/RE-C649/iteration-reports-before-revision.md`;
r1 plan archived to `reviews/archive/RE-C649/task-plan-r1.md`,
sha256 12589575..., matching the RE-C648-to-RE-C649 receipt's
next-plan hash), GLOBAL_PLAN incl. Current strategy, USER_ACTIONS
(C649 block), `reviews/workflow-status.json` and
`re_workflow.py status` (RE-C649 r1, N=6, counted [2961], review
pending on the delivery-failure boundary, starts 2962-2966
remaining under r1), the C648 r1 review/closure and the
RE-C647-r1-to-r2 revision receipt/disposition as precedent, the
2961 evidence file, and the actual consumer/producer chain:
`replay/spellbook.py` (dword-42 join), `replay/spells` ids 0/1/2/13
with lit names, `tests/test_magic_entries.py`
test_dark_boiling_blood_entry/test_cast_costs_boiling_blood,
`tests/test_combat_sim.py` test_hero_spell_boiling_blood, and
`runs/formula-100/live-formula71/capture71.json` (the id-2 cast).
Owner gate: `runs/opencode-control/owner.json` as corrected names
session 01a29631-a674-713f-b973-51fb33ade9af; STOP absent (both
verified). Limits: the reviewer did not re-run the native session,
tests or builds (2961 changed no code or tests; the parent runs
checks after the owners finish), did not re-probe the book, and
did not census save-corpus dword-42 values - that audit is the
r2 first start's offline leg, precisely because its outcome
decides the native session shape.

## Labels

- PROVEN_STATIC (recorded scope): the catalog fields, the priced
  (13, 20) and the 25%-of-LIFE delta reading from
  `resolve_entry_cast`; the refutation of dword 42 as the
  known-spells mask, from the id-2 cast in capture71 against bits
  {0,1,13}.
- Calculated/port: `simulate_battle(hero_spell='dark_boiling_blood')`
  executes the chain at fight level (existing test, pools (11,26),
  Ilon 99->74); no staged native-bound pin exists, and
  `known_spells` returns the wrong list for slot1.
- UNKNOWN (parked until r2 discriminates): whether any reachable
  hero has boiling_blood in the native learned list, and hence
  the native EP/AP/LIFE pair. Reopening needs the memory-state
  list read, not another icon probe.

## The r2 revision (prepared in this dispatch)

Same outcome, materially changed cast method, smaller interval
for the concrete second-delivery-failure risk (N=3; review due
after 2964 or earlier on acceptance/boundary). (0) Pre-begin
owner gate as inherited (mismatch consumes no start). (1) First
start bundled, offline audit before any session: map the eight
2961 hovered names lit->tech via `replay/spells`; census dword 42
and neighbouring sheet fields across the save corpus against
retained native book/cast evidence (capture71 id 2 present-native/
absent-mask is the seed point); name what dword 42 is and where
the port-derivable learned-list source lives, or prove none
exists in port-held save state - fixing `spellbook.py` only on a
bound source, RED before through `known_spells`, GREEN after
(slot1 list must include dark_death_mirror and match the native
eight names). (2) Same start, one native session on the new
method: read the book's memory-state learned list (entry ids) in
the owner session; if boiling_blood is listed for the loaded
hero, cast it on the capture71 route (hover-verified aim, hit
pointer gate, adjacent pre/post EP/AP/LIFE reads, no navigation
between reads, WM_CLOSE, verified reset); if the audit identified
a different save/hero that has the entry learned, that recorded
choice is the session's hero instead - decided offline, before
loading, never guessed from a snapshot. If the native list proves
the entry unlearned in every reachable hero the audit found, no
cast runs: that is the bound boundary, the entry parks with the
join tables, and the spellbook-join fix/audit is the start's
landed outcome. (3) Join and acceptance in the same start: on a
bound pair, staged `simulate_battle` acceptance by max_rounds
truncation (refusal-before, priced (13,20), per-cast debit, LIFE
write 99->74, pools, no appended record), each stage independent,
non-change controls intact (dark_death_mirror chain pin,
natr_acid_cloud, C631 tick points); on no pair, no pin and no
fixture values re-pinned. Contingency starts only: consumer-fix
completion, or a second-hero cast on a recorded material change.
No second cast on icon-name probing; no same-branch return to the
POISON_DMG factor (C648 parked); sheet-effect mechanism gate,
0x20 branch, capacity branch and clock-gated rows stay parked and
unmixed. Runtime scope derives afresh from AGENTS.md and the live
STATE mode at begin; no inherited launch cap. The r2 review
closes the cycle honestly unless a bound pair plus an unfinished
bound consumer fix needs the remaining ceiling.

## User assistance

The owner record as corrected names session 01a29631... and STOP
is absent, so under standing authorization no operator action is
required; the r2 offline audit needs no session and its one
contingency cast runs only in the owner session under the
pre-begin gate (mismatch consumes no start). Optional user
actions do not block the revision, and UA-C023-ATTACH remains
deferred and optional.
