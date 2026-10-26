<!-- re-plan {"cycle_id":"RE-C061","revision":1,"status":"active","type":"Source-backed read-only selected-save identity","global_milestone":"G5","baseline_iteration":1261,"review_baseline":1261,"N":3,"latest_review":"reviews/review-RE-C060-r4.md"} -->

# RE-C061 — Human-readable stored identity in ordinary save selection

## Coherent outcome and accounting

Make the existing READ_ONLY save browser identify the selected save using its
source-backed stored user-name and caption, rather than only a filename and
technical record/area keys. Recover the exact native/storage meaning and text
encoding FIRST, then publish only the supported values through ordinary slot
selection/reselection, preserving the current playable session unchanged.

This is an explicitly independently useful read-only selection capability,
not a fixture-only milestone, native save loading, player/actor admission,
saved-world restore or checkpoint repair. A stored name is not proof of the
visible player's identity; a stored caption is not automatically a resource
title. Native/storage association remains to be established at selection.
Do not add saved time, thumbnails, new save paths or a full BT_INFO decoder.

C061r1/G5/N3, baseline/review1261, zero starts/reports; first unused1262,
review by1264 or a standing early criterion. Hard maximum10 unique substantive
starts includes failed/research-only/interrupted work. N is a maximum, not a
quota or one start per query. Combine required producer recovery, supported
implementation and actual intended-consumer verification.

C060 CLOSED PARTIAL finalr4/G1, acceptance_met:false, project_complete:false.
All ten canonical starts1252–1261 remain PARTIAL, none unfinished; original
baseline1251, intervals4/4+3/3+1/3+2/2. No native pause/resume or same-calendar
gate join, no new pause-input consumer.1259's menu-open calendar advancement
and blocked post-close sample remain bounded facts. No r5 or renamed pause/
clock-input continuation. All earlier parked verdicts remain unchanged.

## Necessary dependencies and reuse

- replay/save_reader.py load_info_fields already frames exactly one BT_INFO,
  reads user-name, skips36 fixed bytes, reads a caption then an ASCII area key,
  and requires exact trailing closure. The caption is currently discarded.
  Reuse this parser and existing SavError behavior; do not introduce a second
  BT_INFO walker. If the return contract changes, migrate every caller/test.
- replay/save_browser.py configured_save_slots/SaveSlot already enumerate
  numeric configured saves and bind technical identities to filenames. Reuse
  this selection identity and error path. Do not infer actor/world identity
  from record order, BT_PNAME prefixes or matching strings.
- replay/input_play.py open_save_browser/show_slot_names publish the current
  selected slot and technical metadata. Extend that ordinary surface; do not
  add a parallel viewer, preview mode or separate metadata UI application.
  Preserve existing packaged-scene preview, read-only wallet/Hero inspection,
  generic scene-load restrictions, ordinary close/reopen and main controls.
- evidence/save-record-stream-20261003.json and
  evidence/client-save-subsystem-20261003.json are source-recovery starting
  points, not a proven caption/name-display join. Use targeted existing
  native Client reader/publication work only as needed to establish meaning,
  framing and encoding. Never infer bytes from text that happens to look right.
- Retained native load-menu observations for slot0 and slot1 include readable
  preview captions:1259's pinned slot0 run and909's slot1 selection. Reconcile
  exact fixture/module identities before using a retained image as comparison;
  if it cannot establish the selected field contract, obtain only the missing
  bounded ordinary selection observation using existing disposable machinery.
  Selecting a row is sufficient; no game load, save, movement or actor action
  is required for the native metadata comparison.
- Existing host-path, text/resource, Tk observer and input-pin conventions.
  Keep source saves immutable. Any missing/corrupt source intervention uses a
  guarded project-local copy and existing configured-input mechanism, not
  protected-root writes, synthetic metadata injected into production, a broad
  filesystem audit or private cache resets.

## Dependent work and checkpoints

1. **Join stored fields to their native meaning, then integrate.** Starting at
   the current exactly framed BT_INFO parser, recover only the name/caption
   producer/reader, field boundaries, decoding and native publication needed
   for this outcome. Resolve exact saved bytes independently against the
   selected native fixture/visible caption; keep raw/decoded/semantic claims
   distinct. Preserve exact text, do not normalize it into a guessed asset
   title or use a live actor capture as a saved field.
   Extend the existing parser/result and all affected callers without legacy
   shims; publish supported stored name/caption on the ordinary selected row.
   Unsupported text/source must be explicit, never stale prior-slot text or
   a plausible fallback. No full save model or parser taxonomy.
2. **Complete the real selection/lifecycle consumer.** On one frozen revision,
   serial fitted scale1/2 actual pointer input opens the existing browser,
   selects at least two source-distinct saves, reselects the first and closes/
   reopens. Capture readable whole-client and selected-detail images proving
   each displayed value belongs to the CURRENT slot. Compare against the
   independent stored-byte/native reference, not observer expected literals.
   Preserve technical identity and preview/inspection controls; no gameplay
   state may be committed by read-only selection. After browser close, continue
   an existing admitted Kotar page/ordinary control to show the host session
   still works; no full dialogue/Journal matrix or actor-admission campaign.
3. **Prove the source and publication edges in that same consumer.** Disconnect
   only the new selected-text publication edge while leaving real slot
   selection/technical metadata operational; observe loss of new text, exact
   callable restoration and ordinary reselection recovery. Separately exercise
   a real same-path missing/corrupt source refusal in the guarded copy, visibly
   excluding prior-slot name/caption leakage; restore exact bytes and retry
   through ordinary close/reopen/reselection, without clearing private caches.
   Refusal must preserve the existing gameplay session. Combine this with the
   final both-scale route, not a standalone fixture substituted for acceptance.

Local parser/query/observer/input repairs remain in-plan. Missing information
is not permission to invent field semantics or switch to timestamp/thumbnail
work. A material mismatch/no supported source route warrants an early review,
not endless adjacent-field analysis. Do not spend a start per helper/query.

## Observable acceptance

- Exact supported stored name/caption framing/encoding/native meaning and
  current-slot identity have independent evidence. Missing/invalid/unsupported
  data never becomes invented user, actor identity or stale previous-slot text.
- Actual ordinary browser selection/reselection/close/reopen shows correct,
  readable selected text at both fitted scales on the final frozen revision.
  Two source-distinct selections and return to the first prove replacement,
  not a label copied from one fixture. Retained native comparison is pinned
  to the same save identity; otherwise obtain the required bounded observation.
- Publication-only ablation/exact restoration/ordinary retry and separate real
  same-path source refusal/exact byte restore/ordinary retry are visibly
  observed. Technical selection stays usable during publication ablation.
  Refusal never leaks stale name/caption or changes the playable session.
- Owner/script/quest/diary/dialogue identity and earned state remain unchanged
  by read-only browser actions; expected live clock advancement is not a state
  corruption. An ordinary host-session continuation works after browser close.
  No full-world invariant or native restoration claim.
- Finite actual consumed project/save/resource inputs and production/observer
  revisions are pinned BEFORE consumption and checked after each attempted
  route, including failure finalization; generated outputs are distinguished.
  A finite consumer scope suffices, not a whole-host/import/OS-loader census.
- Full original foreground identity is recorded before UI/input, revalidated
  at mainloop/pre-restore and matched afterward. Every input is HWND/PID/
  foreground gated. Serial unique native/port/scaled runs, readable refusals,
  reachable normal Close/Quit, saved original mainloop return, destroyed
  windows/root, zero callback/harness errors, no residual ordinary timer and
  attributable cursor/foreground/audio teardown. No native audio-stop claim.

Default runs relevant existing contract tests after implementation and actual
consumer smoke; add permanent tests only for meaningful behavioral boundaries.
Update replay/README.md with the proven stored-text feature and exact limits.
Optimization UNMEASURED; no performance or framework objective.

## Review, boundaries and parent application

Review after at most three starts/by1264, or early ONLY on achieved outcome,
materially invalidated route/scope, necessary protected-file change or repeated
equivalent failures with no useful in-plan alternative. Hard maximum10; preserve
every start/report across any revision. No silent scope/gate reduction.

No C060 pause-event/calendar continuation; no C053/C052/C056/C058/C042 receipt
or matrix repair, equipment/combat/trade/travel, actor-admission or appearance
campaign. No full save/load implementation, save creation/overwrite/deletion,
world-state restoration, new driver/watcher or native keyboard assumptions.
Resolve paths through automation.host_paths. Every intentional write is under
project_root/outside protected roots; runtime changes only disposable/work.
Shared STOP/mode/single-primary/accounting/review/reporting gates unchanged;
only operator clears STOP. No new user-only prerequisite or permission gate.
UA-C023-ATTACH stays optional/dormant; UA-OMO-VERSION fulfilled.

Final review: reviews/review-RE-C060-r4.md.
Verbatim C060 archives/closure: reviews/archive/RE-C060/.
Recovery: reviews/transitions/RE-C060-to-RE-C061.pre-transition.json.
Ready genuine-cycle receipt LAST: reviews/transitions/RE-C060-to-RE-C061.json.
Closed-C060 reporter input: reviews/archive/RE-C060/reporter-inputs.json.

Default verifies actual fresh bridge role/definition/success/usage/result and
transition, aligns factual STATE/sole NEXT at1261, activates C061, then completes
ONE fresh verified closed-C060 re-results-reporter @task result with parent-
clock recorded_utc and acknowledges it BEFORE begin1262. Do not repeat C059
reporting or report superseded C060 revisions. Re-read shared live gates.
Reviewer does not edit STATE/status/RESULTS_RU/implementation/evidence/LOOP or
launch RE/runtime/input/tests/builds/agents/continuation/staging/commit.
