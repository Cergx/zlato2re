# Review RE-C622 r2 - writer watch armed correctly but fired nowhere: no write in the sheet-display window (2827, firing control verified) and the mutation attempt mutated nothing (2828, inconclusive); appender still unlocated, no port change - close RE-C622 PARTIAL at the hard maximum (2819-2828; 10 of 10 cycle starts consumed) and select RE-C623 for the one named timing discriminator the 2827 negative itself identifies

**Verdict: ACCEPT 2825-2828 as executed and recorded within
their stated scopes, corrections included; the r2 outcome is
NOT met - no writer was captured, no mechanism was bound,
the replay gate was never reached, and no port change was
made. RE-C622 closes PARTIAL at the hard maximum (revision
2, 10 unique starts 2819-2828, all completed; no failed,
interrupted or unfinished starts; nothing surrendered,
nothing transferred). The port rule is unchanged since 2800
(word + level//4, class-scoped worn gate): correct at every
measured level-20 point, contradicted below level 20. G3
stays PARTIAL. Successor RE-C623 (below) is warranted for
exactly one reason: 2827's completed negative is scoped to
the sheet-display window by its own evidence (the population
happens before the sheet is shown), and the pre-load attach
that discriminates it is named in that record but has not
been run. It is the last timing slice on this leg: if the
pre-load watch cannot fire a control write, or captures a
writer that binds nothing, C623 closes PARTIAL and this leg
ends as a boundary until a genuinely new evidence type -
named in the C623 close rule - exists.**

## What is actually achieved (r2 interval, four starts)

- Iteration 2825 (completed): writer-watch mode built
  (`evidence/rl5-c622-writer-watch-built-20261221.json`,
  `runs/re-2820/ObservePump.cs`/`.exe`): PUMP_WATCH_FIELD
  binds watchAddr = ECX + field at the first manager-entry
  hit, re-arms slot 1 as a dword write watchpoint, dumps
  the writer PC/new value as PUMPWRITE; field +0x48
  (record count) pre-registered with its positive control.
  No game run.
- Iteration 2826 (completed): first live attempt's control
  FAILED, not a negative
  (`evidence/rl5-c622-writer-watch-control-failed-20261221.json`):
  the stock mask-watch bound watchAddr (actor+0xf54,
  MASKWATCH_BOUND in the retained log) before the first
  entry hit, so the pump-field bind (guarded by
  watchAddr==0) never ran: 4517 PUMP hits, 0 PUMPWATCH_BOUND,
  0 PUMPWRITE. Bind condition fixed to
  watchAddr != obj+WatchField; observer rebuilt.
- Iteration 2827 (completed): fixed-bind rerun on the
  crafted L4 save, completed negative for the
  sheet-display window
  (`evidence/rl5-c622-writer-watch-completed-negative-20261221.json`):
  PUMPWATCH_BOUND at 66965552 (field 72 = +0x48), and the
  following ARM line shows slot 1 armed as a 4-byte write
  watch (after=[0, 66965552, ...], dr7_after=0xD00014) on
  tid 16800; no PUMPWRITE in the eight-second sheet window.
  The count is not written while the sheet is displayed;
  population happens at load or outside the attach window.
- Iteration 2828 (completed): in-process mutation attempt,
  INCONCLUSIVE (`evidence/rl5-c622-writer-watch-drag-inconclusive-20261221.json`):
  watch bound at 67162160 on the L4 load, held drag onto the
  empty lower worn cell accepted by the input path but the
  inventory frame unchanged (no equip, attributes identical)
  and no PUMPWRITE - the count never changed because nothing
  was equipped (paired/cursed records refuse, per the drag
  evidence). This start says nothing about the writer under
  a successful mutation and must not be cited as a negative
  for the mutation route.

## Independent check performed

I re-read the four r2 evidence records, REPORTS (starts
2819-2828, all completed), the r2 plan, the r1 review,
workflow status (review pending RE-C622; hard maximum per
the pending reason) and STATE through Iteration 2828.
Decisive retained-log checks, not summaries: 2827's hit log
(`runs/re-2827/observer/hits.jsonl`) opens with
PUMPWATCH_BOUND addr=66965552 field=72 at ms=81, immediately
followed by the ARM line for tid 16800 with
after=[0, 66965552, 335577009, 0] and dr7_after=13631508
(0xD00014) - the watchpoint state is exactly as recorded;
grep counts for that log: PUMPWATCH_BOUND 1, PUMPWRITE 0.
2828's log: PUMPWATCH_BOUND 1 (addr 67162160), PUMPWRITE 0.
2826's log: MASKWATCH_BOUND 1 (actor+0xf54), no
PUMPWATCH_BOUND/PUMPWRITE - the control failure and its
cause are as recorded. The port rule is unchanged:
`replay/hero_card.py` still carries word + level//4 (lines
185, 262) and no C622 commit touches it; no playable
behaviour changed in either revision.

Qualifications recorded plainly, not repeated from the
summaries:

- **2827 is a window-scoped negative, not the plan's
  firing-control negative.** The r2 plan required the watch
  to demonstrate a firing control write (a real population
  write) before any zero is evidence. 2827 demonstrated a
  correctly *armed* watchpoint (DR7 verified above) with
  no write in the sheet-display window. That proves the
  count is not rewritten while the sheet is shown; it
  proves nothing about load-time population, which is where
  r1 showed the level dependence lives. The record says so
  in its own limits; the review accepts it only in that
  scope.
- **2828 is inconclusive, full stop.** The drag did not
  equip anything (frame-verified), so the absence of
  PUMPWRITE carries no information about a writer under
  in-process change. A mutation-route observation requires
  a verified equip (frame/save diff) *before* the watch
  result is interpretable - the C623 plan gates on that.
- **Cost discipline.** This fidelity leg has now consumed
  C619 (10) + C620 (2) + C621 (8) + C622 (10) = 30 starts
  against a port rule correct at every measured level-20
  point, with no port change in C620, C621 or C622. r2
  itself was justified (the r1 plan's conditional leg,
  triggered by the discriminating record array) and its
  negative is informative about timing. A successor is
  justified only as the single named discriminator the
  negative identifies - attach *before* the load, where
  the established observer pattern attaches after it - at
  shortened N=4, with a hard stop: no third timing attempt,
  no mutation re-attempt without verified equip, no census
  or formula re-run (C620/C621 routes stay closed).

## Qualifications and boundaries that stay

- The appender, the exclusion check inside population, and
  every writer of the record array/count (+0x44/+0x48) stay
  unidentified. The per-record level requirement
  (req(76)=19, req(297)=20, req(6) in [5,10]) remains an
  unbound inference anchored in an observed population
  difference (r1), not a mechanism: no field, compare or
  writer is named.
- The 4 ambiguous L19 join records still cannot be
  attributed to worn vs backpack by value; a captured
  writer caller path remains the named discriminator.
- The 15:50 template-filter divergence changes no sheet
  value and justifies no port change unless a bound
  mechanism implicates the template filter. Sheet
  +0x2c/+0x30/+0x3c are clock/phase state (r1, refuted as
  level at 2822) and are not re-opened.
- Leg (a) (passing backpack wearables do not contribute,
  decided 2799) and leg (b) (dexterity/attention failing
  records sheet-vacuous in all 24 saves) stand as C619
  closed them. The bag-side con conjunct (word+5 vs
  displayed>=12) stays unresolved unless writer evidence
  discriminates it. Trigger time stays a named boundary
  (2786/2790/2796 stand). The clothing load-time relocation
  gate (word + level//4 against the ac_con frames) is a
  separate measured check and stays unchanged unless writer
  evidence implicates it.
- Crafted level-4/19 saves are artificial, not admitted
  game states; captured values are native observations for
  the captured saves only. PORT_ONLY on the port side; the
  native structure behind the effect rule stays
  unidentified unless a bound writer path is shown to be
  the native aggregation input. The class model stays
  exemplar-based (classes 9/15/17 and header 8 beyond 918
  unmeasured); packer code not recovered in C616;
  equip/use beyond the measured transfer/swap remains open.
- No user action was ever required. UA-C023-ATTACH remains
  deferred and optional.

## Cycle disposition

RE-C622 closes PARTIAL at revision 2. The verbatim final
plan (r2) and active reports (2819-2828) are archived under
`reviews/archive/RE-C622/` (`task-plan-r2.md`,
`iteration-reports-r2.md`, `closure.json`) before any
live-file replacement; REPORTS is reset to the RE-C623
header only after the archives verify. Default applies
this with `verify-transition` + `activate` and dispatches
the reporter for RE-C622 (the one genuinely closed cycle);
this review produces no reporter work for r1 (superseded
revision, already receipted).

## Next coherent outcome (RE-C623 r1/G3, N=4 shortened, baseline/review baseline 2828)

One bounded pass: arm the writer watch *before* the
load populates the record list (the timing 2827 proved it
was not in), capture the writer with a firing control, and
correct only a bound mechanism. N=4 is shortened from the
default 6 for the specific risk named above: 30 starts
already spent on this leg across four cycles, with the
only unrun discriminator being attach timing. Early review
on acceptance, on a firing-control pre-load negative, or
on a bind-timing/control failure; RE-C623 closes honestly
at that review in every outcome, and if the timing route
fails it does so permanently for this leg (close rule in
the plan).

1. **Pre-load attach writer watch, with a firing control.**
   Attach the established breakpoint observer *before*
   the save load (at the menu/before slot selection, fresh
   observer directory per capture) on the base L20 and
   crafted L4 loads; bind the +0x48 count (and, if the
   first bind is at the cache-reload entry FUN_14007e20
   rather than the manager entry, there) at the earliest
   anchored entry hit, recording the count at bind vs the
   final count so bind-before-population is proven, not
   assumed. The firing control is a real PUMPWRITE during
   the L20 load (the population write itself); without a
   firing control, a zero is an anchor/timing failure
   recorded verbatim, never a negative. Writer EIP/stack
   and per-write values are captured for every write in the
   load window - in particular whether the id 7/8/9/10/11
   rows are appended conditionally and from which
   caller/container path (this also attributes the 4
   ambiguous join records). No broad memory scan, no
   debugger route beyond the established observer pattern,
   no static census or formula re-run (C620/C621 closed).
2. **Conditional verified-equip mutation control.** Only
   if the pre-load bind proves too late (first bind already
   at the final count with no writes captured): one
   in-process equip attempt on a pre-registered ordinary
   unpaired backpack record, gated on *verified* equip
   (inventory frame differs and a re-read/save diff confirms
   the group change) before any watch interpretation. A
   verified equip with a PUMPWRITE captures the writer; a
   verified equip with no write is a completed negative for
   mutation-time rebuild; an unverified equip is
   inconclusive and ends the leg (2828 must not repeat).
3. **Classify and replay.** Any captured writer EIP is a
   stable code identity: read that function and its callers
   statically and name every compare against hero level,
   item/record fields and container source. A mechanism
   counts as identified only if that path reproduces every
   retained readout offline - worn 6 from level 10, worn 76
   first at 19, bag 297 only at 20, all excluded at level 4
   (2800-2808), the 2796/2797 level-20 controls, base slot1
   at level 20, and the captured L4/L19/L20 populations
   (2819-2824). At most one additional pre-registered
   discriminating load only if bound rivals survive and
   disagree about a sheet tuple. No level-only sweep, no UI
   hunt, trigger time is not re-opened.
4. **Correct only the bound mechanism.** One rule over
   record fields in `effect_source_mods` (worn-row
   application only where implicated; no per-reference
   constants, no bracket/threshold table; relocation gate
   and bag-side form unchanged unless implicated). Re-pin
   fixtures/tests and execute the saved-view consumer at
   both window sizes on a save where the correction changes
   the sheet; base L20 unchanged. If the pre-load watch
   fires its control and captures a writer that binds
   nothing, or the timing/control route fails as above,
   make no port change and request early review: RE-C623
   closes PARTIAL and this leg ends - no further slice
   without a genuinely new evidence type named by the
   closing review (for example a statically identified
   appender anchor from a different structure, or a
   verified-equip mutation route this cycle did not reach).

Runtime scope derives afresh from AGENTS.md and the live
STATE mode at `begin` under standing authorization;
planned game sessions (an estimate, not the authorization)
are the two pre-load watch loads plus at most one
conditional discriminating load.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
