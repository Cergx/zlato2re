# Review RE-C641 r2 - nine starts executed (2928-2936, all partial): both ported gates refuted at the L4 divergence point, the native applies zero worn rows at L4, props[10]/props[14] bound and the props[11] level word refuted, and a 3-variant native discriminator pre-registered but not run - close PARTIAL, successor RE-C642/G3 runs the probe and fixes only on a bound rule, no port change

**Verdict: ACCEPT 2928-2936 as executed and recorded within their stated
scopes, with qualifications (2932's native sheet values are quoted from
the retained 2801 read, not re-read in that start; 2933 covers 10
templates; 2934/2935 are bounded negatives on header comparability;
2936 is offline preparation only, explicitly not run). Decide
close_partial: RE-C641 closes PARTIAL at revision 2 (9 unique counted
starts 2928-2931 r1 + 2932-2936 r2, all partial; one ceiling start
surrendered - the r2 plan pre-registered this review as the close in
every outcome and its PARTIAL branch fires: both ported gates were
hand-evaluated at the divergence points and refuted, no rule was bound,
and no port change landed). The one discriminator the r2 plan allowed
was prepared and pre-registered (2936) but not run, so the remaining
route - per-item exclusion vs container-level refusal at L4 - is a
named native observation, prepared and ready, not an exhausted branch.
Closing honestly and succeeding with RE-C642/G3 (prepared in this
dispatch; baseline/review baseline 2936, N=6, first start 2937) keeps
that probe as the successor's first leg instead of spending the last
ceiling start on preparation. No extension of RE-C641. G3 stays
PARTIAL; G4 stays PARTIAL untouched (no calculator/combat scope). No
user action required.**

## What is actually achieved (2928-2936)

- Iteration 2928 (partial, r1 saved-field dump): from
  `rl5-viewer-slot1.sav` and `ilon-turn-slot1.sav`, all 15 worn
  accessory rows (refs 233, 6, 236, 76) have packed = 0 and no flags
  bit 0x08, so `row_applicable` gives identical verdicts at levels
  1/4/10/15/18/19/20; the only refusals are ref 76's flags-0x44 rows,
  refused at every level by condition bit 0x04. The level-range gate
  never fires on these dumped worn rows.
  `evidence/rl5-c641-saved-worn-rows-dump-20261221.json`.
- Iteration 2929 (partial, r1 con-gate term): on the same L20 fixtures
  (displayed con 15) clothing refs 297 (word 7) and 381 (word 8) pass
  `word + level // 4` at every level 1..20 with margins 8/7 against a
  maximum term of 5; where the term could matter it raises the
  requirement - opposite to the L4 divergence. The r1 review added
  the retained L4 point (displayed con 10, 7+1 / 8+1 <= 10 yet both
  excluded natively), so the con term cannot explain L4 either.
  `evidence/rl5-c641-con-gate-level-term-20261221.json`.
- Iteration 2930 (partial, r1 group gate): the group gate carries no
  level term (reviewer re-confirmed in `hero_card.py`
  `_group_requirement` / `_group_gated_worn_mods`); at L20 the margins
  are 297: 13<=15 (2) and 381: 12<=15 (3). Any level dependence
  through this gate would have to enter via displayed stats.
  `evidence/rl5-c641-group-gate-margins-20261221.json`.
- Iteration 2931 (partial, r1 template exposure): `load_item_stats(76)`
  exposes no level-bracket field (con_requirement_word 3). Scope is
  one template's exposed keys, as the r1 review qualified.
  `evidence/rl5-c641-no-template-bracket-20261221.json`.
- Iteration 2932 (partial, r2 L4 measurement - the interval's central
  result): on `runs/re-2801-crafted-level4.sav` the native L4 sheet
  (8, 8, 20, 13, 9, 7, 11) equals the raw BT_HERO stats - the native
  applies ZERO worn rows at L4 - while the port's `effective_stats`
  gives (8, 10, 20, 14, 9, 9, 11): con +2, int +1, luck +2. All three
  ported gates PASS at L4 (no clothing worn; group 702 need 13 dex vs
  displayed 20; no saved row flips with level, packed=0, no 0x08), so
  the native exclusion is outside every gate the port models.
  Qualification: the native sheet values are quoted from the retained
  2801 read (reviewer-confirmed in the r1 review), not re-read in
  2932. `evidence/rl5-c641-l4-native-zero-worn-rows-20261221.json`.
- Iteration 2933 (partial, r2 template words): over 10 worn/known
  templates, props[10] is the con-requirement word (76: 3) and
  props[14] is the group-gate con need (297: 13, 381: 12, matching
  `_group_requirement`). The "props[11] = required level" hypothesis
  does NOT explain the L4 zero-application: 702 has props[11] = 1 yet
  its strength row is absent from the native L4 sheet. Reviewer note:
  props[11] coincides with the retained brackets for some worn refs
  (76: 19, 6: 7 within [5,10]) but not others (297: 10 vs the backpack
  bracket from 20; 381: 1 vs from 20; 702: 1 yet absent at L4), so it
  is refuted as the universal level word while remaining an
  unexplained coincidence for 76/6 - the successor's probe, not
  further word-fitting, separates these. Remaining shape after 2933:
  container-level refusal (one ineligible record drops the whole worn
  set) or another owner property.
  `evidence/rl5-c641-prop-words-20261221.json`.
- Iteration 2934 (partial, r2 header zebra, bounded negative): the
  L4-vs-L20 owner-header comparison is contaminated - the L20 fixture
  carries runtime heap-pointer values (word 1 and words 21-41 differ
  on every record) while the crafted L4 save is disk-origin integers;
  no level-correlated header field is established.
  `evidence/rl5-c641-header-zebra-contaminated-20261221.json`.
- Iteration 2935 (partial, r2 comparison-save absence, bounded
  negative): no clean disk-origin comparison save exists - the two
  native disk saves are level 1 with an empty worn set, the L20
  fixture is runtime-origin, and the crafted L4 header beyond the
  port-read fields is opaque (0x02020202-style repeated bytes). The
  owner-record layout stays unbound beyond off+8 kind, off+0xa8
  reference and the extras row block.
  `evidence/rl5-c641-no-clean-comparison-save-20261221.json`.
- Iteration 2936 (partial, r2 discriminator preparation): three
  variants crafted from the L4 save with `NativeSave.move_item` and
  verified by re-read (`runs/re-2936/`, sha256 in
  `runs/re-2936/variants-readback.json`, reviewer-recomputed:
  v1-only-702 ed1c61f5…, v2-only-76 036f3b25…, v3-702-76
  c6007dc7…): v1 worn [702], v2 worn [76], v3 worn [76, 702]. Port
  predictions: v1 = base (8,8,20,13,9,7,11); v2 = luck 9; v3 = v2.
  Decision table pre-registered before any native run: H2 container
  poisoning if native v2 shows luck 9 but v3 shows base 7; H1
  per-item if v3 shows luck 9; if v2 shows base, 76 alone is
  ineligible at L4 and a variant with an item eligible alone is the
  named next discriminator. The variants were NOT run natively.
  `evidence/rl5-c641-preregistered-l4-discriminator-20261221.json`.

What is NOT achieved: no rule is bound that reproduces the retained
brackets (worn 6 from [5,10], worn 76 from 19, backpack 297/381 from
20) over the same produced rows; the per-item-vs-container question
the whole interval converged on is prepared but unanswered; and no
port change landed (`hero_card.py:185,262` still carry
`word + level // 4`; reviewer-confirmed). Fragmentation note: r2
executed exactly the computation r1 had substituted (2932 at the
crafted L4 point) and then followed the elimination honestly -
template word refuted (2933), header route closed as contaminated
(2934-2935), discriminator prepared with a fixed decision table
(2936) - but the interval ended one leg before the named native
observation, the same bottleneck the C641 r1 review recorded.
2936's preparation is therefore carried into the successor as a
ready probe, not re-prepared. No optimization is claimed or needed.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. verify-transition
requirements in `tools/re_workflow.py:225-270`), STATE header through
Iteration 2936 and its sole NEXT (2928-2936 entries read in full),
LOOP, GLOBAL_PLAN, the r2 TASK_PLAN (whole incl. close rule), REPORTS
2928-2936 (archived verbatim to
`reviews/archive/RE-C641/iteration-reports.md`, sha256 d061ded3…,
byte-identical to the pre-reset active file; final r2 plan archived
to `reviews/archive/RE-C641/task-plan-r2.md`, sha256 70fb3ff5…),
USER_ACTIONS, `reviews/workflow-status.json` (RE-C641, review
pending), the C641 r1 review as predecessor, the C640-to-C641
transition receipt and C640 closure as format precedent, the 2932 /
2933 / 2936 evidence records in full, and the `runs/re-2936/`
readback (variant sha256 values recomputed by the reviewer and
matching). Reviewer spot checks: `replay/hero_card.py` con gate
(`word + level // 4` at the sheet-effect and relocation sites),
`_group_requirement` / `_group_gated_worn_mods` (no level term), and
`effect_source_mods`. Limits: the reviewer did not re-run the dumps,
gates or any save computation, did not re-read the retained 2801
sheet image, and ran no tests, game or builds; the parent runs
checks after the owners finish.

## Labels

- Native/captured: native L4 sheet = raw base stats on the crafted
  L4 save, i.e. zero worn rows applied natively at L4 (2801 retained
  read, carried by 2932); ref 76's row present at L4 with the sheet
  excluding it (2907, carried); flip brackets worn 6 from [5,10],
  worn 76 from 19, backpack 297/381 from 20 stand for their recorded
  scopes (C619/C634/2801).
- Static/calculated: on the dumped L20 fixture saves the level-range
  gate never fires on worn rows (packed 0, no 0x08; 2928). The
  con-gate level term is inert at L20 and cannot explain the L4
  exclusion (2929 + the retained 2801 point). The group gate has no
  level term (2930, code-confirmed). props[10] = con word and
  props[14] = group con need over the 10 dumped templates (2933);
  props[11] as required level is refuted as a universal word (702,
  297, 381 counterexamples) though it coincides for 76/6. The
  owner-header zebra is contaminated / no clean disk-origin
  comparison save exists (2934/2935, bounded scopes). UNKNOWN: the
  native exclusion mechanism at L4 (per-item vs container-level vs
  another owner property) - the prepared 3-variant probe decides
  the first split. The withdrawn 30->20 premise supports no claim.
- Port (calculated): unchanged; the L4 divergence stands measured
  and unbound (port con+2/int+1/luck+2 where the native applies
  nothing). No parity claimed anywhere in r2. The reader's
  flags/packed drop (2927) remains a recorded structural defect,
  but 2928/2932 show the relevant rows carry no level-range values
  for it to lose, so retaining the fields is not presupposed to be
  the fix.

## G4 and the successor lead

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C641 r2: no calculator/combat scope, no combat consumer and no
Training behaviour is in this cycle, and nothing here should be read
as G4 progress or regression. The parked neighbours stand as recorded
(0x20 status-record branch C630; Training cross-record stage C629;
tick tail C631; trigger_11 C628; capacity branch C627, not mixed into
this divergence; product-level clock-gated template rows C633).

RE-C642/G3 (prepared in this dispatch; baseline/review baseline 2936,
N=6, first start 2937, review due after 2942 or earlier on
acceptance/boundary): (1) run the pre-registered 3-variant native
discriminator (runs/re-2936/ v1/v2/v3, hashes verified) under the
fixed decision table - one native load per variant through the proven
recipe, sheet readout per variant; (2) only on the table's named
branch (v2 base = 76 alone ineligible), craft the one additional
variant with an item eligible alone at L4 to test container poisoning
directly; (3) implement only the implicated site on the bound rule
(per-item gate or container refusal, whichever the probe binds) with
consumer acceptance at L4/L19/L20 and base slot1 unchanged. No
re-preparation of the 2936 variants, no re-tracing of the
2918-2936 chains, no new rival families beyond the named branches,
no formula fits. Runtime scope derives afresh from AGENTS.md and the
live STATE mode at begin; no inherited launch cap.

## User assistance

None required. `UA-C023-ATTACH` remains deferred and optional; it does
not block the successor, whose native probe is authorized under the
standing disposable-runtime rules.
