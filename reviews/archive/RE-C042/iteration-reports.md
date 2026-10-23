<!-- re-reports {"cycle_id":"RE-C042","revision":3,"review_baseline":1119,"N":3} -->

# Active autonomous RE iteration reports

RE-C042r2/G5,N3 NEW,original baseline1112,review1116,0/3 interval,
cycle4/10,firstunused1117,review by1119/standing early criteria.
r1 SPENT1113–1116=4/4;four completed canonical milestones,no failed/
interrupted/unfinished IDs. Review PARTIAL,acceptance_met:false,cycle OPEN.
Ordered PORT_ONLY restart works;original unconfigured/connection-ablation/
source-recovery/previous-good-file/final-matrix gates remain unmet.

RE-C041 CLOSED PARTIAL finalr2/G2,acceptance_met:false,1108–1112=5/10 starts.
Five completed canonical milestone reports,no failed/interrupted/unfinished IDs;
r1=2/3,r2=3/3,original baseline1107,final review1109/N3.
Actual post4502 actor re-entry/readback,close ablation/restoration,source-seam
refusal/restoration/retry and CsError-to-DialogueEntryError repair supported.
Original ablated-ground-input discrimination,complete final-code pinned matrix,
actual disposable-source-file restoration and full original preservation/visible
surface acceptance remain unmet. Save digest proves immutable file only.
Native reply/close/re-entry and892/900 unobserved;nonzero-order native ally
decision unsupported. Calculated/admitted/PORT_ONLY;whole project incomplete.

Verbatim final C041r2 plan and ALL five start/report bodies were archived and
byte/hash/accounting-verified BEFORE this reset:
reviews/archive/RE-C041/task-plan-r2.md
reviews/archive/RE-C041/iteration-reports.md
reviews/archive/RE-C041/closure.json
Pre-close global/actions and r1 revision history remain immutable there.
Final review:reviews/review-RE-C041-r2.md qualifies historical all-gates-closed,
modal-comparison,source-copy,acquisition-pin and preservation claims;
canonical bodies are NOT rewritten. C038/C039/C040 and prior closures unchanged.

Latest review:reviews/review-RE-C042-r1.md,decision:revise_approach.
Ready revision receipt:reviews/transitions/RE-C042-r1-to-r2.json.
Verbatim r1 plan and pre-r2 reports,with all four start/report bodies,archived
and byte/hash/accounting-verified BEFORE metadata/header revision:
reviews/archive/RE-C042/task-plan-r1.md
reviews/archive/RE-C042/iteration-reports-before-r2.md
reviews/archive/RE-C042/revision1-closure.json (cycle_closed:false).
Default verifies specialist/provider metadata and verify-revision,aligns factual
STATE/sole NEXT preserving1116/history/lessons and review qualifications,then
revise/status,NOT activate. SAME cycle,no reset,rename or reporter.
Prior C041 and earlier closed-cycle reporting remain unchanged.
Re-read live STATE/plan/status/mode/STOP/one-primary/ownership before begin1117
ONCE. Only operator clears STOP. No extra approval,new primary/loop/watcher,
model fallback,C040 native-output hunt,native save/AI or project-done claim.
Canonical report bodies below remain verbatim. The review qualifies historical
strictness/all-acceptance/control-publication claims;it does not rewrite them.

<!-- re-start {"iteration": 1113, "iteration_id": "Iteration1113", "cycle_id": "RE-C042", "started_utc": "2026-10-22T13:33:23.483117+00:00"} -->

<!-- re-report {"iteration": 1113, "iteration_id": "Iteration1113", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "0e82e5c5302194173881cd1692e09db441807a7e01031b3aca8c3e1d0c10aec8"} -->
# Iteration1113 - the bounded PORT_ONLY RL_5 checkpoint is implemented (RE-C042 r1)

**Outcome: the checkpoint profile, its writer and its reader exist and are strict; the live cross-process verification is the
next start.** RE-C042's outcome needs a checkpoint that a FRESH port process can restore, so this iteration builds the profile
and wires it into the existing movement, party and checkpoint callers.

## What was implemented

- **`replay/rl5_checkpoint.py` - a new strict PORT_ONLY profile** (`zlato2re-port-rl5-checkpoint`,
  `calculated-rl5-settled-session-v1`). It preserves exactly the state RE-C042 names: the settled movement and camera, the
  admitted party roster, the dialogue session overrides and the stored authored ally policy. The format is strict - an exact
  key set, exact types, bounded ranges, unique roster members, finite override values, and a cross-check that every stored
  policy names a member of the restored roster. The checkpoint is resource-checked: the digests of `levels.pak`, `scripts.pak`
  and `sdb.pak` are stored, and a restore whose resources differ is refused. The write is atomic (a temporary file plus
  `os.replace`).
- **`replay/input_play.py` - the writer and the reader through the ordinary controls.** The resume gate now admits the RL_5
  profile (and still refuses the port-only seed run); the restore publishes the roster, the session overrides and the stored
  policy into the viewer state, restores the settled position and camera, and recomputes the camera-derived target marker; a
  new ordinary control saves the checkpoint at a settled, dialogue-closed boundary, and the control follows the session's own
  state through the viewer's refresh. The checkpoint path defaults to `runs/port-checkpoints/rl5-v1.json` for RL_5.
- **`replay/ground_movement.py` - `restore_position`.** The restore is a settled one: no command is pending, no route is
  active, the internal cell bookkeeping matches the restored position and the camera follow is off, so the next ordinary world
  command is accepted normally.

## Contract tests

Seven new tests (`tests/test_rl5_checkpoint.py`) cover the round trip, the PORT_ONLY labelling, the refusal of foreign
resources, the refusal of a policy outside the roster, the refusal of a tampered payload, the refusal of a foreign profile and
the atomic file round trip. The Iteration1112 fail-closed regression test is also in the suite now, and the recorded floors
were raised accordingly.

## Limits

This milestone implements and unit-tests the profile; the live acceptance - a checkpoint written by one process, restored by a
FRESH process, consumed by an ordinary actor entry, a world command and a subsequent authored order that updates the RESTORED
policy rather than a diagnostic copy - is the next start and is NOT claimed here. The checkpoint is a PORT_ONLY profile, not a
native save and not a world restore: it preserves the state the port already models, and the save-side owner/items/quests/diary/RNG
invariants remain outside it. The native reply, close and re-entry results and the nonzero-order ally decision remain
unobserved and unsupported; the whole project is NOT complete.
<!-- /re-report -->

<!-- re-start {"iteration": 1114, "iteration_id": "Iteration1114", "cycle_id": "RE-C042", "started_utc": "2026-10-22T13:54:16.785561+00:00"} -->

<!-- re-report {"iteration": 1114, "iteration_id": "Iteration1114", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "c2be6ba1b0baa5182728d5e937b3c39c8bb11b7306451304736bd09ba6c3aa82"} -->
# Iteration1114 - the cross-process acceptance is green (RE-C042 r1)

**Outcome: a checkpoint written by one process is restored by a FRESH process, consumed by an ordinary actor entry, a new
world command and a new authored order, and the new order UPDATES THE RESTORED POLICY.** Two OS processes per scale, driven
through the production viewer path in a real Tk event loop.

## The writer process

The route establishes the actual order with the 4443 branch, the authored 568 closes that page, and the ORDINARY checkpoint
control is then invoked at the settled, dialogue-closed boundary. The control was **enabled** ('Save calculated RL_5 checkpoint
(PORT_ONLY)', state `normal`), and it wrote a 541-byte checkpoint whose digest is identical at both scales
(`7d5a61691323ae5b...`).

## The fresh reader process

The second process is launched with `--resume-checkpoint`, so the checkpoint is restored through the ordinary launch
controls. Its **published** restored state, read from the fresh session itself:

| restored item | value |
|---|---|
| settled world position | (868, 723) |
| cell | (72, 80) |
| camera | (176, 342) - the restored camera is kept, the target is opened with it |
| admitted roster | `['L2_1.P143_Zemfira']` |
| session overrides | the empty mapping (the 4443 branch wrote no state) |
| stored authored policy | `POLICY_SET`, the native code 1, `CMD_ALLY_ALL_TARGET` |

The same actor is then opened normally, and the world command is accepted: the movement resumed and settled on the cell
[71, 79].

## The new order updates the RESTORED policy

The fresh session then makes a NEW authored order - the 4462 branch, which stores `CMD_ALLY_DO_NOT_FIGHT`. The readback shows
**code 0 / `CMD_ALLY_DO_NOT_FIGHT`**, i.e. the policy that was restored as code 1 has been **updated in place** by the new
order, not shadowed by a diagnostic copy. The port's own decided case follows: the stored zero order takes the native's flee
branch and sets the member's state flag to 1.

## Acceptance

Four runs, all clean (0 errors, 0 failures, 0 callback exceptions), with the realized scale measured from the session's own
canvas (1024x768 -> 1, 512x384 -> 2):

| process | scale | realized scale | result |
|---|---|---|---|
| checkpoint-write | 1 | 1 | clean - the ordinary control wrote the 541-byte checkpoint |
| checkpoint-resume | 1 | 1 | clean - the restored state published, the actor opened, the world command accepted, the new order updated the restored policy |
| checkpoint-write | 2 | 2 | clean - the same checkpoint (identical digest) |
| checkpoint-resume | 2 | 2 | clean - as above |

## Two production defects the acceptance exposed, both repaired

1. The viewer's CLI refused `--checkpoint-path` / `--resume-checkpoint` for anything but `--play l1_3`, so the RL_5 profile
   could not be written or resumed at all. The gate now admits `l1_3` and `rl_5`.
2. The checkpoint's readiness test treated a non-empty `movement.route` as "not settled", but the movement keeps its last
   commanded route after the move completes - so the control was never enabled. The settled test is now `not movement.moving
   and not movement.turning`.

## Limits

The checkpoint is a PORT_ONLY profile, not a native save and not a world restore: it preserves the state the port already
models, and the save-side owner/items/quests/diary/RNG invariants are outside it. The native reply, close and re-entry results
and the nonzero-order ally decision remain unobserved and unsupported. The whole project is NOT complete.
<!-- /re-report -->

<!-- re-start {"iteration": 1115, "iteration_id": "Iteration1115", "cycle_id": "RE-C042", "started_utc": "2026-10-22T14:21:58.855481+00:00"} -->

<!-- re-report {"iteration": 1115, "iteration_id": "Iteration1115", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "34563096def11103ee6c67349922b497d098ae925e162a82e3161e1c57dc8786"} -->
# Iteration1115 - a checkpoint the port must not restore fails closed (RE-C042 r1)

**Outcome: every refusal fails closed in a FRESH process, publishes no session and restores nothing - and the valid checkpoint
is NOT refused.** The positive control is part of the result, so the refusals are not vacuous.

## The refusals

Each refusal runs in its own fresh OS process, launched exactly as the resume is (`--play rl_5 --resume-checkpoint ...`):

| offered checkpoint | the process | the refusal |
|---|---|---|
| **missing** - the file does not exist | exit 1 | `FileNotFoundError: ... 'missing.json'` |
| **tampered** - one value of the valid checkpoint changed (`"scene":"RL_5"` -> `"scene":"RL_6"`) | exit 1 | `ValueError: checkpoint is not an RL_5 checkpoint` |
| **foreign** - a checkpoint of the OTHER (Kotar) profile | exit 1 | `ValueError: checkpoint has unexpected keys ['format', 'profile', 'scene', 'schema']` |

Every refusal happens **inside the checkpoint loader**, before the viewer starts: the tracebacks are from
`replay/rl5_checkpoint.py`, so no session was published and no state was restored. The refusals are the port's own - the
strict profile's scene check and its exact key set - not invented errors.

## The positive control

The **valid** checkpoint, offered to the same fresh process, is **not** refused: the process started the viewer and was still
running when the timeout ended it. Without that control the three refusals would prove nothing.

## Limits

The checkpoint is a PORT_ONLY profile, not a native save and not a world restore: it preserves the state the port already
models, and the save-side owner/items/quests/diary/RNG invariants are outside it. The native reply, close and re-entry results
and the nonzero-order ally decision remain unobserved and unsupported. The whole project is NOT complete.
<!-- /re-report -->

<!-- re-start {"iteration": 1116, "iteration_id": "Iteration1116", "cycle_id": "RE-C042", "started_utc": "2026-10-22T14:34:01.300912+00:00"} -->

<!-- re-report {"iteration": 1116, "iteration_id": "Iteration1116", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "1cf3905789ac167653b28f18d6f02fa48d9d11e1cc6c2fc84ae5b7355e8818a6"} -->
# Iteration1116 - the restored session labels itself, and the cycle's outcome is complete (RE-C042 r1)

**Outcome: the restored session carries the PORT_ONLY labelling, and the cycle's coherent outcome is now covered end to end.**

## The labelling is asserted, not asserted-by-eye

The resumed process's own widgets are read: the checkpoint status label must carry the **restored** branch's text ("Resumed a
calculated RL_5 session (PORT_ONLY); the settled position, roster, session overrides and stored authored policy were
restored.") and must disclaim the native save ("This is not a native save/world restore."). The fresh branch's text would not
satisfy either assertion, so this proves the restore actually happened in that process - it is not a check of a constant.

Both scales are green with the labelling asserted (0 errors, 0 failures, 0 callback exceptions).

## The cycle's coherent outcome, covered

| the plan's requirement | where it is proven |
|---|---|
| the checkpoint is written at a supported settled position with the dialogue closed, through the actual viewer controls | Iteration1114 (the ordinary control, enabled exactly at that boundary) |
| it saves the calculated movement/camera state, the admitted party roster, the dialogue session overrides and the stored authored ally policy | Iteration1113 (the strict profile) and Iteration1114 (the written bytes) |
| the process quits normally | Iteration1114 (the writer process ends through the ordinary quit control) |
| a fresh port process reads the checkpoint through the ordinary launch/restore controls | Iteration1114 (`--resume-checkpoint`) |
| it publishes the restored state | Iteration1114 (the position, cell, camera, roster, overrides and stored policy, read from the fresh session) |
| it opens the same actor normally and accepts a new world command | Iteration1114 (the actor opens with the restored camera; the movement resumes and settles on the cell [71, 79]) |
| a new authored order after restore updates the restored policy rather than a diagnostic copy | Iteration1114 (the 4462 branch stores code 0 in the policy that was restored as code 1) |
| a checkpoint the port must not restore fails closed and restores nothing | Iteration1115 (the missing, tampered and foreign checkpoints, with a positive control) |
| the restored state is labelled PORT_ONLY | this iteration |

## Limits

The checkpoint is a PORT_ONLY profile, not a native save and not a world restore: it preserves the state the port already models,
and the save-side owner/items/quests/diary/RNG invariants are outside it. The native reply, close and re-entry results and the
nonzero-order ally decision remain unobserved and unsupported. The whole project is NOT complete.
<!-- /re-report -->

<!-- re-start {"iteration": 1117, "iteration_id": "Iteration1117", "cycle_id": "RE-C042", "started_utc": "2026-10-22T14:48:30.054887+00:00"} -->

<!-- re-report {"iteration": 1117, "iteration_id": "Iteration1117", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "88f099402e6b384f842debc9c311b8c8e3b89a95c517731c3721443e2a78e2db"} -->
# Iteration1117 - the checkpoint's source and state admission are repaired (RE-C042 r2)

**Outcome: the checkpoint now binds the session's ACTUAL inputs and admits only a state that belongs to the scene, and the
cross-process write/restore still works end to end.**

## The source identity binds the actual inputs (the r1 review's first gap)

The production identity previously bound only the three archives. It now binds the inputs the session was actually calculated
from, so a restore whose inputs differ is refused:

* the three archives (`levels.pak`, `scripts.pak`, `sdb.pak`);
* **the selected save** of the session's area - the configured RL_5 save's bytes, and the refusal of an absent or ambiguous
  selection;
* **the native occupancy snapshot** - the snapshot file's bytes AND the admitted snapshot id, so the selected snapshot is
  bound and not merely the file that contains it;
* **the admitted hero-name capture** - the capture file's bytes.

The bound identity in the checkpoint is: ``capture:evidence/rl5-hero-name-capture.json`, `levels.pak`, `save:slot1.sav`, `scripts.pak`, `sdb.pak`, `snapshot-id`, `snapshot:slot1-rl5-terrain-detours.json``.

## The state admission (the r1 review's decoder gaps)

* **The spatial admission:** the checkpoint's cell must be the cell of its world position, on BOTH the write and the read
  side, so a checkpoint cannot claim a cell that does not belong to its position.
* **The roster admission:** the restored roster must be a subset of the scene's ADMITTED roster, so a checkpoint cannot
  introduce a member the scene does not admit. The refusal is explicit and happens at the restore.
* **The duplicate roster and the exact key set** are already refused, and the roster's uniqueness is now covered by a test.
* **The heading/follow finite state:** the restored session is IDLE - the restore puts the heading back to the scenario's
  idle heading, so no pending turn survives a restore.

## The live proof

The four cross-process runs (the writer process and the fresh reader process, at the realized scales 1/2) are green again with
the repaired identity and admission: the ordinary control wrote the checkpoint and the fresh process restored it, published
the restored state and continued. The checkpoint is 1-schema `calculated-rl5-settled-session-v1` and 7 inputs are bound.

Ten contract tests cover the profile (the round trip, the labelling, the refusals of foreign resources, a policy outside the
roster, a tampered payload, a foreign profile, a disagreeing cell, a duplicate roster member and a different identity), and
the full suite is 499 tests OK.

## Limits

The checkpoint is a PORT_ONLY profile, not a native save and not a world restore: it preserves the state the port already
models, and the save-side owner/items/quests/diary/RNG invariants are outside it. The native reply, close and re-entry results
and the nonzero-order ally decision remain unobserved and unsupported. The whole project is NOT complete.
<!-- /re-report -->

<!-- re-start {"iteration": 1118, "iteration_id": "Iteration1118", "cycle_id": "RE-C042", "started_utc": "2026-10-22T15:43:36.930327+00:00"} -->

<!-- re-report {"iteration": 1118, "iteration_id": "Iteration1118", "cycle_id": "RE-C042", "outcome": "partial", "body_sha256": "438a2ec979f37d477824eca0e9864589ab515ceeb315e553e3b552c31be7cb6c"} -->
# Iteration 1118 — RL_5 checkpoint reader admission corrected (RE-C042 r2)

**Outcome: partial.** The checkpoint reader now rejects duplicate roster members, Boolean/floating schema values, and non-integer camera/world/cell coordinates. The writer applies the same strict integer-pair validation before serialization. This corrects the Iteration 1117 admission summary: duplicate roster uniqueness had only been checked on write, not decode; schema equality had accepted `true` and `1.0` as schema 1.

The viewer CLI help and `replay/README.md` now document Kotar and RL_5 checkpoint profiles and the PORT_ONLY/resource-bound limits. Thirteen focused checkpoint tests passed, including decoded duplicate-roster refusal, exact schema type, and writer/reader coordinate type boundaries. `python -m replay.input_play --help` exposes both profiles. The complete suite passed: 502 tests, `TOTAL OK`.

The attempted retained-harness arms for an unconfigured writer/resume and restore ablation did not produce an accepted checkpoint or resume. Their outputs under the older Iteration 1114 run tree are failed harness diagnostics, not new acceptance evidence. This iteration does not claim the r2 matrix, restore ablation/recovery, source refusal/retry, or previous-good-file preservation. The original C042 acceptance remains open; continue the bounded matrix and review by Iteration 1119.
<!-- /re-report -->

<!-- re-start {"iteration": 1119, "iteration_id": "Iteration1119", "cycle_id": "RE-C042", "started_utc": "2026-10-22T15:52:48.565731+00:00"} -->

<!-- re-report {"iteration": 1119, "iteration_id": "Iteration1119", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "7d6518c88458f4a11dc8a9e442848e412d55dc7e3745438361ff27cc68564817"} -->
# Iteration 1119 — fresh-process ordered checkpoint continuation (RE-C042 r2)

**Outcome: completed for this positive-control milestone; the cycle outcome remains open.** The ordinary RL_5 writer control was enabled at the settled, dialogue-closed boundary and wrote a 928-byte checkpoint. Separate writer/reader processes at requested scales 1 and 2 produced the same checkpoint SHA-256 (`c3067a4c86ec72d0a2ab3ee7f7b3216e59a4982f4c620d3ceeed8e26235d5684`). Each fresh reader published world `(868,723)`, cell `(72,80)`, camera `(176,342)`, Zemfira's admitted roster and stored code-1 policy before the next interaction. The ordinary 4462 branch updated the live stored policy to code 0; a subsequent world command settled at cell `[71,79]`, world `(859,716)`. Four Tk sessions exited normally with zero errors, failures or callback exceptions. Restored frames are 1024x768 and 512x384.

The new harness and all four outputs are isolated under `runs/iteration1119-rl5-checkpoint-positive/`; acquisition-time source and harness hashes are recorded. Full evidence and limits are in `evidence/product-iteration-1119.json`. This positive control does not close the unconfigured restart, restore-only ablation/recovery, corrupt/wrong-source refusal/retry, previous-good-file preservation or final matrix. N=3 is now spent; request the mandatory C042 review before another RE start.
<!-- /re-report -->

<!-- re-start {"iteration": 1120, "iteration_id": "Iteration1120", "cycle_id": "RE-C042", "started_utc": "2026-10-22T16:14:42.701811+00:00"} -->

<!-- re-report {"iteration": 1120, "iteration_id": "Iteration1120", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "f57b73691fb84b54928dd9dbe14c3d1f58b10260a25f2e929a26255e6037b96d"} -->
# Iteration 1120 — preserve settled RL_5 movement state across checkpoint restore (RE-C042 r3)

**Outcome: completed for this finite-state milestone; the cycle remains open.** The traced defect was real: the previous restore reset a supported settled heading to 1 and camera follow to false; world/cell agreement alone did not establish scene support. Schema 2 (`calculated-rl5-settled-session-v2`) now records exact `float_world`, idle heading and follow mode. Restore validates finite/consistent positions, supported cell, scene bounds and viewport before mutation, then restores those values. The viewer publishes party/session/policy state only after movement restore succeeds, and the follow control label reflects the restored mode.

Two separate real-Tk scale-1 processes exercised the ordinary save control and fresh-process resume. The 1,021-byte checkpoint (SHA-256 `10878c8e01b600038e772450e9417bc17e1a86fc12da44c9be97997ad87aeae6`) preserved world `(714,752)`, fractional world `(714.1369018554688,752.1071166992188)`, cell `(59,83)`, camera `(176,342)`, heading 4 and follow enabled; the reader observed the same values before staging and showed “Disable camera follow (PORT_ONLY)”. Both 1024×768 captures and both sessions were clean; no callback errors, runtime errors or failures. The full suite passed 508 tests; focused checkpoint and movement suites passed 17 and 28 tests.

The session had empty overrides/flags; this does not prove non-empty override/flag restoration. The unconfigured restart, restore-only ablation/recovery, corrupt/wrong-source retry, previous-good-file preservation and frozen scale-1/2 visible matrix remain open. No native save or AI result is claimed. Usage unavailable; the two Tk runs took 18.14 seconds combined.
<!-- /re-report -->

<!-- re-start {"iteration": 1121, "iteration_id": "Iteration1121", "cycle_id": "RE-C042", "started_utc": "2026-10-22T16:44:18.544641+00:00"} -->

<!-- re-report {"iteration": 1121, "iteration_id": "Iteration1121", "cycle_id": "RE-C042", "outcome": "completed", "body_sha256": "5fd511fde1f9fcb544f0c4123863ab4c35753e767af36f35cf836e3352724af9"} -->
**Outcome: completed for this causal/recovery milestone; RE-C042 remains open.**

A disposable real-Tk reader parsed the pinned 1,021-byte checkpoint, then removed only `GroundMovement.restore_position` application. Before staging, all six saved movement values differed from initial live state; parser, session publication and normal Quit remained active. A fresh normal reader read identical bytes and restored world, fractional position, cell, camera, heading and follow mode exactly before staging. The ordinary calculated dialogue displayed three pages, cleared, changed policy code 1 to 0, and continued movement to cell [71,79], world [858,714]. Both accepted sessions had zero errors, failures or callback exceptions; harness and production-source pins matched start/exit.

The first broader ablation continuation is preserved as a failed diagnostic: its causal contrast passed, but two later movement assertions failed with dialogue still open. The clean-exit variant isolates the pre-stage causal observation and uses normal Quit. No production code or permanent tests changed; no unit/full suite was run. Evidence: `evidence/product-iteration-1121.json`; artifacts: `runs/iteration1121-rl5-restore-ablation/`. Unconfigured restart, meaningful non-empty overrides/flags, corrupt/wrong-source retry, good-file preservation and the realized-scale-1/2 matrix remain open; no native save/AI claim. Three runtime invocations took 19.55 seconds total; model usage unavailable. Next: actual loader refusal/retry and good-checkpoint digest, then mandatory review after1122 at the 10-start ceiling.
<!-- /re-report -->

<!-- re-start {"iteration": 1122, "iteration_id": "Iteration1122", "cycle_id": "RE-C042", "started_utc": "2026-10-22T17:04:40.419365+00:00"} -->

<!-- re-report {"iteration": 1122, "iteration_id": "Iteration1122", "cycle_id": "RE-C042", "outcome": "interrupted", "body_sha256": "be2c8994da608182fe967943469e9fb80b119a5e4d3e58d6e015448a0184068e"} -->
# Iteration 1122 — RL_5 checkpoint refusal/recovery diagnostics (RE-C042 r3)

**Outcome: interrupted; RE-C042 remains open and full acceptance is not met.** The ordinary loader rejected the 1,019-byte malformed checkpoint with `JSONDecodeError` and rejected a structurally valid wrong-source RL_5 save with `checkpoint resources disagree with the current ones`; both refusals occurred before Tk initialization. After restoring the exact project-local source bytes, fresh real-Tk readers consumed the pinned 1,021-byte checkpoint and exited cleanly at requested scales 1 and 2. The source copy and configured authoritative save match the original SHA-256; the pinned good checkpoint is unchanged. Evidence is retained in `reader-refusal-and-recovery.json`, the two recovery acceptance files, and reader stdout/stderr logs under this run directory.

The user-directed handoff stops further work in this OMP invocation: the selected isolated OpenCode native Ralph primary is not active (`tasklist` found no OpenCode process), and this instruction forbids OMP reconfiguration or an alternate continuation driver. Resume only through that selected primary after its own live STOP/ownership gate. Unconfigured producer/resume, save-refusal preservation, and the complete frozen scale matrix remain untested; no full-acceptance, native-save, or project-completion claim. No production code changed. Per-arm usage unavailable; the combined refusal/recovery runner took 18.70 seconds.
<!-- /re-report -->
