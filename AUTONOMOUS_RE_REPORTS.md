<!-- re-reports {"cycle_id":"RE-C102","revision":1,"review_baseline":1460,"N":3} -->

# Active autonomous RE iteration reports

C102 r1/G2/N3, original baseline 1460, review baseline 1460; ZERO
starts/reports (0/10), interval 0/3, next 1461/review by 1464, hard 10.
Prior C101 inputs archived BEFORE this genuine-cycle initialization:
final r1 plan `reviews/archive/RE-C101/task-plan-r1.md`, ALL THREE reports
`reviews/archive/RE-C101/iteration-reports.md`, closure
`reviews/archive/RE-C101/closure.json`.
C101 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (completed-state
886 re-entry unobserved with the exact proximity/no-page block; post-close
save unwritten across F5 VK x4 plus scan 0x3F x1 with zero artifacts;
items 1/3/4/5 supported with item 1 in blocked form, item 2 blocked for a
stated cause; zero product files changed; seven ceiling starts unused).
No prior revision closure exists for C101.
Review: reviews/review-RE-C101-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C101/.
Recovery: reviews/transitions/RE-C101-to-RE-C102.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C101-to-RE-C102.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at 1460 preserving 1458–1460/1411/history/136 lessons/all accounting,
activates, then ONE verified existing @task C101 report with fresh
parent-clock UTC/unique complete result/ack BEFORE 1461. No reviewer
activation/dispatch.

C100 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (full native
route 886→6645→899→900→15090→15088 with screenshots plus field
differential: povtor=10.0, HeroHasParty=2.0, entry 886, roster
behavioural MATCH; policies/policy_flags/spatial honestly UNOBSERVABLE;
zero mismatches; zero product files changed; seven ceiling starts
unused). No prior revision closure exists for C100.
C099 CLOSED COMPLETED finalr1 at 2/10, acceptance_met:true.
Both canonical COMPLETED starts/reports 1453–1454 are archived VERBATIM
and byte-verified BEFORE the C100 genuine-cycle active-file initialization.
Interval 2/3; eight ceiling starts intentionally unused. No prior revision
closure exists for C099.

PLANNED distinct outcome: probe the first onward leg from the SAME proven
reunion checkpoint in the disposable runtime and record the reached native
state with the port-continuation differential; port change only on a
bounded defect; a blocked onward trigger closes partial with the exact
reason. The 1454 consumer acceptance, the C100 vicinity/differential and
the C101 detector/loop/negatives stand and are not recertified; reuse
them as producers.

C098 CLOSED COMPLETED finalr2/G2 at 3/10, acceptance_met:true.
All THREE canonical COMPLETED starts/reports 1450–1452 are archived VERBATIM
and byte-verified BEFORE the C099 genuine-cycle active-file initialization.
Intervals 2+1; seven ceiling starts intentionally unused. Prior revision1
closure remains cycle_closed:false.
C097/C096 CLOSED PARTIAL unchanged. C095/C094/C093 remain CLOSED COMPLETED.
Calculated CAPTURED/ADMITTED/PORT_ONLY; G2/G5/G6 and whole project
incomplete; optimization UNMEASURED.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled; no user-only blocker.
LOOP/roles/drivers/STOP/pause/mode/owner/input/protected roots unchanged;
only operator clears STOP; C089 clearance is not perpetual.

<!-- re-start {"iteration": 1461, "iteration_id": "Iteration1461", "cycle_id": "RE-C102", "started_utc": "2026-11-01T10:23:45.486019+00:00"} -->

<!-- re-report {"iteration": 1461, "iteration_id": "Iteration1461", "cycle_id": "RE-C102", "outcome": "completed", "body_sha256": "e5ebf2567c6f7de867587a631d294f8c51c2d71fb57d7cc6aa8696568a88fa06"} -->
# Iteration 1461 — RE-C102 r1 native onward leg

Outcome: COMPLETED (probe; no product change).

## Run

`runs/20261101T102345.644168Z-input-11d479c5`, pid 18248, 12 steps, real
pointer input in the verified foreground window, disposable work reset before
and after.

Route executed: **886** (TALK, one attempt) → **6645** → **899** → **900** →
**15090** (TALK, two attempts: the first click walked, the second talked) →
**15088 close** → onward walk 1 → onward walk 2.

Frames: `step-004-TALK.png` (886), `step-008-TALK.png` (15090),
`step-010-DRAG.png` (post-close), `step-011-DRAG.png`,
`step-012-DRAG.png` (onward).

## Observations

- After the 15088 close the party panel holds the hero and Zemfira.
- Two onward ground clicks moved the hero; Zemfira moved with him across the
  two frames (follow behaviour), and the dialogue stayed closed.

## Differential against the port continuation

| field | port | native | status |
|---|---|---|---|
| party after the checkpoint | `[L2_1.P143_Zemfira]` | hero + Zemfira in the panel | MATCH |
| movement after the checkpoint | settled walk from the loaded checkpoint | two onward clicks moved the hero, Zemfira following | behavioural MATCH |
| world position / cell / camera | `[882,733]` / `[73,81]` / `[176,294]` | not decoded | UNOBSERVABLE |
| ally policy code | 1 | not decoded | UNOBSERVABLE |

No mismatch, so no bounded defect and no product change.

## Cleanup

`COMPLETED`, `hkcu_restored: true`, `disposable_reset_after: true`,
`cleanup_errors: []`; no GoldenLand/DXWnd process remains; `work` equals
`base`; outputs under `runs/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1462, "iteration_id": "Iteration1462", "cycle_id": "RE-C102", "started_utc": "2026-11-01T10:28:17.600807+00:00"} -->

<!-- re-report {"iteration": 1462, "iteration_id": "Iteration1462", "cycle_id": "RE-C102", "outcome": "completed", "body_sha256": "ea963c1a4907aa588d894b61c487ad3761532c0cb99537fa937011435b97ec54"} -->
# Iteration 1462 — RE-C102 r1 keyboard delivery

Outcome: COMPLETED (negative on keyboard; route confirmed again; no product
change).

## Run

`runs/20261101T102817.760009Z-input-ad1ee506`, pid 18576, 11 steps.

Route: **886** (TALK) → 6645 → 899 → 900 → **15090** (TALK) → **15088 close**
→ ESC. This is the third independent run reaching the close; the party panel
holds the hero and Zemfira in steps 10 and 11
(`screenshots/step-010-DRAG.png`, `screenshots/step-011-ESC.png`).

## Keyboard delivery

- ESC was delivered as two SendInput events (VK 0x1B) and produced **no
  menu** — the next frame is ordinary gameplay with the villagers still
  animating.
- Together with five F5 deliveries (VK ×4, DirectInput scan code 0x3F ×1)
  that wrote no save, the observed behaviour is: **keyboard input does not
  reach the game; mouse input does.**
- The mechanism (DirectInput filtering, DXWnd mapping or focus handling) is
  not established — only the behaviour is recorded.

Consequence for the cycle: any save path must be mouse-driven (the in-game UI
buttons), not a key binding.

## Cleanup

`COMPLETED`, `hkcu_restored: true`, `disposable_reset_after: true`,
`cleanup_errors: []`, no artifacts; no GoldenLand/DXWnd process remains;
`work` equals `base`.
<!-- /re-report -->

<!-- re-start {"iteration": 1463, "iteration_id": "Iteration1463", "cycle_id": "RE-C102", "started_utc": "2026-11-01T10:32:32.507136+00:00"} -->

<!-- re-report {"iteration": 1463, "iteration_id": "Iteration1463", "cycle_id": "RE-C102", "outcome": "completed", "body_sha256": "21d13d878d4d6dda686e61c7e7ce2569a92e47499c06e8de7772e3b840376007"} -->
# Iteration 1463 — RE-C102 r1 native UI screens

Outcome: COMPLETED (mouse-driven screens found; menu not located; no product
change).

## Run

`runs/20261101T103232.677099Z-input-d1c117f2`, pid 18900, 6 steps: the proven
slot load, then three HUD clicks.

## Findings

- Client **(902,745)** opens the **spellbook** screen with the tabs Богов /
  Света / Природы / Стихий / Теней / Тьмы (`step-004-DRAG.png`).
- Client **(960,745)** — the screen's X — closes it; step 6 is gameplay again.
- Mouse-driven screens therefore work in this runtime, which is why a save
  path has to be reached through HUD buttons rather than a key binding.
- The game menu with the save entries was **not** located in this run.

## Cleanup

`COMPLETED`, `hkcu_restored: true`, `disposable_reset_after: true`,
`cleanup_errors: []`, no artifacts; no GoldenLand/DXWnd process remains;
`work` equals `base`.
<!-- /re-report -->
