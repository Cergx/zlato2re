# RE-C597 r1 → r2 · G6 · 2026-12-20 · revise_approach

**Early review: materially invalidated scope, not a budget extension.**
The [previous night](review-RE-C596.md) ended under R10 with zero game
sessions. Its restriction on 2705 belonged to that window. The [new mandate](../runs/night-autonomy-20261220/strategist-assignment-1.md)
changes how we assess an action in the Viewer: follow a supported training
command to its displayed consequences and return of control, not an unbound
native wear reader. N12 remains unresolved; no old prerequisite was met by
changing plans. Keep the cycle open. The r1 files match the C596 activation
hashes. STATE is 2704, REPORTS has neither starts nor reports and workflow
status is review_pending, with no pending reporting. [Disposition](archive/RE-C597/revision-r1-to-r2.json):
zero starts, no range, both baselines 2704, N=5, hard cap ten. No reporter.

## Why this handover

- In `replay/input_play.py`, `lmb_attack_click` consumes a visible target
  through the same `run_skirmish_attack` as the button. In `replay/skirmish_ui.py`,
  `walk_tick` can hand an exhausted move to `_start_npc_turn`, also used by
  End turn. The Viewer scheduler advances that run. This is not a request
  to implement those controls again.
- `replay/combat_sim.py:skirmish_action` contradicts its “Never passes”
  docstring: a real debit to zero in a continuing fight drains `_cycle_turns`
  **before return**. `SkirmishUI._attack` then calls `finish` on the combined
  events, and `_start_hero_attack` rejects a changed round/current/training
  tuple. [INFERENCE] A reachable last-AP shot can therefore skip both the
  hero presentation and the stepped reply. A refusal, a shot leaving AP and
  a killing shot are different paths. Do not repair this with a replay of
  already resolved NPC damage or an extra End turn.
- `tests/test_skirmish_viewer_path.py` supplies visible-body click/button
  comparisons, an eight-shot victory without walking, and a stepped automatic
  **walk** handover. They are useful controls, not evidence that a real walk
  leaves exactly the shot price with a valid target. Establish that through
  the bound consumer first. This review inspected source, not a running Tk
  session. No new observed defect, gameplay, native parity or timing claim.

Prior descriptor work could not decide the final frame. Repeating it or
splitting the two buttons into separate fixes would obscure the common
boundary. Preserve the synchronous caller and the single turn generator.
Check the command that actually works after handback, not just a label.
No measured performance blocker or reason to optimize; reuse focused hidden
routes. Keep launcher and post-combat ownership as successor candidates, not
conditions for this result. No user action needed. The [new window](../runs/night-autonomy-20261220/session.json)
ends at **09:24:17Z** without extension, including review and reporting.
