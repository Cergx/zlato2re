# RE-C231 r1 review — revise_approach; pointer/state follow-up from the validated phrase16546 anchor

## Decision

**revise_approach; acceptance_met:false; cycle_closed:false; project_complete:false.**
Same cycle ID RE-C231, baseline1985 preserved; all four r1 starts
(1986–1989) and canonical reports preserved byte-verbatim. Successor
r2/G2/N3, baseline1985/review1989, cycle4/10, next1990, review
by1992/before1993; six ceiling starts unused. No report reset, no
reporter, no cycle rename, no closed-cycle activation.

The outcome is unchanged: bind the opened native Kotar dialogue to
its exact packaged page/state or document the join ABSENT. Only the
method of the remaining in-plan work changes: full-memory text scans
are exhausted and forbidden to repeat; r2 works exclusively from the
validated 1989 text anchor by pointer/state follow-up.

## Why r2, not a close

r1 interval N4 is spent (1986–1989, 4/10). Acceptance: criterion1
partial (three owned-process sampling runs exist with cleanup, but
only one yielded a validated memory join); criteria2/3 unmet (no
native page-ID/state field, no reply key, no port consequence, no
product). That would normally close PARTIAL — except 1989 is not a
repeated equivalent failure: it is a terminal validated anchor with
an explicit named follow-up that was never attempted. 1987's
full-space scan and 1988's bounded scan both returned null
(scanner-limited, not evidence); 1989's standalone bounded scan of
155,516,928 bytes found the phrase16546 opening text at 8 addresses
with positive control `High_Priest_Cult_Heroes` 52 and negative
control 0, first opening hit `0x3A6D308` (61267080). No numeric
page-ID16546 within ±512 bytes was found, and no reply key was
identified — so the state join stays open, but the text anchor plus
controls is new capability, not a fourth null. Closing now would
strand a measured lead one step before its first use; the materially
different method (pointer/state follow-up, not another scan) is the
textbook case for `revise_approach`.

## Real behavior and limits

Real: the native Kotar opening text is bound to packaged phrase16546
in `sdb\dialogs\dialogsphrases.sdb` ("Доброе утро, %%HeroName.
Слушай меня внимательно..."), proven twice independently — 1986
screenshot-text match against the packaged member, and 1989 native
memory presence (8 opening hits, 13 address hits, control52/
negative0). The port's Page10443/13617 is a different authored page;
the C230 text-mismatch direction is confirmed. Three owned-process
native runs (PID18400/239 samples, PID15788/180 samples,
PID23740/180 samples) all completed with disposable reset true and
no owned process left; no debugger attach occurred at any point.

Not real: no numeric native page-ID/state field exists — text
presence is not a page-ID field, and no claim of one is made. No
reply-key join. No port-side consequence; no product, test, or
canonical change in any of the four starts. The native text → exact
packaged page/state → port consumer chain is unbound. All work
PORT_ONLY; optimization UNMEASURED.

Falsification ledger (retained from C230, updated): (1) native
page-ID/state field — open, now with a validated text anchor and
pointer follow-up named; (2) native-text vs packaged-page join —
RESOLVED to phrase16546 text (not Page10443); (3) native reply-choice
execution/AI — unobserved.

Repeat note: 1987/1988 are equivalent null-scan failures; the
standalone-scanner pivot in 1989 was the useful in-plan alternative
and it worked. No further full or bounded text scan is permitted in
r2: the scan phase is closed by result, not by budget.

## Selected r2 target: pointer/state follow-up from 0x3A6D308

Unknown to resolve: which native structure owns the opened dialogue
text — the numeric page-ID/state field and reply-key handle adjacent
to or pointing at the validated phrase16546 text — or a documented
ABSENT with searched structures and positive control named.

Method (finite, debugger-free): one owned-process dialogue-open run
reproducing the 1989 anchor with the same positive/negative controls;
then ReadProcessMemory-only follow-up within ±4KB of each opening hit
(dword-aligned page-ID/state candidates, pointer chains toward the
text, reply-key handles in the dialogue structure neighborhood);
every claimed read carries a positive control. ABSENT stays ABSENT;
no invented record; no numeric claim without a measured read.

Stop conditions: r2 closes honestly PARTIAL on a decisive binding
plus one observed port consequence, or BLOCKED/PARTIAL on a
documented ABSENT; a second scan-only interval is forbidden. At
cycle10 only honest closure is allowed.

Out of scope: debugger attach/INT3/transient patches (C229 block
stands); landing/occupancy/travel; new save schema; any unrelated
subsystem deepening; retrospective C211/C212/C222/C226/C229/C230
acceptance; no proof-only interval or count/pin-only finalizer.

## Verification budget and framing (binding for r2)

Assert changed behavior plus its intended consumer only: the state
binding (or documented ABSENT) and the one port consequence, with
affected-scope tests (exact count/time); full terminal file only for
a red contract/regression. Reuse without re-deriving: C230 speaker
binding (id2 284,68, P1_Kotar row/script), C228 center rule, C227
arrival provenance, 1986 phrase16546 text binding, 1989 anchor +
controls. Forbid re-running full-memory scans.

## Parent application and STATE alignment

Verify bridge exact role/definition identity/success/actual
usage/nonempty final result; then verify-revision, align compact
sole factual NEXT and revise NOT activate. Preserve
Iteration1989/history/lessons/ALL1986–1989 accounting; zero ceiling
starts dropped. NEXT: RE-C231 r2/G2/N3 pointer/state follow-up from
the validated phrase16546 anchor, baseline1985/review1989,
cycle4/10, next1990, review by1992/before1993; scans forbidden;
PORT_ONLY; optimization UNMEASURED. No reporter, reset, close or
rename. Dynamic envelope authorized; operator-away gates; STOP/mode/
owner/roles unchanged; only operator clears STOP. No user-only
blocker; UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
Optimization UNMEASURED. Project incomplete.

## Paths

- Review: `reviews/review-RE-C231-r1.md`
- Archives: `reviews/archive/RE-C231/task-plan-r1.md`,
  `reviews/archive/RE-C231/iteration-reports-before-r2.md`,
  `reviews/archive/RE-C231/global-plan-before-r2.md`,
  `reviews/archive/RE-C231/user-actions-before-r2.md` (all byte-verbatim)
- Disposition: `reviews/archive/RE-C231/revision1-closure.json`
  (`cycle_closed:false`)
- Recovery: `reviews/transitions/RE-C231-r1-to-r2.pre-revision.json`
- Receipt LAST: `reviews/transitions/RE-C231-r1-to-r2.json`
