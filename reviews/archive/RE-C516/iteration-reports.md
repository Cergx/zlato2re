<!-- re-reports {"cycle_id":"RE-C516","revision":1,"review_baseline":2643,"N":1,"execution_status":"bounded","authorized_starts":1,"next_iteration":2644,"review_by_iteration":2644,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C516 r1/G3 is a bounded runtime observation. Both baselines 2643;
N1; sole authorized start and review 2644. No starts or reports yet.
C515 is archived as a zero-start administrative handoff, with no reporter
or carry-over. Record the workflow begin before prep; one disposable
session only after reverse-pair preflight passes. Close/review at 2644,
report C516 once, then pause. No `/loop`.

<!-- re-start {"iteration": 2644, "iteration_id": "Iteration2644", "cycle_id": "RE-C516", "started_utc": "2026-12-02T15:08:55.058661+00:00"} -->

<!-- re-report {"iteration": 2644, "iteration_id": "Iteration2644", "cycle_id": "RE-C516", "outcome": "failed", "body_sha256": "0a45d1321dd3692f4da3edda456d2bf39ccbdc8d4270514a93739d533e721762"} -->
# Iteration 2644 (RE-C516) — reverse-pair session: blocked at observer READY

## Authorization and pre-launch

One autonomous cycle and one game session; C515 remains administrative; start 2644
registered before work. No `/loop`, no second launch.

Reverse-pair observer built from the C506 observer and preflighted without a game:
`revfull7` binds pair `[7,22]`, executes `F_TERM3..F_TERML` and `FACTOR_RETURN 22`;
`revempty7` binds `[7,22]`, skips the term chain and returns 22; `revbadctx` is refused
by the ctx binding; `wrongpair` (source 22, forward pair) is `SKIP_CALL`; maximum four
hardware slots in both branches. Preflight PASS; `Observe.exe` sha256
`9259c96b7d4f9084d37a5cbd8e3bdd9426d90c66833856ef2062ee3036695e99`.

The operator's second-menu-slot save was identified by content, not by row number:
only `slot1.sav` (sha256 `a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c`)
has the three base equipment UIDs in `BT_HERO` — 702 Platinum crossbow at payload
offset 28004, 297 Silver chainmail at 28416, 381 Light golden greaves at 28632 — and
the names Ilon/Zemfira in the save. A copy is preserved as `live/slot1-source.sav`;
the user-supplied instance suffixes are not independently decoded, and the worn-slot
mapping is inference from the hero record.

## Session

Game PID 14876 (DXWnd 4120), nonce `44d35060f6d6f608`. Main-menu gate passed.
Automated load: Load click (770,235), second row click (210,222), row gate row0 mean
131.36 vs row1 142.63 (second row selected), activate (618,693). The reverse observer
attached (28 install/ARM lines plus `LOAD_SLOT0`).

The observer's READY condition — hero key 22 alive in the loaded world — was not met
within 75 s of the activation. The driver's scene sample was gated behind the same
condition, so no independent scene read, no equipment-at-runtime confirmation, and no
strike followed. The observer was terminated at teardown; the game and DXWnd were
terminated; no game process remains.

## Blocker

`C516_REFUSED: reverse observer READY not confirmed`. The load row selection gate
passed, but the hero-22 READY gate did not fire, so the loaded scene, the hero's actual
key and the worn items could not be confirmed before combat. No combat input was sent;
the hero's strike and the companion return strike are absent; no CALL_CALC/FACTOR_CALL
of the reverse pair exists. Whether the load completed and the hero key is not 22, or
the load did not complete, is unresolved.

## Save and cleanup

`slot1.sav` and `live/slot1-source.sav` both remain sha256
`a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c`; no equipment was
changed. No product or native claim is added. The session is consumed; a further
session requires a new operator authorization and a corrected method: read the loaded
scene first, derive the hero's actual key from it, then parameterize and arm the reverse
observer instead of assuming key 22.
<!-- /re-report -->
