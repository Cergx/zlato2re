# RE-C329 r1 final review — CLOSED PARTIAL (PORT_ONLY)

**Decision: `close_partial`.** One durable completed start and report, 2208;
baseline/review baseline 2207, interval 1/3, cycle 1/10. Close on delivery of
the playable action, not on full r1 acceptance. Preserve the original
completed iteration report; do not spend another start on a proof-only replay.
G4 and the project remain incomplete.

## What works and what remains unproved

1. **A current exit icon now redirects ground movement.** The bound Tk click
   from earned l1_2 (packaged Take from l1_3) shows the old diagnostic
   `Journey marker refused: stop the active ground route first`: same ground
   token still MOVING, no level change. The fixed branch reuses the current
   authored row check and `journey_exit_approach`; the shared publisher
   receives the old token. Right-click retained the ground token and level on
   both builds; the C329 test does not independently assert its new selector
   value. Page, ambiguity, current-row and non-ground motion guards remain by
   source inspection; C329 did not run those negative cases.
2. **Reached scheduling refusal and same-click recovery.** The injected
   registration failure leaves the L1_3 combobox/index/backing choice, goal
   `(3774,463)`, presented position `(3738,463)` and the same MOVING token
   with `after#5` intact. No pump after event delivery before the assertions;
   the helper does pump for focus between the pre-event sample and delivery.
   The old ground route then advances to `(3750,463)`. Retrying the same
   L1_1 click without Stop or selector change creates a 199-step exit token
   from that position, retires ground once, clears the old goal and produces
   one handoff to `l1_1`/`L1_1_e_L1_2`, with no further old-token advance.
3. **Same-panel Guardian continuation.** The test compares owner, committed
   overrides, requests, diary and diary rows across the handoff at the
   inspected scope. Guardian 2237 offers 2238; choosing it closes the page
   with `CryindgGuard_povtor=3.0`, bracelet 1019×1 and diary root 482. This
   is not evidence of another quest stage or native parity.

Basis: `0f276f96f0`, `evidence/product-iteration-2208.json`,
`replay/input_play.py:6522–6538,7307–7359` and
`tests/test_tk_journey_panel.py:19177–19550`. The pinned prefix and fixed
route JSON digests match. Generated/invoked Tk reached real handlers; the
required before/after foreground, target HWND/PID and every-pump gates were
not established. `gate()` forces focus and calls `update()` after the idle/
control check, and the wait helpers pump directly. This is the same
acquisition shortfall as recent marker cycles; do not reuse that gate as
proof of compliant live acquisition. No physical, native or captured/admitted
parity, occupancy or landing recovery. The reported 12.4 s and 41.5 s are
unequal scenario durations (refusal vs recovery, travel and dialogue), not a
benchmark. Optimization unmeasured; no reviewer game, test or build run.

## Successor — RE-C330 r1/G4/N4: a playable l1_1→l1_1_3 outing

Move beyond the same Priest/Guardian travel seam. Iteration1139 binds the
packaged outward/return LoadArea names and placed P385 source as leads;
`WALK_DESTINATIONS` excludes l1_1_3 today. A LoadArea record and a dialogue
member do not prove a loadable scene, usable entry or offered page. First
join the exact two packaged edges, real destination resources/entries and
P385's ordinary offered branch in earned post-Guardian state. Then use the
existing explicit Take and speaker consumers for one visit with offered play
and return on the same panel. No new approach planner, checkpoint profile,
seeded elixir/item/quest state or C045/C253 acceptance claim. If the exact
required asset, footprint, or supported dialogue path fails, retain the first
joined blocker and use the standing review gates; do not substitute a scene
or broaden the allowlist indiscriminately.

Default: keep `Iteration: 2208`, its completed iteration record and all
STATE history. Append C329 CLOSED PARTIAL with the playable exit redirect,
refusal/retry and Guardian result; note the live gate and unexercised guard
limits. Sole NEXT: **RE-C330 r1/G4/N4 — next 2209, review by 2212: bind the
packaged l1_1↔l1_1_3 route and P385's earned-state offer, then integrate and
verify the same-panel outing (PORT_ONLY).** Verify specialist execution and
`reviews/transitions/RE-C329-to-RE-C330.json`, align STATE and activate. Use
`reviews/archive/RE-C329/reporter-inputs.json` and fresh parent-clock
`recorded_utc` for the one C329 reporter; acknowledge before begin 2209.
No user prerequisite. STOP/mode/owner/roles and LOOP unchanged.
