# Review RE-C641 r1 - four starts executed (2928-2931, all partial): the level-range gate never fires on the dumped L20 worn rows, the con-gate level term is inert there, the group gate has no level term and templates expose no level bracket - but the planned hand-computation over the retained crafted level saves was substituted with L20 fixtures, so the boundary is not proven; the cycle stays open as r2 (revise_approach) aimed at that computation, no port change

**Verdict: ACCEPT 2928-2931 as executed and recorded within their stated
scopes, with qualifications (2928 dumps only the two L20 fixture saves
sharing one worn set, not the crafted level saves the r1 plan named;
2930's L1 margin comes from a different-setup sweep used as orientation;
2931's template claim rests on `load_item_stats(76)`'s exposed keys and a
depth-2 search). Decide revise_approach: RE-C641 does NOT close yet. The
r1 plan's first leg was to dump the full saved 0x14 fields from the
retained crafted L1/L4/L10/L15/L18/L19/L20 saves and hand-compute both
gates at the points where the divergence lives; r1 instead dumped L20
fixtures and parked the L4 explanation for a "missing native low-level
save" that is not in fact missing from retained data (reviewer finding
below). A boundary close therefore is not justified: the pivot leg was
evaluated at the wrong points, not exhausted. RE-C641 stays open as r2
(prepared in this dispatch; cycle baseline 2927 preserved, review
baseline 2931, N=6 = min(6, 10-4 counted starts), first start 2932,
review due after 2937 or earlier on acceptance/boundary; the r2 review
closes the cycle in every outcome at the hard maximum of ten starts):
(1) hand-compute BOTH gates (con word + level//4 and the group
requirement) over the produced rows of the retained crafted saves at
every retained point, for worn 6/76 and backpack 297/381; (2) only if
that leaves a named material rival, exactly one discriminating leg
named in the r2 plan; (3) implement only the implicated site on a bound
rule, with consumer acceptance in the same outcome. G3 stays PARTIAL;
G4 stays PARTIAL untouched (no calculator/combat scope). No user action
required.**

## What is actually achieved (2928-2931)

- Iteration 2928 (partial, saved-field dump in scope): from
  `rl5-viewer-slot1.sav` and `ilon-turn-slot1.sav` (same worn set;
  `door-l1_3-slot.sav` and `2005-post-close.sav` hold none), all 15 worn
  accessory rows (refs 233, 6, 236, 76) have packed = 0 and no flags
  bit 0x08, so `row_applicable` (reviewer re-read
  `replay/modifier_eval.py:29-50`, FUN_1400dec0 decode) returns the same
  verdict at levels 1/4/10/15/18/19/20 for every row. The only refusals
  are ref 76's flags-0x44 rows, refused at every level by the condition
  bit 0x04 at the evaluated condition 1.0 - not by level. Conclusion
  stands for this population: the level-range gate does not fire on
  these worn rows. Qualification: the crafted level saves were not
  dumped, so this does not by itself cover their rows.
  `evidence/rl5-c641-saved-worn-rows-dump-20261221.json`.
- Iteration 2929 (partial, con-gate term): on the same L20 fixtures
  (sheet con 11, displayed con 15) clothing refs 297 (word 7) and 381
  (word 8) pass `word + level//4` at every level 1..20 with margins 8
  and 7 against a maximum term of 5, and where the term could flip a
  verdict it raises the requirement - opposite to the L4 divergence
  (port keeps rows the game drops). Reviewer confirms the gate code
  (`replay/hero_card.py:164-190`, the measured relocation gate) and
  adds the retained L4 point r1 did not compute: in the crafted L4 save
  displayed con is 10 and 7+1 / 8+1 <= 10 yet both records are excluded
  natively (2801 via C634), so the con term cannot explain the L4
  exclusion either - it is not the defect. Qualification: that L4 point
  is carried from retained evidence, not recomputed in 2929.
  `evidence/rl5-c641-con-gate-level-term-20261221.json`.
- Iteration 2930 (partial, group-gate margins): the group gate carries
  no level term (reviewer-confirmed in `_group_gated_worn_mods` /
  `_group_requirement`, `replay/hero_card.py:192-214,268-283`), so any
  level dependence through it must enter via displayed stats. At L20
  the margins are 297: 13<=15 (2) and 381: 12<=15 (3); the sweep's L1
  displayed con 13 puts 297 at margin 0, but that sweep is a different
  setup and is orientation only, as recorded. Qualification: the
  recorded missing input ("a native low-level save; XP edits cannot
  make one") is corrected below - the crafted level saves and their
  native sheets are retained, and the plan named exactly those saves
  for this computation.
  `evidence/rl5-c641-group-gate-margins-20261221.json`.
- Iteration 2931 (partial, template exposure): `load_item_stats(76)`
  exposes no level-bracket field (keys listed in the evidence;
  con_requirement_word 3). Qualification: this is one template's
  exposed keys - it does not dump other templates' header/requirement
  words, so "no template carries a bracket" is wider than its scope.
  The accompanying depth-2 search found no L4 hero-sheet capture.
  `evidence/rl5-c641-no-template-bracket-20261221.json`.

What is NOT achieved: the r1 plan's central hand-computation - both
gates evaluated over the crafted saves' produced rows at L1/L4/L10/
L15/L18/L19/L20 (worn 6 from [5,10], worn 76 from 19, backpack 297/381
from 20) with exact `_displayed_con` - was never run; the pivot to the
requirement words was evaluated only at L20 and on a foreign sweep.
No rule is bound, no port change landed (hero_card.py:185,262 still
carry `word + level // 4`; reviewer-confirmed), and the conditional
native discriminator was not attempted (its premise also needs
correction: a native L4 sheet on the crafted save is already retained
in 2801, so any future discriminator must name a new observable, not
re-obtain that sheet). Fragmentation note: four starts each named the
next hop honestly and the level-range-on-saved-rows branch is genuinely
refuted for the dumped population, but the interval swapped the planned
crafted-save points for L20 fixtures and then declared the input
missing; r2 therefore starts at the planned computation itself instead
of another tracing leg. No optimization is claimed or needed: the
demonstrated bottleneck across C638-C641 is intervals ending one leg
before the named computation/implementation; C641 r2 removes the
substitution (retained crafted saves, both gates, one computation).

Reviewer correction (material): the crafted level saves ARE retained
as files - `runs/re-2801-crafted-level4.sav`, `re-2802-crafted-L1.sav`,
`re-2804-crafted-L10.sav`, `re-2805-crafted-L15.sav`,
`re-2807-crafted-L18.sav`, `re-2808-crafted-L19.sav` (glob + sha256sum
by the reviewer) - and the native L4 sheet on the level-4 save is
retained evidence (2801: native (8, 8, 20, 13, 9, 7, 11) = port base,
`effective_stats` applies worn rows; `evidence/
rl5-c634-port-vs-native-l4-20261221.json`, reviewer re-read). The L4
hand-computation is therefore possible offline from retained data;
"XP edits cannot make a native save" limits what crafted saves prove
about a fresh hero, it does not make the planned computation impossible.

## Independent check performed

AGENTS.md and the cycle workflow (whole), STATE header through
Iteration 2931 and its sole NEXT (2928-2931 entries read in full),
LOOP, GLOBAL_PLAN, the r1 TASK_PLAN (whole incl. close rule), REPORTS
2928-2931, USER_ACTIONS, `reviews/workflow-status.json` (RE-C641,
review pending, agent_id null), the C640 r2 review as predecessor, the
C640 r1-to-r2 receipt/disposition as revision-format precedent,
`tools/re_workflow.py` verify_revision requirements (lines 283-337),
and all four r1 evidence records. Reviewer spot checks:
`replay/modifier_eval.py:29-50` (row_applicable nibble decode);
`replay/hero_card.py:164-214,230-283` (con gate with `word + level//4`,
`_group_requirement` classes/needs, `effect_source_mods` sheet-effect
gate, `_group_gated_worn_mods` with no level term); retained crafted
save files listed above (presence + sha256 by the reviewer);
`evidence/rl5-c634-port-vs-native-l4-20261221.json` (L4 native vs port
tuples). Limits: the reviewer did not re-run the dumps, gates or any
save computation, did not re-scan templates beyond the recorded 76
scope, and ran no tests, game or builds; the parent runs checks after
the owners finish.

## Labels

- Native/captured: ref 76's row present at L4 with the sheet excluding
  it (2907, carried); native sheet points and flip brackets (worn 6
  from [5,10], worn 76 from 19, backpack 297/381 from 20) stand for
  their recorded scopes (C619/C634/2801); native L4 tuple
  (8, 8, 20, 13, 9, 7, 11) on the crafted level-4 save (2801).
- Static/calculated: on the two dumped L20 fixture saves the
  level-range gate never fires on worn rows (packed 0, no 0x08, no
  level-dependent verdict; 2928 scope). The con-gate level term is
  inert at L20 (margins 8/7 vs max 5) and cannot explain the L4
  exclusion (2929 scope, strengthened by the retained 2801 point).
  The group gate has no level term; level dependence through it would
  have to enter via displayed stats (2930, code-confirmed).
  `load_item_stats(76)` exposes no level bracket (2931 scope: one
  template's exposed keys). UNKNOWN: whether either gate, evaluated
  over the crafted saves' produced rows at each retained point,
  reproduces every bracket - in particular whether the group
  requirement explains the worn 6/76 exclusion at L4. The withdrawn
  30->20 premise supports no claim.
- Port (calculated): unchanged; the L4 divergence stands shown and
  unbound. No parity anywhere in r1. The reader's flags/packed drop
  (2927) remains a recorded PORT_ONLY structural defect, but 2928 shows
  the dumped worn rows carry no level-range values for it to lose, so
  retaining the fields is not presupposed to be the fix.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C641 r1: no calculator/combat scope, no combat consumer and no
Training behaviour is in this cycle, and nothing here should be read
as G4 progress or regression. The parked neighbours stand as recorded
(0x20 status-record branch C630; Training cross-record stage C629; tick
tail C631; trigger_11 C628; capacity branch C627, not mixed into this
divergence; product-level clock-gated template rows C633).

RE-C641 r2/G3 (prepared in this dispatch; cycle baseline 2927 preserved,
review baseline 2931, N=6, first start 2932, review due after 2937 or
earlier on acceptance/boundary; the r2 review closes the cycle in every
outcome): (1) hand-compute both gates over the produced rows of the
retained crafted saves (re-2801/2802/2804/2805/2807/2808 + the L20 base)
at L1/L4/L10/L15/L18/L19/L20 for worn 6/76 and backpack 297/381, with
exact `_displayed_con` and the native tuples as controls - this
distinguishes "a bound gate reproduces every bracket" from "both gates
refuted at the divergence points"; (2) only on a named material rival
the computation leaves open, exactly one discriminating leg (the named
static sheet-summation arm read, or one bounded native session naming
a new observable beyond the retained 2801 sheet); (3) implement only
the implicated site on a bound rule with consumer acceptance at the
named points. No re-tracing of the 2918-2931 chains, no new rival
families beyond the named legs, no formula fits.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block r2, which runs offline first under standing authorization.
