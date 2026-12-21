<!-- re-reports {"cycle_id":"RE-C642","revision":2,"review_baseline":2942,"N":4} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2937, "iteration_id": "Iteration2937", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:02:03.672827+00:00"} -->

<!-- re-report {"iteration": 2937, "iteration_id": "Iteration2937", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "afd740fb8a08858fed3fffd066afe8bdb7d3d970d2bddcc714587d0147dfc0a9"} -->
Pre-registered variants verified byte-for-byte before the native leg: v1-only-702 sha ed1c61f5 (worn [702]), v2-only-76 sha 036f3b25 (worn [76]), v3-702-76 sha c6007dc7 (worn [76, 702]) - each file's sha256 and worn set match runs/re-2936/variants-readback.json. The native load per variant is the next leg and needs a held live session across many steps, so it is not started here. Limits: no native run this step; no port change. evidence/rl5-c642-variants-verified-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2938, "iteration_id": "Iteration2938", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:03:06.201311+00:00"} -->

<!-- re-report {"iteration": 2938, "iteration_id": "Iteration2938", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "da13699f8ee48d64989460f64aff081459a3262502406d88a6d722fa8353f852"} -->
Native leg prep: the interface is documented (tools/_native_menu_input.py launches the disposable DXWnd/game, VK steps SPACE/I/ESC/digits/F5, interactive hold up to 1800 s, HKCU + disposable cleanup) but the run is NOT started - a live session spans many steps and must not be left half-done. The battery has no L4 hero-card fixture, so the L4 readout exists only in runs/re-2801 (full worn set). Run order set: v3-702-76 first (native luck 9 proves per-item directly), then v2-only-76 if v3 is base. Limits: no native run; no port change. evidence/rl5-c642-native-leg-prep-20261221.json.
<!-- /re-report -->
<!-- re-start {"iteration": 2939, "iteration_id": "Iteration2939", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:09:00Z", "recorded_late": true, "note": "started after the protocol begin step was omitted; the work was performed in this iteration and the durable start is recorded now, counted normally"} -->

<!-- re-report {"iteration": 2939, "iteration_id": "Iteration2939", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "c86dd14d3c607a6507a28d568d57dd5e393ea0464b9490a380ab15bbf9d8e56d"} -->
Accounting note: `begin` for 2939 came AFTER the native launch, the refused input and the WM_CLOSE - the start is recorded now (late), counted normally, and no earlier row was rewritten or renumbered.

Native discriminator leg LAUNCHED but input REFUSED by the owner-session gate: runs/opencode-control/owner.json records session 01a28f84-f674-74fc-9c10-387bf89ec7d6 while this session is 01a29631-a674-713f-b973-51fb33ade9af - game_window run returned 'refused: owner session ... expected ...'. No input was delivered. The disposable run (pid 16764, hwnd 5703060) was closed with WM_CLOSE and the process is gone; the initial reset reported baseline_hashes_match true. The native readout cannot be obtained until the operator transfers ownership. Limits: no sheet readout; the gate was not bypassed; no port change. evidence/rl5-c642-owner-gate-refused-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2940, "iteration_id": "Iteration2940", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:09:50.227298+00:00"} -->

<!-- re-report {"iteration": 2940, "iteration_id": "Iteration2940", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "7454e4296b22ce864b61c2057517af69076b7d4d9b06f8a7a62f452fdb3046c8"} -->
Per-item attribution of the port's L4 worn deltas (crafted L4 save): only ref 6 (con +2, dex +1) and ref 76 (luck +2) change the seven displayed stats; 233, 155, 236, 702, 922 contribute nothing there. Since the native L4 sheet equals base, the native applies NEITHER 6 NOR 76 at L4. This sharpens the pre-registered readout: v2-only-76 native luck 9 = 76 eligible alone (container poisoning for the full set); v2 base = 76 itself excluded at L4. Limits: attribution is the port's model, not a native per-item readout; no port change. evidence/rl5-c642-per-item-attribution-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2941, "iteration_id": "Iteration2941", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:10:50.482786+00:00"} -->

<!-- re-report {"iteration": 2941, "iteration_id": "Iteration2941", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "27340cf02c894d40c53bcfbfc8e7c2d11dec5b34509a9c79390d7abe997e1dbf"} -->
The 2933 refutation of 'props[11] = required level' is WITHDRAWN as non-decisive: 702's template row (1, 4) changes no displayed stat in the port either (2940), so native strength 8 cannot refute the hypothesis. Reconciling runs/re-2801 (native L4 sheet = base for all seven), the only observably contributing worn refs are 6 (props[11] = 7) and 76 (props[11] = 19) - both exceed level 4 and are <= 20, so props[11] as a minimum hero level fits L4 (excluded) and L20 (applied). Viable, NOT proven: the decisive test is the native single-item load (v2-only-76), blocked on ownership. Limits: other rules could fit the same points; no port change. evidence/rl5-c642-props11-refutation-withdrawn-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2942, "iteration_id": "Iteration2942", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:12:20.903797+00:00"} -->

<!-- re-report {"iteration": 2942, "iteration_id": "Iteration2942", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "77ae8c3b67a41c9505cde8e3bfb389eb08c3bcfb9cdbc9776250ed7ed18c4888"} -->
Rival-verdict table for the L4 worn exclusion over all retained native points: H_a (per-item minimum hero level = props[11]) and H_b (container-level refusal) BOTH fit every point and no offline discriminator exists. Points: L4 full set applies nothing (H_a: observable items 6 -> 7, 76 -> 19 > 4; H_b: 6 and 76 fail); L20 applies everything (H_a all <= 20; H_b no failures); 2797 (297 alone, props[11] = 10, L20) applied under both. What would separate them - an item with props[11] <= level AND an observable row - appears in no retained point. Next: r2 review due at N=6, then a single-item native load under ownership. Limits: both rivals survive; no port change. evidence/rl5-c642-rival-table-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2943, "iteration_id": "Iteration2943", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:17:53.285509+00:00"} -->

<!-- re-report {"iteration": 2943, "iteration_id": "Iteration2943", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "153f5b884305682e44991e4625c17ed76751cb484b4c0a0fceda939f0f3689c4"} -->
Census branch (the r2 plan's named branch) run over all 1199 item templates (46 accessories with template rows): EXACTLY ONE accessory has props[11] <= 4 AND a displayed-stat row - uid 207 (props[11] = 1, row (11, 1); effect 11 = luck, as ref 76's luck +2 comes from its (11, 2) row). The census is NOT empty: the H_a-vs-H_b discriminator is buildable - 207 alone (H_a: luck +1 at any level; container rule: base) and 207 + 76 together (H_a: +1 if 76 excluded, +3 if both; H_b: base). The native load still needs the owner session. Limits: census only; no port change. evidence/rl5-c642-census-207-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2944, "iteration_id": "Iteration2944", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:18:51.300492+00:00"} -->

<!-- re-report {"iteration": 2944, "iteration_id": "Iteration2944", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "61d413e80b357fb8d6cb9d8933537bcd1f806b41cee582a9bf768ff82581c1a7"} -->
A buildable H_a-vs-H_b discriminator without 207: no save among 1993 scanned contains worn 207 (cannot be placed by move_item), so two L15 variants were crafted from the L4 crafted save (xp 10500 = level 15 via sheet_dword 8): v6-6-76-L15 (sha d7e84792, worn [6,76], port (8,10,20,14,9,9,11)) and v7-6-L15 (sha c62d988b, worn [6], port (8,10,20,14,9,7,11)). Pre-registered: H_a predicts v6 native (8,10,20,14,9,7,11) (6 applied 7<=15, 76 excluded 19>15) and v7 (8,10,20,14,9,7,11); H_b predicts v6 = base if 76 poisons the set, v7 same control. Decision: v6 con 10 luck 7 -> H_a; v6 base -> H_b; both base -> a third rule. Native loads still need the owner session. Limits: no native readout; no port change. evidence/rl5-c642-l15-discriminator-variants-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2945, "iteration_id": "Iteration2945", "cycle_id": "RE-C642", "started_utc": "2026-12-21T17:21:11.538096+00:00"} -->

<!-- re-report {"iteration": 2945, "iteration_id": "Iteration2945", "cycle_id": "RE-C642", "outcome": "partial", "body_sha256": "73b55c51e74cd3aefd424f33482d5f496ca9f16bf9964374a1ea2381e981f126"} -->
Two more pre-registered variants complete the H_a/H_b table: v8-76-L15 (level 15, worn [76], port (8,8,20,13,9,9,11)) and v10-6-L6 (level 6, worn [6], port (8,10,20,14,9,7,11)). H_a predicts native v8 = base (19 > 15) and v10 = base (7 > 6); with v7-6-L15 these pin item 6's threshold at level 7. A native v8 with luck 9 would REFUTE H_a at L15. H_b makes no level-threshold prediction for single items, so v7/v10 test H_a specifically. All four native loads still need the owner session (owner.json 01a28f84 vs this session 01a29631). Limits: no native readout; no port change. evidence/rl5-c642-boundary-variants-20261221.json.
<!-- /re-report -->
