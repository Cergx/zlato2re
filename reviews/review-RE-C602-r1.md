# RE-C602 · 2026-12-20 · r1 interval review

**Verdict: accept r1's outcome and extend the cycle to r2 (`extend_budget`).**
Both planned player-visible edges are covered in the withdrawn RL_5 Training
viewer at 1280x720 and 1440x1040: the last hero shot line survives every NPC
response stage, and the busy refusal names a possible battle end instead of
promising a return. It is achieved at 2 of 6 starts, so this is an early
acceptance review, not a budget review. The cycle stays open: the next
bounded item - the cast chain per spellbook entry, the remaining P0 magic
item in [the audit roadmap](../docs/GLOBAL_AUDIT_2026-12-13.md) - is more
useful than closing now, and the two starts remain counted.

Baseline **2753**, review baseline **2753**, N=6, two completed reports
**2754-2755**, none failed, interrupted, unfinished or research-only.
**2755's start was recorded late after the work** and is counted once; the
same process defect occurred at 2747 and 2753. It is this session's own
defect, not a product defect, and r2's first item must record `begin`
before substantive work.

## Per-iteration verdicts

### [2754](../evidence/rl5-shot-retained-through-npc-response-20261220.json) - accept

RED first at 1280x720: after the hero shot the first NPC stage details held
only the wait text and the wear detail; `hero attack vs ilon: hit 20
(LIFE 79, AP 0)` was gone, and every later stage replaced it too. The fix
keeps the last publication carrying a hero attack line (`_retain_shot`),
appends it to later details, replaces it on a new shot and clears it at
response finish or Training end. GREEN in all eight button/LMB busy/quiet
runs at both sizes for every recorded stage (approach, decide, walking, hit,
finish), with the compact line still naming the stage and the final model,
NPC events and transition counts unchanged. Limits stated by the record:
one sample per Tk update (value-level, no pixel capture) and the lethal NPC
response path is not covered by this iteration.

### [2755](../evidence/rl5-busy-label-conditional-20261220.json) - accept with qualifications

The busy label during an NPC turn now reads `... it may end the battle -
control returns to the hero only if it does not`. Non-lethal drives at both
sizes show it and still return the hero in round 3. The clocked lethal drive
at both sizes shows the same label with hero LIFE 11 before the killing
packet, keeps the existing held `hero down ... restored` result and exactly
one automatic restore. The matched busy/quiet assertions of the same run
(final model including positions and both RNG states, ordered NPC events,
transition counts) stay equal, so plan item 4 is covered at the sample
level.

Qualifications, all visible in the record or the plan:

- The lethal label was read **before** the killing packet, not during the
  death hold. It proves the wording at the busy attempt, not the label
  while the result is held; the hold message is the pre-existing one.
- Item 4's transition counts and stage retention are sampled once per Tk
  update. This is value-level equality, not exactly-once at the executor,
  and there is no pixel capture - the plan's own limits say the same.
- Everything is deterministic PORT_ONLY hidden-Tk comparison. No native
  draw, turn or spellbook behavior is established.

## Cycle outcome

`completed` for r1 at the recorded sample level: reproduce/retain (RED
first), readable retention, conditional label and matched equality are all
covered by 2754-2755. The cycle remains open with eight starts left in the
hard maximum. G4 stays PARTIAL: this does not establish native parity,
exactly-once presentation, a second executed spell effect or general
spellbook support.

## Next coherent outcome

**RE-C602 r2/G4, N=6, review baseline 2755:** the per-entry cast chain in
the same offline viewer. Enumerate the loaded save's ordered spellbook
entries and pre-cast inputs, then for each entry in a fresh Training
session require either an executed cast matching the independent projection
(EP/AP debit, LIFE effect, alive, mirror, one index advance, installed line)
or an explicit projection refusal with unchanged state and index - never
count a refusal as an executed effect. Record the cast control's selector
rows as present or explicitly absent. Busy refusal keeps the choice for
each entry. Offline PORT_ONLY, hidden Tk, both sizes; the projection shares
`resolve_entry_cast` and draw 0 is deterministic, so this is not a native
draw or general spellbook proof. C8 stays parked.
