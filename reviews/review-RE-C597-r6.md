# RE-C597 · closure review r6 · 2026-12-20 · partial

**Close G6 on final plan r5, not a sixth plan.** STATE is at 2713 despite
its stale r4 NEXT. Workflow status was `review_pending`. [Nine starts and
nine reports](archive/RE-C597/iteration-reports.md), 2705–2713: eight
completed, 2711 research-only. The first revision had no starts. No failed,
interrupted or open start. Do not spend the tenth as a quota.

## What the player gets

On the admitted RL_5 save in the withdrawn Tk Viewer, `--training-mode full`
selects six flags; route preview stays separate. With Training on, the
[last-AP shot](../evidence/rl5-last-ap-shot-handover-20261220.json) spends
12 AP and one ammo, hits Ilon for 20, shows the shot and reaction before
the NPC approach and reply, and returns control in round 2. Cancellation
clears the old handover; the turn finish no longer presents the shot again.
[Busy attempts](../evidence/rl5-busy-shot-parity-and-restart-20261220.json)
do not buy another action. This is PORT_ONLY, not a native comparison.

[2712](../evidence/rl5-victory-defeat-continuity-20261220.json) and
[2713](../evidence/rl5-defeat-hold-feedback-20261220.json) establish one
counted automatic restore per tested outcome at 1280×720 and 1440×1040,
then a fresh Training ON and arrival at (69,86). Both pre-fix traces match
[the review hashes](review-RE-C597-r5.md). In the new [small](../runs/training-wear-hidden/target-hover/hero-death-hold-1280x720.json)
and [large](../runs/training-wear-hidden/target-hover/hero-death-hold-1440x1040.json)
records the click during defeat now leaves “hero down” and the automatic
restore notice through the last hold sample. `_busy` checks battle end
before ordinary waits. The defeat test checks fresh round 1; victory checks
that the round after fresh ON survives the order, not its starting value.

**Why partial:** the narrower defeat repair succeeds. The [full r5
contract](archive/RE-C597/task-plan-r5.md) also requires the executed result
and input state together. The [nonterminal trace](../runs/night-autonomy-20261220/shot-tk/1440x1040-lmb.json)
still shows `turn=hero` at zero AP, then only a wait instruction. The
ordinary `_busy` branches still replace the compact text. The eighth shot
in `_victory_route` does not establish a last-AP kill. Do not infer this
intersection from 2706, uninterrupted readability from final state, or
persistent progression from snapshot restoration. Inventory was not an r5
criterion. Repeated final-state checks missed the intervening message;
observe the actual widget across input in the same route. No measured
performance bottleneck or speedup; reuse the existing driver.

## New outcome: RE-C598 r1/G3, N=4, baseline 2713

[2711](../evidence/rl5-inventory-surface-boundary-20261220.json) found drawn
art, not an RL_5 inventory action. `replay/input_play.py` already installs
explicit-save `saved_wallet`, `saved_worn`, slot and digest, but the saved
records button starts disabled. `open_saved_owner_items` reads a snapshot;
`toggle_inventory` needs a different, live owner. The fitted click and
rectangle gates exclude RL_5. Connect one source-checked Object 1 hit to
the saved view outside Training, before and after combat. Keep the existing
L1_3 route separate. The hidden root alone does not hide a new Toplevel.
No user action or escalation. Keep the fixed 09:24:17Z deadline including
closeout. Activate and report C597 once before successor work.
