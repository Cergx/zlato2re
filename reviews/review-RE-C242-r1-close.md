# RE-C242 r1 close review — decision: close_completed; successor RE-C243

## Verdict

Close RE-C242 COMPLETED at 1/10 starts (2013, final r1/G5).
Early review on achieved outcome: all three acceptance
criteria are met. 2013 pinned exact MainQuest/wallet
spans in the baseline and both native post-close
fixtures, found the target-field differential empty,
and recorded the exact observed gap (baseline slot0 is
a configured save, not a same-run pre-close capture)
with no invented state and no port value changed. Nine
ceiling starts unused. Successor RE-C243 r1/G5/N3:
quest-request close persistence differential on pinned
fixtures, PORT_ONLY.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2013 | r1 | completed | Exact spans in all three (tag837217, ref1019 body2056 kind25/amt1, MQ766875=1, ZLATO_state1); no target-field differential; gap recorded; 2/2+6/6+31/31 |

Cycle 1/10; r1 interval 1/3; nine ceiling starts unused.
Start marker 09:21:10Z; the iteration commit lands
09:22:02Z (52s later) carrying the finished report, new
test, evidence and STATE — late begin inferred by
review, undisclosed in-report (unlike C241); counted
normally, no accounting rewritten. Canonical report
preserved verbatim in
`reviews/archive/RE-C242/iteration-reports.md`.

## Actual behavior and limits

Real: the earned Hero bracelet and MainQuest=1 decode at
identical exact spans in all three files — BT_HERO tag
at world offset837217; ref1019 record at body offset2056
(group1/index1, kind25, amount1); `L1_Svetlograd_s1_MainQuest`
entry at766845 (26 name bytes) with value at766875=1.0
flags0; `ZLATO_state`=1.0. Post saves differ from the
baseline only outside these fields (header time and
non-target world bytes). The differential test pins all
of this (2/2 in0.027s); capture-source6/6 in0.414s and
the existing save suite31/31 in1.634s keep every C239
refusal and the C241 weekday-zero join green. No native
acquisition of any kind, no new decoder/schema, no
debugger, no scan, no heap reuse, no panel chase, no
product change. PORT_ONLY; optimization UNMEASURED.

Corrections and limits: (1) The 4017 non-target-byte
count is a falsification-ledger entry, not a proven
census — no test pins its derivation; treat it as
unclassified scope, not a measured diff. (2) The
baseline is a configured post-dialogue-era save
(slot0 LastPhrase15151 corroborates), not a pre-close
state: the verdict is "no differential versus baseline",
not "the close persists nothing natively"; the C238
reward-persistence edge stays open. (3) Full terminal
suite not complete; affected-scope plus existing save
suite only. (4) ZLATO_state is decoder-corroborated by
name; the byte-offset-pinned spans are the MainQuest
entry/value and the ref1019 record. (5) Late begin
inferred by review (52s marker-to-commit), counted
normally.

Falsification ledger: (1) same-run pre-close state —
OPEN, C238/C240 acquisition both closed; (2) non-target
world bytes — OPEN, unclassified; (3) full terminal
suite — OPEN, incomplete.

## Acceptance — 3 of 3

1. Met: MainQuest and Hero wallet decoded from the
   baseline and both pinned fixtures with exact spans
   (BT_HERO tag, 26-byte MainQuest entry/value, ref1019
   kind/count record) cited per file by byte offsets.
2. Met: exact observed gap recorded — expected pre-close
   absence versus decoded presence at the pinned spans,
   with the configured-baseline cause; no invented state,
   no port close-commit value changed.
3. Met: affected-scope 2/2 plus capture-source6/6 and
   existing save suite31/31 green with measured times;
   C239 refusals and C241 join intact; ledger names every
   still-open differential.

## Repeat note

No re-probing of the MainQuest/bracelet spans without a
new native fixture: the pins hold for the configured
baseline and the two post-close fixtures only. No
in-dialogue F5 rerun (C238 stands), no
menu-save-in-dialogue rerun (C240 stands).

## Successor

**RE-C243 r1/G5/N3**, baseline/review2013, cycle0/10,
next2014, review by2016/before2017: quest-request close
persistence differential — decode the quest-persistence
surface (quest-related BT_VARS rows and/or registration
spans) from both pinned fixtures versus the baseline
with exact spans, then bind one bounded discrepancy to
the port QuestRegistrations/diary consumer or record the
exact observed gap; C239 discipline, the weekday-zero
join and the C242 span pins must stay intact. PORT_ONLY;
no native acquisition; no new schema beyond a named
exact-span decoder repair only if an existing decoder
provably cannot parse a pinned fixture; no refusal
weakening.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C242 CLOSED COMPLETED** at 2013/1 start
  (final r1); preserve the canonical report and the
  corrections (no target-field differential at pinned
  spans; baseline configured, not pre-close; 4017 is an
  unpinned ledger count; full terminal incomplete;
  slot0 post-dialogue-era corroboration; late begin
  inferred 52s, counted normally; criteria3/3; tests
  2/2+6/6+31/31; no product change; PORT_ONLY).
- NEXT: RE-C243 r1/G5/N3 quest-request persistence
  differential, baseline/review2013, next2014 only after
  verified activation and ONE acknowledged C242 reporter;
  quest surface diff versus baseline, one bounded
  discrepancy to registration/diary consumer or exact gap;
  discipline, join and span pins intact; PORT_ONLY;
  UNMEASURED.

## Paths

- Review: `reviews/review-RE-C242-r1-close.md`
- Closure: `reviews/archive/RE-C242/closure.json`
- Reporter inputs: `reviews/archive/RE-C242/reporter-inputs.json`
- Verification: `reviews/archive/RE-C242/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C242/task-plan-r1.md`,
  `reviews/archive/RE-C242/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C242-r1-to-RE-C243.receipt.json`
