# RE-C243 r2 review — revise_approach; same cycle r3/G5/N3

## Verdict and accounting

Do not close COMPLETED. Criteria1/2 remain partial: the new numeric pins are
useful, but the claimed root absence confuses stored roots with pending requests.
Keep TWO completed starts2014–2015 and their canonical reports verbatim;
baseline2013, final r2 interval1/3, cycle2/10, eight ceiling starts remain.
Same outcome, r3/N3, review baseline2015, next2016; review by2018/before2019.
No REPORTS reset, cycle rename/close, activation or reporter. No RE start here.

## Decisive existing evidence — no new binary query or fixture decode

The assignment calls body+8 and+96 two flat keyed records with children1/483.
That interpretation does not follow the existing serializer/reader:

- `runs/iteration800-diary-reader.txt:100-112`: FUN_140588C8 reads an outer
  keyed-group count, then a per-group record count, reads that count times0x58
  bytes and inserts the block by its FIRST dword key. Only AFTER all groups
  does it read the pending-request count and0x58-byte pending records.
- `runs/iteration801-diary-writer.txt:62-75`: FUN_14058768 writes keyed groups;
  each block occupies `(block[1]+1)*0x58` bytes. It then serializes the separate
  pending section. Thus block[1] controls the stored child population; it is
  not the pending request's child_key field.
- The2015 pins give `[1,2]` at body+0/+4, root block prefix `[482,1,0,1]`
  at+8 and stage prefix `[482,483,0,0xffffffff]` at+96. Under the cited reader,
  this is consistent with ONE keyed root group containing TWO records:
  a root header with ONE child, followed by its483 child. A final4-byte
  pending count follows at+184. Its actual value is not asserted in2015.
  Parent must finish this framed decode in all three fixtures; review did
  not newly decode their bytes or assert that trailing value.
- `replay/quest_registration.py:155-204`: consume() converts child_key=-1
  requests into RegisteredQuest roots and empties pending. Stored roots
  carry `children`, not a retained -1 request sentinel. Comparing a saved
  post-drain root block with the pre-drain pending request layout cannot
  establish a missing native root or a port defect.

Numeric483 IS pinned. R1 literal-absence inference remains withdrawn. But
“root absent; child1 semantics unknown” is another unsupported semantic
promotion: the existing framing already supplies a different role for that1.
No product discrepancy has yet been demonstrated. Do not remove the port root
request or invent an external root location on this evidence.

`tests/test_native_diary_keyed_records.py:29-63` pins prefixes, length and two
selected second dwords. It never walks outer/per-group/pending counts and
never consumes/asserts the trailing word. The sentinel test checks the wrong
representation. The test named “only_date_words_differ” compares prefixes
only; it does not establish an exhaustive byte-difference set. Keep true raw
observations; replace invalid semantic assertions, not their constants.

## Original criteria

1. PARTIAL: exact spans and numeric prefixes in all three files are pinned;
   required keyed/nested/pending framing and exact closure are not decoded.
2. PARTIAL: the reported gap compares unlike representations. Compare the
   decoded saved ROOT/child state with the actual post-close port ROOT/child
   state and separate pending count; only then fix a proven consumer defect
   or record exact supported-field differences. No invented mapping.
3. Tests reported keyed3/3 in0.032s, combined14/14 in0.484s, save31/31 in1.737s;
   not rerun by strategist. C239/C241/C242 regression coverage remains useful.
   Green pins do not validate the misbound predicate. Falsification ledger
   must explicitly retain no same-run pre-close comparator, opaque/unpinned
   date/pointer bytes and incomplete terminal suite, without false root absence.

acceptance_met:false; cycle_closed:false; project_complete:false.
PORT_ONLY; native close timing/world/ending parity unproved. No new gameplay.

## Executable r3 correction

Reuse the two cited artifacts directly, not another broad census. Decode outer
count, per-root block count, ROOT header/child records and pending count/records
with bounded offsets and exact closure on baseline and both post fixtures.
Name only writer/reader-supported fields. Reconcile the root's child count
with the serialized group length. Assert the actual trailing count. If an
actual field remains unbound, use only a narrow existing-artifact followup;
a targeted new static query is allowed only for a genuinely missing branch.

Then exercise the existing farewell-close intended consumer, including
`test_walk_l1_3_farewell_close_commits_reward_and_quest_requests` and the
existing quest-registration consume coverage. Compare its consumed root482,
children and pending state with decoded saved state, not queued request bytes.
Fix only a proven bounded defect; otherwise record the exact remaining gap
including unknown native timing/date fields. No second schema or standalone
inspector. Local repairs/dependencies do not need another strategic dispatch.

Keep C239 refusals/C241 weekday-zero live-route join/C242 span pins. No native
acquisition, in-dialogue F5/menu-save rerun, debugger/INT3, memory text scans,
heap reuse, panel chase, source-string census or old span re-probe. Do not
silently change old reports/evidence; default appends factual supersessions.

## Bottleneck, optimization and assistance

Two iterations selected adjacent predicates rather than applying the available
serialization contract end to end. Another raw-pin cycle would fragment the
same outcome. R3 keeps the same cycle and directly joins stored state to the
existing consumer. No tool-speed baseline/proxy exists; optimization UNMEASURED.
No user-only blocker; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
LOOP unchanged: stable charter, not stale cycle metadata.

## Application and factual alignment — default owns STATE/status

Verify bridge exact role/definition identity/success/actual usage/nonempty result,
then verify-revision and revise, NOT verify-transition/activate. Preserve both
completed canonical reports, Iteration2015, all history/lessons and both starts.
Do not claim root absence or external root location in factual NEXT. Compact
NEXT: RE-C243 r3/G5/N3, review2015, next2016, review by2018/before2019; decode
stored root-group versus pending framing then compare consumed farewell state;
PORT_ONLY; UNMEASURED. Append correction to2015: raw prefixes valid; child1/root
absence and exhaustive-only-date claims not established by those assertions.
No closed-cycle reporter input exists.

## Artifacts

Review: reviews/review-RE-C243-r2.md. Verbatim archives under
reviews/archive/RE-C243/: task-plan-r2.md, iteration-reports-before-r3.md,
global-plan-before-r3.md, user-actions-before-r3.md. Revision disposition:
revision2-closure.json (NOT cycle closure; cycle_closed:false).
Recovery: reviews/transitions/RE-C243-r2-to-r3.pre-revision.json.
Ready revision receipt LAST: reviews/transitions/RE-C243-r2-to-r3.json.
STOP/mode/ownership/roles unchanged; only operator clears STOP.
