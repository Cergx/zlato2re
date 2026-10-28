# RE-C079 r2 — supported names; consumer acceptance still incomplete

## Verdict and accounting

**Decision: `revise_approach`; retain RE-C079; acceptance_met:false; project_complete:false.**
Keep the same resource-named live-owner overview outcome. No cycle close,
reporter, renamed task, or upgrade of earlier PARTIAL outcomes.

Canonical REPORTS contains four unique starts **1340–1343**, each reported
COMPLETED, none unfinished/failed/interrupted/research-only. Original baseline1339;
r2 review baseline1341/N3; actual r2 interval **2/3**, cycle **4/10**. Evidence1343
and its canonical report incorrectly call this 3/3; pending status says boundary
at1344, but1344 has not started. Preserve canonical bodies and correct those claims
explicitly in the next factual handoff. This is not budget exhaustion. The joined
envelope provides a concrete acceptance claim to assess, but inspection below does
not establish achieved outcome; do not manufacture a third start or another trigger.
Resolve this already-pending review through this decision, not a duplicate review.

Select **C079r3/G3/N3**, original baseline1339, review baseline1343,
next1344, review by1346 or earlier only under protocol criteria. All four starts
and reports remain consumed. The new interval is a maximum, not three mandatory
microtasks; its full use would bring the cycle to7/10.

## Scope and independently inspected evidence

Explicitly read AGENTS.md and the cycle workflow, STATE/sole NEXT, LOOP, active
plan/REPORTS/status, selected GLOBAL_PLAN/USER_ACTIONS, r1 review, assigned1342/1343
evidence, terminal/naming regressions/README, retained runner/observer/finalizer/
supervisor sources and selected process streams/sidecars/checkpoint. Ran read-only
workflow status (`review_pending`, reporting null), path guard and offline artifact,
AST and accounting checks. No product execution, RE, tests/builds, game/debugger/Tk/
input, delegation, staging or commit by this reviewer.

Offline verification establishes:

- Acceptance records59/59 runner checks; finalizer records55/55 verdicts. These
  are their actual recorded populations, not proof that every required gate exists.
- All **24 finite execution pins** agree before/after/current. All **14 retained
  child stdout/stderr hashes** match acceptance metadata.
- Seven distinct child PIDs/exits: named14624/0, edge21860/0, guarded5476/2,
  restored19880/0, reader5664/0, corrupt13908/2, refusals4904/0.
  Supervisor binds runner22240/0 and finalizer10584/0 in distinct processes.
- `named.json` and retained `pre-reader-named.json` are byte-identical. Reader
  sidecar records that same checkpoint digest before/after owner inspection.
- AST counts27 test methods. The assignment's full-suite634-green claim was not
  independently established from a retained suite log here and was not rerun.

## Real behavior supported, without acceptance inflation

The existing `_print_owner` enumerates actual current-owner rows and calls the
shared guarded name producer, keeping raw kind/reference/amount. The configured
money/bracelet names remain `Деньги` / `Браслет Алдана` with
`STRONG_INFERENCE; native lookup unproven`; no second decoder or label cache.

The retained named child actually runs ordinary stdin commands through generated
`3551 → 3AAD → 3583`, shows money-only then earned money/bracelet rows, inspects
1019, continues retained321A, shows one bracelet and dated Journal482, saves and
quits. A distinct ordinary `--resume-checkpoint` reader shows `closed_repeat`
and both names. Guarded missing-sdb startup returns2/empty stdout; exact same-path
restoration and fresh named earn run are retained, with populated copy hashes.
Unknown/unowned detail refusals and corrupt startup refusal also execute.

The envelope edge child shows two explicit unavailable suffixes, then correct names
on the same ordinary command in the same child. Its fault is at the suffix helper,
not at the required shared resolver. `_print_owner` now catches every `Exception`
from that helper; this does not establish a general optional-resource error contract
and can conceal programming defects. The original suffix already handles
OSError/KeyError/ValueError from the actual resolver, including ConnectionError.
Do not use the wrong fault seam as justification for broad exception suppression.

All this is calculated CAPTURED/ADMITTED/PORT_ONLY. No native name-lookup recovery,
native UI/actor/save/world parity, whole-game playability, combat/trade/travel,
new native input or GUI acceptance. Optimization **UNMEASURED**.

## Remaining original gates — concrete evidence gaps

1. **Complete read-only observation is absent.** `wrap_observe.py:38–56`
   records summaries, not complete supported state: no raw owner item records
   (including kinds/amounts), full script dictionary, quest pending/records,
   dated diary contents, full page, presentation IDs, resource identities or
   explicitly absent fields. `clock.snapshot()` omits actual `active`,
   `last_tick`, `weekday_bias` (`game_clock.py:14–40`). The label
   `edge-full-dict-equality` compares only this reduced dictionary. Named
   overview/detail read-only equality and recorded file hashes are not asserted
   at every required boundary. Owner observation ends before the ordinary
   `inspect` command's subsequent Journal rendering.
2. **Required command/output joins are incomplete.** `acceptance.py:318–338`
   checks aggregate substring counts and two sidecar name cells, not each exact
   printed row against that boundary's live raw tuple/name/qualification.
   The positive named route never issues `inspect 812`; only1019 is inspected.
   Reader checks at418–423 likewise count strings and preserve bytes; neither
   runner nor finalizer joins decoded saved owner records to the fresh reader's
   complete live rows. Sidecar-derived names do not independently prove what
   the terminal printed.
3. **Wrong ordinary fault seam.** Observer94–106 replaces
   `KotarTerminalSession._owned_row_name_suffix`, not
   `item_catalog.resolve_item_display_name`. The1342 regression does replace
   the shared resolver, but progresses via private `_choose` and calls
   `_print_owner` directly (tests1166–1201), not ordinary dispatch/run. Its comment
   calling that an ordinary same-loop retry overstates what it runs. The
   envelope's observer separately calls the unfaulted resolver, so its names
   remain populated during the suffix fault. There is no required ordinary
   shared-resolver disconnect/full-state/file/exact-callable retry proof.
4. **Independent semantic finalization is absent.** `finalizer.py:43–48`
   accepts runner booleans;82–97 only checks sidecar/artifact existence and
   the resume flag. It never reads sidecar values or checkpoint contents to
   recompute owner/name/state/file/retry joins. Hash/PID/exit/pin verification
   is useful integrity evidence, not independent semantic acceptance.
5. **Player documentation is still unchanged for this feature.** README1192
   still only says owner/Journal summary; the inspected Kotar section contains
   no named-overview example or explicit `[name unavailable]` fallback. This
   is the same documentation gap called out in r1, not a newly invented gate.

These are missing original observations and one mis-targeted experiment, not a
request for the entire inventory, checkpoint, clock or native subsystem. Passing
counts cannot replace them. Operational proxy: four substantive starts delivered
one naming feature, catch-all hardening, regressions and an integrity envelope;
the previously requested complete observation/independent semantic join is still
missing. No speed/cost improvement is measured. Repair this bounded execution
method instead of adding unrelated child arms or test-count increments.

## r3 executable method and owner/default handoff

Retain the outcome and existing useful routes. Before execution, map each original
gate to ordinary commands and retained independent observations. Use a fresh
attempt directory; preserve1343 and all failed attempts verbatim.

- Reuse existing complete session-observation patterns rather than inventing
  another summary. Capture raw owner records, supported script/quest/dated diary/
  clock/page/delivery/presentation/admission/resource state and explicit absence.
  Observe the whole ordinary overview/detail inspection, not just a partial
  renderer. Compare each read-only boundary and checkpoint existence/bytes.
- In one actual configured ordinary child: initial overview; authored earn;
  earned overview; **both**812 and1019 detail; retained repeat; overview; eligible
  explicit save/quit. Segment stdout by boundary and compare exact complete rows
  to observed live records. Reader joins restored raw owner fields to the retained
  decoded saved records and corresponding printed names; no new load campaign.
- Fault only the shared name resolver at a reached ordinary inspect edge. Arm
  it after passive pre-observation so the observer cannot consume the fault.
  Observe raw rows plus unavailable names, full state/file equality, exact callable
  restoration and identical ordinary command retry in the SAME child. Do not
  replace run/dispatch/loader or use suffix-only injection as its substitute.
  Review the catch-all against the intended handled error contract; avoid masking
  unrelated implementation errors merely to pass the harness.
- Retain the real configured project-copy sdb startup refusal/exact same-path
  restoration/fresh named earn route and populated source-to-copy integrity.
  Corrupt/unknown-detail arms may remain useful but do not substitute for missing
  gates. No extra matrix/framework/child quota is required.
- Finalizer must independently read streams, full sidecars, saved document and
  copied-file hashes and recompute the actual semantic comparisons, then verify
  finite consumed input/code/config/anchor/resource pins. Supervise both exits.
  Update the player-facing overview/fallback/qualification docs. Parent runs
  relevant checks after owner work; tests alone do not close acceptance.

This bounded assignment writes **only this review**. No plan, STATE, REPORTS,
status, archive, receipt, implementation or evidence was modified. This document
is not a ready revision receipt and does not self-prove specialist routing.

Owning strategist materialization, without re-reviewing this same state: archive
verbatim r2 plan and pre-revision REPORTS with hashes and a revision closure
`cycle_closed:false`; preserve every start/report body; write r3 plan and update
REPORTS metadata only, never reset reports. Align current GLOBAL_PLAN/short Russian
USER_ACTIONS as needed; LOOP needs no change. Correct plan78's stale review-by1342
when writing r3. Verify archives/accounting/owner files, then write ready revision
receipt LAST at `reviews/transitions/RE-C079-r2-to-r3.json`. Default verifies actual
bridge receipt and `verify-revision`/`revise`; review stays pending until verified.
No reporter inputs, activation or reporter dispatch for this in-cycle revision.

Default STATE alignment: retain factual Iteration1343, lesson135/high-water136 and
all milestone facts. Replace stale2/10/0-of3 NEXT plus obsolete successor fragments
with ONE NEXT: C079r3/G3/N3, baseline1339/review1343,1340–1343 preserved,4/10 cycle,
0/3 new interval,next1344/by1346,acceptance false, whole project incomplete.
Append explicit factual corrections to evidence1343/report claims (2/3, not3/3;
integrity finalizer, not independent semantics; suffix seam, not shared-resolver
ordinary acceptance). Do not rewrite canonical report bodies or discard counts.

No user-only blocker or new permission/desktop gate. Сейчас помощь пользователя
не требуется. Keep UA-C023-ATTACH optional/dormant and UA-OMO-VERSION fulfilled;
STOP/pause, protected inputs, single primary, native driver and role routes unchanged.

## Executable decision

```json
{
  "cycle_id": "RE-C079",
  "reviewed_revision": 2,
  "decision": "revise_approach",
  "cycle_closed": false,
  "cycle_remains_open": true,
  "closed_cycle": null,
  "acceptance_met": false,
  "project_complete": false,
  "next_cycle": "RE-C079",
  "next_revision": 3,
  "type": "Resource-named current-owner overview in the existing foreground-free Kotar terminal",
  "global_milestone": "G3",
  "baseline_iteration": 1339,
  "review_baseline": 1343,
  "review_budget": 3,
  "N": 3,
  "cycle_hard_max": 10,
  "preserved_iterations": [1340, 1341, 1342, 1343],
  "preserved_outcomes": {"1340": "completed", "1341": "completed", "1342": "completed", "1343": "completed"},
  "unfinished_iterations": [],
  "failed_iterations": [],
  "counted_iterations": 4,
  "previous_interval_consumed": 2,
  "previous_interval_budget": 3,
  "next_iteration": 1344,
  "review_by_iteration": 1346,
  "review_path": "reviews/review-RE-C079-r2.md",
  "revision_receipt_path": "reviews/transitions/RE-C079-r2-to-r3.json",
  "materialization_required": true,
  "reset_reports": false,
  "reporter_required": false,
  "reporter_input_paths": [],
  "user_only_blocker": null
}
```
