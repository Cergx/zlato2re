# Review RE-C622 r1 - captured across three levels, outcome NOT met: the predicate operands are clock/phase state, not level, and the per-record thresholds are reproduced in the record-list population; the appender stays unlocated and the planned writer-watch leg is unattempted - extend RE-C622 in-cycle to r2 at the hard-max remainder (2819-2824; 6 of 10 cycle starts consumed)

**Verdict: ACCEPT 2819-2824 as executed and recorded within
their stated scopes, corrections included, but the r1 outcome
is NOT met - no mechanism was bound, the replay gate in the
plan's sense (a captured path reproducing every retained
readout as one rule) was not passed, and no port change was
made. Decide extend_budget: RE-C622 stays open as r2 with
N=4 (the remaining starts under the hard maximum of 10;
review baseline 2824), starts 2819-2824 preserved verbatim,
no reporter and no cycle close. Closing now would certify a
completed-negative runtime capture that was not run: the
r1 plan made the writer watch conditional on the captures
showing the operands or the record array discriminate, the
captures proved the record array does (count 30 at level 20
vs 20 at levels 4 and 19, with exactly the gated rows
7/8/9/10 absent or present), and that conditional leg has
not been attempted. The same error was avoided at the
C621 r1->r2 revision. At the r2 review (after 2828, or
earlier on acceptance or on a completed writer-watch
negative) the cycle is at the hard maximum and closes
honestly in every outcome; no further interval is possible
inside RE-C622. G3 stays PARTIAL.**

## What is actually achieved (r1 interval, six starts)

- Iteration 2819 (completed): capture pre-registered
  (`evidence/rl5-c622-capture-preregistration-20261221.json`,
  `runs/re-2819/preregistration.json`): manager entry,
  operand/record fields, saves L20/L4/L19, id filter.
  Its stack-layout reading was superseded by 2820.
- Iteration 2820 (completed): custom-point observer built
  (`evidence/rl5-c622-observer-built-20261221.json`,
  `runs/re-2820/ObservePump.exe`); stack layout corrected
  (entry [ESP]=return, [ESP+4]=base float, [ESP+8]=id).
  No load, no attach.
- Iteration 2821 (completed): first runtime capture at
  FUN_14007fb0 entry on base slot1, sheet open
  (`evidence/rl5-c622-first-runtime-capture-20261221.json`):
  4832 PUMP hits claimed, clean detach; operands read
  20/57/1.0f, count 30, records id:amount:flags:window:extra.
  The anchor itself is proven: base values match the
  requested stat's sheet dword (strength 8.0 for id 6,
  constitution 11.0 for id 7) and the C621 layout reads.
  The reading "+0x2c = 20 = the hero level" is WITHDRAWN
  by the correction recorded in that file and refuted at
  2822 - it survives only as a superseded claim.
- Iteration 2822 (completed): L4 capture
  (`evidence/rl5-c622-l4-capture-refutes-level-20261221.json`):
  operands 21/20/~0.9f at L4 vs 20/57/1.0f at L20, so the
  operands are clock/phase state, not level; record count
  20 vs 30, and the missing rows are exactly the gated
  id 7/8/9/10 rows. The level dependence is therefore at
  list population (the appender), not at the predicate.
- Iteration 2823 (completed):
  L19 capture, fresh observer directory
  (`evidence/rl5-c622-l19-capture-population-20261221.json`):
  count 20; ref 6's rows (7:2, 8:1) and ref 76's row
  (11:2) present, ref 297's row (9:2) absent; operands
  21/20/~0.9f, identical to L4 (same save clock), vs
  L20's 20/57/1.0f. The inferred per-record thresholds
  are reproduced directly in the population.
- Iteration 2824 (completed): record join at L19
  (`evidence/rl5-c622-record-join-20261221.json`,
  `runs/re-2824/join.py`): after fixing a first-run sign
  error (unsigned captured amounts vs signed item rows),
  13 worn-explained, 4 ambiguous (same id:amount on worn
  and backpack items), 1 real-but-neither (15:50, ref
  76's template row, flags 68, which the port's template
  filter `(flags & 63) == 1` drops; it changes no sheet
  value because effect 15 maps to no sheet stat), 2 stale
  entries beyond the live count. Nothing is uniquely
  explained by a backpack item at L19.

## Independent check performed

I re-read the four evidence records, REPORTS (starts
2819-2824, all completed, no failed/interrupted starts),
the r1 plan, the C621 r2 review, workflow status (review
pending for RE-C622) and STATE through Iteration 2824.
Decisive retained-log checks: the L19 hit log
(`runs/re-2823/observer/hits.jsonl`, 4621 PUMP lines)
opens with a hit reading f2c=21, f30=20, count=20 and
live records including 7:2, 8:1, 11:2 and 15:50:68, with
no 9:2 among the first 20 and garbage beyond the live
count - as recorded. The port rule is unchanged:
`replay/hero_card.py` still carries word + level//4
(lines 185, 262) and no C622 commit touches it; no
playable behaviour changed in r1. The shipped rule
matches every measured level-20 point and stays
contradicted below level 20, unchanged since 2800.

Qualifications recorded plainly, not repeated from the
summaries:

- **The L20 raw hit log no longer exists.** 2822 reused
  the 2821 observer directory, which truncated
  `runs/re-2821/observer/hits.jsonl` on start; that file
  now holds the L4 run (4670 PUMP lines). L20 values
  survive only in the 2821 evidence record. Accepted
  within its stated scope (the anchor and L20 record
  set are corroborated by the independent L4/L19
  captures and the sheet frame), but r2 must use a
  fresh observer directory per capture, as 2823 did.
- **The pending-review reason counts four starts,
  accounting counts six.** The recorded reason says
  "N=4 starts (2821-2824)"; the preregistration (2819)
  and observer-build (2820) starts count against the
  hard maximum like every other start, and this review
  preserves all six (2819-2824). The interval consumed
  is the planned N=6.
- **2821's level reading is superseded, on record.** The
  2821 file carries a corrections entry pointing to
  2822; no live claim in STATE or the plan should cite
  +0x2c as level. The operands follow the save clock
  (identical at L4/L19, which share a clock; different
  at L20) - level enters at population, by an
  unidentified mechanism.
- **The join's first run was wrong and is replaced in
  the same file.** The signed rerun is the accepted
  join; the unsigned first pass (26:-30 and 28:-10 as
  "neither") must not be cited.
- **Cost discipline.** This fidelity leg has now
  consumed C619 (10) + C620 (2) + C621 (8) + C622 r1 (6)
  = 26 starts against a port rule correct at every
  measured level-20 point, with no port change in C620,
  C621 or C622 r1. r2 is justified only because its
  single next observation - writer EIP/stack on the
  now-anchored record array - is a different, named,
  discriminating observation that the captures just
  proved is where the level dependence lives, and it
  was the r1 plan's own conditional leg. It is the
  last interval this cycle can grant: 4 starts to the
  hard maximum, then mandatory honest closure.

## Qualifications and boundaries that stay

- The appender, the exclusion check inside population,
  and the writers of +0x2c/+0x30/+0x3c stay unidentified.
  The per-record level requirement (req(76)=19,
  req(297)=20, req(6) in [5,10]) is now anchored in an
  observed population difference, but as a mechanism it
  stays an unbound inference: no field, compare or
  writer is yet named.
- The 4 ambiguous join records cannot be attributed to
  worn vs backpack by value alone; a writer-watch caller
  path is the named discriminator, not another join.
- The 15:50 divergence (native captured row dropped by
  the port's template flags filter) is recorded as
  observed; it changes no sheet value and justifies no
  port change on its own in r2 unless the bound
  mechanism implicates the template filter.
- Leg (a) (passing backpack wearables do not
  contribute, decided 2799) and leg (b)
  (dexterity/attention failing records sheet-vacuous in
  all 24 saves) stand as C619 closed them. The bag-side
  con conjunct (word+5 vs displayed>=12) stays
  unresolved unless the writer evidence discriminates
  it. Trigger time stays a named boundary (2786/2790/
  2796 stand). The clothing load-time relocation gate
  (word + level//4 against the ac_con frames) is a
  separate measured check and stays unchanged unless
  the writer evidence implicates it.
- Crafted level-4/level-19 saves are artificial, not
  admitted game states; captured operand/record values
  are native observations for the captured saves only.
  PORT_ONLY on the port side; the native structure
  behind the effect rule stays unidentified unless a
  bound writer path is also shown to be the native
  aggregation input. The class model stays
  exemplar-based (classes 9/15/17 and header 8 beyond
  918 unmeasured); packer code not recovered in C616.
- No user action was ever required.

## Cycle disposition

RE-C622 does not close at this review. The r1 plan
revision and the pre-revision reports (2819-2824) are
archived verbatim under `reviews/archive/RE-C622/`
before any live-file edit, with a revision record
declaring `cycle_closed:false`; REPORTS is not reset -
only its header metadata advances to revision 2
(review baseline 2824, N=4), preserving every start and
report. Default applies this with `revise`, never
`activate`; no reporter runs for a superseded revision.

## Next coherent outcome (RE-C622 r2/G3, N=4, baseline 2818 preserved, review baseline 2824)

Execute the r1 plan's conditional writer-watch leg on
the anchored object, then replay, then correct only a
bound mechanism. One outcome, four starts to the hard
maximum; early review on acceptance or on a completed
writer-watch negative, after which the cycle closes
honestly at that review in every outcome.

1. **Writer watch on the record array, with a firing
   positive control.** Hardware-write-watch the anchored
   sheet object's record array (the +0x44 array and its
   +0x48 count) during load/reload population on the
   level-20 and level-4 saves (the established
   sheet-load route), capturing writer EIP/stack and
   values per appended record - in particular whether
   the id 7/8/9/10/11 rows are appended conditionally
   and from which caller/container path (this also
   discriminates the 4 ambiguous join records). Fresh
   observer directory per capture; a watch that cannot
   demonstrate a firing control write (a real
   population write on reload) proves nothing and is
   recorded as an anchor failure, not a negative. The
   operand fields +0x2c/+0x30/+0x3c, already shown to
   follow the clock and not the level, are watched
   only if the array-watch evidence implicates them.
   A failed watch anchor after bounded harness repair
   within its start is the boundary: no escalation
   beyond the anchored object, no broad memory scan,
   no static census re-run (C621 routes stay closed).
2. **Classify the captured writer statically.** The
   writer EIP is a stable code identity (unlike the
   run-local object address): read that function and
   its callers, and name every compare against hero
   level, item fields and container source. This is
   not a repeat of the C621 census - the census lacked
   an anchor; the watch supplies one.
3. **Replay gate, unchanged.** A mechanism counts as
   identified only if the captured writer path
   reproduces every retained readout offline - worn 6
   applied from level 10, worn 76 first at 19, bag 297
   only at 20, all excluded at level 4 (2800-2808), the
   2796/2797 level-20 controls, base slot1 at level 20,
   and the captured L4/L19/L20 populations (2819-2824).
   Rival readings are named with the discriminating
   record/staging, if any, pre-registered before any
   further load; at most one additional discriminating
   native load only if bound rivals survive and
   disagree about a sheet tuple. No level-only sweep
   on refs 6/76/297, no UI hunt, trigger time is not
   re-opened.
4. **Correct only the bound mechanism.** Apply it as
   one rule over record fields in `effect_source_mods`
   (worn-row application only where implicated; no
   per-reference constants, no bracket/threshold table
   for refs 6/76/297; relocation gate unchanged unless
   implicated; bag side keeps its labelled form unless
   its con conjunct is discriminated). Re-pin affected
   fixtures/tests and execute the saved-view consumer
   at both window sizes on a save where the correction
   changes the sheet: totals equal an independent
   `hero_card` call, base slot1 at level 20 unchanged.
   If the writer watch anchors and captures but no
   fitting path binds, or the watch anchor fails as
   above, make no port change and request early
   review; the r2 review closes RE-C622 PARTIAL at the
   hard maximum as a boundary, with no further method
   slice on this leg without a new evidence type named
   by that closing review.

Runtime scope derives afresh from AGENTS.md and the
live STATE mode at `begin` under standing
authorization; planned game sessions (an estimate, not
the authorization) are two writer-watch loads plus at
most one conditional discriminating load.

## User assistance

None required. UA-C023-ATTACH remains deferred and
optional.
