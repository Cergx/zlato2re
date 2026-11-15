# RE-C239 r1 close review — decision: close_completed; successor RE-C240

## Verdict

Close RE-C239 COMPLETED at 1/10 starts (2009, final r1/G5).
Early review at interval1/3 on achieved outcome: all three
acceptance criteria are met. The live save-browser consumer
refuses in-dialogue baseline contamination by name with no
partial install, refuses a missing baseline, names invalid
headers and recovers through a stable-copy retry; the two
native post-close writes plus the 2008 negative are pinned
with provenance and exact digests; affected-scope tests pass
5/5 in0.369s with existing save consumers31/31 in1.921s and
a falsification ledger. Nine ceiling starts unused.
Successor RE-C240 r1/G1/N2: native menu-save-vs-dialogue
acquisition discriminator, PORT_ONLY except one owned run.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2009 | r1 | completed | Capture-source discipline in `configured_save_slots`; native post fixtures pinned; tests5/5 +31/31; late begin disclosed, counted normally |

Cycle 1/10; r1 interval 1/3; nine ceiling starts unused.
Canonical report preserved verbatim in
`reviews/archive/RE-C239/iteration-reports.md`.

## Actual behavior and limits

Real: `configured_save_slots` accepts optional
`baseline_dir/capture_point/retry_seconds`. At
`capture_point='in-dialogue'` a save byte-identical to the
baseline raises a named SavError (baseline equality, F5
does not write during dialogue) before any slot summary
is built, so no partial list is returned; a missing
baseline refuses instead of silently disabling the
control; an invalid header names the file and
`retry_seconds` re-reads until the bytes are stable/valid
or the deadline expires. Fixtures: 2005 post-close
159,305 bytes sha297f9f…d784, 2006 post mid-write
159,586 bytes sha6254d1…8a6b, baseline slot0 159,522
bytes sha6c838f…d3438, all with capture-point
provenance; the 2008 triple-baseline-equal negative is
recorded. No new schema or decoder. PORT_ONLY.

Correction from the plan's assumption: both native post
fixtures carry a day0/day-of-week0 header variant that
the current parser rejects (`load_header` requires
1<=dow<=7); the plan's "2005 post valid" label was wrong.
The fixtures still satisfy criterion1 (provenance plus
exact digests, world payloads decode via `load_world`);
the valid stable-copy control is the baseline slot0, not
a native post save. No parser extension was made, per
the minimal-join rule. Limits: late begin disclosed;
full terminal suite not complete; no valid native
pre-close state exists, so the C238 persistence edge is
still open; optimization UNMEASURED.

## Acceptance — 3 of 3

1. Met: both native post-close fixtures and the 2008
   contamination negative exist with provenance and
   exact digests; world payloads decode; no invented
   record; the day0 correction is explicit.
2. Met: the live consumer refuses baseline contamination
   with a named reason and no partial install, refuses a
   missing baseline, and recovers from an invalid header
   via stable-copy retry on the same route.
3. Met: affected-scope tests5/5 in0.369s plus existing
   save consumers31/31 in1.921s; the evidence
   falsification ledger names the day0 variant, invalid
   fixture headers and the unresolved pre-close state.

## Repeat note

No repeat is owed: one start, one achieved outcome. The
day0 header variant is now a pinned negative — any future
parser relaxation must take these two fixtures GREEN with
a named consumer, not re-derive them.

## Successor

**RE-C240 r1/G1/N2**, baseline/review2009, cycle0/10,
next2010, review by2011/before2012: native
menu-save-vs-dialogue acquisition discriminator — one
owned run decides whether menu save writes while a
dialogue page is open. WRITES pins one valid native
in-dialogue save and names the edge-resolution follow-up;
BASELINE_EQUAL closes the menu-save method and leaves the
read-only memory join as the only remaining acquisition.
No in-dialogue F5 rerun, no new save schema, no
debugger/scans/heap reuse, no panel chase.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C239 CLOSED COMPLETED** at 2009/1 start
  (final r1); preserve the canonical report and the
  day0 correction (both native headers day0-invalid,
  stable-copy control is baseline slot0; criteria3/3;
  tests5/5 +31/31; PORT_ONLY).
- NEXT: RE-C240 r1/G1/N2 menu-save discriminator,
  baseline/review2009, next2010 only after verified
  activation and ONE acknowledged C239 reporter; one
  owned run max, away gate, verified cleanup; PORT_ONLY
  except that run; UNMEASURED.

## Paths

- Review: `reviews/review-RE-C239-r1-close.md`
- Closure: `reviews/archive/RE-C239/closure.json`
- Reporter inputs: `reviews/archive/RE-C239/reporter-inputs.json`
- Verification: `reviews/archive/RE-C239/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C239/task-plan-r1.md`,
  `reviews/archive/RE-C239/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C239-r1-to-RE-C240.receipt.json`
