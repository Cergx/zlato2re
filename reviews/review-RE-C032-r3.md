# RE-C032 r3 — mandatory hard-cap close

## Verdict: CLOSED PARTIAL; close and reselect

Ten unique starts1039–1048, final interval1046–1048=3/3; no extension is legal.
All ten starts have final reports: nine partial and1048 completed. Preserve that
report verbatim; the strategic cycle verdict is PARTIAL, not a rewrite of1048.
The native-backed southwest capability and its in-session consumer acceptance
are delivered. Strict callback-clean shutdown is NOT established: both final
restored runs contain a real teardown TclError despite `clean_exit:true` and
`errors:[]`. Consequently the plan's unqualified clean-exit acceptance is unmet.
The whole project remains incomplete. No user-only blocker or new approval gate.

## Independent result assessment

Read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md explicitly, then live
STATE/LOOP/plans/reports/status, products1046/1048 and primary command/arrival,
consumer JSON, adapter and retained acceptance harness. Workflow status is
review_pending. This review ran no game, debugger, research, tests or build.

- Native1046: entity1 starts[73,81], selected target[59,83], exact raw input frame
  `8b1e29bfc3fb2f66697af7fa7a830b7e6a3cd597d16e49bd2081c8fcb6cdd8f2`.
  Independent sampled native route and calculated route both equal
  `[[60,81],[59,82],[59,83],[59,83]]`; sampled contiguous traversal reaches
  cell[59,83], world[714,750], float[714.5847778320312,750.19677734375], heading4,
  idle/action0, zero velocity and no remaining path. Source: native2 commands,
  samples and arrivals under `runs/iteration1046-southward-correction-native2/`.
  The stable-target native gate ran. One-correction success is synthetic actual-
  sender proof ONLY; no native correction-path claim, nor planner-call atomicity.
-1047 integrated exact-frame occupancy and bounded southwest direction admission
  through the existing planner/mover/callers, not copied waypoint output or an
  unrestricted southward pathfinder. Earlier NW/NE/direct support is retained;
  unknown terrain/occupied destinations and unsupported indirect directions
  remain guarded. Natural world admission and moving NPCs are not supplied.
-1048's actual Tk Label ground bindings at scales1/2 reach the matching native
  route and settled pose. Real follow controls move camera[176,294]→[176,342].
  The same screen point resolves[58,83] now, versus[58,78] under stale camera;
  the subsequent click moves and settles[58,83]. This follow-up is PORT_ONLY
  calculated behavior, NOT an independently native-observed second command.
  Active rejection/HUD input preserves sampled mover state, manual pan disables
  follow without moving the actor, and modal exclusion is exercised.
- Retained deferred display reconstruction observes the scheduled display,
  not just selected frame state or a forced repaint. Both normal runs retain
  walking/idle frame advancement and zero reconstruction mismatches. Direction-
  only in-memory ablation rejects the same new click at both scales; restored
  fresh processes pass. All four JSON source identities and every referenced
  screenshot hash match current files. Inspected actual scale1 arrival and scale2
  post-follow screenshots: visible world/actor/control/status surfaces support
  the bounded result; no native appearance/layout parity follows.

### Correction to product/report1048: shutdown is not callback-clean

Both `restored-scale1/viewer-result.json` and `restored-scale2/viewer-result.json`
have ONE `captured_callback_tracebacks` entry with phase `teardown`:
`input_play.py:2509 movement_tick → refresh → input_play.py:1774 root.focus_force`
raises `TclError: can't invoke "focus" command: application has been destroyed`.
The callback-hook self-check is separate and deliberately injected; these two
teardown entries are NOT that self-check. Ablation runs have no such entry.
The harness's empty `errors` list and true `clean_exit` therefore prove normal
return/no acceptance-phase failure, not absence of real callback errors across
exit. Do not repeat “all four final sessions zero callback errors” or discard
teardown attribution. This review qualifies the evidence without editing it.
Default should add this factual correction to STATE/evidence through its own
ownership; archived reports and original observations remain immutable.

Scale2 observed zero turning samples; adapter replaces a mandatory turn-sample
assertion with a tautology. It is NOT independent scale2 turn-hold proof. That
sampling limitation does not refute route/arrival/display checks, which remain
observing. No new permanent test should copy that tautology. Neither this nor
the unexercised native correction arm is the reason for a new route campaign.

## Limits and operational bottleneck

Captured/admitted terrain patch[54,64,80,90], dimensions100x118, entity1 and
immutable command-time NPC occupancy only. Snapshot admission is not arbitrary
pose restoration. Camera/follow, animation association/pacing and Siger body
remain PORT_ONLY; Siger is NOT the native controlled actor's appearance.
1039/1040's first-waypoint mismatch remains unresolved for that different case;
1046's independently matching subset does not explain it or unlock all south.

Seven initial partial starts produced no new production movement; the final
three produced native contract, integration and actual consumer acceptance.
This is a measured start-count/integration proxy, not a CPU or time baseline.
Usage/time/speedup remain unavailable. The demonstrated bottlenecks were stale
selector inputs, fragmented guard-only milestones and report filtering that
missed teardown callbacks. Reuse existing harnesses with distinct attempt paths
and inspect raw attributed errors; no observer/framework/cache/telemetry project.
Known unrelated1047 suite failures remain out of scope; no whole-suite-green claim.

## Successor: RE-C033 r1, G2, N4, baseline/review1048

Choose a genuinely new playable link: one bounded registered RL_5 NPC interaction
opens its source-calculated initial dialogue through the actual movement/input/
display consumer, with movement continuity after closing. Prefer the already
observed entity2 Zemfira (`L0.P1044_Zemfira`) as a candidate, NOT a proven talkable
binding. Required first dependency: prove the exact target's authored dialogue
and runtime identity/entry inputs; do not assume a person resource is a dialogue
script. Only one independently supported nearby target is required, not all NPCs,
full natural admission, native visual-body recovery or a general interaction VM.
If that candidate lacks an authored talkable route, default may select another
already registered target inside the verified patch on actual source evidence;
absence of any bounded candidate materially invalidates this approach and merits
review, not invented dialogue or an unrestricted content census.

The plan covers source/identity/entry-input producers, one independently native-
observed initial page, minimum supported evaluator/caller integration, then real
scale1/2 movement→current-camera target click→dialogue/modal close→next movement,
with wrong-target/source/entry-state rejection and entry-connection ablation/
restoration. Native hit/proximity policy can remain unknown if the port policy is
explicit PORT_ONLY; no arbitrary native-distance claim. Read-only initial-page
entry is independently useful; no reply/reward/equipment subsystem is required.
Do not reselect C032 shutdown/another quadrant/selector correction as C033's
outcome. The shutdown defect is retained as a real local consumer dependency:
repair its actual callback lifecycle when touching this consumer and verify
exit; never swallow TclError or filter it from acceptance. C032 stays historically
partial, not reopened/relabelled to gain budget. Paused/exhausted campaigns stay
paused/closed; no C017/C020 startup mask/admission revival, C023 travel, C024 voice,
C029 appearance, C031 rarity/d5 or P382/Ivlis continuation.

## Archive, transition and reporting

Verbatim final plan/reports archived BEFORE replacement/reset:
- `reviews/archive/RE-C032/task-plan-r3.md`
  SHA256 `831dd3d25e8ac64e947817b3fa94aaf167ae88299188d62d6611834690ac1b80`.
- `reviews/archive/RE-C032/iteration-reports.md`
  SHA256 `94272f1f8b7399f39d7662e43018ea4f2c2f2b9ac630412c7a130c3eed3d361b`.

Preimages of GLOBAL_PLAN/USER_ACTIONS are also archived. Earlier r1/r2 plans,
reports, revision closures and receipts remain immutable. Closure records all
starts, nine partial/one completed reports, failed attempts and this strategic
partial verdict. Validate archives/accounting/next plan before REPORTS reset;
write `reviews/transitions/RE-C032-to-RE-C033.json` ready LAST. Default verifies
and activates; reviewer does not mutate status, STATE, evidence or RESULTS_RU.
After activation dispatch ONE fresh existing @task re-results-reporter with
`reviews/archive/RE-C032/reporter-inputs.json`; verify complete Russian cycle
entry and acknowledge reporting before new C033 RE. Parent verifies actual
specialist routing from OMP metadata, not this session's role label.

## Exact factual STATE/NEXT alignment for default

Keep `Iteration: 1048`, all lessons/high-water/unrelated history. Add factual
correction:1048 in-session acceptance passed at both scales; both restored runs
also captured one teardown movement_tick/refresh/focus_force TclError after root
destruction. Zero callback errors only describes acceptance phase, not full exit.
RE-C032 CLOSED PARTIAL, finalr3,G2,1039–1048=10/10 starts; r1=4/4,r2=3/3,r3=3/3;
nine partial/one completed canonical reports, no unfinished IDs. Delivered bounded
southwest route/native arrival and scale1/2 Tk acceptance; unqualified callback-
clean shutdown unmet. Keep native one-correction unverified and all domain limits.
RE-C033 r1,G2,N4,baseline/review1048,0/4,firstunused1049 is SELECTED pending default
activation and required closed-C032 reporting, not already executing.

Sole Current NEXT: verify specialist completion/routing and ready transition;
run verify-transition; apply factual STATE correction/summary; activate receipt;
verify C033 active/C032 reporting pending; dispatch/verify one @task reporter with
reporter-inputs.json and acknowledge `reported --cycle RE-C032`. Then reread live
STATE/plan/status/mode/STOP/one-primary/ownership gates and begin1049 once to
establish one existing RL_5 NPC's exact source/identity/initial-entry-input
contract, continuing through supported interaction and actual consumer acceptance.
No duplicate review, no C032 extension and no new RE before reporting settles.

LOOP intentionally unchanged: stable charter fits. No user assistance required;
UA-C023-ATTACH remains dormant/advisory; only operator clears STOP.
