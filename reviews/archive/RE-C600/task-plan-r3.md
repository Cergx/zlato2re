<!-- re-plan {"cycle_id":"RE-C600","revision":3,"status":"active","type":"offline PORT_ONLY RL_5 Training turn feedback","global_milestone":"G4","baseline_iteration":2733,"review_baseline":2739,"N":4,"latest_review":"reviews/review-RE-C600-r2.md","decision":"revise_approach","preserved_iterations":[2734,2735,2736,2737,2738,2739],"cycle_hard_max":10,"next_iteration":2740,"review_by_iteration":2744,"review_by_exclusive":true,"review_due_after_iteration":2743,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C600 r3/G4 — Whose turn is it after the shot?

[Interval review](reviews/review-RE-C600-r2.md) · [r2 plan](reviews/archive/RE-C600/task-plan-r2.md) · [Six preserved reports](reviews/archive/RE-C600/iteration-reports-r2-to-r3.md)

**Same player outcome.** In RL_5 Training the player can read the last
result, round, acting side, AP and LIFE after a shot or refused order.
They know when to wait and can execute the indicated action on each normal
return. Waiting does not guarantee survival.

**Why revise.** The shot result survives a refusal. The joined driver used
a body click only for the first shot at 1280×720, with no preview opt-in
on the button route. Nondecreasing samples can miss a start or a replay.
The retreat to (55,70) stopped at (60,75), spending 26 AP down to zero.
The hero lived and moved in round 3, but that does not show that End turn
started the response. The compared snapshot precedes the next order.

## Follow two turns in one battle

1. **Run both routes through the installed viewer.** At 1280×720 and
   1440×1040 run full Training in withdrawn `--play rl_5`, busy and quiet
   for each pair: Attack button **with** `--training-route-preview`, visible
   Ilon body LMB **without** it. Use the [dedicated flag mapping](tests/test_skirmish_viewer_path.py#L9014-L9023)
   in the [joined driver](tests/test_skirmish_viewer_path.py#L9092-L9143).
   Check actual hover and preview. Bind `ctx['movement']` before repaint.
   Reacquire Ilon from the settled installed image and its camera for
   **both** clicks, including after the first response. If the camera is
   missing, trace the compose/install binding and record the precise gap;
   neither a button fallback, an unintended walk nor a separate test passes.
2. **Make guidance follow admission.** Follow resolved events and pools
   from `replay/combat_sim.py` through `replay/skirmish_ui.py` to
   `replay/input_play.py`. Fix the installed text where it misleads:
   distinguish AP-zero pending handover from a playable hero turn and an
   announced NPC turn from an executed action. Keep actor, target and
   result alongside the wait reason. Do not promise control after a lethal
   response. Derive guidance from live admission, not predicted rolls.
   Compare the fitted compact line, turn indicators, hover hint and
   accessible scrollable details with independent live state at each
   publication. Check fit beside the controls at both sizes. A model
   `allowed` flag is not an instruction the player can see.
3. **Observe what actually starts the second response.** Reach 12 AP with
   real orders, shoot to zero for one ammo and wait through the stepped
   response. Execute the indicated round-2 shot with AP left. Try a shorter
   legal retreat toward the observed stop. After settling, require a living
   active hero, positive AP, no busy action, handover or NPC run. Capture
   state before one End turn invocation and immediately after, before the
   next tick. Establish admission by a new response attributable to that
   command. Follow it to a living round-3 return in the same battle.
   Record requested and settled cells, AP, admission or refusal reason,
   response origin and outcome for each attempt. A refusal during an
   automatic response is not a successful End turn. If legal alternatives
   fail, bound the finding to those attempts and leave acceptance partial.
4. **Execute what the player saw.** On each return record the displayed
   action, target, cell and pools before a single input. Verify the actual
   settled target, position, debit and result, including the round-3 order.
   Do not try another destination just because the first order finished
   before polling. Compare busy and quiet through this effect.

## Evidence required for acceptance

- Observe action starts, frame installations and completions from before
  the first input through **both** shots and responses. Join the [installed
  PhotoImage and compose snapshot](tests/test_skirmish_viewer_path.py#L9437-L9453)
  to the battle, action, presentation record and column or movement step.
  Compare against the progression required by the producer. Detect missing,
  duplicated or replayed presentations, including consecutive duplicates;
  distinguish an unchanged hold or repaint from a new presentation. Require
  one presentation per shot and one NPC run per response in every variant.
  A constant sequence, sampled flags or monotone controller values cannot
  prove this. Show the observer catches a duplicate and a missed publication.
- During shots, NPC movement and attack, capture refused Attack, movement
  and End turn immediately before and after each attempt, before another
  tick. Refusals change feedback only. For matched admitted inputs compare
  both ordered response journals, costs, ammo, LIFE, positions, round,
  owner, AP and both RNG states before restore. No extra roll or debit.
- Keep the AP-exhausting retreat as an automatic-handover control and the
  no-retreat lethal End turn as a separate joined branch. Verify held defeat,
  exactly one automatic restore, Training off, fresh battle binding and a
  completed fresh order without stale feedback. Restart is not handback.
  Preserve victory and cancellation; an AP-left win is not a last-AP kill.
- Keep distinct traces by run, branch, size, route and refusal mode under
  `runs/`, with inputs, stage order, source identities and red/green evidence.
  Use focused `test_skirmish_viewer_path` feedback and last-AP cases plus
  adjacent `test_skirmish_ui` and `test_training_walk` checks. Report skips
  and callback errors. No fixture-only acceptance or speedup claim.

## Accounting and boundaries

`revise_approach` supersedes r2 only. Baseline **2733**. Preserve starts
and completed reports **2734, 2735, 2736, 2737, 2738, 2739**, counting the
late-recorded 2738 once. None failed, interrupted or unfinished. Review
baseline **2739**, **N=4**: six of ten starts consumed, four left. Review
by **2744** means **after 2743 at the latest, before any 2744 start**.
At ten starts close honestly; no extension. No reset, activation or reporter.

Keep related fixes, recovery and consumer proof together. These checks are
not a quota. Repair local harness issues and follow dependencies in scope.
Review early only on acceptance, material invalidation, necessary protected
change or repeated equivalent failures without a useful alternative. Stop
immediately for safety, STOP or pause. Only after primary verification,
STATE alignment, `revise` and valid continuation gates may default record
`begin` for 2740 before substantive work. Verify, retain evidence, clean up,
update STATE/NEXT, finish and commit locally for each milestone.

Offline PORT_ONLY. Withdraw root and children before updates. No state
seeding, forced turns, changed rules, costs or RNG. No game, DXWnd, runtime
changes, visible windows, focus, dialogs, audio, desktop probes, input or
capture, gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.
C8 stays parked without a sourced Client idle draw. No native parity,
Journey, inventory, wear or save expansion.
