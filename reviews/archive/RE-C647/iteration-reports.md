<!-- re-reports {"cycle_id":"RE-C647","revision":2,"review_baseline":2958,"N":6} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2958, "iteration_id": "Iteration2958", "cycle_id": "RE-C647", "started_utc": "2026-12-22T09:09:57.592903+00:00"} -->

<!-- re-report {"iteration": 2958, "iteration_id": "Iteration2958", "cycle_id": "RE-C647", "outcome": "completed", "body_sha256": "907ec99626091966921e8b0f9acbe4509bb8b584a9c386965c89569ef8a428a8"} -->
RE-C647 r1, iteration 2958 (census/selection leg).

Joined the three census sources: the 97-entry magic catalog (78 entries with
school and base AP, all admitted and parsing), the retained native sample
families and the two real consumers (combat_sim hero_spell, input_play
run_demo_cast).

The native samples carry: the 0x100 live captures (damage-formula stages,
LIFE/pool deltas, but no spell-entry EP/AP debit or appended record), the s55
AP-debit writer (the AP store during a cast window, without the entry or any
appended record) and the C630/C631 records (port-side simulate_battle with a
spy, not native casts).

No admitted entry has a retained native cast sample with BOTH an observable
EP/AP debit AND an observable appended effect record, so the census is EMPTY -
the plan's kill criterion. No fresh native cast is run (the selection criterion
requires a retained sample), no product change lands, and the join tables are
recorded as the boundary for the review.
<!-- /re-report -->

<!-- re-start {"iteration": 2959, "iteration_id": "Iteration2959", "cycle_id": "RE-C647", "started_utc": "2026-12-22T09:18:17.777309+00:00"} -->

<!-- re-report {"iteration": 2959, "iteration_id": "Iteration2959", "cycle_id": "RE-C647", "outcome": "completed", "body_sha256": "87b7eef6fe3d7670b96407761b579f23ded9aa2f036ad0272d5ad0f1e05ee7c6"} -->
RE-C647 r2, iteration 2959 (corrected census, pre-registration, offline join, pin).

Corrected census for dark_death_mirror (DARK, base_ap 10 / k_ep 5, aimed,
IDSPEC_POISON_DMG id0 base 0 / k 10, flags 65) with the retained captures
70-73; the 2958 enumeration omission is recorded explicitly.

Pre-registered before joining: at intel 11 / skill17 1 (scale 1.13) EP 5 and
AP 10, pools 50/38 -> 45/28, appended [0, roll in [1,11], 0x50, 8, -1].

Join: EP debit exact (-5 every cast); AP priced 10 is bound by capture72's
second cast (45/13 -> 40/3), the first-cast -25 is the named contamination
tuple; the append shape (effect 0, flags 0x50, duration 8, permanent) matches
with the native rolls 2/4 inside the predicted range; the pools are written by
the cast and the target's LIFE is unchanged (an effect, not damage).

simulate_battle does not complete the cast for this entry: its spell args carry
no factor/draw inputs, so the resolver refuses with missing-factor-pct - a
named consumer limit, no fix (no native factor value is bound for this entry).

Landed the staged named-stage pin test_resolve_entry_cast_dark_death_mirror_chain
(refusal, priced cost, debit, append, pool/effect each asserted separately);
test_magic_entries 27 OK, test_magic_cost OK, test_combat_sim OK with the
natr_acid_cloud pin and the C631 tick points unchanged.
<!-- /re-report -->
