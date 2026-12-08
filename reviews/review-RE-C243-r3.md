# RE-C243 r3 review — revise_approach; same cycle r4/G5/N3

## Verdict and accounting

Keep the cycle OPEN. Criterion1 is now supported at the decoded-field scope;
criterion2's specifically required consumed-consumer join is still partial.
Criterion3 has reported scoped green checks, not the named end-to-end join.
No native or test rerun by this reviewer; no new RE start.

Preserve all THREE completed starts2014–2016 and canonical report bodies.
Cycle baseline2013, final r3 interval1/3, cycle3/10, seven ceiling starts remain.
R4 keeps the SAME outcome, N3, review baseline2016, next2017, checkpoint by2019
before2020. N is a maximum, not a quota: finish the bounded join in one milestone
if possible and review on achieved outcome. No close, rename, REPORTS reset,
activation or closed-cycle reporter. acceptance_met:false; cycle_closed:false;
project_complete:false. PORT_ONLY; optimization UNMEASURED.

## Independent assessment

The framing error is repaired. Existing reader800 and writer801 distinguish
stored root groups from pending requests. `tests/test_native_diary_root_group.py`
31–45 pins all three files: body836633/188, outer1, per-group records2,
root prefix at836645 `(482,1,0,1)`, child prefix at836733
`(482,483,0,0xffffffff)`, pending0 at836817. Two0x58-byte records plus framing
close exactly at836821. Root word+4 is child COUNT1, not child key1.
This supersedes the2015 child1/missing-root interpretation, not its raw bytes.

The new consumer test at55–67 resolves road482/road_1 483, executes the actual
farewell path, then reads `session.quest_requests`. It does NOT enqueue that
batch into QuestRegistrations, consume it, deliver notifications to a diary,
or compare the resulting root/value/flag/children/pending state to native data.
The existing terminal test at514–530 checks close, MainQuest, request count and
reward, also not consumed registration state.

`tests/test_quest_registration.py:20–47` independently uses a hardcoded two-command
batch and proves the generic consume/diary projection: root482/value0/flag1,
child483, pending0 and the localized title/description. This supports the method,
not execution of the actual farewell-emitted batch through that consumer.
`replay/placed_session.py:2147–2157` copies/deduplicates deferred commands into
a request ledger. The inspected placed-session path has no automatic registration
drain/diary installation; the existing drain lives in `replay/kotar_session.py:51–64`.
Do not claim ordinary-terminal diary installation from composing separate tests.

Thus the keyed identity/structure is COMPATIBLE with the existing consume algorithm,
not yet a demonstrated consumed-farewell comparison. No product defect is proved.
No new binary decode is needed: the remaining decode/join is the actual emitted
batch through the existing request-to-root/notification-to-diary conversion,
including status/flag representation, then an exact supported-field comparison.
Do not remove root requests, introduce a serializer or demand an entire subsystem.

Baseline and both post fixtures share the asserted root/child/pending fields.
They are NOT a same-run pre/post pair. Close timing, native date/pointer semantics
and exhaustive changed-byte coverage remain open. Prefix tests do not prove
that only date/pointer bytes differ.2014's no-literal/no-opcode observation did
not establish absence of numeric registrations; keep that correction explicit.

## Criteria and next coherent work

1. Supported at pinned-field scope: exact native keyed group/root/child/pending
   framing and closure on all three inputs. Uninterpreted0x58-byte tails stay opaque.
2. PARTIAL: perform the single remaining representation-normalized comparison
   with the ACTUAL farewell batch, not another manually reconstructed batch.
   Use existing QuestCatalog, GameClock and QuestRegistrations/DiaryRegistrations
   or drain_calculated_quest_registrations. Assert root482/value0/flag1,
   exactly child483, pending empty, child status0 and raw-vs-boolean flag conversion
   only where the existing projection supports it; compare the localized diary row.
   If the placed terminal remains request-only, explicitly record that as the exact
   consumer gap. An adapter-assisted comparison is not production auto-drain.
   Fix a demonstrated bounded discrepancy only; no speculative diary integration.
3. Reported2016 tests: root4/4 in1.880s; diary+C242+C23911/11 in0.467s;
   save31/31 in1.641s. No test output was rerun here. The reported groups do not
   establish the named consumed join. Parent exercises the affected consumer and
   existing quest-registration/save regressions once after its change. Keep every
   C239 refusal, C241 weekday-zero live join and C242 exact span contract.
   Falsification ledger retains no same-run pre-close, opaque/unpinned fields,
   incomplete terminal suite, request-only versus consumed/installed distinction.

## Bottleneck, boundaries and assistance

Three short milestones have advanced from literals to flat prefixes to grouped
framing without completing the specifically requested consumer conversion. Do not
spend another interval on census/pins or unrelated proof controls. Reuse the existing
consumer now; local repairs/dependencies do not require another review. No performance
baseline/proxy exists; no optimization claim. No user-only blocker.
UA-C023-ATTACH remains optional/deferred; UA-OMO-VERSION fulfilled.

No native acquisition, F5/menu-save retry, debugger/INT3, memory text scan,
heap-address reuse, panel chase, broad static census, new schema or standalone
inspector. No new production terminal diary merely to satisfy a test. Project-root
writes only; authoritative/legacy roots immutable. STOP/mode/owner/roles unchanged;
only operator clears STOP. LOOP is unchanged: no stale stable charter identified.

## Artifacts and parent application

Verbatim r3 plan/reports/global/actions archived under reviews/archive/RE-C243/:
`task-plan-r3.md`, `iteration-reports-before-r4.md`, `global-plan-before-r4.md`,
`user-actions-before-r4.md`. Revision disposition `revision3-closure.json` declares
cycle_closed:false with actual iteration_range[2014,2016]. Recovery:
reviews/transitions/RE-C243-r3-to-r4.pre-revision.json. Ready receipt LAST:
reviews/transitions/RE-C243-r3-to-r4.json. No closed-cycle reporter inputs.

Parent verifies bridge exact role/definition identity/success/actual usage/nonempty
result, then verify-revision and revise, NOT activate. Default alone aligns STATE:
retain Iteration2016, all history/lessons and three starts; append correction that2016
proved native framing and emitted request keys, not actual consumed farewell/diary
installation or exhaustive date/pointer-only changes. Compact sole NEXT:
RE-C243 r4/G5/N3; review2016, next2017, review by2019/before2020; feed actual
farewell-emitted batch into existing consume/diary conversion and compare supported
stored fields, recording terminal request-only gap honestly. PORT_ONLY; UNMEASURED.
No edit to STATE/status/RESULTS_RU/implementation/evidence by strategist.
