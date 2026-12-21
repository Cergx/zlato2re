# Review RE-C618 r1 - effect source discriminated as far as measured; cycle closure (2797-2798; 2 of 3 starts used)

**Verdict: ACCEPT 2797-2798 and the r1 outcome. Close RE-C618
PARTIAL at two starts; select RE-C619 (G3) to validate the
scope of the fitted effect-source rule before it is trusted
beyond the measured clothing record. The planned outcome is
met: the offline census plus one pre-registered native probe
discriminated the sheet effect list's source as far as the
retained and new points can, the port now aggregates sheet
effects from that one source for every consumer, and the
saved-view acceptance executed the consumer at both window
sizes. The third r1 start was contingent on a separated
correction or a second discriminating setting; acceptance
arrived with it unspent, and it is not owed. G3 stays
PARTIAL: the fitted rule is a PORT_ONLY inference (the
native data structure behind it is unidentified), its scope
beyond clothing 297 is unmeasured, and the carried
boundaries - trigger time, the exemplar-based class model,
classes 9/15/17 and header 8 beyond 918 - are unchanged.**

## What is actually achieved (r1 interval)

- Iteration 2797 (completed): offline census first, as
  planned. Reference 297's full 0xc0 record is semantically
  identical between the crafted dword-8 original (worn in
  file) and the native resave (backpack after native
  packing) - only runtime pointer dwords differ, so no
  per-record field/flag distinguishes the copies (that
  hypothesis is refuted). The pre-registered probe
  (`runs/re-2797/preregistration.json`, written before the
  load) then moved 297 worn->backpack by file edit alone,
  never worn in that file, at sheet constitution 8: the
  native sheet read intelligence 11, dexterity 20,
  constitution 12 - the retained 2796 control values - and
  the resave keeps 297 in the backpack (9/125, 7ba8ce24),
  so a load-time worn snapshot is also refuted.
  Wholesale all-owned aggregation is refuted by the
  retained frames: on base slot1 it would change the
  totals far beyond the native sheet (effect 0 +30,
  effect 5 +70, effect 23 +50). The narrow rule below is
  the only stated reading that fits every retained and
  new point.
  `evidence/rl5-c618-effect-source-census-and-probe-20261221.json`
- Iteration 2798 (completed): one shared effect source.
  `save_reader._load_hero_group_mods` generalizes the
  group reader; `save_reader.load_hero_effect_mods` =
  worn mods plus backpack records failing their group
  requirement (`hero_card.effect_source_mods`), consumed
  by `hero_card()` and `input_play.read_save_state`, so
  the saved view, its `saved_effect_totals` and the turn
  priorities share one set. Acceptance executed on a
  working copy of the control resave
  (`runs/re-2798/control-copy.sav`): sheet intelligence
  11, constitution 12 (the native frame values), totals
  equal to an independent `hero_card` call, the priority
  input reading that same stored value, 381 dropped by
  the sheet gate as measured. Base slot1 effective stats
  unchanged (8, 15, 22, ...), so the retained native base
  sheets still match. Targeted battery 116 tests OK
  (hero_card 17, save_corpus 25, training_wear 63 at
  1024x768, training_tryon 11 at 1280x720); floor pins
  aligned to the verified counts in `tests/run_all.py`.
  `evidence/rl5-c618-effect-source-port-correction-20261221.json`

## Independent check performed

I re-read both evidence records, the 2797
pre-registration, the r1 plan, REPORTS, workflow status
(2 counted starts, review pending on acceptance), the
STATE records for 2797-2798 and NEXT, and the port paths
in `replay/save_reader.py` (`load_hero_effect_mods`),
`replay/hero_card.py` (`effect_source_mods`,
`_group_requirement`) and `replay/input_play.py`
(`read_save_state`). Findings:

- **The correction is one source, wired to every
  consumer named in the plan.** The saved view's totals
  and the turn-priority input derive from the same gated
  set the card aggregates; there is no second worn-only
  aggregation left on these paths. The file-group
  worn/backpack lists and the load-time relocation are
  untouched, as planned.
- **The rule's measured base is one record in one
  class.** The discriminating pair (2796 control, 2797
  probe) is clothing 297 (constitution requirement) in
  both legs; the retained-sheet refutation of wholesale
  all-owned is the base/ac_con population. Nothing yet
  measures a failing backpack record of the dexterity
  families (classes 3/4) or the attention family
  (class 5) contributing, a *passing* backpack wearable
  not contributing, or two failing backpack records
  adding - yet the implemented rule applies to all of
  those by construction (`_group_requirement` covers
  11/12/13/14, 3/4 and 5). The probe's own leg also
  shows the rule's condition is not "was relocated":
  a never-worn file-bagged failing record contributes.
  So the rule is a fitting inference over a narrow
  population, extrapolated by the code to populations
  never read natively. That extrapolation is exactly
  what a successor can falsify cheaply, and a hit would
  be consumer-visible (wrong sheet/totals on saves
  carrying such records).

## Qualifications

- **PORT_ONLY inference, plainly:** the native data
  structure behind "worn plus backpack records failing
  their group requirement" is unidentified. No static
  route for it was attempted in this cycle (2790's
  negative stands; no debugger/memory escalation), so
  the claim is behavioral fit over the measured points,
  not a recovered mechanism. Medium confidence for the
  rule, high for the acceptance numbers, per the 2798
  evidence record - I concur with both labels.
- One probe record, one class, one sheet setting per
  leg (con 8 probe / con 12 control). Crafted sheet
  values and the file-edited placement are artificial,
  not admitted game states. PORT_ONLY hidden-Tk
  sampling on the port side.
- Carried boundaries unchanged: trigger time closed by
  the RE-C617 stop rule; the class model stays
  exemplar-based (packer code unrecovered); classes
  9/15/17 and header 8 beyond the single 918 exemplar
  stay unmeasured; the two companion bindings are read
  from no field; equip/use beyond the measured
  transfer/swap stays open.
- No user action was ever required.

## Cycle disposition

RE-C618 closes PARTIAL (G3). Two starts consumed
(2797-2798, both completed); no failed, interrupted or
unfinished iteration. The r1 acceptance is met: census,
one pre-registered discriminating probe, scoped port
correction and executed consumer acceptance at both
window sizes, with base sheets unchanged. Closure rather
than a same-cycle revision, because the remaining work
is not more of the r1 outcome: it is validation of the
new rule's unmeasured scope, a different question the
2798 evidence already records for a successor. The third start was contingent budget, deliberately unspent
on acceptance.

## Next coherent outcome (RE-C619, G3, N=3, baseline 2798)

Validate the scope of the fitted effect-source rule -
"worn plus backpack records failing their class-bound
group requirement" - across the populations the port
now applies it to, correcting the port only where a
pre-registered native leg contradicts it:

1. **Offline population census first.** Across the
   corpus and retained resaves with captured native
   sheets, enumerate backpack records by class-bound
   requirement family (constitution 11/12/13/14,
   dexterity 3/4, attention 5), pass/fail at the
   displayed stat, and sheet-visible saved effect rows;
   state for each leg whether the retained sheets
   already decide it, naming the population beside
   every count (records checked; records passing the
   effect gate whose rows would change a sheet value
   are the informative denominator). Expected sheet
   values under the fitted rule and under the live
   alternatives (any backpack wearable contributes;
   only constitution-family backpack records
   contribute; failing backpack records contribute
   only if previously worn) are pre-registered before
   any new native load.
2. **Pre-registered native legs only where the census
   leaves a live ambiguity**, in this priority: (a) a
   passing backpack wearable - 297 bagged by file edit
   with sheet constitution raised so the requirement
   passes: the fitted rule predicts no contribution
   (intelligence 9), the any-backpack-wearable reading
   predicts 11; (b) a failing backpack record of a
   non-constitution family with a sheet-visible saved
   effect row (a dexterity-family weapon or an
   attention-family record, chosen from the census
   templates and pre-registered before the load): the
   fitted rule predicts its rows apply from the
   backpack; (c) only if (a)/(b) leave it live, two
   failing backpack records at once, which the fitted
   rule predicts add. No debugger/memory escalation,
   no repeated static search (2790 stands), no renewed
   UI hunt (2786 stands), trigger time not re-opened.
3. **Correct only what is contradicted.** If a leg
   refutes the fitted rule, narrow or replace the
   effect-source condition to the discriminated scope,
   re-pin the affected fixtures/tests and re-execute
   the saved-view consumer at both window sizes in the
   same pass. If every staged leg fits, keep the rule
   and record the validated scope (families and
   settings measured); the unidentified native
   structure then stays a named boundary and earns no
   successor of its own without a new consumer-visible
   discrepancy.

Stop rule: if a leg cannot be staged with a
sheet-visible record, or a probe contradicts every
pre-registered hypothesis, record the blocker verbatim,
make no port change on that leg and close that leg as a
named boundary. N=3 is the shorter bounded interval for
this concrete risk - the rule's extrapolation is the
risk, and legs (a)/(b) decide it on the demonstrated
probe route with the correction merged; the third start
is reserved for a separated correction or leg (c). Early
review on acceptance or on the stop-rule blocker.
Runtime scope derives afresh from AGENTS.md and the live
STATE mode at begin under standing authorization; the
session counts in the plan are estimates, not
authorization. Classes 9/15/17 and header 8 beyond 918
stay out of scope and unmeasured.

## User assistance

None required. UA-C023-ATTACH remains deferred and optional.
