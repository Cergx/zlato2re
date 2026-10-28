# RE-C077 r2 review — publication repaired; intended-consumer proof still incomplete

## Verdict and accounting

**revise_approach; cycle_closed:false; acceptance_met:false; project_complete:false.**
Keep RE-C077/G5 and its original live-load outcome. Preserve ALL six canonical
COMPLETED starts/reports1320–1325, including their original claims and subsequent
qualifications; none is unfinished. Original baseline1319, r2 review baseline1322,
interval3/3, cycle6/10. Authorize **r3/N3, review baseline1325, next1326,
review by1328**, earlier on achieved outcome or existing protocol criteria.
This is one dependent consumer-acceptance interval, not one start per assertion.
No new cycle, cycle closure, REPORTS reset, activation or closed-cycle reporter.

## Independent assessment and real behavior

Explicitly read AGENTS.md and the cycle workflow, LOOP, current STATE/plan/
REPORTS/status, the r1 review, all three assigned r2 evidence files, terminal,
relevant codec/clock/admission producers, all relevant checkpoint tests, README,
and retained r1 acceptance/finalizer/observer/pin-construction records. The three
named r2 run directories each contain only iteration-report.md. Ran workflow
status and read-only offline JSON/hash checks; no product execution, RE, tests,
builds, native launch, finalizer rerun, staging or commit.

The publication repair is real. In replay/kotar_terminal.py:118–162,
_apply_checkpoint calls _prepared_live_fields BEFORE its first assignment.
Phase/admission derivation, presentation validation and script-state copying
finish privately; the remaining operations publish prepared references/scalars,
clear page and set resumed. The incremental _restore path is removed, and
startup resume and explicit load share preparation/publication. No observed
partial-mutation defect is established; do not invent one or rewrite this seam
merely to create further implementation work.

Ordinary in-process load and continuation remain supported: the existing
subprocess regression sends save/repeat/load/inspect/repeat/save through the
real stdin loop. New direct-method coverage exercises a saved closed_repeat
load followed by repeat refusal, and individual invalid-candidate restoration/
retry for four modes. Those are useful gains, but their observations are narrower
than the acceptance claims. Publication-field key presence is not state-integrity
proof; direct-method tests are not the required final ordinary-loop envelope.

Offline verification of the retained r1 JSON yields90/90 recorded acceptance
checks,56/56 recorded finalizer verdicts and seven distinct child PIDs. These
are historical populations, NOT r2 acceptance. Current terminal SHA-256 is
`e9e4b210d8ee46e9307ad9e6e6d80ec81933cc589798310c6b049467fb8c4855`;
the r1 execution bracket pins
`8c20443ea7cd070cde662e7693ae9aa45d0865a83f7013e0d71f957fb2fbd2e7`.
Current checkpoint-test SHA-256 is
`89083b8066a07786a91a3a4bffd08db0fb39af5c126303590e1eaa2b92e24569`,
also different from its r1 execution pin. Thus that envelope cannot establish
execution of the repaired product. The observer's current hash DOES match its
r1 before/after pins:
`cf8e2408dba3243b6d329b7a1e9d27f4d38519c6647d3fd06ab03fada7c7154d`.
The prospective1325 hash correction is valid; it does not change observer coverage.

All behavior remains calculated CAPTURED/ADMITTED/PORT_ONLY: no native Load Game,
native save/world, natural actor admission, GUI, movement, combat/AI or whole-game
completion. Prior parked/PARTIAL outcomes remain unchanged. Optimization is
**UNMEASURED**. The reported11 focused/618 full-suite passes are parent evidence,
not reviewer reruns, and do not substitute for consumer acceptance.

## Remaining original-contract gaps

1. **The new saved-document test does not observe loaded live state.**
   tests/test_kotar_terminal_checkpoint.py:741–772 runs load and then reads the
   unchanged checkpoint file. Assertions inspect that file's phase, repeat,
   owner, item map, root keys and presentation values, not the loaded object.
   A load that returned success without replacing the live session could pass
   this test. It is not writer→exact document→loaded boundary equality. Replace
   this false join with independent immediate live observations for EVERY codec
   field (kotar_checkpoint.py:172–217), including complete owner/item records,
   world/RNG, all script variables, dated root/child records, all represented
   calendar fields and closed delivery/presentation. Separately observe last_tick
   rebasing, resumed/page/admission and retained checkpoint destination/resources.
   Compare save's post-save boundary; do not relax the calendar indiscriminately.

2. **Full refusal values/strong identities are still absent.**
   The retained observer's live_state/identities remain the selected projection
   identified in r1: item count/money, eight clock words, root keys, one script
   variable and six held object identities. It still omits complete inventory/
   script/registration/calendar state, presentation fields, destination/resumed,
   retained admission/resource inputs and script/page/current-inventory identities.
   The newer direct tests compare only phase/name, or phase/name/item1019 count.
   Inventory the finite replaced versus retained terminal fields, then observe
   complete supported values and relevant strong-held identities immediately
   around refusals and read-only inspect/journal boundaries. Do not replace run,
   dispatch, the codec or the real resource producer to obtain observations.

3. **The r2 routes are not joined into an executing ordinary consumer.**
   The new repeat-refusal test:774–811 drives private methods, not stdin; the
   invalid-file test:880–947 does likewise. Both earn only the short1,1,1 route.
   The latter never progresses past closed_initial before its failures, despite
   the evidence saying progressed state is preserved. The apply-edge test:
   833–878 also faults at _apply_checkpoint entry over closed_initial and checks
   only phase/name; it does not reach a preparation edge while replacing a
   meaningfully progressed session. The startup edge calls preparation successfully
   and then throws from an apply wrapper; field-key checks prove neither a
   preparation failure nor live replacement preservation.

   In actual stdin/stdout children on the repaired product, exercise the standard
   generated3551→31AD→31B4→31B7→31C9→3583 route and keep the source-distinct
   3551→3AAD→3583 route usable. Save closed_initial, progress to closed_repeat,
   load initial, inspect1019 and Journal, repeat once without duplicates, and
   immediately load again at a closed boundary. Explicitly load saved
   closed_repeat and refuse further repeat with complete preservation. Reach one
   actual post-decode/pre-publication preparation edge with a fail-once connection
   fault, restore the EXACT callable and retry the identical ordinary load in the
   SAME loop over progressed state. Observe all values/identities/good bytes.
   No extra native research or parallel consumer is needed.

4. **Invalid lifecycles need accurate cases and ordinary-loop recovery.**
   The four-mode direct test DOES now restore and successfully call load after
   EACH mode; retain that gain. Its `contradictory` case still sets bogus_phase
   (:911–915), so it proves unsupported-phase rejection, not a contradiction
   between supported fields. Add a real closed_initial/Kotar_povtor=2 mismatch,
   or another supported-field inconsistency reaching the existing consistency
   guard. Preserve the old unsupported-phase result honestly. In the final
   ordinary-loop envelope, pair EACH missing, truncated/corrupt, foreign,
   contradictory and resource refusal with exact SAME-path restoration and
   successful identical load before the next intervention. Keep active-page and
   malformed refusals. Repeat the real configured project-copy source removal
   after session establishment with the resource producer connected, full
   preservation, exact source restoration and same-child retry. Use a populated
   expected copy map and verify copied bytes; immutable originals untouched.

5. **README hashes are not execution-bracket admission pins.**
   The1325 ledger lists four archives and generic configured anchors. The retained
   execution pin_set still imports RL_5 ADMITTED_CAPTURE_PATH and pins slot1;
   its actual pin maps lack the Kotar admission scenario files, selected central
   ledger capture/screenshot dependencies and dialogue_text.py. Native .sav
   non-consumption is a useful clarification, not closure of this gate. Pin the
   finite consumed code/configuration/name/admission inputs and exact referenced
   files for these routes, including startup-kotar.json,
   kotar-stage2-selection.json, kotar-farewell-0x3b2f.json,
   kotar-dialogue-clear.json and the selected central-ledger records/referenced
   captures used by input_play.py:4969–5275. Bracket the SAME final product and
   executing observers pre-FIRST/post-LAST. No repository-wide provenance audit.

6. **No new final revision envelope or attempt history is supplied.**
   The three r2 run directories retain reports only. The historical runner still
   writes fixed records/acceptance.json paths. Extend the existing narrow harness
   into unique attempt directories; keep1322 immutable and retain future failed
   attempts. Preserve real argv/PIDs/stdin/stdout/stderr/exits, checkpoints and
   boundary sidecars, independent runner AND finalizer exit/stream evidence,
   execution pins, and any pre-reader bytes before overwrite. Do not manufacture
   unavailable earlier artifacts or demand a fixed check/process quota.

## Operational decision and factual handoff

The repeated bottleneck is acceptance substitution: assertions about files,
field names, selected tuples and README descriptions were treated as complete
live consumer joins. The product seam is now prepared; prioritize completing
ONE bounded passive observer/envelope with an explicit gate→ordinary command→
independent observation map, not additional publication abstractions or three
more documentation-only starts. Repair the misleading document-only test rather
than pinning wording or field-presence wiring. Keep permanent tests focused on
observable replacement/refusal/nonduplication behavior; harness observations
remain intermediate until the intended-consumer envelope executes successfully.

Qualify1323's document-join claim,1324's progressed/contradictory/same-loop claims,
and1325's admission-pin closure prospectively in factual evidence/STATE; preserve
canonical reports verbatim.1324 itself says no product change, so its
new_executable_behavior:true must not be represented as added product behavior.
No user-only prerequisite, desktop gate or new approval is needed.
Сейчас помощь пользователя не требуется. UA-C023-ATTACH stays optional/dormant;
UA-OMO-VERSION stays fulfilled. Existing STOP, ownership, accounting, single-primary,
native-driver, role and protected-input policies remain unchanged.

Default STATE alignment: retain factual Iteration1325 and all six COMPLETED
reports. Correct stale Current NEXT cycle3/10 and interval0/3 to the factual
r2 cycle6/10, interval3/3, review pending, acceptance unmet; after the owning
strategist materializes and default verifies/applies r3, ONE NEXT becomes
C077r3/G5/N3, original baseline1319/review1325, cycle6/10, new interval0/3,
next1326/by1328. No unrelated compaction or lesson-accounting change.

This bounded assignment writes ONLY this review. No plan/archive/receipt was
created and no closed-cycle reporter inputs exist. The owning strategist must
archive the verbatim r2 plan and pre-revision reports, preserve all starts/reports,
record revision closure with cycle_closed:false, materialize r3 and write the
ready revision receipt LAST. This review is not that receipt and does not clear
pending status. Complete owner-file materialization, not a fresh review of this
same decision. Default independently verifies bridge execution and revision,
then verify-revision/revise before any new begin. The hard ceiling remains10;
this interval authorizes at most starts1326–1328, not an implicit tenth start.

## Executable decision

```json
{
  "cycle_id": "RE-C077",
  "decision": "revise_approach",
  "cycle_closed": false,
  "cycle_remains_open": true,
  "acceptance_met": false,
  "project_complete": false,
  "next_revision": 3,
  "type": "Atomic in-process Kotar checkpoint load with owner and Journal continuity",
  "global_milestone": "G5",
  "baseline_iteration": 1319,
  "review_baseline": 1325,
  "review_budget": 3,
  "N": 3,
  "preserved_iterations": [1320, 1321, 1322, 1323, 1324, 1325],
  "counted_iterations": 6,
  "unfinished_iterations": [],
  "cycle_hard_max": 10,
  "next_iteration": 1326,
  "review_by_iteration": 1328,
  "review_path": "reviews/review-RE-C077-r2.md",
  "required_revision_receipt": "reviews/transitions/RE-C077-r2-to-r3.json",
  "receipt_created": false,
  "archive_and_preserve_all_starts_reports": true,
  "reset_reports": false,
  "activate_closed_cycle_transition": false,
  "dispatch_closed_cycle_reporter": false,
  "apply_only_after_owner_materialization_and_bridge_verification": [
    "python tools/re_workflow.py verify-revision --receipt reviews/transitions/RE-C077-r2-to-r3.json",
    "python tools/re_workflow.py revise --receipt reviews/transitions/RE-C077-r2-to-r3.json"
  ],
  "new_start_blocked_until_verified_revision": true
}
```
