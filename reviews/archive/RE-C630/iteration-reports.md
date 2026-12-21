<!-- re-reports {"cycle_id":"RE-C630","revision":2,"review_baseline":2859,"N":2} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2858, "iteration_id": "Iteration2858", "cycle_id": "RE-C630", "started_utc": "2026-12-21T12:52:00.277371+00:00"} -->

<!-- re-report {"iteration": 2858, "iteration_id": "Iteration2858", "cycle_id": "RE-C630", "outcome": "partial", "body_sha256": "84584d4d98f6423a4704cb0e911cd1770229d1fcf99aad5cabfee96008bd5863"} -->
Producer enumeration: the generic resolve_entry_cast sweep over all admitted entries appended 0 status records with nominal inputs (per-entry real inputs are required), and deterministic simulate_battle runs for gods_ice_blood, dark_boiling_blood and elem_brick_wall (two seeds each) show ONLY 0x10-bearing survivors (flags 0x450). No 0x20 record is appended by any sampled producer, so the 0x10+0x20 pair the acceptance test needs cannot form in these fights - rival (b) is supported in the sample while (a) and (c) are unobserved. The 0x450 records never expired in the fights (reason unrecorded). Limits: three entries sampled, not a full census; no test written. No port change. evidence/rl5-c630-producer-enumeration-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2859, "iteration_id": "Iteration2859", "cycle_id": "RE-C630", "started_utc": "2026-12-21T12:54:45.088672+00:00"} -->

<!-- re-report {"iteration": 2859, "iteration_id": "Iteration2859", "cycle_id": "RE-C630", "outcome": "partial", "body_sha256": "6ef3dec6b833e0b7c4617a34f7d6768a0953a2fb460d9a83737eedc30d591510"} -->
Producer sample extended: 98 duration-bearing specials exist across admitted entries (so a 0x20 producer is not excluded), but eight entries x two seeds in simulate_battle produce ZERO 0x20-flagged records - only 0x450 survivors. Rival (b) stays supported by sample with the census incomplete; (a) unobserved; (c) moot. No acceptance test written. No port change. evidence/rl5-c630-producer-sample-extended-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2860, "iteration_id": "Iteration2860", "cycle_id": "RE-C630", "started_utc": "2026-12-21T13:00:46.385050+00:00"} -->

<!-- re-report {"iteration": 2860, "iteration_id": "Iteration2860", "cycle_id": "RE-C630", "outcome": "completed", "body_sha256": "29b1435b43048ba2c48b8bb83389349125209363034dcc97c88c2098a9ea5692"} -->
Analytic census over all admitted entries (r2's first step): zero BUFF-arm specials carry the 0x20 flag (93 carry 0x10), and only the BUFF arm can mint a 0x20 record (flags = special flags | 0x400). No admitted entry can therefore append a 0x20 record, so the 0x10+0x20 acceptance pair cannot be built from admitted producers - rival (b) is proven for that producer set, not merely sampled. The fight samples agree (only 0x450 survivors). Scope limit: NPC-cast or item-effect producers outside the hero_spell consumer are not excluded. No port change, no acceptance test. evidence/rl5-c630-buff-census-zero-0x20-20261221.json.
<!-- /re-report -->
