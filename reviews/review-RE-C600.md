# RE-C600 · 2026-12-20 · Close partial at 10/10 starts

**G4, offline PORT_ONLY RL_5 Training.** Adopt the [r4 verdict](review-RE-C600-r4.md). The [final plan](archive/RE-C600/task-plan-r4.md) required readable, reliable guidance through a shot, refusal, NPC response and return. The [ten completed reports](archive/RE-C600/iteration-reports.md) cover 2734–2743, including late 2738 once. No failed, interrupted or unfinished start. Baseline 2733, final interval 2742 + 1. No extension.

## What the player gets

[2734](../replay/skirmish_ui.py#L149-L177) keeps the shot result when Attack, End turn or movement is refused during its presentation. [2741](../replay/skirmish_ui.py#L183-L201) marks a spent, nonterminal hero turn as `handover pending`. These are text changes, not new combat rules. The other starts exercised the viewer and its observers.

I checked the eight [current route traces](../runs/re-c600-2734/) named `feedback-<size>-<route>-<mode>.json` against the [driver](../tests/test_skirmish_viewer_path.py#L9108-L9146): 1280×720 and 1440×1040, Attack with preview or body LMB without, busy or quiet. The four busy runs retain `hit 20` through all three shot refusals. All eight show the pending note, another shot after the first return, a retreat to (64,78) with AP 26 → 6, End turn, a living round-3 return and subsequent movement. The recorded second shots match their routes; this does not exclude fallback in the driver.

**Acceptance fails in the UI itself.** In all eight the [NPC announcement](../replay/skirmish_ui.py#L1006-L1016) replaces the result and pools. Both sampled NPC refusals in each busy run [promise control will return](../replay/skirmish_ui.py#L448-L453) even though a lethal response is possible. A later finished-battle guard cannot make that promise true.

## Corrections for reporting

- 2735–2737 broadened size, refusal and route coverage. Earlier lethal observations and later living returns are distinct; reused output names are not separate branch archives. 2738 records nondecreasing sampled values, not exactly-once installed frames. 2739–2740 show a living return and both route pairs, not a native retreat rule.
- Narrow [2742](../evidence/rl5-end-turn-ap-left-admitted-20261220.json) and [2743](../evidence/rl5-single-order-after-return-20261220.json). The new response is distinct, but [capture follows invocation](../tests/test_skirmish_viewer_path.py#L9412-L9436). All four larger runs already show Ilon's approach decision. This is not a pre-tick observation.
- All eight agree on the **pre-order** model including both RNG states, first response events and sampled transition counts. At return AP is 38; at `next-order` the hero is already at (69,86), AP 28, then ends at (77,85). The [loop](../tests/test_skirmish_viewer_path.py#L9462-L9479) can try another destination before journaling. Accept movement only, not a single dispatch, exact debit, second-response journal equality or post-settlement equality. No duplicate game action diagnosed.
- Keep [r3](archive/RE-C600/task-plan-r3.md) limits: fitted guidance, hover, immediate refusals through NPC phases, automatic and lethal branches, single restore and completed restart were not jointly verified. No last-AP kill or native parity claim.

Repeated polling after re-entrant callbacks missed the decisive events. For future checks record entry, mutation and settlement in order, including synchronous completion. Retain distinct runs. The reported focused 2743 check took 144 s; no measured speedup or optimization cycle justified.

## Successor

**RE-C601 r1/G4, N=6:** use a known self-spell in Training and move on the balance. Verify the RL_5 save and reachable Cast control first, then pool synchronization, busy and unaffordable refusals against quiet controls, restore and re-entry. This tests another player action, not an extension of the handback journal. Keep C8 parked. No user action needed. Default verifies the transition, aligns STATE at 2743, activates and completes C600 reporting before any new start.
