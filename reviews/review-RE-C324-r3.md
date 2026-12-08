# RE-C324 r3 review — Verify the two unexercised chapter launches

**Verdict: PARTIAL at 2201; `revise_approach` in RE-C324 r4/G5/N1.** Keep cycle baseline 2198 and all three PARTIAL starts/reports (2199–2201, 3/10; r3 interval 1/1). Review baseline 2201; one bounded iteration 2202, then review. The two unexercised graphical launches are distinct player-facing consumers and have intact earned inputs. This is not another acquisition or instrumentation-only interval.

## What the run supports

- The 2199 payload binding still feeds the selected bytes into the three chapter installers from held Load and graphical dispatch (`replay/input_play.py:7447–7463,7511–7539,10357–10369`). 2201 (`57c99e9a10`) changed the route check, not product behavior. The retained route (`evidence/product-iteration-2201.json`) shows held forward A `[3558,487]`, then separate B `[3570,487]`; `tg_exit_L1_1.scr` follows B. Priest 5224/568 was **before** forward Load. The old forward prefix reached the success status after two reads at B, where the walker already stood: zero restoration of A, not a distinct B position change.
- Guardian 2237/2238 earns the guardian file. The held guardian Load button is invoked and packaged `tg_exit_L1_2.scr` returns to `L1_2_e_L1_1`, but the guardian was saved and loaded without moving; level, page-free state and marker level alone do not distinguish installation from a no-op. The held returned loads do distinguish A `[3750,2722]` and B `[3762,2722]`; the actual offered Priest 568 then closes page 5224. Held guardian/returned reads are **not** instrumented in the route test. The report/evidence's one-read wording cannot cover them.
- Actual in-process returned startup publishes page-free `l1_2` at `L1_2_e_L1_1` / `[3750,2722]` with `l1_2` markers and one observed read, after controlled replacement by same-entry B. There is no separate graphical B launch. The forward/graphical wrappers count calls and lengths, not action-scoped ordered returned-byte digests. Writer hashes are not reader witnesses. Exact installed Hero rows, committed scalars, ordered requests and diary/root/derived rows are not joined per action. Forward and guardian graphical startup are unobserved, not known broken.

## One bounded r4 step

Use the following intact files from `runs/c255-acq-20261120T175235Z-20192-223400/save-shots/` (verified on disk; `c324-route.json` SHA-256 `910187e9d6751bd7b08abe395aea327c4484369671d5a7b4f286dd9fb07b4065`):

| File | SHA-256 | Closed entry and walker XY |
| --- | --- | --- |
| `c324-forward.journey` | `cd486c3b2baacee9a357eb62b6f3feccc7d8b2a2338835193bbf3f0b3713f2ee` | schema16, `L1_2_e_L1_3` / `[3570,487]` |
| `c324-guardian.journey` | `49b9d5d3c76985398b7973d2bf9d861d87c89d3cfbb0887067a49045f3c3d2ee` | schema17, `L1_1_e_L1_2` / `[438,520]` |

Open each via actual `main --play l1_3 --resume-checkpoint` → **Open calculated journey**. Bind each returned read to its actual installed panel and compare its progress to its own writer before movement. From the resumed forward panel consume the offered Priest 568 on page 5224, then take the packaged guardian exit; from the resumed guardian panel take the packaged return to `L1_2_e_L1_1`. Check the exact passage and carried progress. Fix only a defect reached on those paths. No new schema/infrastructure, no re-earning the route or replaying intact controls. Do not use two startup checks to waive the original six-action/read/progress acceptance; record remaining gaps and close PARTIAL if they remain after this step. No further proof-only extension for residual instrumentation.

The repeated r2/r3 route acquisition already exercised the intact legs; the recorded 73.4 s r3 run versus 52.4 s in r2 covered different work, not a regression or benchmark. Reuse the saves instead of repeating that setup; optimization UNMEASURED. Generated/gated Tk with controlled file substitution is PORT_ONLY, not physical input, captured/admitted or native world-save parity. No new user prerequisite; mode, ownership, STOP and role mappings unchanged.

## Default handoff

Independently verify the specialist dispatch, then `verify-revision` and `revise` with `reviews/transitions/RE-C324-r3-to-r4.json`; not `activate`. No reset, closed-cycle archive or reporter. Keep `Iteration: 2201`, the three PARTIAL records and prior reports; qualify the held guardian/returned one-read claim in factual STATE if necessary. Sole Current NEXT: `RE-C324 r4/G5/N1 — next2202, review by2202: open the retained forward and guardian saves via graphical startup; compare installed progress and play forward Priest/exit and guardian return (PORT_ONLY).` Pass live gates before the durable begin.
