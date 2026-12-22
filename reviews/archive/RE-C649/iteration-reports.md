<!-- re-reports {"cycle_id":"RE-C649","revision":3,"review_baseline":2963,"N":1} -->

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

<!-- re-start {"iteration": 2963, "iteration_id": "Iteration2963", "cycle_id": "RE-C649", "started_utc": "2026-12-22T10:59:56.226634+00:00"} -->

<!-- re-report {"iteration": 2963, "iteration_id": "Iteration2963", "cycle_id": "RE-C649", "outcome": "partial", "body_sha256": "d61ed3378e539d496d0e585038d2b63d11068359fd779122f9f3771eb911b1c2"} -->
RE-C649 r2, iteration 2963 (one native session leg through the updated launcher).

The updated standard launcher (a59e306d1) was run directly: AllowSetForegroundWindow
for the verified game pid, a 60 s startup focus wait and the new diagnostics.
The startup window is a normal top-level GX-Class window (style 0x14cf0000,
exstyle 0x100, no owner, no NOACTIVATE). AllowSetForegroundWindow returned
FALSE and all 60 owner-checked focus requests over 60 s were refused, the
foreground staying on the Orca window (HWND 66556) throughout.

Root cause is now fully diagnosed: the foreground grant can only come from
the process that currently owns the foreground; the launcher chain holds none
while Orca owns it, so neither SetForegroundWindow nor the AttachThreadInput
chain can take it. The operator-verified background launch from Codex worked
because Codex itself held the foreground at that moment. No global unlock
keys were sent, per the operator instruction, and no wrapper was used.

The native session leg is therefore a DELIVERY FAILURE, recorded as such:
no input was delivered and the missing observable remains the native
EP/AP/LIFE pair for dark_boiling_blood. Full diagnostics are preserved in the
run manifest and the evidence entry. The tree was reset by the launcher's own
cleanup. Per the plan's boundary branch the start settles here and the
standard r2 review follows.
<!-- /re-report -->

<!-- re-start {"iteration": 2964, "iteration_id": "Iteration2964", "cycle_id": "RE-C649", "started_utc": "2026-12-22T11:17:27.715479+00:00"} -->

<!-- re-report {"iteration": 2964, "iteration_id": "Iteration2964", "cycle_id": "RE-C649", "outcome": "partial", "body_sha256": "e19866fb2b814549cf4d17eee7389505e92519edb108858cf1f2aea89ef9aeda"} -->
RE-C649 r3, 2964: PARTIAL (c), safety stop before delivery. Pre-begin session matched owner, no STOP. Direct disposable launch, no focus request, no global input. DXWnd 8296 spawned validated GoldenLand 19020. The foreground event and GetForegroundWindow both identified the owned GX HWND 10946062 before the first post, violating the required never-foreground condition. Zero mouse messages: neither queue rejection nor client non-processing observed. The only lifecycle.screenshot HWND frame (Pillow 12.3.0) is entirely black at startup; no inference about the rendered DirectDraw surface or occlusion. No picker, memory list, cast or EP/AP/LIFE sample. No pin or product change. WM_CLOSE queued, wait timed out, owned termination fallback, registry restore without reported errors, baseline reset verified; no remaining game or DXWnd. No second route. 2963 causal claim withdrawn: same initial HWND 66556, opposite grants at 094253/110000; actual reason unknown. Evidence: evidence/rl5-c649-r3-prepost-stop-20261222.json and runs/re-2964/events.jsonl. Mandatory closing review now; no further start.
<!-- /re-report -->
