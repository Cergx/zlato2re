<!-- re-reports {"cycle_id":"RE-C104","revision":1,"review_baseline":1466,"N":3} -->

# Active autonomous RE iteration reports

C104 r1/G2/N3, original baseline 1466, review baseline 1466; ZERO
starts/reports (0/10), interval 0/3, next 1467/review by 1470, hard 10.
Prior C103 inputs archived BEFORE this genuine-cycle initialization:
final r1 plan `reviews/archive/RE-C103/task-plan-r1.md`, ALL THREE reports
`reviews/archive/RE-C103/iteration-reports.md`, closure
`reviews/archive/RE-C103/closure.json`.
C103 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (HUD sweep
mapped character/spellbook/spell-slot/perk screens with the exact double
blocker: no probed mouse HUD point opens a menu with save entries and
keyboard does not reach the game; items 1/3/4/5 supported with item 1 in
blocked form, item 2 blocked for a stated cause; zero product files
changed; seven ceiling starts unused). No prior revision closure exists
for C103.
Review: reviews/review-RE-C103-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C103/.
Recovery: reviews/transitions/RE-C103-to-RE-C104.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C103-to-RE-C104.json.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT
at 1466 preserving 1464–1466/1411/history/136 lessons/all accounting,
activates, then ONE verified existing @task C103 report with fresh
parent-clock UTC/unique complete result/ack BEFORE 1467. No reviewer
activation/dispatch.

C102 CLOSED COMPLETED finalr1 at 3/10, acceptance_met:true (onward leg
roster + follow MATCH; keyboard-dead/mouse-live contract; spellbook
mapped at (902,745)/(960,745); menu with save entries unlocated; zero
product files changed; seven ceiling starts unused). No prior revision
closure exists for C102.
Review: reviews/review-RE-C102-r1.md.

C101 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (completed-state
886 re-entry unobserved with the exact proximity/no-page block; post-close
save unwritten across F5 VK x4 plus scan 0x3F x1 with zero artifacts;
items 1/3/4/5 supported with item 1 in blocked form, item 2 blocked for a
stated cause; zero product files changed; seven ceiling starts unused).
No prior revision closure exists for C101.
Review: reviews/review-RE-C101-r1.md.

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

PLANNED distinct outcome: sample the post-close native state read-only in
memory from the SAME proven reunion checkpoint in the disposable runtime
and join it against the port Save#2 contract over the decodable
observable subset (no save write required); product change only on a
bounded defect; an undecodable sample closes partial with the exact
reason. The 1454 consumer acceptance, the C100 vicinity/differential, the
C101 detector/loop/negatives, the C102 onward leg plus keyboard/mouse
contracts and the C103 HUD map stand and are not recertified; reuse them
as producers.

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

<!-- re-start {"iteration": 1467, "iteration_id": "Iteration1467", "cycle_id": "RE-C104", "started_utc": "2026-11-01T11:17:15.477068+00:00"} -->

<!-- re-report {"iteration": 1467, "iteration_id": "Iteration1467", "cycle_id": "RE-C104", "outcome": "completed", "body_sha256": "397335a3b209d096142e44ba06a23fe84383608a3123d94ee6e5c7904494b49e"} -->
# Iteration 1467 — RE-C104 r1 in-memory variable sample

Outcome: COMPLETED (sample taken; undecodable with this layout; no product
change).

## Tool

`tools/_native_menu_input.py` gained a `SAMPLE` step and `_vars_sample`:
a read-only scan (`PROCESS_QUERY_INFORMATION | PROCESS_VM_READ` only) over the
WOW64 address space, 64 KB `ReadProcessMemory` chunks, byte search for
`L23_zevfira_povtor`, `HeroHasParty` and `LastPhrase`, then a decode of
`[u32 len][name][double]`.

Positive control: the same decode returns 10.0 and 2.0 from a synthetic
len-prefixed buffer, so the parser fires when the layout is present.

## Runs

| run | pid | result |
|---|---|---|
| `…T111945Z-input-73baa480` | 15132 | first sample: 3911 chunks, 230 834 176 bytes, 67 name hits, values unparsed (no length check yet) |
| `…T112306Z-input-0cf52ca7` | 16088 | refined decode: **93 name hits, 0 plausible entries** |

Both runs executed the proven route to the 15088 close and sampled the live
process afterwards.

## Finding

The variable names do exist in the readable address space (script/string data),
but **no occurrence is followed by the length-prefixed double the save format
uses**. The in-memory representation of the variable table is therefore not the
BT_VARS layout, and no decoder for the runtime table exists — the sample is
undecodable with this method, which is the exact blocker for this start.

## Cleanup

Both runs `COMPLETED`, `hkcu_restored: true`, `disposable_reset_after: true`,
`cleanup_errors: []`; no GoldenLand/DXWnd process remains; `work` equals
`base`.
<!-- /re-report -->

<!-- re-start {"iteration": 1468, "iteration_id": "Iteration1468", "cycle_id": "RE-C104", "started_utc": "2026-11-01T11:27:11.902171+00:00"} -->

<!-- re-report {"iteration": 1468, "iteration_id": "Iteration1468", "cycle_id": "RE-C104", "outcome": "completed", "body_sha256": "5f71f072633649e4f7269a40a2223ec000fc1c7e9bee58b8b0cbe0fb0aa1e650"} -->
# Iteration 1468 — RE-C104 r1 pointer-follow variable sample

Outcome: COMPLETED (both session overrides decoded natively; no product
change).

## Method

`SAMPLE2` / `_vars_pointer_sample` in `tools/_native_menu_input.py`, read-only
(`PROCESS_VM_READ`): find the variable's ASCII name, scan committed readable
regions for a 4-byte pointer to that string, then read a 96-byte window around
each referrer and look for the expected double.

## Result — run `…T112712Z-input-2766d7a0`, pid 11196

| variable | name string | pointer word | value address | value |
|---|---|---|---|---|
| `L23_zevfira_povtor` | `0x104616c8` | `0x104616b0` | `0x10461698` | **10.0** |
| `HeroHasParty` | `0x1044efc8` | `0x1044efb0` | `0x1044ef98` | **2.0** |

Both sampled **after** the 15088 close (the route ran first, `SAMPLE2` last).
The value sits 24 bytes before the dword that points at the name — the observed
relation for both entries, not a general claim about the table.

## Join against port Save#2

| field | port | native memory | status |
|---|---|---|---|
| `L23_zevfira_povtor` | 10.0 | 10.0 | MATCH |
| `HeroHasParty` | 2.0 | 2.0 | MATCH |
| party roster | `[L2_1.P143_Zemfira]` | not decoded | UNOBSERVABLE |
| policies / flags / spatial | code1 / `{}` / viewer | not decoded | UNOBSERVABLE |

Iteration 1467's name-anchored byte scan found 93 name occurrences but zero
entries in the save's `[len][name][double]` layout; this pointer-follow is the
method that decodes the live table.

## Cleanup

`COMPLETED`, `hkcu_restored: true`, `disposable_reset_after: true`,
`cleanup_errors: []`; no GoldenLand/DXWnd process remains; `work` equals
`base`.
<!-- /re-report -->

<!-- re-start {"iteration": 1469, "iteration_id": "Iteration1469", "cycle_id": "RE-C104", "started_utc": "2026-11-01T11:30:55.654303+00:00"} -->

<!-- re-report {"iteration": 1469, "iteration_id": "Iteration1469", "cycle_id": "RE-C104", "outcome": "completed", "body_sha256": "2d893bf58b6d76c102e4538e0527d540bb26736ee9cad057e92515723c46ef9f"} -->
# Iteration 1469 — RE-C104 r1 roster pointer probe

Outcome: COMPLETED (roster still undecodable; cleanup deviation repaired and
recorded; no product change).

## Run

`runs/20261101T113059.782069Z-input-98b8b717`, pid 4848, 11 steps: the proven
route to the 15088 close, then `SAMPLE3` (pointer-follow for
`L2_1.P143_Zemfira`, no expected double).

## Result

- 16 string occurrences of `L2_1.P143_Zemfira`.
- 1 referrer (`0x3e7f108`) holding a pointer to the name; the surrounding
  window contains only zero doubles — no membership structure or roster count.
- Roster membership therefore stays **UNOBSERVABLE**; the two decoded fields
  remain `L23_zevfira_povtor = 10.0` and `HeroHasParty = 2.0` (iteration 1468,
  both MATCH Save#2), with policies, flags and spatial fields also
  unobservable.

## Cleanup deviation (recorded, repaired)

The harness reported `disposable_reset_after: false` with
`reset: [WinError 299] ReadProcessMemory or WriteProcessMemory was partially
completed`. An explicit `automation.disposable.reset()` then returned
`reset: true`, `baseline_hashes_match: true`, `external_writes: false`, and
`work/game/GoldenLand.exe` matches `base` byte-for-byte with the same mtime.
The disposable tree is therefore restored; the deviation and the repair are
recorded here rather than smoothed over.
<!-- /re-report -->
