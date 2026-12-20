# RE-C599 · G2 · 2026-12-20 · close partial

**Close r4 at 10/10 starts; select RE-C600 r1/G4, N=6.** This implements
[the interval decision](review-RE-C599-r5.md), not a fifth revision.
[Final plan](archive/RE-C599/task-plan-r4.md) · [Reports](archive/RE-C599/iteration-reports.md) · [Closure](archive/RE-C599/closure.json).
2724 was research-only; 2725–2733 were reported completed. Count the late
2725 and 2731 markers once each. No unfinished, failed or interrupted start.
The report outcomes do not imply that the joined acceptance passed.

## What the player can do

In the calculated Journey, right-click selects a speaker without moving.
[Production](../replay/input_play.py#L10331-L10404) checks identity and position
against one current row set, updates the choice and selector, and refuses
actor selection during motion. Go opens Kotar's dialogue. After farewell,
[Inventory and Journal](../evidence/rl5-journey-earned-consumers-20261220.json)
show money ×1000, the bracelet ×1 and the dated entry «Дорога в Марвию».
Travel to L1_2 and the priest conversation work on this route. The separate
[try-on comparison](../tests/test_training_tryon.py#L654-L698) now checks values
and element identity after Training for both original lists (10 worn, 124
backpack) at both sizes. This is the same loaded state, not save restoration
or a transfer between Journey and RL_5. All are withdrawn Tk, PORT_ONLY;
no native comparison. The final two starts added verification, not gameplay.

## Corrections that govern reporting

- 2731 samples immediate refusal but [issues Go again](../tests/test_journey_actor_marker.py#L916-L937).
  The separate safety route does not trace the original timer chain. No one
  route follows that same walk after refusal through a confirmed close while
  comparing both selectors, frame, step events, owners, party, overrides,
  requests and Diary from before exit selection. Do not join runs as proof.
- 2732: [Take precedes the first Diary read](../tests/test_journey_actor_marker.py#L1003-L1091).
  [Recorded progress](../runs/journey-map-acceptance/live-timer-second-go.json)
  is index 0 → 3 on the installed motion; a second Go retired the sampled
  timer and registered a replacement at step 0/11 from (3678,463). Timer
  IDs are local. Only 568 was offered at 5224 and dismissal was asserted.
  Diary 482 matches from arrival through close, **not across travel**.
  The test allows either Go outcome and does not count every callback,
  step or page open. Exactly-once execution remains unproved.
- 2733: [Button-1 driver](../tests/test_journey_actor_marker.py#L1093-L1152)
  uses Kotar, the exit and priest without issuing Go. The [14 planned steps](../runs/journey-map-acceptance/direct-left-click.json)
  distinguish approach from reopening. 5224 offered only 568. The driver
  invoked it and sampled the same Diary, not a closed page. `go_invoked`
  is a constant, not an independent invocation counter.

## Successor

The initial harness gap was overcome, but splitting controls across starts
left the decisive sequence unobserved. Keep the next interaction and its
refusal in one production run. No measured speedup or optimization case.
[Ordinary Training refusals](../replay/skirmish_ui.py#L386-L409) replace the
result with a wait instruction. Preserve the resolved action alongside the
round, owner, AP/LIFE and next legal action through handover. Compare actual
labels to the model and execute the advertised action at both viewer sizes.
This addresses C2/C5, not a renamed Journey extension. No user action needed.
The idle draw remains unsourced; do not extend the expired night window.
Default must ensure pending C599 review, verify the transition, align STATE
at 2733, activate and complete C599 reporting before another start.
