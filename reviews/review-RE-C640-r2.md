# Review RE-C640 r2 - four starts executed (2924-2927, all partial): 2922 corrected (FUN_1400dec0 is the level-range gate the port already decodes as row_applicable), template flags carry no level range, and the port's worn model structurally drops flags/packed so the gate is unrepresentable on worn records - the cycle closes PARTIAL at the hard maximum of ten starts, no port change landed, successor RE-C641/G3 implements the named fix leg

**Verdict: ACCEPT 2924-2927 as executed and recorded within their stated
scopes, with qualifications (2924 is a bounded offline negative with no
Ghidra query; 2925's correction rests on the port's two pre-existing
decodes of FUN_1400dec0, not a fresh decompile; 2926 covers the 9 known
gated accessory templates only; 2927's native gate on saved worn records
is inferred, not observed in a trace). Decide close_partial: RE-C640
closes PARTIAL at revision 2 (10 unique counted starts 2918-2923 r1 +
2924-2927 r2, all partial; hard maximum reached). The r2 plan
pre-registered this review as the close in every outcome and its PARTIAL
branch fires: the sheet stat summation was not identified, no level rule
was bound, and no port change landed. What r2 does establish is a
structural port-model defect and the exact fix leg: saved worn records
lose their flags/packed words at the reader, so the level-range gate the
port itself models for status rows can never fire on worn records.
RE-C641/G3 (prepared in this dispatch; baseline/review baseline 2927,
N=6 workflow default, first start 2928) first dumps the actual saved
flags/packed values and hand-computes row_applicable at the retained
points - the 4-bit nibbles cap at 15 and cannot directly encode the
19/20 thresholds, so routing alone is not presupposed to explain them -
then implements only the implicated site with consumer acceptance, or
pivots in-plan to the requirement words if the saved packed values
refute the level-range reading for those refs. G3 stays PARTIAL; G4
stays PARTIAL untouched (no calculator/combat scope in this cycle). No
user action required.**

## What is actually achieved (2924-2927)

- Iteration 2924 (partial, bounded negative): the retained 0x48 census
  log (`runs/re-2874-disp48.log`) carries only function references - 128
  functions reference +0x48 and there are 0 write/store markers - so the
  85 triple-reference functions cannot be split into writers and pure
  readers offline; a fresh store-classified census or the item-side
  worn-row builder is named next. The r1 plan's first leg (filter the
  85 by a stride-0x14 summation loop) was therefore not executed as
  written; the summation site stays unidentified.
  `evidence/rl5-c640-writer-split-attempt-20261221.json`.
- Iteration 2925 (partial, CORRECTION of 2922): FUN_1400dec0 is the
  LEVEL-RANGE gate, not a time window. The port already decodes it twice:
  `replay/modifier_eval.py:30-50` (`row_applicable`, docstring names
  FUN_1400dec0 and the level-range bit 0x08; min/max level and sublevel
  from packed nibbles) and `replay/hero_effective.py:89-110` (same nibble
  decode labelled "packed level range", level from capture +0x2C,
  sublevel +0x30). Reviewer re-read both. 2922's hour/minute reading is
  superseded; its nibble observations stand. Qualification: 2925 ran no
  fresh Ghidra query, so the correction inherits the earlier decompile
  bindings behind the two port decodes.
- Iteration 2926 (partial, template hypothesis refuted in scope): all 9
  gated accessory templates (uids 5, 16, 35, 76, 89, 213, 216, 225, 239)
  carry flags 0x41/0x42/0x44/0x81/0x84 - activation subtype in the low
  bits plus 0x80 - with all four level nibbles zero and no 0x08 bit, so
  worn template rows never trigger the level-range gate via their flags
  word. Template rows also have their fourth (packed) word asserted 0
  (`replay/item_stats.py:43-61`, reviewer-confirmed), so the template
  path cannot trigger it via packed either.
- Iteration 2927 (partial, structural consolidation): the port's worn
  model drops the gate fields. `save_reader._load_hero_group_mods`
  (reviewer-confirmed, `replay/save_reader.py:318-338`) reads only
  `'<Ii'` - (effect, amount) - from each 0x14-byte saved record;
  flags/packed at +8/+12 are discarded. `_template_rows`
  (`replay/hero_card.py:314-335`) keeps only (effect, amount) for
  subtype-1 template rows, and `effect_totals`/`effective_stats` re-enter
  worn rows as flat flags 0x40 with packed 0. So the level-range gate is
  structurally unrepresentable on worn records in the port: not missing
  from a formula, missing from the data model. The named fix leg:
  retain flags/packed, split template vs saved rows, route worn records
  through `row_applicable`, pin with test_hero_card + a save-corpus case.

What is NOT achieved: the sheet stat summation site is still
unidentified (2924); no per-record required-level source is bound (the
brackets - worn 6 from [5,10], worn 76 from 19, backpack 297/381 from
20 - are still reproduced by no named field); the saved worn records'
actual flags/packed values were never dumped, so whether the native
gate fires on them, and whether the 4-bit nibble encoding (max 15 per
nibble) can even express the 19/20 thresholds, is UNKNOWN - this is the
successor's first discriminating leg, not a presupposed fix. The L4
port divergence stands shown and unbound (C634: base = native
(8, 8, 20, 13, 9, 7, 11), `effective_stats` applies worn rows
(8, 10, 22, 14, 11, 9, 11)); `replay/hero_card.py` still carries both
`word + level // 4` sites (reviewer-confirmed at lines 185 and 262) -
port unchanged. Fragmentation note: r2's four starts first lost the
planned summation filter (2924, unclassified census log), then spent
2925-2927 correcting the predicate reading and consolidating the model
defect - each start named the next hop honestly and the correction
chain is real progress (2922 superseded, template source refuted, model
drop located), but the interval again ended one leg before
implementation. The successor therefore starts at the named consumer
fix with its encoding check first, instead of re-tracing the resolver
or predicate chains. No optimization is claimed or needed: the
demonstrated bottleneck across C638-C640 is repeated chain-tracing
starts that end before the consumer implementation; C641 removes the
tracing legs entirely (offline saved-field dump, then the implicated
site only).

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. verify_transition
requirements in `tools/re_workflow.py:225-271`), STATE header through
Iteration 2927 and its sole NEXT (2924-2927 entries), LOOP, GLOBAL_PLAN,
the r2 TASK_PLAN (whole incl. close rule), REPORTS 2918-2927,
USER_ACTIONS, `reviews/workflow-status.json` (RE-C640 r2, review
pending, N=4 spent), the C640 r1 review as predecessor, the
C639-to-RE-C640 transition receipt and C639 closure as format
precedent, and all four r2 evidence records. Reviewer spot checks:
`replay/modifier_eval.py:30-50` and `replay/hero_effective.py:71,89-110`
(both FUN_1400dec0 nibble decodes; 4-bit fields);
`replay/save_reader.py:318-338` (`'<Ii'` read discarding flags/packed);
`replay/item_stats.py:43-61` (template fourth word asserted 0);
`replay/hero_card.py` lines 185/262 (`word + level // 4`), 314-335
(`_template_rows` subtype-1 (effect, amount) only), 341-385
(`effect_totals` re-entering worn rows as flags 0x40). Limits: the
reviewer did not re-run Ghidra, the 2926 template scan or any save
dump (retained code/evidence re-read; the scan is accepted for its
9-uid scope); no tests, game or builds run by the reviewer; the parent
runs checks after the owners finish.

## Labels

- Native/captured: ref 76's row present at L4 with count 20 (2907,
  carried from C638 r2); native sheet points L1/L4/L10/L15/L18/L19/L20
  and the flip brackets (76 from 19, 297/381 from 20, worn 6 from
  [5,10]) stand for their recorded scopes (C619/C634).
- Static: FUN_1400dec0 is the level-range gate (flags 0x08, packed
  min/max level+sublevel nibbles) - 2922's time-window reading is
  superseded (2925, resting on the port's two decodes). Template flags
  for the 9 gated accessories carry no level range and no 0x08 bit
  (2926, scanned scope). The sheet stat summation site and the
  per-record required-level source are UNKNOWN; whether saved worn
  records carry 0x08/packed values that reproduce the 19/20 brackets
  is UNKNOWN (4-bit nibbles cap at 15 - encoding tension named, not
  resolved). The withdrawn 30->20 premise supports no claim.
- Port (calculated): unchanged; the L4 divergence stands shown and
  unbound. The worn-model field drop (2927) is a PORT_ONLY structural
  defect, reviewer-confirmed in code. No parity anywhere in r2.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C640 in both revisions: no calculator/combat scope, no combat consumer
and no Training behaviour is in this cycle, and nothing here should be
read as G4 progress or regression. The named fix leg touches the hero
card / saved-view consumers only if the saved-field dump binds it; the
parked neighbours stand as recorded (0x20 status-record branch C630 -
the source-record 0x20 skip inside FUN_14050dd0 and the `| 0x400` flag
OR in FUN_140549a0 are different sites and do not reopen it; Training
cross-record stage C629; tick tail C631; trigger_11 C628; capacity
branch C627, not mixed into this divergence; product-level clock-gated
template rows C633).

RE-C641/G3 (prepared in this dispatch; cycle baseline 2927, review
baseline 2927, N=6 workflow default, first start 2928, review due
after 2933 or earlier on acceptance/boundary): (1) dump the full saved
0x14 record fields (effect, amount, flags, packed, fifth word) for the
worn/backpack rows of refs 6, 76, 297, 381 from the retained level
saves and hand-compute `row_applicable` predictions at L1/L4/L10/L15/
L18/L19/L20 against the brackets - this distinguishes "saved packed
encodes the thresholds" from "level-range-on-saved-rows refuted for
these refs (0x08 absent or nibble cap)", with the requirement words
props[11..17] as the in-plan pivot only in the refuted branch; (2)
implement only the implicated site - retain flags/packed in
`_load_hero_group_mods`, split template vs saved rows (template rows
keep the subtype-1 filter, packed 0), route saved worn records through
`row_applicable` in the hero_card consumers, updating every caller of
the changed tuple shape - pinned by failing-then-passing test_hero_card
acceptance at L4 (8, 8, 20, 13, 9, 7, 11), L19/L20 inclusion where the
rule speaks, base slot1 unchanged, plus a save-corpus case; (3) one
bounded native discriminator only if the offline dump leaves a named
material rival (e.g. runtime-transformed packed values), under standing
authorization derived afresh at begin. No re-tracing of the
2918-2927 resolver/predicate/model chains, no new rival families beyond
the named pivot, no formula fits.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block C641, which runs offline first under standing authorization.
