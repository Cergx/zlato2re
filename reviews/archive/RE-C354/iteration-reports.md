<!-- re-reports {"cycle_id":"RE-C354","revision":1,"review_baseline":2244,"N":3} -->

# Active autonomous RE iteration reports

RE-C354 r1/G5/N3 — Restore the ordinary paid P543 journey Save/Load.
Cycle/review baseline 2244; first 2245, review by 2247/before 2248.
Closed C353 reports: `reviews/archive/RE-C353/iteration-reports.md`.

<!-- re-start {"iteration": 2245, "iteration_id": "Iteration2245", "cycle_id": "RE-C354", "started_utc": "2026-11-26T14:29:12.274916+00:00"} -->

<!-- re-report {"iteration": 2245, "iteration_id": "Iteration2245", "cycle_id": "RE-C354", "outcome": "completed", "body_sha256": "5657fc095029276fa01d8363cbf49b89eb17ebbbff8b554e676d72d23620600d"} -->
## RE-C354 r1 / Iteration 2245 — COMPLETED (PORT_ONLY)

### Result

The ordinary nonwalking paid P543 Save/Load is restored on schema5. The spatial walker paid profile is unchanged.

### Root cause and repair

- Nonwalking paid `l10_2` state was classified as `paid_l10` and fell through `save` to the guardian refusal. It now selects the existing schema5 `journey` writer unless `walk_mode` is active; spatial Save still uses `paid_l10`/schema18.
- An explicit owner Load over a live paid journey now validates the owner document against its own `l10_1` sibling context, then installs that identity/owner and clears the paid ledger. `read_owner_identity` is the bounded reader.

### Observed

- Unpaid file: 1583 bytes, owner `812×1000 + 532×1`, no move ledger.
- Paid file: 2056 bytes, schema5 `calculated-placed-hero-journey-closed-progress-v1`, exact `L10_2_e_L10_1`/P543, owner `812×995 + 532×1`, only `L10.P543_Anarchists_Agent = MON_1_0_1:5`, empty committed.
- Same held terminal loaded unpaid over paid (live `l10_1`, 1000, empty ledger), then paid over unpaid (live `l10_2`, 995, ledger5).
- Open-page Load refused at the command boundary; live `l10_2`/995/ledger5/page7741 and both files stayed. Dismiss then paid Load succeeded; restored P543 offered `[7742,7289]`; choice7289 played without re-debit.
- Save As wrote and adopted a 2056-byte byte-identical copy; originals unchanged.
- Independent `--resume-checkpoint` child consumed paid bytes, displayed page7741, chose7289, retained 995/ledger5, and left paid bytes unchanged.

### Verification

- Full `tests.test_placed_terminal`: 210 tests OK605.869s.
- Focused lifecycle test OK4.725s; evidence validator 0 failures.

### Artifacts

- `runs/iteration2245-c354/c354-lifecycle.json` SHA `b154bbaff34bcb43819350a02be703ed9ab596b274843ba06b7e0b45fc6f8660`
- `runs/iteration2245-c354/lifecycle/paid.json` SHA `b7cdbce5dbf8194d5aeb2b0a15cc4a9f6fa103633dfda74281e21f9042f998e9`
- `runs/iteration2245-c354/lifecycle/unpaid.json` SHA `6dd6303679705fc94de0a0e45f94393fc7afc0abc83193dde75d7d4d1710aa0d`
- `runs/iteration2245-c354/placed-terminal-final.log` SHA `d0d8ea5dd11abaca6618999119ee01ebf75528ea6545e3eef1a757257c3e23f5`

### Limits

PORT_ONLY nonwalking persistence repair. No native/graphical/save parity, new schema, spatial paid profile change, commerce, quest installation or full-game completion. Optimization UNMEASURED.
<!-- /re-report -->
