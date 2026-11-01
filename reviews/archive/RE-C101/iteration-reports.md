<!-- re-reports {"cycle_id":"RE-C101","revision":1,"review_baseline":1457,"N":3} -->

# Active autonomous RE iteration reports

C101 r1/G2/N3, original baseline 1457, review baseline 1457; ZERO
starts/reports (0/10), interval 0/3, next 1458/review by 1461, hard 10.
Prior C100 inputs archived BEFORE this genuine-cycle initialization:
final r1 plan `reviews/archive/RE-C100/task-plan-r1.md`, ALL THREE reports
`reviews/archive/RE-C100/iteration-reports.md`, closure
`reviews/archive/RE-C100/closure.json`.
C100 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (full native
route 886→6645→899→900→15090→15088 with screenshots plus field
differential: povtor=10.0, HeroHasParty=2.0, entry 886, roster
behavioural MATCH; policies/policy_flags/spatial honestly UNOBSERVABLE;
zero mismatches; zero product files changed; seven ceiling starts
unused). No prior revision closure exists for C100.
Review: reviews/review-RE-C100-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C100/.
Recovery: reviews/transitions/RE-C100-to-RE-C101.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C100-to-RE-C101.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at 1457 preserving 1455–1457/1411/history/136 lessons/all accounting,
activates, then ONE verified existing @task C100 report with fresh
parent-clock UTC/unique complete result/ack BEFORE 1458. No reviewer
activation/dispatch.

C099 CLOSED COMPLETED finalr1/G2 at 2/10, acceptance_met:true.
Both canonical COMPLETED starts/reports 1453–1454 are archived VERBATIM
and byte-verified BEFORE the C100 genuine-cycle active-file initialization.
Interval 2/3; eight ceiling starts intentionally unused. No prior revision
closure exists for C099.
C098 CLOSED COMPLETED finalr2/G2 at 3/10, acceptance_met:true.
All THREE canonical COMPLETED starts/reports 1450–1452 are archived VERBATIM
and byte-verified BEFORE the C099 genuine-cycle active-file initialization.
Intervals 2+1; seven ceiling starts intentionally unused. Prior revision1
closure remains cycle_closed:false.

PLANNED distinct outcome: probe native completed-state 886 re-entry plus
post-close native save persistence for the SAME reunion checkpoint in the
disposable runtime, with the field-by-field differential against the port's
Save#2 contract; port change only on a bounded defect; a blocked re-entry
or unwritable/unreadable post-close save closes partial with the exact
reason. The 1454 consumer acceptance and the C100 vicinity/differential
stand and are not recertified.

C097/C096 CLOSED PARTIAL unchanged. C095/C094/C093 CLOSED COMPLETED unchanged.
Calculated CAPTURED/ADMITTED/PORT_ONLY; G2/G5/G6 and whole project
incomplete; optimization UNMEASURED.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled; no user-only blocker.
LOOP/roles/drivers/STOP/pause/mode/owner/input/protected roots unchanged;
only operator clears STOP; C089 clearance is not perpetual.

<!-- re-start {"iteration": 1458, "iteration_id": "Iteration1458", "cycle_id": "RE-C101", "started_utc": "2026-11-01T09:22:59.969260+00:00"} -->

<!-- re-report {"iteration": 1458, "iteration_id": "Iteration1458", "cycle_id": "RE-C101", "outcome": "completed", "body_sha256": "18d661c3cb796ce6ff8bb1164796fa788b4ea1d1e4fdc46ea87ecef603b3f086"} -->
# Iteration 1458 — RE-C101 r1 completed-state 886 re-entry

Outcome: COMPLETED (negative: re-entry not observed; no product change).

## Attempts (all in `runtime/disposable/work`, real pointer input)

| run | pid | steps | result |
|---|---|---|---|
| `…T092300Z-input-2074077b` | 10728 | 10 | no page after the close; the hero walked |
| `…T092650Z-input-33d1d671` | 14640 | 11 | paired TALKs after the 900 removal walked instead of talking |
| `…T093204Z-input-f680bf67` | 2608 | 10 | settle 4 s; the hero reached Zemfira, she rejoined on proximity, the following TALKs opened no page |
| `…T093535Z-input-b2b7cf2b` | 468 | 12 | full route retried with body-centroid clicks; hero adjacent, no page |

Tool change: `_npc_head` now returns the magenta body centroid (a point above
the head resolves to ground and walks the hero).

## Result

**No page was presented after the 15088 close in any of the four runs.**
Zemfira re-joins the party on proximity (her portrait returns), but a click
inside her sprite while the hero stands next to her does not reopen the
dialogue. The port's completed-state re-entry to page 886 therefore has no
native counterpart observed here — recorded as **unobserved**, not as a
differential: either the completed state presents no page or the click is not
accepted for a party member, and these runs cannot separate the two.

## Cleanup

All four runs `COMPLETED`, `hkcu_restored: true`,
`disposable_reset_after: true`, `cleanup_errors: []`; no GoldenLand/DXWnd
process remains; `work` equals `base`; outputs under `runs/`.

Remaining C101 extra check: post-close native save persistence through the
harness, which resets `runtime/disposable/work` after each run.
<!-- /re-report -->

<!-- re-start {"iteration": 1459, "iteration_id": "Iteration1459", "cycle_id": "RE-C101", "started_utc": "2026-11-01T09:40:06.024834+00:00"} -->

<!-- re-report {"iteration": 1459, "iteration_id": "Iteration1459", "cycle_id": "RE-C101", "outcome": "completed", "body_sha256": "34357fe42bcc37b087d242ee60d53f00312cf960198655447afe7bbac6530205"} -->
# Iteration 1459 — RE-C101 r1 native quick-save path

Outcome: COMPLETED (negative on the save; no product change).

## Established

- `runtime/disposable/work/game/GoldenLand.ini` binds `DIK_F5, vk_quick_save`
  and `DIK_F9, vk_quick_load` — a native quick save exists.
- The harness already preserves every changed file under `WORK/game` into
  `run_dir/game-artifacts/` **before** `reset()`. The work reset is therefore
  not a blocker for reading a save written during a run.
- `_dialogue_open` calibrated on real frames: page 886 and 15090 give 1616
  light pixels in the y 505–660 band, gameplay 402 and 527 → threshold 1000.
- `TALK` now issues a **single** click: a double-click opened the page and
  immediately selected its first answer, which is why earlier runs lost the
  dialogue between steps.

## Runs

| run | pid | key sent | artifacts |
|---|---|---|---|
| `…T094033Z-input-9824fceb` | 14512 | F5 (VK) | 0 |
| `…T094305Z-input-b43e03a9` | 15176 | F5 (VK) | 0 |
| `…T094519Z-input-0c1f025f` | 17148 | F5 (VK) | 0 |
| `…T094753Z-input-21af8ba5` | 6628 | SCAN:F5 (0x3F) | 0 |

**No native save was written** by either injection path, so no post-close
checkpoint exists to read. Exact blocker: the quick-save key does not take
effect through SendInput VK or scan-code injection in this runtime.

## Route stability

Answer-row y drifts between runs (the 899 single row was at y 573 here, 551
in the 1456 runs), so fixed row clicks can land on the page background and
leave the page open. That is why the 15090/15088 steps reproduced only in some
runs. Completed-state 886 re-entry remains unobserved.

## Cleanup

All four runs `COMPLETED`, `hkcu_restored: true`,
`disposable_reset_after: true`, `cleanup_errors: []`; no GoldenLand/DXWnd
process remains; `work` equals `base`; outputs under `runs/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1460, "iteration_id": "Iteration1460", "cycle_id": "RE-C101", "started_utc": "2026-11-01T09:50:40.949173+00:00"} -->

<!-- re-report {"iteration": 1460, "iteration_id": "Iteration1460", "cycle_id": "RE-C101", "outcome": "completed", "body_sha256": "c81c0ea73436c5cca56d7e447c8ba41f7483bd19d23ac748f9397ab3678d1884"} -->
# Iteration 1460 — RE-C101 r1 native page gating

Outcome: COMPLETED (page gating fixed; two negative findings; no product
change).

## Detector

The light-count `_dialogue_open` false-positived on bright sand (it reported a
page on plain gameplay). It now tests for the page's long light border line:
pages 886 and 15090 both carry a 317-pixel contiguous light run at y = 514
starting at x = 297, while gameplay frames peak at 0–4 pixels. Verified on
three page frames and three gameplay frames.

## Runs

| run | pid | steps | result |
|---|---|---|---|
| `…T095047Z-input-539c7edb` | 4352 | 9 | digits 2 then 1 left page 886 open; pre-fix detector aborted the loop after one click |
| `…T095528Z-input-e6ab5da5` | 15152 | 9 | border-line detector: page opened on the first attempt; digits again changed nothing |
| `…T095845Z-input-1ee9c1d5` | 6684 | 11 | 886 → 899 → TALK needed two attempts (walk, then talk) and opened **15090**; answer clicks at y 551/573; F5 wrote nothing |

## Findings

- **Native dialogue answers are not selected by digit keys.** Pressing `2` then
  `1` left page 886 open in two runs; selection is pointer-only.
- **The answer row's y depends on the wrapped say text.** The two-line 15090
  page puts its answer near y 549, the one-line variant near y 573, so a fixed
  row coordinate cannot be trusted — a dynamic row locator is required.
- **The walk-then-talk loop works**: TALK re-frames and retries; it opened the
  page on the second attempt after the first click walked the hero.
- **F5 still writes no save** through a virtual key or a DirectInput scan code.

## Cleanup

All three runs `COMPLETED`, `hkcu_restored: true`,
`disposable_reset_after: true`, `cleanup_errors: []`; no GoldenLand/DXWnd
process remains; `work` equals `base`; outputs under `runs/`.
<!-- /re-report -->
