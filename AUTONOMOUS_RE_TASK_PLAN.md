<!-- re-plan {"cycle_id":"RE-C600","revision":4,"status":"active","type":"offline PORT_ONLY RL_5 Training turn feedback","global_milestone":"G4","baseline_iteration":2733,"review_baseline":2742,"N":1,"latest_review":"reviews/review-RE-C600-r3.md","decision":"revise_approach","preserved_iterations":[2734,2735,2736,2737,2738,2739,2740,2741,2742],"cycle_hard_max":10,"next_iteration":2743,"review_by_iteration":2744,"review_by_exclusive":true,"review_due_after_iteration":2743,"operator_loop_command_required":true,"authorized_game_sessions":0,"planned_game_sessions":0,"game_sessions_max":0,"game_launch_allowed":false,"game_launches_max":0} -->
# RE-C600 r4/G4 — End turn once, then give one order

[Interval review](reviews/review-RE-C600-r3.md) · [r3 acceptance](reviews/archive/RE-C600/task-plan-r3.md) · [Nine preserved reports](reviews/archive/RE-C600/iteration-reports-r3-to-r4.md)

**Same player outcome.** In RL_5 Training the player can read the last
result, round, acting side, AP and LIFE after a shot or refusal, tell when
to wait and execute the indicated action on each normal return. Waiting
does not guarantee survival.

**Why change the observation point?** End turn at AP 6 led to a living
round-3 return in all eight retained runs. But after `invoke()` the four
1440×1040 runs already show Ilon deciding an approach. In all eight the
`next-order` cell is (69,86) with AP 28, then `order_cell` is (77,85).
The [driver](tests/test_skirmish_viewer_path.py#L9453-L9463) can try another
destination if the first walk finishes inside the click. Its model comparison
ends before either order. These samples establish movement, not one order.

## Iteration 2743 — follow one command through handback and settlement

Use the [joined withdrawn viewer](tests/test_skirmish_viewer_path.py#L9108-L9146)
with full Training in `--play rl_5` at 1280×720 and 1440×1040. Pair busy
and quiet for Attack with route preview on and body LMB with preview off.
Record actual inputs, not just requested routes. A fallback is not a body
shot. Retain the last-AP shot, first response, round-2 shot and retreat to
(64,78), AP 26 → 6, in the same battle.

1. **Capture admission inside the command.** Check live hero ownership,
   LIFE, positive AP, no pending handover, attack, walk or NPC run and the
   installed readout. Invoke End turn once. Observe entry, [new run
   assignment before refresh](replay/skirmish_ui.py#L1006-L1029), first
   [NPC tick](replay/input_play.py#L7731-L7743), command return and response
   completion in actual sequence. Bind snapshots to the same battle and
   the new run, distinct from the first. Require one creation after entry
   and a snapshot of its initial state before any advance. Keep the
   post-return sample separate: [refresh](replay/input_play.py#L4232-L4242)
   can process ticks inside `invoke()`. Do not suppress or delay them.
2. **Follow one visible order.** On the living round-3 return capture the
   installed return message, hero cell, pools and available action. Select
   one legal destination before input, using (69,86) if admitted. Record
   the actual hint, target, route and expected debit from the live movement
   producer; distinguish displayed facts from calculated ones. Send one
   registered ground click. Count dispatch, acceptance, walk start, steps,
   AP charges and completion through the settled model and installed result.
   Require one command, one completion, the intended cell and exact cost,
   with no second action or extra charge. Accept synchronous completion;
   no polling for a pending walk as proof and no retry on another cell.
3. **Compare through the effect.** Preserve busy refusals and a matched
   quiet control. Compare both ordered response journals, the admitted
   order and its effects, round, owner, positions, LIFE, AP, ammo and both
   RNG states **after settlement**. Separate refusal feedback and timing
   from gameplay. Demonstrate rejection of a late snapshot and a duplicate
   order. Fix the driver or product at the demonstrated cause; do not
   infer a gameplay defect from the old polling loop alone.

Keep distinct traces by run, size, route and refusal mode under `runs/`;
preserve existing observations. Retain stage order, inputs, callback errors,
skips and red/green evidence. Use focused `test_skirmish_viewer_path`
turn-feedback and last-AP cases plus adjacent `test_skirmish_ui` and
`test_training_walk` checks. No fixture-only acceptance or speedup claim.

**Closure standard unchanged.** This one check does not discharge the
remaining [r3 criteria](reviews/archive/RE-C600/task-plan-r3.md): route
fidelity, fitted guidance and result retention through NPC announcement
and refusal, exact installed presentation progression, immediate refusal
checks and separate automatic, lethal, restore and restart controls. Preserve
victory and cancellation. The AP-zero note alone is not complete guidance.
Close partial if full acceptance is not established; no extra starts.

## Accounting and boundaries

`revise_approach` supersedes r3 only. Baseline **2733**. Preserve starts
and completed reports **2734, 2735, 2736, 2737, 2738, 2739, 2740, 2741,
2742**, counting late 2738 once. None failed, interrupted or unfinished.
Early review after three of four starts since 2739. Review baseline
**2742**, **N=1**: nine of ten consumed. Only **2743** remains. Mandatory
closure review after it, before 2744, even on failure. No extension, reset,
closed-cycle activation or reporter for this revision.

Default verifies the revision, aligns STATE/NEXT and applies `revise`.
Only after valid continuation gates record `begin` before substantive work.
Keep local repairs, verification and recovery together. Review early only on
acceptance, material invalidation, necessary protected change or repeated
equivalent failures without a useful alternative. Stop immediately for
safety, STOP or pause. Retain evidence, clean up, update STATE/NEXT, finish
and commit locally.

Offline PORT_ONLY. Withdraw root and children before updates. No state
seeding, forced turns, changed rules, costs or RNG. No game, DXWnd, runtime
changes, visible windows, focus, dialogs, audio, desktop probes, input or
capture, gate bypass, legacy access or push. The [night window](runs/night-autonomy-20261220/session.json)
expired on 20 December at 09:24:17Z; no extension. Protect immutable inputs
and unrelated changes. No game data, PNGs, dumps or saves in commits.
C8 stays parked without a sourced Client idle draw. No native parity,
Journey, inventory, wear or save expansion.
