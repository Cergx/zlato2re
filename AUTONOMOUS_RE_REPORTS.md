<!-- re-reports {"cycle_id":"RE-C649","revision":2,"review_baseline":2961,"N":3} -->

# Active autonomous RE iteration reports

<!-- re-start {"iteration": 2961, "iteration_id": "Iteration2961", "cycle_id": "RE-C649", "started_utc": "2026-12-22T09:40:15.813404+00:00"} -->

<!-- re-report {"iteration": 2961, "iteration_id": "Iteration2961", "cycle_id": "RE-C649", "outcome": "completed", "body_sha256": "3169c62c36fa6190f1c479fbbf82b955a9faaa3d05a97f61a2d2cfb9224dac9e"} -->
RE-C649 r1, iteration 2961 (census, pre-registration, one authorized cast).

Census, explicitly by family: the 0x100 captures 70-73 re-find capture71's
dark_death_mirror debit+record pair (positive control PASS) but carry no
boiling_blood pair; s29/s52 were not found by name; the s54/s55 AP-debit
evidence, the endtoend-live evidence and the cost-inputs evidence carry no
boiling_blood EP/AP + LIFE pair. The census is empty over these families.

The catalog fields are recorded (DARK, base_ap 20 / k_ep 12, HEALTH_CURRENT
-25 relative) and the port joins bit 0 of the spellbook mask to the entry; the
native book did not corroborate that join: eight occupied dark slots probed by
name include Зеркало боли, Огненные спирали, Жгучая пыль, Объятия смерти,
Запугивание, Щит ветров, Огненный щит and Вдохновение - none is boiling_blood.

Pre-registered before any cast: priced (13, 20); delta = 25% of current LIFE
(20 at 80, 25 at 99 -> 74); the staged simulate_battle prediction. The cast leg
is a recorded DELIVERY FAILURE (no verified slot, so no aim and no adjacent
EP/AP/LIFE reads - not evidence). No pin lands and no product code changed; a
retry requires a recorded material method change (slot from memory state or a
prepared quick slot).
<!-- /re-report -->

<!-- re-start {"iteration": 2962, "iteration_id": "Iteration2962", "cycle_id": "RE-C649", "started_utc": "2026-12-22T10:05:38.267933+00:00"} -->

<!-- re-report {"iteration": 2962, "iteration_id": "Iteration2962", "cycle_id": "RE-C649", "outcome": "partial", "body_sha256": "cbe7587d17e7407d2947f21f4f8d9df725091b48228dd4bfcd0ffcc3f9214fa8"} -->
RE-C649 r2, iteration 2962 (offline spellbook audit, one native session leg).

Offline audit (completed): the spellbook entry name map is joined exactly -
entry id 0 "Кипящая кровь" is dark_boiling_blood, and every other lit name has
a unique dark counterpart. The port's dword-42 join (bit 0 -> boiling_blood)
is REFUTED as a learned mask: slot1's dword 42 = 8195 = bits {0,1,13} does not
contain id 2 dark_death_mirror although that spell was cast natively in
capture71. No fix was applied: a replacement join needs a bound native source,
and the fix-without-source rival was rejected.

Native session leg: DELIVERY FAILURE, recorded as such, not evidence. The
fixed standard launcher (d5affbef8) was run directly, without wrappers. Its
bounded owner-checked focus recovery (game_command.wait_for_focus) ran: ten
focus requests, all refused, the foreground staying on the Orca window
(HWND 66556). The desktop is idle, unlocked and capturable, and another
window (Notepad probe) took the foreground with the same chain - the GX-Class
window specifically never becomes foreground. The operator-verified recovery
covers a LOST focus; here the window was never foreground. No global unlock
keys were sent, per the operator instruction. Earlier materially different
attempts (harness retries, minimize, no-click launch, external watcher, plain
chain) are recorded together in runs/re-2962/spellbook-audit.json; no further
method remains in this desktop state.

No pin lands and no product code changed. The tree was reset and verified
(baseline_hashes_match true, external_writes false). Per the plan's failure
branch the start closes PARTIAL with the delivery failure and no judgement.
<!-- /re-report -->
