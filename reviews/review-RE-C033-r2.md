# RE-C033 r2 interval review — close completed; select authored reply execution

## Executable verdict

**Decision: close_completed; cycle outcome COMPLETED; acceptance_met:true.**
The original bounded movement→one NPC initial-page→PORT_ONLY dismiss→movement
outcome is met. Close RE-C033 final r2 at five unique starts1049–1053, five
completed canonical reports, no unfinished IDs. R1 used4/4; r2 closes EARLY on
achieved outcome at1/3 (two unused), cycle5/10. No erased accounting, acceptance
relaxation, retroactive C032 upgrade or whole-project completion.

Select **RE-C034 r1/G2, N4, baseline/review1053, first unused1054**: execute one
authored Zemfira reply (892, «Ни о чем. Пойдем дальше.») through the existing
script/session/delivery consumer, then reopen through the current-camera target
and resume movement. The reply's exact close/effect/re-entry contract is a
required producer to recover, NOT established by this review. This is new reply
execution, explicitly excluded from C033, not another initial-page or native-
dismiss-polish cycle. No new approval gate; continue after activation/reporting.

## Independent acceptance audit

Read the assigned plan/reports/state/status, preceding review, products1049/1053,
the production entry/click callers, the retained1053 harness, all six final JSONs,
the earlier non-target/HUD consumer artifacts and native/port page screenshots.
Offline structural checks parse the actual JSON values and compare current source
hashes; no game, debugger, research probe, suite, build or agent was launched.

1. **Camera change precedes successful entry at BOTH scales.** The phase records
   order stage→camera_change→stale_point→target_click. Actual follow control moves
   camera[176,294]→[176,342]. Staging is[72,80]. The old point[598,502] leaves the
   page closed; transformed[598,454] opens `zemfira_initial`. Delivery is
   DISPLAYED with keys[886,892,6645,4391], source CSCRIPT_CALCULATED and the four
   exact native-backed lines, then CLEARED on explicit dismiss. Screenshots
   visibly contain the prompt and all three replies at scales1/2.
2. **Connection-only ablation is causal at BOTH scales.** The throwaway harness
   replaces only `dialogue_entry.zemfira_target_hit` with false. Production
   `on_ground_click` imports it at dispatch time; the failed predicate bypasses
   only `open_zemfira_dialogue` and falls through to `movement.command_screen`.
   No entry evaluator, marker generator, delivery, compositor or movement module
   is disabled. Harness checks target-marker presence and real entry-row10.0.
   Same point[598,454] yields no page, no delivery, destination[64,88] and sampled
   moving cell[69,82]; that cell is NOT asserted as a settled target arrival.
   Independent unpatched restored sessions open the page at both scales.
3. **Failed-entry control uses the actual caller at BOTH scales.** A separate
   throwaway patch removes only `L23_zevfira_povtor` from returned configured-save
   rows. Target routing remains connected. The real opener calls the real entry
   calculation, which raises before page assembly/delivery; source rejects the
   absent value, not a default0. Both JSONs record the exact absent-variable
   error, no page and no delivery. World/cell/camera/destination/dialogue-index
   snapshots are unchanged across the target click. This establishes sampled
   caller invariance, not a census of every world/owner field.
4. **Composed behavior is retained.** Restored modal before/after snapshots are
   equal, explicit PORT_ONLY dismiss closes the page, and subsequent actual
   ground input settles at[71,79] under camera[176,342]. In the negative arms
   ordinary ground input still moves the actor. Earlier retained1050-path
   scale1/2 JSONs separately show beside-marker input opening no wrong page and
   moving to[69,88], plus HUD input preserving the sampled state. The same six
   production hashes match these older rejection runs and all six1053 runs.
5. **Exit is callback-clean in the retained finals.** Every final1053 JSON has
   errors:[], failures:[], counters.callback_errors:[], clean_exit:true, and one
   actual Quit phase. The handler remains installed through mainloop return;
   no phase filtering discards teardown callbacks. This supports these observed
   runs, not an all-future-schedules guarantee. C032's original teardown failures
   remain historical partial closure; C033 repaired that consumer dependency.

## Artifact identity and bounded claims

Final paths under `runs/iteration1053-zemfira-r2-acceptance/`:
`restored-scale1d`, `restored-scale2`, `ablation-scale1c`, `ablation-scale2`,
`failed-entry-scale1`, `failed-entry-scale2`, each `acceptance.json`.
Full hashes, current production/member/scenario-related provenance inputs and
screenshot identities used in this review are pinned in
`reviews/archive/RE-C033/transition-verification.json`.

The two restored JSONs record harness b9521f32ce4a0c226dc98df90e55a3d1a36abfe0297b505aebbfd60f4c5ea1f5;
the four negative JSONs and CURRENT harness record
c4254938ce9a371802b6314ffa29300afe39e17a3693c2a36029ce81ebe8f289.
Do NOT claim all six executed one immutable harness revision: the earlier harness
source is not separately retained here. The current reviewed driver, recorded
phase/state/delivery results, screenshots and identical production identities
support the finite acceptance verdict; old-code reconstruction is not claimed.
The harness contains no production-file writes; all six recorded production
identities match current files. This is not a before/after filesystem audit.

Earlier failed/incomplete attempts remain under their distinct1053 paths:
restored-scale1, restored-scale1b, restored-scale1c, ablation-scale1,
ablation-scale1b. They are not silently replaced by the final successful paths
and are not separate unaccounted RE iteration IDs. The archived reports header
still describes the pre-1053 revision transition; canonical starts/reports, not
that stale prose, establish the five-start accounting. Archive it verbatim.

Self-composition pixel equality proves the port overlay path, NOT native layout
parity. Native prompt/reply content/order has the independent1049 frame oracle.
Marker/hit/dismiss remain PORT_ONLY at retained world[774,796]; no tracked live
pose, native body/geometry/proximity or global-map engine dispatch is established.
Reply selection/effects/follow-on dialogue remain unimplemented/unobserved at
closure. Other save pages fail closed on unsupported predicates. No dismissal
was observed after injected ESC WITHOUT a game-level positive keyboard-delivery
control; do not revive the stronger universal ESC-exclusion claim. Saved inputs
and captured occupancy are not natural admission/general saved-world restoration.

## Successor rationale, dependencies and operational limits

A second initial-page actor adds breadth but no script transition. Merely tying
PORT_ONLY dismiss to static close text adds no executable reply selection. Choose
one real authored answer→evaluator→delivery-close/re-entry path. Reuse C033's
supported entry, actual target/camera/movement and existing Kotar answer/session
producers. Do not hardcode reply892 to the current dismiss callback or reset all
session state to saved defaults after the reply. Recover exactly the LastPhrase/
LastAnswer and any world-effect inputs/outputs read/written by this finite branch.
A no-effect branch is sufficient if established, not assumed; no whole VM/party
subsystem is required. Unsupported replies stay explicitly unsupported.

Native numbered-reply closure is still an input dependency. Change method before
another attempt: positively gate the opened exact page, derive and retain the
FIRST NUMBERED reply row separately from the prompt, and inspect its selected
point in the frame before a bounded mouse action. Reuse current actor identity,
foreground/screenshot/input/cleanup gates. No ESC inference, generic detector
framework, stale pointers, blind retries or repeat of seven equivalent failed
close probes. Static branch recovery and implementation may proceed independently
where supported; review a materially invalidated route rather than fabricate a
native result or quietly replace intended-consumer acceptance with a fixture.

Measured operational proxy: C033's first two starts established/integrated the
link;1051/1052 added acceptance/native-close work with seven diagnosed native
attempt paths;1053 closed the three original consumer gaps in one start with
six final sessions. This supports combining valid dependencies/implementation/
consumer checks and using distinct pinned attempts. It is NOT a CPU/time speedup
measurement; performance/usage benefit remains unmeasured. No optimization,
cache/telemetry, new observer or continuation framework is selected.

## Exact factual STATE/NEXT alignment for default

Keep Iteration:1053, every lesson/high-water and all historical findings. Record
RE-C033 CLOSED COMPLETED finalr2/G2,1049–1053=5/10, r1=4/4,r2=1/3, five completed
reports/no unfinished IDs.1053 adds acceptance, not new production behavior.
Retain the PORT_ONLY/admitted/unsupported/native-unknown qualifications above.
RE-C032 remains partial. Do not edit prior canonical reports or upgrade native
reply closure before it is observed.

Sole Current NEXT: verify completed specialist/routing metadata and
`reviews/transitions/RE-C033-to-RE-C034.json` with verify-transition; align factual
STATE/NEXT without changing owner files, activate, inspect status, dispatch ONE
fresh existing @task `re-results-reporter` using
`reviews/archive/RE-C033/reporter-inputs.json`, verify its unique complete Russian
C033 cycle_result and acknowledge `reported --cycle RE-C033`. Then reread live
STATE/plan/status/mode/STOP/one-primary/ownership, begin unused1054 once, and
recover the exact authored886→892 selected-reply/session/effect/close/re-entry
contract as the first dependency of RE-C034, integrating when supported rather
than spending a start on a standalone dump. No new external authorization.

Verbatim final plan/reports/global/user-action preimages are byte-verified before
replacement under `reviews/archive/RE-C033/`. R1 archives/revision receipts remain
immutable. Closure/reporter inputs and ready transition receipt name all five
starts. Default owns activation/status/STATE and reporter dispatch/ack; review
leaves them untouched. LOOP, evidence, implementation and RESULTS_RU unchanged;
no staging/commit/model-role mapping edits. Parent verifies routing, not the
specialist label. No genuine user-only blocker. UA-C023-ATTACH stays dormant;
UA-OMO-VERSION stays fulfilled; only operator clears STOP.
