# Review RE-C642 r2 - starts 2943-2945 executed (all partial): census found exactly one eligible-alone candidate (207, props[11] = 1, luck +1) but it is worn in no save and cannot be placed by the supported route, so four L15/L6 discriminator variants were crafted, hash-verified and pre-registered instead; no native readout exists, the owner-session gate still blocks every load, and no port change landed - close RE-C642 PARTIAL at nine counted starts (one ceiling start surrendered under the r2 close rule) and succeed with RE-C643/G3 (N=6): execute the four pre-registered loads in the owner session, bind H_a/H_b or a third rule, fix only the implicated site on a bound rule

**Verdict: ACCEPT 2943-2945 as executed and recorded within their stated
scopes, with qualifications (2943 is a template census, not a readout;
2944's substitution of the r2 plan's named 207 branch is accepted as a
justified deviation, see below; 2945's evidence points at
`runs/re-2945-readback.json` while the variant saves live in
`runs/re-2944/` - reviewer verified all four sha256 values against the
files themselves). Decide close_partial: RE-C642 closes PARTIAL at
revision 2 with nine counted starts (2937-2942 r1 + 2943-2945 r2, all
partial; one ceiling start surrendered). This is the r2 plan's own
close rule firing early at its boundary, not a rename to escape N:
the r2 review was pre-registered as closing the cycle in every outcome
at the hard maximum, the offline legs are now exhausted (census done,
both discriminator variant sets crafted and pre-registered, no further
offline start can change the verdict), and only one ceiling start
remains inside C642 - insufficient for a coherent leg of four separate
native loads plus the conditional fix and consumer acceptance. Closing
now with one start surrendered and a successor sized N=6 is the honest
accounting; extending N=1 would force four loads into a single start
or guarantee a half-read probe at the hard maximum. Precedent: C641
closed PARTIAL at nine starts with one surrendered and its successor
ran the prepared probe. No rule is bound, no port change landed
(`hero_card.py` `word + level // 4` unchanged at both sites,
reviewer-confirmed). G3 stays PARTIAL; G4 stays PARTIAL untouched
(no calculator/combat scope). One closed-cycle reporter is required.**

## What is actually achieved (2943-2945)

- Iteration 2943 (partial, census): over all 1199 item templates in
  items.pak (46 accessories with template rows), exactly one accessory
  has props[11] <= 4 AND a displayed-stat row: uid 207 (props[11] = 1,
  row (effect 11, amount 1); effect 11 is luck, cf. ref 76's luck +2
  from its (11, 2) row). The census population and predicate are named
  in the evidence. Census only; no native readout.
  `evidence/rl5-c642-census-207-20261221.json`.
- Iteration 2944 (partial, L15 discriminator variants): no save among
  1993 scanned contains worn 207, so 207 cannot be placed by the
  supported `move_item` route and the r2 plan's named branch
  ("craft exactly that one alone-variant") is NOT buildable as
  written. The substituted route is accepted: two variants crafted
  from the L4 crafted save at xp 10500 = level 15 -
  v6-6-76-L15 (sha256 d7e84792…, worn [6, 76], port
  (8,10,20,14,9,9,11)) and v7-6-L15 (c62d988b…, worn [6], port
  (8,10,20,14,9,7,11)) - with predictions pre-registered before any
  load: H_a (props[11] minimum level) predicts v6 native
  (8,10,20,14,9,7,11) and v7 the same tuple; H_b (container refusal)
  predicts v6 = base (8,8,20,13,9,7,11) if 76 poisons the set, v7
  unchanged as control; v6 base with v7 also base would name a third
  rule (6 itself excluded at L15). Reviewer verified both sha256
  values against `runs/re-2944/*.sav` directly. No native readout.
  `evidence/rl5-c642-l15-discriminator-variants-20261221.json`.
- Iteration 2945 (partial, boundary variants): two more
  pre-registered variants complete the table - v8-76-L15 (level 15,
  worn [76], port (8,8,20,13,9,9,11); H_a predicts native base since
  19 > 15, luck 9 would refute H_a at L15) and v10-6-L6 (level 6,
  worn [6], port (8,10,20,14,9,7,11); H_a predicts base since 7 > 6).
  With v7-6-L15 these pin item 6's H_a threshold at level 7.
  Reviewer verified sha256 1741f599… (v8) and 55bb5e37… (v10) against
  `runs/re-2944/v8-76-L15.sav` / `v10-6-L6.sav` and
  `runs/re-2945-readback.json`. All four loads still need the owner
  session (owner.json 01a28f84… vs executing 01a29631…). No native
  readout; variants only.
  `evidence/rl5-c642-boundary-variants-20261221.json`.

What is NOT achieved: still no native readout of any prepared variant
- the four L15/L6 loads (and the 2936 L4 loads) have never run, blocked
solely by the owner-session mismatch (reviewer-confirmed:
`runs/opencode-control/owner.json` session 01a28f84…, STOP absent, gate
never bypassed, no start consumed by the check itself per the r2
pre-begin rule). Per-item (H_a) vs container-level (H_b) exclusion
remains exactly as open as at 2942, now with a buildable four-variant
discriminator ready to run. No rule reproduces every retained bracket,
and no port change landed. The r2 interval's fragmentation is recorded
candidly: the census start (2943) was the plan's named branch and
produced a real narrowing (and its substitution in 2944), 2944/2945
are preparation for a probe that still cannot run from this session -
necessary preparation, but preparation nonetheless; the successor
forbids further prep-only starts.

## Labels

- Native/captured: unchanged from r1 - native L4 sheet = base
  (8, 8, 20, 13, 9, 7, 11) on the crafted full worn set (2801 retained
  read); flip brackets stand (worn 6 from [5, 10], worn 76 from 19,
  backpack 297/381 from 20 on their own path). No new native readout
  in r2.
- Static/calculated: census over 1199 templates finds exactly one
  props[11] <= 4 accessory with an observable row (207; 2943); 207 is
  worn in none of 1993 scanned saves and is not placeable by the
  supported route (2944); four variants crafted and hash-verified with
  pre-registered H_a/H_b readouts (2944-2945, reviewer-confirmed
  sha256). UNKNOWN: the exclusion mechanism - H_a and H_b both still
  fit every retained point; the four loads separate them.
- Port (calculated): unchanged; the L4 divergence stands measured and
  unbound (port adds con +2 / dex +1 / index-5 +2 where the native
  applies nothing; `hero_card.py` both `word + level // 4` sites
  reviewer-confirmed). No parity claimed anywhere in r2.

## G4 and the successor direction

G4 (travel, combat, quests, ending) remains PARTIAL and untouched by
C642 r2: no calculator/combat scope, nothing here is G4 progress or
regression. Parked neighbours stand (0x20 branch C630; Training
cross-record stage C629; tick tail C631; trigger_11 C628; capacity
branch C627, not mixed in; product-level clock-gated template rows
C633; relocation trigger-time boundary C617).

RE-C643/G3 (prepared in this dispatch; baseline/review baseline 2945,
N=6 workflow default, first start 2946): (0) pre-begin owner-session
check at every start - mismatch consumes no start, launches nothing,
gate never bypassed; (1) in the owner session, execute the four
pre-registered loads in the order v7-6-L15 (control) + v6-6-76-L15
(discriminator) first, then v8-76-L15 and v10-6-L6 (threshold pins),
full seven-stat tuple per variant, decided ONLY by the 2944/2945
pre-registered tables (hashes re-verified inside the first load's
start against `runs/re-2944/variants-readback.json` and
`runs/re-2945-readback.json`, not as a separate prep start); the 2936
L4 v2/v3 loads only if the L15 set binds nothing the fix needs; (2)
only on a rule reproducing every retained bracket it speaks to (L4
full set = base, the variant tuples as read, worn 76 from 19, worn 6
threshold as pinned by v7/v10, backpack 297/381 from 20 on their own
path, L20 all applied), fix the implicated site with consumer
acceptance (L4 base tuple, L19 tuple where the rule speaks, L20
inclusion control, base slot1 unchanged, save-corpus case). No
207-crafting by invented records, no new rival families beyond
H_a/H_b/third-rule-as-pre-registered, no formula fits, no prep-only
starts. Runtime scope derives afresh from AGENTS.md and the live
STATE mode at begin; no inherited launch cap. Early review on
acceptance or on the proven boundary (four loads exhausted without a
bind); in any case at N=6.

## User assistance

The four native loads must execute in the owner session recorded in
`runs/opencode-control/owner.json` (01a28f84…). If the executing
session is that session, no operator action is required. If it is not,
ownership transfer to the executing session is a genuine user-only
prerequisite for the successor's native leg - recorded in USER_ACTIONS,
and no RE start is consumed while it is unresolved (pre-begin check).
Optional user actions do not block the closure itself, and
`UA-C023-ATTACH` remains deferred and optional.

## Independent check performed

AGENTS.md and the cycle workflow (whole, incl. "Scope of the next
experiment" and the strategic-transition/verify-transition
requirements in `tools/re_workflow.py`), STATE header through
Iteration 2945 and its sole NEXT (2943-2945 entries), LOOP,
GLOBAL_PLAN, the C642 r2 TASK_PLAN (whole incl. close rule), REPORTS
2937-2945 (archived verbatim to
`reviews/archive/RE-C642/iteration-reports.md`, sha256 11b116b1…,
byte-identical to the pre-reset active file; final r2 plan archived to
`reviews/archive/RE-C642/task-plan-r2.md`, sha256 8665b082…),
USER_ACTIONS, `reviews/workflow-status.json` (RE-C642 r2, review
pending, starts 2943-2945 of N=4), `runs/opencode-control/owner.json`
(owner session 01a28f84…, STOP absent, reviewer-confirmed), the C642
r1 review and the C641 closure/receipt as format precedent, evidence
2943/2944/2945 in full, `runs/re-2945-readback.json`, and sha256 of
all four variant saves in `runs/re-2944/` (d7e84792…, c62d988b…,
1741f599…, 55bb5e37… - all match the evidence/readback records).
Reviewer spot checks: `replay/hero_card.py` both `word + level // 4`
sites unchanged; `python tools/re_workflow.py status` returns
review_pending for RE-C642 r2. Limits: the reviewer did not re-run
the census, variant crafting, any save computation, tests, game or
builds; the parent runs checks after the owners finish.
