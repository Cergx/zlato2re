<!-- re-reports {"cycle_id":"RE-C633","revision":1,"review_baseline":2866,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2867, "iteration_id": "Iteration2867", "cycle_id": "RE-C633", "started_utc": "2026-12-21T13:31:50.761208+00:00"} -->

<!-- re-report {"iteration": 2867, "iteration_id": "Iteration2867", "cycle_id": "RE-C633", "outcome": "partial", "body_sha256": "382ca060e6e8fcd27b4417c3842f04518b0ee06cb1f1c220cec9ff7e35eecb4f"} -->
Accessory template census: 9 templates carry clock-gate rows (25 rows, bits 0x02/0x04) and the admitted fixture WEARS template 76 whose rows (effect 15 and 44) both carry the night gate 0x04 - a concrete candidate. The port's worn path drops template flags so it never gates them; whether the native gates worn aggregation by phase is unproven, and at the fixture's night clock (hour 20) both rules predict the same total, so retained matches do not discriminate. Not yet a bound divergence: a day-phase native sheet read or a bound rule would be needed. No port change. evidence/rl5-c633-gated-worn-candidate-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2868, "iteration_id": "Iteration2868", "cycle_id": "RE-C633", "started_utc": "2026-12-21T13:34:08.781704+00:00"} -->

<!-- re-report {"iteration": 2868, "iteration_id": "Iteration2868", "cycle_id": "RE-C633", "outcome": "partial", "body_sha256": "6601f73c3769c002c4c50610b23f46dd4f29d38f90de34da573f2eb11e49fb61"} -->
Binding step: CallersOf FUN_1400dec0 returns exactly ONE caller - FUN_14007fb0, the modifier manager itself - so the native phase/hour predicate runs for every modifier record, worn-item rows included. The port's worn path strips the template flags (_template_rows keeps subtype-1 pairs; the combined list enters worn rows as flags 0x40), so template 76's night-gated rows (effects 15, 44) are counted at every phase. At the fixture's night clock the gate is satisfied, which keeps every retained native match consistent with the corrected rule; the fix is needed for day phases where the port over-counts. The port fix is NOT implemented in this iteration (blast radius and tests need their own stage). No port change. evidence/rl5-c633-predicate-inside-manager-20261221.json.
<!-- /re-report -->

<!-- re-start {"iteration": 2869, "iteration_id": "Iteration2869", "cycle_id": "RE-C633", "started_utc": "2026-12-21T13:35:53.704510+00:00"} -->

<!-- re-report {"iteration": 2869, "iteration_id": "Iteration2869", "cycle_id": "RE-C633", "outcome": "completed", "body_sha256": "31fbb2ae708e8013323770f363aa1b9a7837d54efc6181f21e0a931ad5972a50"} -->
Correction: the worn clock-gate candidate is REFUTED at the port level. Template row flags share the low six bits between the activation SUBTYPE (measured natively - only subtype 1 applies) and the clock bits 0x02/0x04/0x08, so any gate-bearing row has subtype != 1 and is already dropped by _template_rows (template 76: flags 68 = subtype 4, excluded per bracelet_swap.json). No worn row the port counts can be clock-gated; the 2868 'fix justified' statement is WITHDRAWN and no fix is needed. FUN_1400dec0 running inside the manager stays true for runtime status records (already modelled). No port change. evidence/rl5-c633-subtype-gate-overlap-refutation-20261221.json.
<!-- /re-report -->
