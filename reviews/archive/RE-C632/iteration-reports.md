<!-- re-reports {"cycle_id":"RE-C632","revision":1,"review_baseline":2863,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2864, "iteration_id": "Iteration2864", "cycle_id": "RE-C632", "started_utc": "2026-12-21T13:19:49.525775+00:00"} -->

<!-- re-report {"iteration": 2864, "iteration_id": "Iteration2864", "cycle_id": "RE-C632", "outcome": "partial", "body_sha256": "c50f703cee93068ee469a78da6911a0a047fb4a91b5a53d9d397b4d288106bb3"} -->
First census step for the clock-gate cycle: across all admitted magic entries, zero specials carry a clock-gate bit (0x02/0x04/0x08), so no hero_spell cast can append a clock-gated status row through the BUFF arm (record flags = special flags | 0x400). The model test for the gate semantics is already pinned (test_clock_gated_status_rows). The worn-row flag census is not done: hero_card exposes 'worn' but not the raw modifier rows. No product-level clock-stage assertion written. No port change. evidence/rl5-c632-gate-bit-census-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2865, "iteration_id": "Iteration2865", "cycle_id": "RE-C632", "started_utc": "2026-12-21T13:21:19.234145+00:00"} -->

<!-- re-report {"iteration": 2865, "iteration_id": "Iteration2865", "cycle_id": "RE-C632", "outcome": "partial", "body_sha256": "f6929c41176888bbbf14c256d60fcf16f3f9ad1feaaa8569ed5b4a383ac76611"} -->
Worn-side census limit: the save carries worn modifier rows only as (effect, amount) dword pairs (stride 0x14), so a worn row's clock-gate bits are template/runtime-derived and not save-visible; no census API for them was located. With the magic side already at zero gate-bearing specials, no real producer -> consumer pair with a clock-gated row was produced in this cycle's offline steps - the plan's boundary branch applies (clock-gated rows parked at product level), with the model gate staying pinned by its test. A template-derived worn gate bit is not excluded. No port change. evidence/rl5-c632-worn-flags-not-save-visible-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2866, "iteration_id": "Iteration2866", "cycle_id": "RE-C632", "started_utc": "2026-12-21T13:23:02.131724+00:00"} -->

<!-- re-report {"iteration": 2866, "iteration_id": "Iteration2866", "cycle_id": "RE-C632", "outcome": "partial", "body_sha256": "f4a076e238e635cf7a16552e7e2d8147e0eb237075c416dcf6c485db9efe44e8"} -->
Lead recorded: the port's item model does expose template effect flags for rings/bracelets (item_stats._accessory_template_mods: (effect, amount, flags, zero) rows from the .itm tail, verified against 236.itm), so a template-derived clock-gate bit on a worn accessory row is possible in principle - unlike the save side, which carries no flags. A full .itm template scan was not run in this step (needs the load_item_stats pipeline per uid), and even a positive would need a consumer stage forwarding the clock. No port change. evidence/rl5-c632-accessory-template-flags-lead-20261221.json.
<!-- /re-report -->
