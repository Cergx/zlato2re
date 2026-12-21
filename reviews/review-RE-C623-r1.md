# Review RE-C623 r1 - the pre-load timing route failed with no surviving structural explanation: 2829 reload not delivered, 2830 armed 150 s window with a delivered reload and zero PUMPWRITE, 2831 refuted the object-recreation reading (singleton ECX 66703336); writer, appender and exclusion check stay unbound, no port change - close RE-C623 PARTIAL (3 of 4 planned starts used, 1 surrendered) and end this leg permanently absent a new evidence type named below; select RE-C624/G2 for one uninterrupted calculated-Journey walk

**Verdict: ACCEPT 2829-2831 as executed and recorded within their
stated scopes, with the 2831 correction governing; the r1 outcome is
NOT met - the firing PUMPWRITE control never fired, no writer was
captured, the replay gate was never reached, and no port change was
made. RE-C623 closes PARTIAL at revision 1 (3 unique starts
2829-2831, all completed; no failed, interrupted or unfinished
starts; the fourth planned start is surrendered, not transferred).
Per the r1 plan's own close rule, a failed timing route closes
C623 PARTIAL and ends this leg: the level-dependence mechanism
behind the sheet-effect rule stays a named boundary with no
further method slice unless a genuinely new evidence type exists
(named below). The port rule is unchanged since 2800 (word +
level//4, class-scoped worn gate): correct at every measured
level-20 point, contradicted below level 20. G3 stays PARTIAL.
Successor RE-C624/G2 (below) takes the one remaining
uninterrupted-walk proof gap on the playable spine that C599
named and never closed.**

## What is actually achieved (r1 interval, three starts)

- Iteration 2829 (completed;
  `evidence/rl5-c623-preload-attach-20261221.json`): attach BEFORE
  the load worked - READY with the actor list, pump watch bound at
  the first entry hit after the sheet opened, ahead of a 90 s
  window - but the in-game reload that would re-populate the
  watched list was not delivered in the window (the in-game
  picker's three populated rows could not be identified by preview
  clock before the window ended). PUMPWRITE 0. A delivery failure
  of the timing route, correctly not recorded as a negative.
- Iteration 2830 (completed;
  `evidence/rl5-c623-armed-window-no-write-20261221.json`): 150 s
  armed window - READY, watch bound to obj+0x48, and combat entry,
  sheet reopen and an in-process reload of the same save (in-game
  picker row identified by preview clock 21:14 11.09.1125; the
  world view after it shows a load occurred) produced zero
  PUMPWRITE over the window. The record's object-recreation
  reading ("if a load recreates the sheet object, an address-bound
  watch can never catch the population") is superseded by 2831
  (correction recorded in the 2830 evidence itself).
- Iteration 2831 (completed;
  `evidence/rl5-c623-singleton-object-20261221.json`): retained-log
  analysis of the 2830 window - every PUMP hit carries the single
  ECX 66703336, so the sheet object is a singleton and did not
  change across the in-process reload. The absent write therefore
  means the reload did not rebuild the watched list, or no load
  occurred at that click; which of the two holds is unknown. The
  timing route stays failed, now without its structural candidate
  explanation.

## Independent check performed

I re-read the three r1 evidence records, active REPORTS (starts
2829-2831, all completed), the r1 plan, the C622 r2 review,
workflow status (review_pending RE-C623, reason as assigned) and
STATE through Iteration 2831. Decisive retained-log checks, not
summaries: `runs/re-2830/observer/hits.jsonl` - PUMPWRITE count 0,
PUMPWATCH_BOUND count 1, and exactly one distinct `"ecx"` value
(66703336) across the log, as 2831 records; `runs/re-2829` -
PUMPWRITE 0, PUMPWATCH_BOUND 1. The port rule is unchanged since
2800 and no C623 commit touches it; no playable behaviour changed
in this cycle.

Qualifications recorded plainly:

- **No firing control ever fired.** The r1 plan made a real
  PUMPWRITE during the L20 load the control without which a zero
  is evidence of nothing. 2829 never re-populated the list inside
  the window and 2830's delivered reload produced no write, so
  the cycle ends with the writer unidentified and the two
  remaining explanations (reload does not rebuild the list through
  the watched field, or the reload click did not load) openly
  undecided. 2831 says so; the review does not upgrade either.
- **The conditional verified-equip leg was never reached.** It
  was gated on the pre-load bind proving too late (first bind
  already at the final count), which the evidence never showed;
  2828's unverified-drag lesson stands and no equip was attempted.
  The leg therefore ends unexecuted, not negative.
- **Cost discipline, final accounting for this leg.** C619-C623
  consumed 10 + 2 + 8 + 10 + 3 = 33 starts against a port rule
  correct at every measured level-20 point, with the last port
  change at 2800. The timing hypothesis was the last named
  discriminator; it has now failed twice (2829 delivery, 2830
  delivered-no-write) with its structural explanation refuted.
  No fourth timing attempt, no census/formula re-run (C620/C621
  routes stay closed), no mutation re-attempt.

## Boundaries that stay (this leg is closed)

- The appender, the exclusion check inside population, and every
  writer of the record array/count (+0x44/+0x48) stay
  unidentified. The per-record level requirement (req(76)=19,
  req(297)=20, req(6) in [5,10]) remains an unbound inference
  anchored in an observed population difference (C622 r1), not a
  mechanism: no field, compare or writer is named. The 4 ambiguous
  L19 join records still cannot be attributed worn vs backpack.
- The interim port rule (word + level//4 in `effect_source_mods`,
  unchanged since 2800) stays labelled contradicted below level
  20; the clothing load-time relocation gate is a separate
  measured check and stays unchanged. The bag-side con conjunct
  (word+5 vs displayed>=12), the 15:50 template-filter divergence
  (changes no sheet value), trigger time (2786/2790/2796), leg (a)
  (decided 2799) and leg (b) (sheet-vacuous, unobservable) all
  stand as C619-C622 closed them.
- **Reopening condition.** This leg reopens only on a genuinely
  new evidence type, named here so a future review can judge it:
  (a) a statically identified appender anchor from a different
  structure than the C620 formula space and the C621
  displacement/vtable censuses (both closed negative in their
  scopes); or (b) a verified-equip in-process mutation route
  (equip proven by frame/save diff before any watch reading) that
  this cycle's plan gated but never ran - and then only as the
  mutation route, not as another timing attempt. A third pre-load
  attach, a longer window, or a re-read of the retained logs
  against the same watch do not qualify.
- Crafted level-4/19 saves remain artificial, not admitted game
  states. PORT_ONLY on the port side; the native structure behind
  the effect rule stays unidentified. G3 remains PARTIAL (level
  leg closed as a boundary; exemplar-based class model, classes
  9/15/17 and header 8 beyond 918 unmeasured, equip/use beyond the
  measured transfer/swap open - all unchanged from C622).

## Cycle disposition

RE-C623 closes PARTIAL at revision 1. The verbatim final plan
(r1) and active reports (2829-2831) are archived under
`reviews/archive/RE-C623/` (`task-plan-r1.md`,
`iteration-reports.md`, `closure.json`) before any live-file
replacement; REPORTS is reset to the RE-C624 header only after the
archives verify. Default applies this with `verify-transition` +
`activate` and dispatches the reporter for RE-C623 (the one
genuinely closed cycle).

## Next coherent outcome (RE-C624 r1/G2, N=4 shortened, baseline/review baseline 2831)

One uninterrupted calculated-Journey walk in the withdrawn
production panel (PORT_ONLY), closing the three proof gaps the
C599 close review named and that no later cycle touched: the
decisive sequence was split across starts and runs, so exactly-once
execution, Diary continuity across travel, and direct-click page
closure remain unproven while joining runs is explicitly not proof.
N=4 is shortened from the workflow default 6 for the specific
risk: the harness exists and is proven (three landed tests), so
the work is one continuous run plus at most one defect
fix-and-rerun; a longer interval would manufacture test-only
starts. Early review on acceptance; unused starts are surrendered
at closure.

1. **One continuous walk after a refused click.** In
   `tests/test_journey_actor_marker.py`'s withdrawn production
   panel, start the priest (or Kotar farewell) walk through the
   registered commands, then during the SAME in-flight walk issue
   a refused different-actor click / premature command - with no
   second Go - and follow that original timer chain through
   arrival and a confirmed page close. Assert step execution is
   exactly once (contiguous step journal, no duplicate or skipped
   step, the sampled after-token retired exactly once) and that
   both selectors, the map image and the walk owner are unchanged
   by the refusal except for walk progress. (Extends the 2731/2732
   shapes without joining their runs; if the refusal or a repeated
   Go demonstrably replaces the walk, that is a reproduced defect:
   fix it minimally in the same outcome and rerun.)
2. **Diary continuity across the whole route.** Sample actual
   Diary rows before travel, mid-walk, at arrival, at page open
   and after close on the L1_3 -> L1_2 -> priest route in the same
   run, and assert equality of the travel-unaffected rows across
   travel itself (2732 sampled only from arrival onward).
3. **Direct left-click route closure.** The Button-1-alone route
   (2733) must assert the opened page actually closes (5224 offers
   only 568; invoking it dismisses the page), with Go-no-invocation
   proven by an independent counter/journal rather than a constant,
   and Diary rows equal at arrival/open/close.
4. **Consumer acceptance.** All of the above in the production
   panel at both window sizes (1280x720 and 1440x1040) the harness
   supports, windows withdrawn, no callback errors; the earned
   Kotar result (money/bracelet/Journal) still visible afterwards
   as in 2728. If no defect is found, record plainly that no
   gameplay was added - the cycle's deliverable is the closed
   proof gap (or one minimal fix), not a new feature claim.

Runtime scope derives afresh from AGENTS.md and the live STATE
mode at `begin` under standing authorization; this successor is
offline PORT_ONLY (no native load planned). Trigger time, the G3
level leg, RL_24/P55/Diary (C8 parked) and the retaliation route
stay closed/parked and are not re-opened.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
