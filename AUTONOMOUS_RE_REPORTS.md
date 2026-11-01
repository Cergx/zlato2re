<!-- re-reports {"cycle_id":"RE-C100","revision":1,"review_baseline":1454,"N":3} -->

# Active autonomous RE iteration reports

C100 r1/G2/N3, original baseline 1454, review baseline 1454; ZERO
starts/reports (0/10), interval 0/3, next 1455/review by 1458, hard 10.
Prior C099 inputs archived BEFORE this genuine-cycle initialization:
final r1 plan `reviews/archive/RE-C099/task-plan-r1.md`, BOTH reports
`reviews/archive/RE-C099/iteration-reports.md`, closure
`reviews/archive/RE-C099/closure.json`.
C099 CLOSED COMPLETED finalr1 at 2/10, acceptance_met:true (1454 final 15/15
real-child proof per scale: Save#1 1208B d2b9928e3703 → Save#2 1252B
a0271ca907d3 → faulted Load refused → retry applied → Save#3 byte-identical;
all five groups supported; eight ceiling starts unused). No prior revision
closure exists for C099.
Review: reviews/review-RE-C099-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C099/.
Recovery: reviews/transitions/RE-C099-to-RE-C100.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C099-to-RE-C100.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at 1454 preserving 1453–1454/1411/history/136 lessons/all accounting,
activates, then ONE verified existing @task C099 report with fresh
parent-clock UTC/unique complete result/ack BEFORE 1455. No reviewer
activation/dispatch.

C098 CLOSED COMPLETED finalr2/G2 at 3/10, acceptance_met:true.
All THREE canonical COMPLETED starts/reports 1450–1452 are archived VERBATIM
and byte-verified BEFORE the C099 genuine-cycle active-file initialization.
Intervals 2+1; seven ceiling starts intentionally unused. Prior revision1
closure remains cycle_closed:false.
Terminal reunion persistence stands (15088 close + povtor=10.0, member
retained, ordinary Save writes 1274B `20fe2e907e96`, ordinary Load restores
exactly, continued play re-enters 886).

Review: reviews/review-RE-C098-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C098/.
Recovery: reviews/transitions/RE-C098-to-RE-C099.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C098-to-RE-C099.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at 1452 preserving 1450–1452/1411/history/136 lessons/all accounting,
activates, then ONE verified existing @task C098 report with fresh
parent-clock UTC/unique complete result/ack BEFORE 1453. No reviewer
activation/dispatch.

PLANNED distinct outcome: probe native parity for the proven reunion
checkpoint in the disposable runtime and record the field-by-field
differential against the port's Save#2 contract; port change only on a
bounded defect; an unreachable vicinity closes partial with the exact
blocker. The 1454 consumer acceptance stands and is not recertified.

C097/C096 CLOSED PARTIAL unchanged. C095/C094/C093 remain CLOSED COMPLETED.
Calculated CAPTURED/ADMITTED/PORT_ONLY; G2/G5/G6 and whole project
incomplete; optimization UNMEASURED.
UA-C023-ATTACH optional/dormant; UA-OMO-VERSION fulfilled; no user-only blocker.
LOOP/roles/drivers/STOP/pause/mode/owner/input/protected roots unchanged;
only operator clears STOP; C089 clearance is not perpetual.

<!-- re-start {"iteration": 1455, "iteration_id": "Iteration1455", "cycle_id": "RE-C100", "started_utc": "2026-11-01T07:53:58.772682+00:00"} -->

<!-- re-report {"iteration": 1455, "iteration_id": "Iteration1455", "cycle_id": "RE-C100", "outcome": "completed", "body_sha256": "35b674097070ae24d4c6d7c944893ec824aecd14fec96f96067ee1280df1ff90"} -->
# Iteration 1455 — RE-C100 r1 native reunion-parity probe

Outcome: COMPLETED (probe; no product change).

## What was probed

The SAME reunion checkpoint in `runtime/disposable/work`, with the proven
slot-load route (`DRAG@770:235` → `DRAG@210:232` → `DRAG@618:693`) and real
pointer input in the verified foreground window. Four disposable runs, each
resetting work before launch and restoring it afterwards:

| run | pid | steps | observed |
|---|---|---|---|
| `runs/20261101T081729.678031Z-input-33adab7b` | 9188 | 4 | double-click on Zemfira's head opens native page **886** |
| `runs/20261101T082046.362099Z-input-d49a48ca` | 14712 | 5 | selecting row 2 of 886 (authored **6645**) renders page **899** |
| `runs/20261101T082319.819327Z-input-a436c8a7` | 12188 | 8 | selecting the 899 answer (**900**) drops Zemfira's party portrait |
| `runs/20261101T082631.657751Z-input-f83013cf` | 12128 | 8 | fixed re-talk coordinate misses: Zemfira moved and re-joined on proximity |

Native 886 text — "О чем ты хотел поговорить?" with "Ни о чем. Пойдем
дальше.", "Я хотел, чтобы ты подождала меня здесь.", "Я хотел бы поговорить
о твоей манере боя." — is character-for-character the packaged CScript page
886 with answers 892/6645/4391. Reply-row selection therefore acts on the
authored answer of the clicked row; single ground clicks and single clicks on
an NPC only move/select.

Limits: page **15090** and the **15088** close were not reached. After the
900 removal the sprite shifts and rejoins on proximity, so a stale coordinate
lands on the ground. No native key readout exists to prove which branch ran;
the next probe must locate the sprite per frame instead of reusing a
coordinate.

## Differential (native checkpoint vs port Save#2)

Native source: configured `Saves/slot1.sav`, sha256 `a52e2e8018…` (the same
bytes the port pins as `save:slot1.sav`), 495 544 B, 945 BT_VARS rows.

| field | port Save#2 | native | status |
|---|---|---|---|
| `session_overrides.L23_zevfira_povtor` | 10.0 | 10.0 (BT_VARS) | MATCH |
| `session_overrides.HeroHasParty` | 2.0 | 2.0 (BT_VARS) | MATCH |
| `party_members` | `[L2_1.P143_Zemfira]` | roster bytes not decoded; Zemfira follows, holds a party portrait, owns page 886 | behavioural MATCH, bytes UNOBSERVABLE |
| `policies` / `policy_flags` | `{Zemfira: 1}` / `{}` | no native reader, no UI field | UNOBSERVABLE |
| spatial (world/cell/camera/heading) | viewer state | not decoded from the save | UNOBSERVABLE |
| entry page | 886 | 886, identical text | MATCH |

No mismatch was found, so no bounded defect exists to correct and no product
file changed. The port's viewer state (camera, cell, heading) is not claimed
as native.

## Cleanup

All four runs: `COMPLETED`, `hkcu_restored: true`,
`disposable_reset_after: true`, `cleanup_errors: []`; `inspect()` returns no
GoldenLand/DXWnd process; `work/game/GoldenLand.exe` equals base byte-for-byte
with the same mtime. Run outputs stay under `runs/`; no save was written.

Probe record: `runs/iteration1455-c100-native-probe/probe.json`;
evidence: `evidence/product-iteration-1455.json`.
<!-- /re-report -->

<!-- re-start {"iteration": 1456, "iteration_id": "Iteration1456", "cycle_id": "RE-C100", "started_utc": "2026-11-01T08:40:20.106297+00:00"} -->

<!-- re-report {"iteration": 1456, "iteration_id": "Iteration1456", "cycle_id": "RE-C100", "outcome": "completed", "body_sha256": "0e081c17fb1b877cdf4f4c891a13cc0fa07e84281470b08426c54246f4e70968"} -->
# Iteration 1456 — RE-C100 r1 native reunion close

Outcome: COMPLETED. Product code unchanged; one input-tool step added.

## Tool

`tools/_native_menu_input.py` gained `TALK` (optionally `TALK@x:y`). It grabs
the live frame and runs `_npc_head`, which finds Zemfira's magenta top
(`r>150, b>110, g<110, r-g>60, b-g>40`, party portrait excluded) and returns
the head point above the cluster; fewer than 8 matches falls back to the given
point and records `located: false`. Needed because her sprite drifts when the
hero walks and after a removed member re-joins: the fixed coordinate from
1455 missed.

## Native route

Three disposable runs, real pointer input in the verified foreground window:

| run | pid | steps | result |
|---|---|---|---|
| `…T084148Z-input-502bc58a` | 17788 | 8 | `TALK` located `[800,363]` (26 hits) → page **15090** open |
| `…T084424Z-input-94729029` | 11068 | 8 | located point had drifted; double-click hit ground, no page |
| `…T084851Z-input-49cd3f89` | 8028 | 9 | page **15090** (step 7), answer click (step 8) **closes it** |

Full native route now executed end to end: **886 → 6645 → 899 → 900 → 15090 →
15088**. Page 15090 says "Рада тебя видеть, парень... Если ты не против, я
хотела бы пойти с тобой." with "Конечно. Я буду рад видеть тебя рядом с
собой." — character-for-character the port's 15090 lines, whose selectable
key is 15088. After the close the party panel shows the hero and Zemfira.

## Differential effect

- `party_members`: port `[L2_1.P143_Zemfira]`; native panel holds Zemfira
  after the 15088 close → MATCH, observed rather than inferred.
- `page_15090` text and the 15088 close: MATCH.
- Persisted `L23_zevfira_povtor = 10.0` and `HeroHasParty = 2.0` remain
  byte-verified from the configured save (iteration 1455).
- `policies`, `policy_flags`, spatial fields: still UNOBSERVABLE.

## Not observed

- Completed-state re-entry to page 886 after the close: the follow-up `TALK`
  moved the hero instead of opening a page. That is iteration 1457's target.
- A native save written after the close (the harness resets `runtime/
  disposable/work` after each run, so no post-close `.sav` exists to read).

## Cleanup

All three runs `COMPLETED`, `hkcu_restored: true`,
`disposable_reset_after: true`, `cleanup_errors: []`; no GoldenLand/DXWnd
process remains; `work` equals `base`. Outputs under `runs/`.
<!-- /re-report -->

<!-- re-start {"iteration": 1457, "iteration_id": "Iteration1457", "cycle_id": "RE-C100", "started_utc": "2026-11-01T08:56:36.543867+00:00"} -->

<!-- re-report {"iteration": 1457, "iteration_id": "Iteration1457", "cycle_id": "RE-C100", "outcome": "completed", "body_sha256": "3451a0488f3e3e732957dda8a7db77494be211ab0cff0ff994b37307ccfdeaec"} -->
# Iteration 1457 — RE-C100 r1 completed-state re-entry attempt

Outcome: COMPLETED (negative on the extra check; no product change).

## What changed

`_npc_head` returned a point 6 px above the magenta cluster, which the game
resolves as ground — the click walked the hero instead of talking. It now
returns the centroid of the head band, inside the sprite.

## Runs

| run | pid | steps | result |
|---|---|---|---|
| `…T085636Z-input-15321bbc` | 19092 | 10 | page 15090 at step 7, the step-8 answer closed it with Zemfira in the party panel; a 6 s hover plus a final `TALK` walked the hero instead of opening a page |
| `…T090026Z-input-bfb01429` | 7208 | 9 | the located in-sprite point resolved to ground this run; steps 7–9 produced no page |

## Status of the extra check

Completed-state re-entry to page 886 after the 15088 close is **not**
observed. After the close the hero and Zemfira stand apart in some runs, so a
single located click can land on ground and the following row click does
nothing. This is an extra check: the C100 acceptance asks for the reunion
checkpoint vicinity and the field differential, both already recorded
(iterations 1455/1456).

## Cleanup

Both runs `COMPLETED`, `hkcu_restored: true`, `disposable_reset_after: true`,
`cleanup_errors: []`; no GoldenLand/DXWnd process remains; `work` equals
`base`; outputs under `runs/`.
<!-- /re-report -->
