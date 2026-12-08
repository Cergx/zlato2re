# RE-C525 r1/G3 review — superseded before iteration

**Decision: `close_superseded` → RE-C526 r1/G3, bounded background observer-READY qualification.** C525 remained paused administrative, both baselines 2648, schema-only N1. Zero authorized or counted starts, game sessions and canonical reports; no iteration range, carry-over or own reporter. STATE records the C524 result acknowledged and workflow has no pending reporting. Archive C525's final plan and REPORTS verbatim. No C524 redispatch.

## Retained behavior and bottleneck

- C524's independent `live/hero.json` records a loaded managed Hero, key **1**, LIFE **80**. `c524.py` reads that key from the scene journal and supplies it to the game-mode observer for the owned PID. The second-row `slot1.sav` load and visible wear were confirmed; worn tooltips did not bind equipment handles or resource rows. C524 armed but never published READY within 60 s; C516 also timed out and C518 did not reach observer attach. There was no Space, delivery check, combat-entry check or strike in C524.
- `runs/iteration2648-c524/Observe.cs::ReadyActors` still checks the bitmap for keys 22 and 2 before testing `TargetKey`. `Capture` prints a slot0 instruction and requires two equal non-null samples, but those snapshots omit the proxy pointer. The six passing C524 target-1 factor fixtures use `test` mode and do not call game-mode `ReadyActors`; no retained per-condition trace establishes why the native READY gate refused.
- Isolate that bottleneck in one offline iteration rather than consuming another game session. Pass the independently confirmed key, validate its own occupancy/record/LIFE and matching client proxy, bind stable scene confirmation to the current session, and exercise the exact game READY code against a synthetic child with positive/refusal controls. Re-run the existing target-1 factor preflight on the same rebuilt observer. This is diagnostic qualification, not a speedup or a claim that live READY now passes.

## Handoff

`runs/c525-c526/assignment.md` authorizes only **2649**, no game launch/session. Default verifies the strategist execution and transition, aligns STATE at 2648, activates C526 without a C525 reporter, then passes live workflow gates and records the normal durable begin before work. Finish and review 2649 by actual outcome; only then archive C526, activate paused C527 (both baselines 2649, schema-only N1, zero starts/sessions, no carry-over/own reporter), and acknowledge exactly one C526 reporter. Remain paused. No retry or `/loop`.

No new product, playable/admitted or PORT_ONLY behavior, native/port parity or measured optimization. G3/G4 stay PARTIAL; RL_24, P55 and Diary stay parked; `project_complete:false`. No operator assistance needed; `UA-C023-ATTACH` stays optional.
