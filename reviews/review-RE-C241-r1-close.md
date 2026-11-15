# RE-C241 r1 close review — decision: close_completed; successor RE-C242

## Verdict

Close RE-C241 COMPLETED at 1/10 starts (2012, final r1/G5).
Early review on achieved outcome: all three acceptance
criteria are met. 2012 relaxed `save_reader.load_header`
to accept `day_of_week=0` with day1..31 (exposed as
`weekday_zero`), leaving every other calendar bound
unchanged; both native post-close fixtures load GREEN
through the live `configured_save_slots` route with
provenance and exact digests, and every C239 refusal
still fires on its own negative. Nine ceiling starts
unused. Successor RE-C242 r1/G5/N3: Hero wallet close
differential on pinned weekday-zero fixtures, PORT_ONLY.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2012 | r1 | completed | Weekday-zero join: both fixtures GREEN via live route; C239 refusals preserved; 6/6 + 31/31; late begin disclosed |

Cycle 1/10; r1 interval 1/3; nine ceiling starts unused.
Late begin disclosed and counted normally (recorded
09:00:20Z after implementation/tests ran). Canonical
report preserved verbatim in
`reviews/archive/RE-C241/iteration-reports.md`.

## Actual behavior and limits

Real: `load_header` now admits the measured native
weekday-zero variant — `day_of_week=0` with day1..31 —
and exposes `SaveHeader.weekday_zero`; the month, day,
hour, minute and second bounds are byte-identical to
before. Both fixtures are valid weekday-zero saves of
2026-11-15: 2005 saved 02:05:25 sha297f9f…d784, 2006
saved 02:09:33 sha6254d1…8a6b; each loads end to end
through `configured_save_slots(..., capture_point=
'post-close')` with saved_time and `BT_SCRN` world tag
observed. The C239 refusals are intact on the live
route: in-dialogue baseline equality (named, no partial
install), missing baseline, non-dayzero invalid header
(weekday8 → `no usable header … timestamp`), and
stable-copy retry from an invalid file to a valid one.
Tests: capture-source 6/6 in 0.403s; existing save
consumers 31/31 in 2.255s. No native acquisition of any
kind, no new schema, no debugger, no scan, no heap
reuse, no panel chase. PORT_ONLY; optimization
UNMEASURED.

Corrections and limits: (1) The 2006 file's `midwrite`
filename is historical only: its header is valid
weekday-zero and its world decodes; C241 withdraws the
C239 reading that treated 2006 as proof of corruption.
(2) The join is calendar-minimal, not header-exhaustive:
offset-19 variant byte, row-tag and BT_* framing are
unchanged, so other native header variants stay OPEN
per the falsification ledger. (3) The weekday8 negative
proves `dow=8` refuses; no native-produced non-zero
invalid `dow` was observed — a port-mutated control,
not a native discriminator. (4) Full terminal suite
not complete; affected-scope plus existing save suite
only. (5) Late begin disclosed; no accounting rewritten.

Falsification ledger: (1) other header variants —
OPEN, untested; (2) native pre-close state — OPEN,
C238 persistence edge unresolved; (3) full terminal
suite — OPEN, incomplete.

## Acceptance — 3 of 3

1. Met: both fixtures GREEN through the live route with
   provenance and exact digests; the join accepts the
   measured day0 variant and the weekday8 non-dayzero
   control still refuses.
2. Met: every C239 refusal preserved on the live route
   (contamination, missing baseline, invalid non-day0
   header, stable-copy retry) with no partial install.
3. Met: affected-scope 6/6 plus existing save suite
   31/31 green with measured times; falsification
   ledger names every still-open join.

## Repeat note

No re-probing of the weekday-zero join's minimality
without a new native fixture: the predicate is pinned
to the two measured post-close headers, and any new
variant needs its own provenance before a relaxation.
No in-dialogue F5 rerun (C238 stands), no
menu-save-in-dialogue rerun (C240 stands).

## Successor

**RE-C242 r1/G5/N3**, baseline/review2012, cycle0/10,
next2013, review by2015/before2016: Hero wallet close
differential — decode the earned bracelet (ref1019)
and MainQuest=1 from both pinned fixtures versus the
pre-close baseline, then bind one bounded discrepancy
to a code-level cause or record the exact observed
gap; C239 discipline and the weekday-zero join must
stay intact. PORT_ONLY; no native acquisition; no new
schema beyond a named exact-span decoder repair only
if an existing decoder provably cannot parse a pinned
fixture; no refusal weakening.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C241 CLOSED COMPLETED** at 2012/1 start
  (final r1); preserve the canonical report and the
  corrections (2006 midwrite label historical, join
  calendar-minimal, weekday8 is a port-mutated control,
  late begin; criteria3/3; product files
  save_reader/save_capture_source/provenance; tests
  6/6+31/31; PORT_ONLY).
- NEXT: RE-C242 r1/G5/N3 wallet differential,
  baseline/review2012, next2013 only after verified
  activation and ONE acknowledged C241 reporter;
  bracelet/MainQuest diff versus baseline, one bounded
  discrepancy to cause or exact gap; discipline and
  join intact; PORT_ONLY; UNMEASURED.

## Paths

- Review: `reviews/review-RE-C241-r1-close.md`
- Closure: `reviews/archive/RE-C241/closure.json`
- Reporter inputs: `reviews/archive/RE-C241/reporter-inputs.json`
- Verification: `reviews/archive/RE-C241/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C241/task-plan-r1.md`,
  `reviews/archive/RE-C241/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C241-r1-to-RE-C242.receipt.json`
