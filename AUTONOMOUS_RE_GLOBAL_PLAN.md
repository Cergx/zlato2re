# Autonomous RE global plan - 2026-12-22 - Iteration 2960

**RE-C648 closed PARTIAL at revision 1 with one counted start (2960, completed producer-bind leg; interval starts 2961-2965 surrendered at the early boundary review): 2960 statically bound the native poison factor getter FUN_1400a2b8 (FUN_14007fb0 with base = target skill 20, modifier id 3, rounded, +10 per target skills 17/1/20 above 4, addon +30, clamp [0, 90]), matching effect_rows.physical_resist_pct's shape, but the producer join table proved a required input is not derivable from port-held battle state - the target actor's effect-3 modifier records are not modeled in simulate_battle at all (status records only, empty on Zemfira before the capture71 cast; combat_sim worn handling is hero ammo only) and target skills are never passed in - so the wiring leg stopped per the decision rule with no fix and no invented factor. The r1 review qualifies 2960's discrimination note: row_damage scales by (1 - factor_pct/100), so retained rolls 2/3/4/5 exclude only high factors (roughly >59 at amount 11) and no retained or fresh cast at this amount binds the percent. PARTIAL rather than COMPLETED because the plan's named simulate_battle acceptance was not achieved (cast still refused missing-factor-pct, melee fallthrough); the factor branch PARKED - no same-branch successor without a new bound producer input (a port-held NPC modifier-row source proven against native). G4 remains PARTIAL. RE-C649/G4 (baseline/review baseline 2960, N=6, first start 2961) takes the factor-free dark_boiling_blood arm (EP13/AP20, delta 25% of current LIFE) through simulate_battle staged acceptance, with one pre-registered fresh native cast only if no retained cast carries both debit and delta. [Review C648 r1](reviews/review-RE-C648-r1.md) · [C648 closure](reviews/archive/RE-C648/closure.json) · [C648 r1 final plan](reviews/archive/RE-C648/task-plan-r1.md) · [C648 reports](reviews/archive/RE-C648/iteration-reports.md) · [2960 evidence](evidence/rl5-c648-r1-factor-producer-join-20261222.json)

**RE-C647 closed PARTIAL at revision 2 with two counted starts (2958 r1 census leg + 2959 r2 corrected census/join/pin, both completed; r2 interval starts 2960-2964 surrendered at the early boundary review): 2958 recorded an EMPTY census over its enumerated families (97-entry catalog, 0x100 damage captures, s55 AP-debit writer, C630/C631 simulations), and the r1 review corrected that conclusion - the enumeration omitted runs/formula-100/live-formula70-73, whose attempt71 carries EP debit + appended record for dark_death_mirror - revising in-cycle instead of closing on a false boundary. 2959 recorded the corrected census, pre-registered the chain (intel 11/skill17 1 scale 1.13: EP5/AP10, pools 50/38 -> 45/28, record [0, roll(1,11), 0x50, 8, -1]) and joined it stage-by-stage: EP debit exact, AP priced 10 bound by capture72's clean second cast (first-cast -25 named contamination), append shape exact (native rolls 2/3/4/5), pool write, target LIFE unchanged; the staged resolver pin test_resolve_entry_cast_dark_death_mirror_chain landed. PARTIAL rather than COMPLETED because the plan's named simulate_battle acceptance was not achieved: combat_sim passes no factor/draw inputs, resolve_entry_cast refuses missing-factor-pct and the hero falls through to melee (demo-cast refuses verbatim), and the pin's factor_pct=100/draw_rng=0.5 are unbound test fixtures - no native factor invented. G4 remains PARTIAL. RE-C648/G4 (baseline/review baseline 2959, N=6, first start 2960) binds the POISON_DMG factor inputs from the native FUN_1400a2b8/FUN_14007fb0 producer chain and wires the combat consumer with simulate_battle acceptance. [Review C647 r2](reviews/review-RE-C647-r2.md) · [C647 closure](reviews/archive/RE-C647/closure.json) · [C647 r2 final plan](reviews/archive/RE-C647/task-plan-r2.md) · [C647 reports](reviews/archive/RE-C647/iteration-reports.md)

**RE-C647 r1 executed one counted start (2958, completed census leg within its enumerated families) and stays open as r2 (revise_approach; cycle baseline 2957 preserved, review baseline 2958, N=6, first start 2959): 2958 joined the 97-entry catalog, the 0x100 damage captures, the s55 AP-debit writer and the C630/C631 port simulations plus both consumers and recorded an EMPTY census under the kill criterion, but the r1 review re-read the retained formula-100 cast captures the census never enumerated (runs/formula-100/live-formula70-73) and found attempt71 carrying both observables for dark_death_mirror (hover-verified aim, hero EP 50->45 at the priced cost, Zemfira record [0,2,80,8,-1]; attempt72 second cast clean EP-5/AP-10; attempt71 first-cast AP 38->13 is the named driver-sequence limit against the priced -10), so the kill premise is false on the full retained corpus and closing PARTIAL was rejected. r2 verifies dark_death_mirror's chain end-to-end through simulate_battle hero_spell against the retained captures (pre-registered predicted chain, stage-by-stage join, one contingency fresh cast only if the AP stage cannot be bound from retained clean deltas), landing only the implicated fenced fix or the named-stage consumer pin; the entry is admitted, executes by name without seeding, and is not consumer-pinned yet (resolver POISON pin is natr_acid_cloud; C631 tick points are controls). G4 remains PARTIAL; the C646 sheet-effect gate stays parked. [Review C647 r1](reviews/review-RE-C647-r1.md) · [C647 r1 final plan](reviews/archive/RE-C647/task-plan-r1.md) · [C647 r1 reports](reviews/archive/RE-C647/iteration-reports-before-revision.md) · [2958 census](evidence/rl5-c647-r1-cast-chain-census-empty-20261222.json) · [cast end-to-end live](evidence/magic-cast-endtoend-live-20261215.json)

**RE-C646 closed PARTIAL at revision 1 with one counted start (2957, completed leg; interval starts 2958-2960 surrendered at the early boundary review): the bundled census over the paired family (kinds 11/12/13/14, base slots 0-9) named exactly one second pair - enabler 380 (kind 14, no rows, need con 11) + partner 330 (kind 13, wisdom +2, need con 9), both in slot2 (level 14, displayed con 12; pair absent from the E2 base, so cells were crafted from slot2 - recorded deviation, no records invented); the pre-registered S1/S2 fresh loads (sheet gate verified, F5 placement verified) showed no generalization: S1 (380 worn, 330 bagged) native is the base unchanged in sheet-draw order, refuting the generic-kind prediction that 330's row enters with the enabler worn (wisdom 9), and S2 gave the identical control tuple; the port already matches this pair. The cell-swap leg was not run and parks with the mechanism gate: its bind path required the six-cell scan's data flow statically named, which the C645 static leg did not produce, so no swap outcome could complete the cycle. No fix landed (correctly: a kind-based fix would falsify the demonstrated pair-specific behaviour); the A divergence stands, the gate parks until a named native structure appears, and per the r1 close rule no further same-branch successor is scoped. Successor RE-C647/G4 (baseline/review baseline 2957, N=4, first start 2958) is a genuinely different direction: verify one admitted spell entry's cast-to-effect-to-pool-write chain end-to-end through its real consumer (combat_sim hero_spell / input_play demo-cast), census-selected in the first start with a kill criterion if no entry is unpinned-yet-observable. G3 remains PARTIAL; G4 PARTIAL untouched by C646. [Review C646 r1](reviews/review-RE-C646-r1.md) · [C646 closure](reviews/archive/RE-C646/closure.json) · [C646 final plan](reviews/archive/RE-C646/task-plan-r1.md) · [C646 reports](reviews/archive/RE-C646/iteration-reports.md) · [2957 pair-specific boundary](evidence/rl5-c646-r1-second-pair-pair-specific-20261222.json)

**RE-C645 closed PARTIAL at revision 1 with one counted start (2956, completed leg; nine ceiling starts surrendered at the early boundary review): the static leg, recorded before loading, named the modifier manager and the Server summation as aggregators of an already-built list and the doll loops, paired-item price adder and six-cell equipment scans as candidates, but no paired-record scan with an index shift, so the semantics stayed NOT bound (narrowed candidate set recorded); the pre-registered X1/X2 fresh-load cells refuted the worn-normal, current-port and paired-shift readings (X1 [8,14,20,14,7,11,11]: 297's row applied, 381's did not; X2 [8,14,20,14,7,9,11]: neither applied; recorded R3 X2 tuple erratum disclosed in the evidence), F5 showing crafted-worn 297 re-bagged in both cells; joined rule unchanged (297 enters iff 381 is worn, 381's own rows never), no mechanism bind, no fix, A divergence stands. Successor RE-C646/G3 (baseline/review baseline 2956, N=4, first start 2957) tests generality: census a second paired-kind pair, substitute it into the proven route or swap cells at an L20 base, and fix by kind only on a bind reproducing every retained point. G3 remains PARTIAL; G4 PARTIAL untouched. [Review C645 r1](reviews/review-RE-C645-r1.md) · [C645 closure](reviews/archive/RE-C645/closure.json) · [C645 final plan](reviews/archive/RE-C645/task-plan-r1.md) · [C645 reports](reviews/archive/RE-C645/iteration-reports.md) · [2956 boundary](evidence/rl5-c645-r1-paired-scan-static-narrowed-20261222.json)

**RE-C644 closed PARTIAL at revision 1 with two counted starts (2954-2955, both completed legs; eight ceiling starts surrendered at the early boundary review): 2954 audited the retained 2797 probe under the canonical attribute order (the current port matches the 2797 frame exactly; factors vs the 2953 E2 base are level 20/7, raw con 8/10 at displayed 12 both, worn set 9 records/{6,76}), pre-registered W1-W5 before loading, and ran six fresh loads refuting level, raw con, displayed con and passing/failing as the bagged-297 discriminator while isolating the worn-set factor (W5 F5: 297 stays bagged while its row applied); 2955 bracketed the enabler by fresh loads to worn 381 exactly (381 alone present, 236/922 alone absent, worn 381 itself never contributes), binding bagged 297's entry to worn 381 for every retained point. The paired-cell scan mechanism is named but not proven and a 297/381 special case would be exemplar fitting, so no fix landed; the PARTIAL branch fires because identifying the mechanism lies beyond the r1 single-factor cells. RE-C645/G3 (baseline/review baseline 2955, N=6, first start 2956) identifies the paired scan statically in the Client.dll sheet summation, confirms it with pre-registered both-worn/swap fresh-load cells, and lands a general fenced fix only on a mechanism bind. G3 PARTIAL; G4 PARTIAL untouched. [Review C644 r1](reviews/review-RE-C644-r1.md) · [C644 closure](reviews/archive/RE-C644/closure.json) · [C644 final plan](reviews/archive/RE-C644/task-plan-r1.md) · [C644 reports](reviews/archive/RE-C644/iteration-reports.md)

**RE-C643 closed COMPLETED at revision 2 with eight counted starts (2946-2951 r1 + 2952-2953 r2; two ceiling starts surrendered on acceptance): r1 corrected ownership and the pre-registration, ported the 0x08 gate to its native packed level-range semantics and edge-corrected/consumer-aligned it (correct, inert on real data), invalidated the 2946 resave sweep as input copies, and proved the F5 oracle (slot0 from loaded memory) while measuring item 76 relocated worn->bag at L7; r2 bound the class-15 placement rule through that oracle as minimum hero level = props[11] (76: 19, dropped at L18 kept at L19; 6: 7, dropped at L6; attention 20 refuted) and landed the fenced relocation fix with consumer acceptance. The contingent effect leg ended at its recorded boundary: no bagged/failing record contributed in any r2 cell, but the retained 2797 point contradicts the worn-only rule and did not reproduce, so the effect path is unchanged and the A divergence stands (port (8,10,22,14,11,9,11) vs native (8,10,20,14,9,7,11)). RE-C644/G3 (baseline/review baseline 2953, N=6, first start 2954) audits the 2797 probe, runs single-factor fresh-load discriminators against the 2953 E2 base, and lands the fenced effect-path fix only on an exact bind. G3 PARTIAL; G4 PARTIAL untouched. [Review C643 r2](reviews/review-RE-C643-r2.md) · [Review C643 r1](reviews/review-RE-C643-r1.md) · [C643 closure](reviews/archive/RE-C643/closure.json) · [C643 r2 final plan](reviews/archive/RE-C643/task-plan-r2.md) · [C643 reports](reviews/archive/RE-C643/iteration-reports.md)

**RE-C643 r1 executed six counted starts (2946-2951: partial, partial, research-only, completed, completed, completed): ownership corrected to the executing session, pre-registration corrected (wisdom), the 0x08 gate ported to its native level-range semantics, edge-corrected and aligned at all consumers (2947/2949/2950 - correct, inert on real data), the 2946 resave sweep invalidated as input copies, and 2951 proved the F5 oracle (slot0 from loaded memory, sheet-open F5 swallowed) and measured item 76 relocated worn->bag at L7 with 6 kept. No placement rule bound, no placement fix. RE-C643 stays open as r2/G3 (revise_approach; cycle baseline 2945 preserved, review baseline 2951, N=4 = full remaining ceiling, first start 2952): one bundled V1-V7 boundary iteration through the proven oracle (76 at 18/19, 6 at 6, attention-20 separation), fenced relocation fix only on an exact bind, contingent effect-layer leg, r2 review closes at the hard maximum. G3 PARTIAL; G4 PARTIAL untouched. [Review C643 r1](reviews/review-RE-C643-r1.md) · [C643 r1 final plan](reviews/archive/RE-C643/task-plan-r1.md) · [C643 r1 preserved reports](reviews/archive/RE-C643/iteration-reports-before-revision.md)

**RE-C642 closed PARTIAL at revision 2 with nine counted starts (2937-2942 r1 + 2943-2945 r2, all partial; one ceiling start surrendered under the r2 close rule): r1 hash-verified the prepared variants, documented the native interface, launched the native leg once but was refused input by the owner-session gate before any readout (start recorded late, disclosed), narrowed observable L4 refs to 6 and 76, WITHDREW the 2933 props[11] refutation (H_a viable, not proven), and showed H_a/H_b both fit every retained point; r2 censused 1199 templates (exactly one props[11] <= 4 accessory with an observable row: 207) but 207 is worn in no save and cannot be placed by the supported route, so four L15/L6 discriminator variants were crafted, hash-verified and pre-registered (runs/re-2944/) - never loaded, because every native load needs the owner session. No rule bound, no port change. Successor RE-C643/G3 (baseline/review baseline 2945, N=6, first start 2946) executes the four pre-registered loads in the owner session (v7 control + v6 discriminator first, v8/v10 pins), binds H_a/H_b or the pre-registered third rule, and fixes only the implicated site on a rule reproducing all retained brackets. G3 PARTIAL; G4 PARTIAL untouched. [Review C642 r2](reviews/review-RE-C642-r2.md) · [Review C642 r1](reviews/review-RE-C642-r1.md) · [C642 closure](reviews/archive/RE-C642/closure.json) · [C642 r2 final plan](reviews/archive/RE-C642/task-plan-r2.md) · [C642 reports](reviews/archive/RE-C642/iteration-reports.md)

**RE-C642 r1 executed six counted starts (2937-2942, all partial; no
port change): variants hash-verified (2937), native driver interface
documented (2938), native leg launched but input REFUSED by the
owner-session gate before any readout, start recorded late and
disclosed (2939), observable L4 refs narrowed to 6 and 76 (2940), the
2933 props[11] refutation WITHDRAWN - props[11] as minimum hero level
viable, not proven (2941), and H_a (props[11] minimum level) / H_b
(container refusal) shown to both fit every retained point (2942).
The cycle stays open as r2/G3 (revise_approach; cycle baseline 2936
preserved, review baseline 2942, N=4 = full remaining ceiling, first
start 2943): run the prepared discriminator only in the owner session
(pre-begin owner check consuming no start on mismatch, gate never
bypassed) under the fixed 2936 table (v3, then v2 iff v3 base), one
census-chosen branch variant only on the v2-base outcome, fix only the
implicated site on a rule reproducing all retained brackets; the r2
review closes the cycle at the hard maximum in every outcome. G3
PARTIAL; G4 PARTIAL untouched. [Review C642 r1](reviews/review-RE-C642-r1.md) · [C642 r1 final plan](reviews/archive/RE-C642/task-plan-r1.md) · [C642 r1 preserved reports](reviews/archive/RE-C642/iteration-reports-before-revision.md)

**RE-C641 closed PARTIAL at revision 2 with nine counted starts
(2928-2931 r1 + 2932-2936 r2, all partial; one ceiling start
surrendered): r1 dumped the L20 worn rows (packed = 0, no 0x08 - the
level-range gate never fires), showed the con term inert/opposite and
the group gate level-free; r2 MEASURED at L4 that the native applies
zero worn rows while the port adds con+2/int+1/luck+2 with all ported
gates passing, bound props[10]/props[14] and refuted props[11] as the
level word, closed the header route as contaminated, and crafted,
verified and pre-registered a 3-variant native discriminator
(runs/re-2936/) that was NOT run. No rule bound, no port change;
successor RE-C642/G3 (baseline/review baseline 2936, N=6, first start
2937) runs the prepared probe under its fixed decision table and
fixes only the implicated site on a bound rule. G3 PARTIAL; G4
PARTIAL untouched. [Review C641 r2](reviews/review-RE-C641-r2.md) · [Review C641 r1](reviews/review-RE-C641-r1.md) · [C641 closure](reviews/archive/RE-C641/closure.json) · [C641 r2 final plan](reviews/archive/RE-C641/task-plan-r2.md) · [C641 reports](reviews/archive/RE-C641/iteration-reports.md)

**RE-C641 r1 executed four starts (2928-2931, all partial; no port
change): the saved worn rows of two L20 fixture saves carry packed = 0
and no flag 0x08, so the level-range gate never fires on them; the
con-gate term `word + level // 4` is inert at L20 and directionally
opposite at low levels; the group gate has no level term; templates
expose no level bracket. The r1 review corrected the boundary claim -
the planned hand-computation over the retained crafted level saves
(re-2801/2802/2804/2805/2807/2808, native L4 sheet retained in 2801)
was substituted with L20 fixtures, so the pivot was evaluated at the
wrong points, not exhausted. RE-C641 stays open as r2/G3
(revise_approach; cycle baseline 2927 preserved, review baseline 2931,
N=6 = the full remaining ceiling, first start 2932): hand-compute both
gates over the crafted saves' produced rows at every retained point,
then exactly one named discriminator only on a surviving material
rival, then the implicated-site fix only on a bound rule with consumer
acceptance. The r2 review closes the cycle in every outcome. G3
PARTIAL; G4 PARTIAL untouched. [Review C641 r1](reviews/review-RE-C641-r1.md) · [C641 r1 final plan](reviews/archive/RE-C641/task-plan-r1.md) · [C641 r1 preserved reports](reviews/archive/RE-C641/iteration-reports-before-revision.md)

**RE-C640 closed PARTIAL at ten starts (2918-2923 r1 + 2924-2927 r2, all
partial; hard maximum reached): r1 read FUN_1404f980's arms with no
hero-level comparison found and censused 85 triple-field functions
without discriminating the sheet stat summation; r2 lost the summation
filter (the retained 0x48 census log has no store markers), corrected
2922 (FUN_1400dec0 is the LEVEL-RANGE gate - flags 0x08, packed
min/max level+sublevel nibbles - already decoded in the port as
`row_applicable`), refuted the template-level-range source (all 9 gated
accessory templates have zero level nibbles and no 0x08 bit), and
consolidated the structural port defect: `_load_hero_group_mods` reads
only (effect, amount) from each 0x14 saved record, discarding
flags/packed, so the level gate is unrepresentable on worn records in
the port. No port change landed; the summation site and the
required-level source stay unbound, and the saved packed values were
never dumped (4-bit nibbles cap at 15 vs the 19/20 thresholds).
RE-C641/G3 (baseline/review baseline 2927, N=6, first start 2928) dumps
the saved fields and hand-computes `row_applicable` first, then
implements only the implicated site with consumer acceptance. G3
PARTIAL; G4 PARTIAL untouched. [Review C640 r2](reviews/review-RE-C640-r2.md) · [C640 closure](reviews/archive/RE-C640/closure.json) · [C640 r2 final plan](reviews/archive/RE-C640/task-plan-r2.md) · [C640 reports](reviews/archive/RE-C640/iteration-reports.md) · [Review C640 r1](reviews/review-RE-C640-r1.md)

**RE-C640 r1 executed six starts (2918-2923, all partial; no port
change): the FUN_1404f980 requirement/level arm was not found in the
arms read - skeleton/first switch, second-switch value scaling,
caseD_0 record generation (appends id 0x50), and top flag-bit getter
guards (clock/phase, inferred) - and FUN_1400dec0 is a per-record
time-window check, so the manager filters by time only; 85
triple-field functions were censused, not discriminating. RE-C640
stays open as r2 (revise_approach, sheet stat summation: filter the
85 by a stride-0x14 loop writing a stat array), cycle baseline 2917,
review baseline 2923, N=4, first start 2924, review due after 2927 -
the r2 review closes the cycle in every outcome (hard maximum 10).
G3 PARTIAL; G4 PARTIAL untouched. [Review C640 r1](reviews/review-RE-C640-r1.md) · [C640 r1 final plan](reviews/archive/RE-C640/task-plan-r1.md) · [C640 r1 preserved reports](reviews/archive/RE-C640/iteration-reports-before-revision.md)

**RE-C639 closed PARTIAL at ten starts (2908-2917, all partial; hard maximum reached): r1 re-verified the FUN_14050dd0 appender bind via param_1, refuted the level-independent group requirement for ref 76 and the whole word + level // k family, showed the 15:50 row level-invariant in captured first records, and withdrew the C622 30-at-L20 premise (205109 retained PUMP records, count always 20); r2 characterized FUN_14050dd0 as a gate-less copy/merge from a registry object's +0x110c list, censused the +0x14f4 writers, showed FUN_1401792c is a gate-less bounded appender, and located the accept/reject gate in FUN_1404f980's return inside FUN_140549a0's table loop - the specific IDSPEC arm and the per-record required-level source stay unbound, no port change landed (hero_card word + level // 4 sites unchanged). RE-C634 closed PARTIAL at seven starts (2870-2876, all partial; three ceiling starts surrendered): the rejoin refuted the level-scaled word and the single per-record threshold (worn 6 from [5,10], worn 76 from 19, backpack 297/381 from 20), the clock rival is refuted for the sheet-effect gate (all seven retained saves share clock 1125-09-11 21:14), the L4 port divergence is shown (base equals native (8,8,20,13,9,7,11), effective applies worn rows), the manager FUN_14007fb0 is excluded as gate site and only READS its container, candidate FUN_140017e0 is excluded qualified (stack-buffer stores), the writer census narrows to 35 triple-field functions and the manager has 51 callers - but the caller-writer intersection was never run, so the population appender stays UNLOCATED and no port change landed. RE-C635 closed PARTIAL at six starts (2877-2882, all partial; four ceiling starts surrendered): the 51x35 caller-writer intersection is EMPTY, the thiscall provenance proves the container belongs to the caller-class object, the container is a sub-object at this+0x40 with its own vtable (FUN_14007e20 dispatches vtable+0x10(this+0x40)), but the corrected .text+.text1 scan (control 686; 2881 superseded for a wrong pe_map tuple order) names no vtable address or slot target, so no decompile-bind or fix ran and no port change landed. RE-C633 closed PARTIAL at three starts (2867-2869; seven ceiling starts surrendered): gate-bit patterns lie only inside the subtype encoding, so no counted worn row can be clock-gated (template 76 already dropped; immunity_sum corroborates). Product-level clock-gated worn rows park on rival (b), gate model still pinned. RE-C637 closed PARTIAL at six starts (2891-2896, all partial; four ceiling starts surrendered): the staging orchestration was delivered and self-cleans and the launcher gained the I key, but repeated live attempts never loaded the picker slot (load click and ENTER are pixel-identical no-ops; row geometry verified within 1 px, x=768 outside the text band the prime suspect), so zero PUMP hits without a positive control stayed inconclusive and v0/v40 were never captured; no port change landed.**
[Review C639 r2](reviews/review-RE-C639-r2.md) · [C639 closure](reviews/archive/RE-C639/closure.json) · [C639 r2 final plan](reviews/archive/RE-C639/task-plan-r2.md) · [C639 reports](reviews/archive/RE-C639/iteration-reports.md) · [Review C639 r1](reviews/review-RE-C639-r1.md) · [C639 r1 final plan](reviews/archive/RE-C639/task-plan-r1.md) · [C639 r1 preserved reports](reviews/archive/RE-C639/iteration-reports-before-revision.md) · [Review C638 r2](reviews/review-RE-C638-r2.md) · [C638 closure](reviews/archive/RE-C638/closure.json) · [C638 r2 final plan](reviews/archive/RE-C638/task-plan-r2.md) · [C638 reports](reviews/archive/RE-C638/iteration-reports.md) · [Review C638 r1](reviews/review-RE-C638-r1.md) · [Review C637](reviews/review-RE-C637.md) · [C637 closure](reviews/archive/RE-C637/closure.json) · [C637 r1 final plan](reviews/archive/RE-C637/task-plan-r1.md) · [C637 reports](reviews/archive/RE-C637/iteration-reports.md) · [Review C636 r2](reviews/review-RE-C636-r2.md) · [Review C636 r1](reviews/review-RE-C636-r1.md) · [C636 closure](reviews/archive/RE-C636/closure.json) · [C636 r2 final plan](reviews/archive/RE-C636/task-plan-r2.md) · [C636 reports](reviews/archive/RE-C636/iteration-reports.md) · [Review C635 r2](reviews/review-RE-C635-r2.md) · [Review C635 r1](reviews/review-RE-C635-r1.md) · [C635 closure](reviews/archive/RE-C635/closure.json) · [C635 r2 final plan](reviews/archive/RE-C635/task-plan-r2.md) · [C635 reports](reviews/archive/RE-C635/iteration-reports.md) · [Review C634 r2](reviews/review-RE-C634-r2.md) · [C634 closure](reviews/archive/RE-C634/closure.json) · [C634 r2 final plan](reviews/archive/RE-C634/task-plan-r2.md) · [C634 reports](reviews/archive/RE-C634/iteration-reports.md) · [Review C633](reviews/review-RE-C633.md) · [C633 closure](reviews/archive/RE-C633/closure.json) · [C633 r1 final plan](reviews/archive/RE-C633/task-plan-r1.md) · [C633 reports](reviews/archive/RE-C633/iteration-reports.md) · [Review C632](reviews/review-RE-C632.md) · [C632 closure](reviews/archive/RE-C632/closure.json) · [C632 r1 final plan](reviews/archive/RE-C632/task-plan-r1.md) · [C632 reports](reviews/archive/RE-C632/iteration-reports.md) · [Review C631](reviews/review-RE-C631.md) · [C631 closure](reviews/archive/RE-C631/closure.json) · [C631 r1 final plan](reviews/archive/RE-C631/task-plan-r1.md) · [C631 reports](reviews/archive/RE-C631/iteration-reports.md) · [Review C630 r2](reviews/review-RE-C630-r2.md) · [C630 closure](reviews/archive/RE-C630/closure.json) · [C630 r2 final plan](reviews/archive/RE-C630/task-plan-r2.md) · [C630 reports](reviews/archive/RE-C630/iteration-reports.md) · [Review C629](reviews/review-RE-C629.md) · [C629 closure](reviews/archive/RE-C629/closure.json) · [C629 r1 final plan](reviews/archive/RE-C629/task-plan-r1.md) · [C629 r1 reports](reviews/archive/RE-C629/iteration-reports.md) · [Review C628](reviews/review-RE-C628.md) · [C628 closure](reviews/archive/RE-C628/closure.json) · [C628 r1 final plan](reviews/archive/RE-C628/task-plan-r1.md) · [C628 r1 reports](reviews/archive/RE-C628/iteration-reports.md) · [Review C627](reviews/review-RE-C627.md) · [C627 closure](reviews/archive/RE-C627/closure.json) · [C627 r1 final plan](reviews/archive/RE-C627/task-plan-r1.md) · [C627 r1 reports](reviews/archive/RE-C627/iteration-reports.md) · [Review C626](reviews/review-RE-C626.md) · [C626 closure](reviews/archive/RE-C626/closure.json) · [C626 r1 final plan](reviews/archive/RE-C626/task-plan-r1.md) · [C626 r1 reports](reviews/archive/RE-C626/iteration-reports.md) · [Review C625 r1](reviews/review-RE-C625-r1.md) · [C625 closure](reviews/archive/RE-C625/closure.json) · [C625 r1 final plan](reviews/archive/RE-C625/task-plan-r1.md) · [C625 r1 reports](reviews/archive/RE-C625/iteration-reports.md) · [Review C624 r2](reviews/review-RE-C624-r2.md) · [C624 closure](reviews/archive/RE-C624/closure.json) · [C624 r2 final plan](reviews/archive/RE-C624/task-plan-r2.md) · [C624 r2 reports](reviews/archive/RE-C624/iteration-reports.md) · [Review C624 r1](reviews/review-RE-C624-r1.md) · [Review C621 r2](reviews/review-RE-C621-r2.md) · [C621 closure](reviews/archive/RE-C621/closure.json) · [C621 r2 final plan](reviews/archive/RE-C621/task-plan-r2.md) · [C621 r2 reports](reviews/archive/RE-C621/iteration-reports-r2.md) · [Review C621 r1](reviews/review-RE-C621-r1.md) · [C620 r2 review](reviews/review-RE-C620-r2.md) · [C620 closure](reviews/archive/RE-C620/closure.json) · [C620 r2 final plan](reviews/archive/RE-C620/task-plan-r2.md) · [C620 r2 reports](reviews/archive/RE-C620/iteration-reports-r2.md) · [Review C620 r1](reviews/review-RE-C620-r1.md) · [C620 r1 final plan](reviews/archive/RE-C620/task-plan-r1.md) · [C620 r1 reports](reviews/archive/RE-C620/iteration-reports-r1.md) · [Review r3](reviews/review-RE-C619-r3.md) · [C619 closure](reviews/archive/RE-C619/closure.json) · [r3 final plan](reviews/archive/RE-C619/task-plan-r3.md) · [r3 reports](reviews/archive/RE-C619/iteration-reports.md) · [Review r2](reviews/review-RE-C619-r2.md) · [C618 closure](reviews/archive/RE-C618/closure.json).
2799's census over 24 saves: constitution failing 11
(5 sheet-informative), passing 14 (4), dexterity failing
3 (0), passing 2 (0), attention failing 2 (0), other 1525
(165). Base slot1's retained sheet decides the passing
leg (124 passing backpack records, 10 informative, sheet
unmoved); every dexterity/attention record is
sheet-vacuous, so that leg is a named boundary. 2800's
native multi-fail load read the worn-only values
(8, 3, 20, 14, 9, 9, 11), refuting both the fitted reading
(265 kept) and the no-gate reading (int 11/dex 22); the
port was narrowed so a failing backpack record also
passes the sheet-effect gate with its own con word, and
reproduced the control resave and base slot1 (116 tests
OK). 2801's crafted level-4 save (displayed con 10, 297
and 381 both failing and both passing the level-4 gate
arithmetic) read native (8, 8, 20, 13, 9, 7, 11): neither
record contributed, refuting additive and single-record
readings and contradicting word+level//4 (7+1 <= 10 yet
excluded); worn effect 8 on ref 6 and effect 11 on ref 76
(header 15; con words 13 and 3) also did not apply, which
no current candidate explains - a level-independent
word+5 fits the three backpack points but not ref 76.
PORT_ONLY throughout; G3 PARTIAL (trigger-time boundary,
gate level dependence unmeasured, native structure
unidentified, exemplar-based class model, classes 9/15/17
and header 8 beyond 918 unmeasured).

## Current strategy
**RE-C649/G4 is active (see the C648-closed paragraph at the top): take the factor-free dark_boiling_blood (IDSPEC_HEALTH_CURRENT) cast through its real combat consumer - census the retained cast families explicitly (live-formula70-73, s29/s52, s54/s55, ap-writers session55) for a retained cast carrying EP/AP debit + LIFE delta, or run exactly one pre-registered fresh native cast on the proven capture71 route (hover-verified aim at Ilon, adjacent pre/post reads, owner session only) with EP13/AP20 and delta = 25% of current LIFE predicted before loading; then join stage-by-stage and land the staged simulate_battle acceptance by max_rounds truncation (refusal-before at EP < 13, per-cast debit, LIFE write), fixing only the implicated site on a bound divergence, with the dark_death_mirror resolver pin and C631 tick points as non-change controls. Cycle baseline/review baseline 2960, N=6, first start 2961. The POISON_DMG factor branch stays PARKED per C648 (no same-branch successor without a new bound producer input); 0x20 (C630), clock-gated (C633), capacity (C627) and sheet-effect (C646) branches stay parked. G4 remains PARTIAL.
**RE-C648/G4 is active (see the C647-closed paragraph at the top): make a POISON_DMG hero_spell cast complete through its real combat consumer by binding its factor/draw inputs from the native producer. First start 2960 (bundled): identify the producer chain statically (the FUN_1400a2b8-family getter's FUN_14007fb0 argument/inputs for id0 mapped onto port-held state - target skills plus the modifier-manager result already decoded as effect_rows.physical_resist_pct - or a documented proof some input is not port-derivable), pre-register the predicted factor and amount range against the retained native rolls (2/3/4/5, capture70-73) before any wiring, then wire only the implicated site (combat_sim cast/spell_args or scenario_demo.spell_cast_projection) with red-then-green acceptance through simulate_battle hero_spell staged by max_rounds. If the producer input proves not derivable and no retained/native observation binds it, close PARTIAL with the producer join tables and park the branch. Baseline/review baseline 2959, N=6, review due after 2965 or earlier on acceptance/boundary. No invented factor constants, no per-spell special case, no seeded records; 0x20/clock-gated/capacity/sheet-effect branches stay parked. G4 PARTIAL.

**RE-C647/G4 is active (see the C646-closed paragraph at the top): verify ONE admitted spell entry's full cast-to-effect-to-pool-write chain end-to-end through its real consumer. Census leg bundled in the first start, before any native load: join the load_magic_entries catalog, retained native fight/cast samples and the combat_sim hero_spell + input_play demo-cast consumers; select exactly one entry that is admitted/parses, has a retained native sample with observable EP/AP debit and appended effect record, executes in a consumer without seeding, and is not already chain-pinned (C631 tick-pinned dark_imbecility/gods_ice_blood points excluded as the objective, controls only). Pre-register the predicted chain (pools before/after, appended record, totals) by the port's readers before any load; join the retained sample stage-by-stage and run one fresh native cast only if a needed observable stage is missing; land only the implicated fenced fix with red-then-green consumer acceptance, or the named-stage consumer pin if the chain already verifies. Empty census closes the cycle PARTIAL at review with no same-branch successor. Cycle baseline 2957 preserved, review baseline 2957, N=4 (shortened from the default 6: census-entry kill criterion), first start 2958; review due after 2961 or earlier on acceptance/boundary. No seeded records, no invented entries, no 0x20 re-apply (C630 parked), no clock-gated template rows (C633 parked), no capacity mixing, no C629-C631 tick-cell repeats without a changed factor. C646 closed PARTIAL at one start (see top paragraph); the sheet-effect mechanism gate parks until a named native structure appears.

**RE-C643/G3 is active as r2 (see the C643 r1 paragraph at the top): one bundled native iteration (first start 2952) crafts and loads V1-V7 through the proven F5 oracle - 76 boundary at levels 18/19, 6-only at level 6, attention-20 separation, alone/order/fresh-load controls - decides only by the fixed table (minimum-level vs attention word), then lands only the fenced relocation-path fix on an exact bind, with the sheet-effect layer as a contingent leg on a later start. Cycle baseline 2945 preserved, review baseline 2951, N=4 (full remaining ceiling), review due after 2955 or earlier on acceptance/boundary; the r2 review closes the cycle at the hard maximum in every outcome. No 0x08 work (complete and inert), no prep-only starts. C642 closed PARTIAL at nine starts (2937-2945, all partial, one ceiling start surrendered): variants verified, native leg refused by the owner-session gate, props[11] refutation withdrawn. The 0x20 status-record branch stays PARKED per C630; Training cross-record stage unobservable per C629; tick tail parked after C631; trigger_11 PARKED per C628; capacity branch PARKED per C627, not mixed in; product-level clock-gated template rows PARKED per C633.

**RE-C642/G3 is active as r2 (see the C642 r1 paragraph at the top): run the pre-registered native discriminator in the owner session only (runs/re-2936/, decision table fixed in evidence/rl5-c641-preregistered-l4-discriminator-20261221.json; v3 first, v2 iff v3 base), one census-chosen branch variant only on the v2-base outcome, then implement only the implicated site on a bound rule reproducing all retained brackets, with consumer acceptance. Cycle baseline 2936 preserved, review baseline 2942, N=4 (full remaining ceiling), first start 2943; a session/owner mismatch at the pre-begin check consumes no start and launches nothing. C641 closed PARTIAL at nine starts (2928-2936, all partial, one ceiling start surrendered): both ported gates refuted at L4, native applies zero worn rows at L4 while the port adds con+2/int+1/luck+2, props[11] level word then thought refuted (withdrawn in C642 r1, 2941), header route contaminated. Runtime scope derives afresh from AGENTS.md and the live STATE mode at begin. G4 remains PARTIAL untouched.**

**RE-C641/G3 r2 - [the level-4 worn-effect divergence, crafted-save computation half: C640 closed PARTIAL at ten starts (2918-2927 r1 + 2924-2927 r2, all partial; hard maximum reached) - r2 corrected 2922 (FUN_1400dec0 is the level-range gate already decoded in the port as row_applicable), refuted the template flags as its source (9 gated templates, zero level nibbles), and showed the port drops flags/packed at _load_hero_group_mods so the gate is unrepresentable on worn records. C641 r1 executed four starts (2928-2931, all partial, no port change): the dumped L20 worn rows carry packed = 0 / no 0x08 (level-range never fires there), the con term is inert at L20 and opposite at low levels, the group gate has no level term, and templates expose no bracket; the r1 review corrected the boundary claim - the planned computation over the retained crafted level saves (re-2801/2802/2804/2805/2807/2808) was substituted with L20 fixtures. C641 r2 hand-computes both gates (con word + level//4 and the group requirement, relocation vs sheet-effect paths kept separate) over the crafted saves' produced rows at L1/L4/L10/L15/L18/L19/L20 for worn 6/76 and backpack 297/381, then exactly one named discriminator (static sheet-summation arm or one bounded native session with a new pre-registered observable) only on a surviving material rival, then implements only the implicated site on a bound rule with test_hero_card + save-corpus consumer acceptance](AUTONOMOUS_RE_TASK_PLAN.md).**
Cycle baseline 2927 preserved, review baseline 2931, N=6 (workflow
default min(6, 10-4 counted starts) = the full remaining ceiling),
first possible start 2932; starts 2928-2931 preserved verbatim, all
partial. No re-tracing of the 2918-2931 resolver/predicate/model
chains, no new rival families beyond the named legs, no formula fits,
no use of the withdrawn 30->20 premise. Runtime scope derives afresh
from AGENTS.md and the live STATE mode at begin; no launch cap is
inherited as policy. Review due after 2937 or earlier on
acceptance/boundary; the r2 review closes the cycle in every outcome
at the hard maximum of ten counted starts. G4 remains PARTIAL
untouched by C637-C641 (no calculator/combat scope).
RE-C638 closed PARTIAL at ten counted starts (2897-2902
r1 + 2904-2907 r2, all partial; disclosed outside-ledger
2903 not counted; hard maximum reached): r1 proved the
in-band picker route (2897) and, outside the ledger, the
live owner vtable/slot capture (2903); r2 executed the
slot-0x10 decompile, a vtable census and the boundary
synthesis whose recorded conclusions the r2 review
corrects (appender bound via the param_1 alias; not a
load-time direct non-virtual writer), plus the L4
discriminator proving ref 76 populated-but-excluded
(2907). No port change; the comparison stays unbound.
RE-C638 r1 executed six counted starts (2897-2902, all
partial; review baseline then 2896): the in-band click
(175,230) proved the picker route (2897), then focus (2898),
a TypeError skipping the observer (2899), buffering and
readiness-line failures (2900-2901) and a sheet-never-open
attach (2902) consumed the interval with no port change;
disclosed outside-ledger 2903 (not counted) captured owner
vtable 0x140928c0, slot 0x10 = 0x14050dd0, and corrected
2880 (no sub-object; container inline). The r1 review keeps
the cycle open as r2 for the unattempted decompile-bind.
RE-C637 closed PARTIAL at six starts (2891-2896; four ceiling
starts surrendered): the staging orchestration was delivered
and self-cleans and the launcher gained the I key (VK 0x49 /
SCANCODE 0x17), but repeated live attempts never left the
picker - the load-button click (618,693) and ENTER are
pixel-identical no-ops on the x=768 row click, row geometry is
verified within 1 px, and x=768 outside the text band is the
prime suspect - so zero PUMP hits without a positive control
stayed inconclusive and v0/v40 were never captured; no
decompile-bind ran and no port change landed. The in-band click
(175,230) was never tried. C638 takes the picker-route outcome
the C637 review names.
RE-C636 closed PARTIAL at eight starts (2883-2890; two
ceiling starts surrendered): r1 proved the retained C622
dumps lack [this]/[this+0x40] and left a built v0/v40 observer
plus a prepared two-substitution capture driver; r2 bound
the offline candidate table 0x14092ed8 (slot 0x10 =
FUN_140358d4) and refuted it (four-arg __thiscall vs the
one-arg dispatch; only a stack-local 0x44 access), then
pinned the launcher CLI and picker recipe, naming the
staging orchestration between launcher clicks as the
remaining gap. Zero live sessions ran in eight starts, so
no vtable RVA, slot target or applier was bound and no
port change landed - the r2 close rule's PARTIAL branch
fires (corrected in the review: the live read was never
attempted, not repelled). C637 takes the orchestration
outcome the C636 r2 review names.
RE-C635 closed PARTIAL at six starts (2877-2882; four
ceiling starts surrendered): r1 emptied the 51x35
intersection (51 call sites, 42 functions) and proved
the container belongs to the caller-class object
(thiscall prologue); r2 proved the container is a
sub-object at this+0x40 with its own vtable
(FUN_14007e20's vtable+0x10(this+0x40) dispatch), but
the corrected .text+.text1 scan (control 686; 9
data-pointer stores to [reg+0x40], none with a code
slot 0x10; 2881 superseded for a wrong pe_map tuple
order) resolved no vtable address, so the
decompile-bind and fix legs never ran. No port
change. C636 takes the runtime reopen the C634 r2 /
C635 r1 reviews named.
RE-C633 closed PARTIAL at three starts (2867-2869;
seven ceiling starts surrendered): the full accessory
template census (153 templates, 149 rows) finds 9
templates with 25 gate-bit-pattern rows, all inside the
flags&63 subtype encoding; only subtype-1 rows apply
(natively measured) and a subtype-1 row cannot carry a
gate bit, so no counted worn row can be clock-gated and
the port's subtype filter already drops template 76's
rows - the retained immunity_sum native sheet (light 41
base, 51 after the 76->14 swap) corroborates at the
night clock where a gate reading would count 76. The
2868 'fix justified' statement is withdrawn (2869); the
predicate's single caller inside the modifier manager
stands for runtime status records. No port change.
RE-C634 closed PARTIAL at seven starts (2870-2876; three
ceiling starts surrendered): r1 refuted the level-scaled
word, the single threshold and the clock reading, showed
the L4 divergence and excluded the manager site; r2
excluded FUN_140017e0 qualified, narrowed writers to 35
triple-field functions and counted 51 manager callers,
but never ran their intersection - appender unlocated,
no port change. C635 runs exactly that intersection,
decompiles whatever it names, and fixes the consumer
only on a bound rule. The 0x20
branch stays PARKED per C630 and the Training cross-record
stage stays unobservable per C629. The trigger_11
pedestrian edge stays PARKED per C628; the capacity
branch stays PARKED per C627 and is not mixed into this
divergence. Runtime scope derives afresh from AGENTS.md
and the live STATE mode at begin; no inherited
offline-only limit. C8 stays parked.

[One session](runs/night-autonomy-20261220/session.json), 2026-12-20
00:24:17Z–09:24:17Z, never extended. No game, DXWnd, visible windows,
desktop input/capture, legacy access or push. No game data, PNGs, dumps
or saves in commits. The [18 December queue](docs/NIGHT_QUEUE_2026-12-18.md)
ended under R10 with zero game sessions. Its [unmet wear dependencies](reviews/archive/RE-C597/task-plan-r1.md)
remain parked, not prerequisites for this consumer.

## System and blocker ledger — all milestones PARTIAL

| ID | Supported scope | Remaining boundary |
| --- | --- | --- |
| G1 Dialogue and effects | Bounded Kotar and Commander closes, re-entry and reward conservation in the port | General authored effects, owner and Journal continuity across play |
| G2 Start, movement and interaction | Calculated Journey speaker selection, moving refusal, approach, Kotar dialogue and travel to the priest, uninterrupted refused-click walk exactly-once at both sizes with no second Go (PORT_ONLY, 2836) | Native-comparison walking on other edges, integrated fresh start, occupancy; trigger_11 pedestrian edge PARKED after C628 (delivery failure after one retry - no actor-position reader, retry bound a counter; exit-select remains the verified route, reopening only on a reader proven for another consumer) |
| G3 | Inventory, equipment and trade | Journey ownership/detail, bounded transactions, RL_5 read-only saved records, saved owner-item transfer between worn/backpack persisted through a validated reread, paired-side swap of a worn accessory pair through the saved view, saved worn effect rows and totals, the loaded hero sheet in the saved view with load-time-gated totals, gated-record exclusion observed on a crafted copy, exact modified-world sheet/priority acceptance, candidate wear directories, load-time relocation of gated worn records to the backpack in memory following the explicit template constitution requirement (native dword 7/8/9 triple decides both gates; group gate corrected), group packer applying the header-4 weapon's explicit dexterity requirement (702 relocated at displayed dexterity 2 while clothing stayed worn; class-bound explicit requirement, port gate extended and pinned to RAW groups), header-11 clothing gated by constitution (265 relocated at displayed constitution 3; port gate covers 11/12/14), header-13 clothing gated by constitution and header-3 by dexterity (330 relocated at displayed constitution 5, 713 at displayed dexterity 1; port gate covers 11/12/13/14 and 3/4), class-5 attention (742 returned at displayed attention 1) with worn header-10 ammo following a header-3 relocation only (919 event-bound follow; header-4 relocation leaves ammo worn, 2794) and worn header-8 companion 918 following a header-5 relocation event only (2795: 918 stays worn when 742 is pre-bagged, both kept at high attention; port carries both measured follows, no general companion rule) - port TOTAL worn losses equal native on every measured load, static route completed in both modules without identifying the wear-check routine, trigger-time membership bounded out of the native UI by the plan's stop rule (2796: sheet independent of worn group, timing closed as a named boundary), one shared sheet-effect input for every consumer (worn plus backpack records failing their group requirement; census and pre-registered probe discriminate it, executed saved-view acceptance intelligence 11, base sheets unchanged - PORT_ONLY inference from clothing 297, scope validation selected for RE-C619) | Relocation timing inside load (named boundary by the RE-C617 stop rule: sheet independent of worn group, UI route bounded out 2786, static route negative 2790), sheet effect-source gate at low level (passing-backpack leg decided by retained base sheet in 2799; dexterity/attention failing records sheet-vacuous = named boundary; level-20 multi-fail load narrowed inclusion to gate-passing records, but the level-4 load contradicted word+level//4 and worn header-15 effects 8/11 - gate level dependence unmeasured, native structure unidentified (C621 closed PARTIAL at eight starts: predicate, sheet-object ctx, float globals 1.0/0.0 and container layout bound statically; appender, operand writers and cache provider unbound, executed static routes non-anchoring; RE-C622 runtime capture selected); C619 closed PARTIAL at the hard maximum - the level-19 split closes req(76)=19 and req(297)=20 under the per-record inference with no field bound (req(6) in [5,10]); data hunt completed negative in RE-C620 (2809 parsed/sub-dword/single-feature, 2810 raw bytes/two-feature, executed scopes), leg closed as a boundary; native reader identification in RE-C621 closed PARTIAL at eight starts (predicate, sheet ctx, float globals and container layout bound; appender/operands/provider unbound), runtime capture in RE-C622), exemplar-based class model (packer code not recovered; class 16 rests on the sentinel word plus the class-5 measurement), classes 9/15/17 and header 8 beyond 918, strength/wisdom/intellect classes never worn-observed, equip/use beyond the measured transfer/swap, a reachable paired-cell refusal, paired-cell semantics for the player and native reload comparison; worn set → active wear profile unproved; AP capacity x1.1 branch PARKED after the C627 runtime join refuted the traced script mask path (mask table zero over 618 sheet-open samples while the sheet showed 44.0; no port-available input in any examined route; no third successor absent genuinely new positive evidence; C624 max/pool split landed 2837) |
| G4 Travel, combat, quests and ending | Finite travel and quest handoffs, stepped RL_5 Training handover, shot feedback through the NPC response, conditional busy label, known self-cast debit, forecast movement endpoint and net cost, single-order completion, matched busy/quiet continuation, structural Training rollback, live status-record reader join with observed expiry and two live records, single-call combined worn+status aggregation with hand-pinned multi-record aging, bounded calculations and separate native observations, save-clock combined aggregation, Training snapshot carrying cast effect records with demo-cast per-record tick bound as the C629 boundary (2856-2857), analytic census proving no admitted hero_spell producer can append a 0x20 record as the C630 boundary (2860), live whole-list tick expiry removal+shift witnessed in real fights with named-stage product pin as the C631 completion (2861-2863), magic gate-bit census complete at zero with worn flags shown not save-visible and the accessory template flag channel found uncensused as the C632 partial (2864-2866) | 0x20 re-apply branch PARKED at product level after C630 (no admitted hero_spell producer can mint 0x20; reopening only on a new producer with a real consumer), product-level clock-gated rows PARKED after C633 (magic census zero, worn flags not save-visible, template gate-bit patterns only in subtype positions per rival (b); reopening only on a native discriminant contradicting immunity_sum, a subtype-1 gate-bearing row, or a genuinely new producer with a real consumer - never direct seeding), dark_death_mirror POISON_DMG cast chain verified at the resolver after C647 (native EP/AP/append stages joined, staged pin landed) but simulate_battle and the demo-cast projection refuse it missing-factor-pct - the factor-input bind (RE-C648, 2960) statically bound FUN_1400a2b8 (FUN_14007fb0 base=target skill 20, id 3, skill bonuses, clamp [0, 90]) but proved the target's effect-3 modifier records are not modeled in the port battle state, so the wiring stopped with no invented factor and the factor branch PARKED at C648 (reopen only on a port-held NPC modifier-row source proven against native; retained/fresh rolls at amount 11 cannot bind the percent) - successor RE-C649/G4 takes the factor-free dark_boiling_blood arm through simulate_battle staged acceptance; connected progression and ending; RL_24/P55/Diary and C593 retaliation route parked |
| G5 Save and load | Finite PORT_ONLY checkpoints, held refusal/retry and fresh readers for specific states | General world, actor, owner, script, quest and date restoration without loss or duplicate effects |
| G6 Presentation and fidelity | Resource-backed movement frames, resolved participant bodies and diagnostic markers; bounded UI and audio | Wear draw order, anchor and save changes in the final frame; participant ordering, occlusion and native comparison |

## Whole-project completion criteria

`project_complete:false`. Deliver a reproducibly runnable build from packaged
fresh start to ending. Movement, input, interaction, dialogue, inventory,
equipment, travel, combat, loot, trade, quests and save/load must work together.
Verify camera, rendering, UI and sound on those routes. Require a proven native
contract, port and observing regressions with reproducible comparisons, protected
inputs and owned cleanup. Distinguish calculated behavior, captured/admitted
cases, PORT_ONLY behavior and unknowns. A viewer, parser or fixture alone is not
a finished slice.

STATE owns facts and the sole NEXT; `AUTONOMOUS_RE_TASK_PLAN.md` owns cycle
scope. See `AUTONOMOUS_RE_LOOP.md` and the cycle workflow for gates. Consult
[history](docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md) selectively. The detailed
pre-compaction ledger, limits and corrections remain verbatim in
[the C594 archive](reviews/archive/RE-C594/global-plan.md).
