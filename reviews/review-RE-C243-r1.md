# RE-C243 r1 review — revise_approach; same cycle r2/N3

## Verdict and accounting

Do not close COMPLETED. Preserve ONE completed start2014, final r1 interval1/3,
cycle1/10, baseline2013. Revise the approach within RE-C243; r2/G5/N3,
review baseline2014, next2015, review by2017/before2018. Nine ceiling starts
remain. No REPORTS reset, cycle rename, activation or closed-cycle reporter.
The completed iteration report stays completed and byte-verbatim; cycle
acceptance is a separate verdict. No new substantive start in this review.

## Actual behavior and independent assessment

`tests/test_native_diary_surface.py` pins world-relative tags BT_DIARY836621,
188-byte body (full framed span [836621,836821)), BT_HSTRY836821,384-byte body
(full span [836821,837217)), and the following BT_HERO tag. Eight u32 reads at
836677/681/685/689 and836773/777/781/785 change from duplicated
(6,28,2,280) to (7,45,34,620) or (7,48,53,640). The entire framed HSTRY
span is compared byte-for-byte. These are useful fixture observations, not a
registration decoder or a proven clock layout. The two pointer-like dwords
are reported but not pinned by these assertions. No product change.

The test also checks literal `road`, two command opcodes, and BT_VARS names.
Those are the wrong absence predicate for persisted registrations:

- `evidence/product-iteration-801.json` already connects the command writers
  and BT_DIARY serializer to the SAME manager DAT_14088E04, using0x58-byte
  records; it names the existing writer/reader artifacts.
- `evidence/product-iteration-803.json` already resolves road/road_1 to numeric
  keys482/483 and records leading writer fields [482,-1,0,1] and [482,483,0].
- `replay/quest_registration.py:112-153` resolves strings through QuestCatalog
  into key/child_key requests. Literal strings or command IDs need not survive
  that conversion. Their absence does not test for numeric serialized records.

This does NOT prove that either fixture contains482/483; no fixture bytes were
newly decoded in review. It proves that the reported negative cannot establish
absence. Preserve the literal-zero observations, withdraw only their semantic
promotion. Likewise, “memory-only” is too broad: `replay/kotar_checkpoint.py`
restores both quest and diary roots (lines402-413). The correct gap is that the
native .sav BT_DIARY representation has not been joined to the port model;
the port's separate checkpoint is not native-save parity.

Baseline slot0 remains a configured post-dialogue-era save, NOT a same-run
pre-close capture. Neither zero literals nor equal fields prove a close-side
native persistence delta. C238/C240 acquisition closures stay closed.
PORT_ONLY; native timing/world/ending parity unproved; optimization UNMEASURED.

## Original acceptance

1. PARTIAL: MainQuest is decoder-known and prior C242 exact spans are retained;
   candidate diary/history spans and changed raw words are pinned. No keyed
   quest-registration decode or writer-framed population comparison was made.
   Reusing MainQuest plus opcode absence does not finish the advertised quest
   persistence surface.
2. PARTIAL: a narrow true gap exists (no existing native diary decoder). The
   claimed no-native-request-identity conclusion is unsupported because the
   known numeric reference conversion was omitted; no port code-level defect
   has been established. Retain the exact-gap alternative, but evaluate it
   against the native serialization contract, not a literal-string proxy.
3. Scoped tests reported green:3/3 in0.038s, C242+C2398/8 in0.445s,
   save31/31 in1.657s. Not rerun by strategist. Live-route refusal/weekday-zero
   coverage is supplied by the C239/C241 regression file. Full terminal suite
   remains incomplete. Falsification ledger needs the numeric population,
   unbound diary words, unpinned pointer-like values and absent same-run pre-close
   comparator; “no native quest IDs” must not stand as a decoded census.

Acceptance_met:false; cycle_closed:false; project_complete:false.

## Executable correction — same outcome, not a new missing-edge cycle

Reuse801/803 and their existing serializer/reader artifacts FIRST. Follow the
BT_DIARY framing and keyed/nested/pending population into the THREE pinned
files. Establish exact record offsets and supported key/child/status/date fields
only where their writer/reader proves them; keep opaque fields opaque. Compare
numeric roots/stages including the known482/483 references with the actual
QuestRegistrations/DiaryRegistrations close consumer. If a bounded product
mismatch is proven, fix that consumer and observe the result; otherwise record
the exact decoded gap, not a command-opcode search. Existing plan acceptance
still applies, including C239 refusals/C241 join/C242 spans. No new save schema,
no fake rows, no standalone hex inspector or count-only finalizer.

No native acquisition, F5/menu-save rerun, debugger/INT3, memory text scan, raw
heap reuse, panel chase or old span re-probe without new evidence. Static
artifact reuse is sufficient to start; a narrowly targeted new static query is
allowed only for an actual missing writer/reader field, never a new broad scan.
Parent may repair local queries and follow these dependencies without another
review at each obstacle. Mandatory checkpoint by2017, hard10 unchanged.

## Bottleneck, optimization, assistance

The operational bottleneck is failure to reuse the already recovered producer
and testing an adjacent predicate, not lack of another fixture or faster tools.
C241/C242/C243 have successively added joins/pins without product behavior;
continue through this keyed representation and its existing consumer rather
than close/rename another raw-span task. No measured optimization baseline or
proxy exists; make no speedup claim. No user-only blocker. UA-C023-ATTACH is
optional/deferred; UA-OMO-VERSION fulfilled. LOOP unchanged (stable charter).

## Parent application and STATE/NEXT

Verify bridge role/definition identity, success, actual usage and nonempty
result; then `verify-revision` and `revise`, NOT `verify-transition`/`activate`.
Keep workflow status pending until parent application. No reporter inputs:
this is NOT a closed cycle. Do not edit the historical C242 activation receipt.

Default alone aligns the sole compact NEXT to: RE-C243 r2/G5/N3, same outcome,
review baseline2014, next2015, review by2017/before2018; decode native keyed
BT_DIARY via801/803 then compare the existing quest/diary consumer; PORT_ONLY,
UNMEASURED. Retain Iteration2014, its completed report, history/lesson high-water
and all starts. Add factual corrections: literals/opcodes absent only, numeric
482/483 population untested, timestamps/pointer words not semantically decoded,
port checkpoint already persists quest/diary roots; native .sav join open.

## Paths

Review: reviews/review-RE-C243-r1.md.
Archives: reviews/archive/RE-C243/task-plan-r1.md,
iteration-reports-before-r2.md, global-plan-before-r2.md,
user-actions-before-r2.md. Revision disposition: revision1-closure.json
(cycle_closed:false). Recovery: reviews/transitions/
RE-C243-r1-to-r2.pre-revision.json. Ready revision receipt LAST:
reviews/transitions/RE-C243-r1-to-r2.json.
