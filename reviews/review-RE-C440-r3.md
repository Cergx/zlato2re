# RE-C440 r3 early review — CLOSED PARTIAL at4/10; select the Kotar-paper producer

**Decision: `close_partial` → RE-C441 r1/G3/N3.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline2540; r3 review baseline2542; final interval
2543–2544,2/3; cycle4/10. Canonical starts/reports2541–2544 all remain
`partial`; no failed, interrupted or unfinished ID exists. Six unused ceiling
starts do not transfer. This is an early close after a material route gap and a
static contract contradiction, not a budget reset or a renamed C440 revision.

## Actual behavior retained

Iteration2543 added a tightly scoped calculated P382 opening at `l1_3 (207,44)`
from `LastPhrase=0`, `LastAnswer=0`, `L1_Svetlograd_n1_GetWeapon=0`, with
`INTELLIGENCE` supplied by the configured `slot1.sav` Hero sheet. The save
identity is `a52e2e801870c332ad8eb397e4138a15345a644d9e168846db0c4de2bc4a528c`.
This is PORT_ONLY calculated context, not native fresh-save parity.

Two distinct ordinary children, PIDs12460/18024 with parent23736, returned0.
The accepted path played displayed choices through P382 page2033 →2037 →274;
the wrong choice2034 closed at page2033 without entering2037. Raw stdout/stderr
bytes and the three current source hashes are retained. The recorded focused
regression remains 88 tests OK106.367s after the last product edit; this review
did not rerun it.

The accepted behavior stops at page274: the text says the Hero must obtain a
paper from the High Priest Kotar. No paper was acquired, no `QST_1_0_1` transfer
ran, P618 was not opened, and no bow713/arrows919 grant, close/re-entry or onward
movement occurred. `walker:null` throughout; all owner/request/ledger populations
shown in the retained states are empty. Native admission, captured/admitted
parity and native owner persistence remain unclaimed.

## Artifact audit and correction

`consumer_acceptance.py` reports8/8 true only for this reached boundary. Its
`no_grant_reached` assertion is an expected negative, not weapon-acquisition
acceptance. `distinct_children` does not compare the route PID with the parent;
`source_backed_hero_sheet` checks the save identity string, not the finite
identity-bound `INTELLIGENCE` value actually consumed. The wrong control checks
only that page2037 is absent, not complete state equality. The artifact has no
transfer/refusal/retry, P618, repeat, movement, checkpoint or resource-hash
predicate. These limits do not invalidate the narrow page/close observation.

**The retained “conserved transfer support” wording is narrowed to unaccepted
code.** Evidence940 defines `0x05000001` as
`(source,destination,reference,amount)`, and P382 nodes163/198 pass
`(Hero,L1.P618_Svet_1Zav,QST_1_0_1,1)`. Current `replay/cs_dialogue.py:624-644`
instead assigns argument0 to `destination` and argument1 to `source`, reversing
that contract. If reached, `_owners_after_item_commands` would treat P618 as the
source and refuse its empty ledger. The bare item-move arm at lines534-566 also
omits the source. The test at `test_cscript_dialogue_subset.py:1442-1487` covers
the bare-move ledger, not this P382 call-result direction. No ordinary consumer
reached the branch, so this is a static defect, not an observed runtime failure.

## First missing predicate and operational decision

The first missing predicate is the exact P382 prerequisite branch input: an
ordinary source-backed Kotar-paper producer/owner state that satisfies the
packaged guard and permits the authored handoff. Page274 is the prerequisite
notice, not proof that the paper exists. The reversed transfer mapping is the
next independent defect after that guard.

C440 consumed four partial starts without reaching transfer or grant. Continuing
the same weapon-acquisition outcome under a new cycle name would only rename the
missing edge. Close it honestly and select a distinct, bounded producer outcome.
Optimization is UNMEASURED; no user-only action is required.

## Distinct successor — RE-C441 r1/G3/N3

Produce and consume one real Kotar-paper item through the ordinary calculated
Kotar dialogue and existing Hero owner. This is a standalone owned-item producer
outcome, not permission to resume C440's P382→P618 transfer or bow/arrow tail.
Baseline/review baseline2544; next2545; review by2547; N3:

1. **2545 — bind the exact prerequisite and producer.** Decode the P382 guard
   reached by reply2038 and the exact packaged Kotar graph/placement that can
   produce its named paper. Reuse evidence939/945/946 and the existing parser.
   Record the item reference, initial context, displayed reply path and all
   graph-proven effects. If no ordinary packaged producer exists, request early
   review and close the negative result; never seed the item or invent a grant.
2. **2546 — implement only the authored paper grant.** Reuse
   `cs_dialogue`, `placed_session._owners_after_item_commands`, the live Hero
   owner and existing item-move validation. Validate the exact person/item/
   amount before atomic publication; wrong choice, absent source and repeat/
   re-entry must preserve or change only source-predicted state. No new owner
   model, save schema, generalized VM, manual reward or diagnostic page state.
3. **2547 — ordinary consumer acceptance.** One distinct OS child plays the
   supported Kotar context through displayed choices, prints the exact paper
   owner row/reference/amount, closes/reopens without duplication and continues
   an ordinary supported action. Retain PID/argv/return, raw streams, exact
   state joins and source/resource hashes. Run only affected evaluator/session/
   owner/dialogue tests plus that child.

No P382 handoff, P618 grant, equip/unequip, commerce, combat, new save schema,
native/captured/physical parity or optimization claim. Existing native evidence
may be reused; any additional native acquisition must use the supported
foreground-gated route under the standing envelope and is not a user-launch
prerequisite. C440's reversed transfer mapping, P618 local query, full grant,
C439 graphical proof, C426/P333, P251 child55/Diary and native absent-root
allocation remain parked. G3 and `project_complete:false` remain PARTIAL.

## Archives and default handoff

Verbatim final r3 plan and pre-reset reports are archived as
`reviews/archive/RE-C440/task-plan-r3.md` and
`reviews/archive/RE-C440/iteration-reports-r3.md`. `closure.json` records
`cycle_closed:true`, outcome`partial`, range2541–2544 and count4/10. Reporter
inputs are `reviews/archive/RE-C440/reporter-inputs.json`; recovery preimage is
`reviews/transitions/RE-C440-to-RE-C441.pre-transition.json`. The ready close
receipt is `reviews/transitions/RE-C440-to-RE-C441.json`, written last after the
new C441 report header is reset.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the pending review, runs `verify-transition`, aligns
factual STATE/NEXT without rewriting owner edits, then `activate`. Dispatch and
acknowledge one RE-C440 reporter before begin2545. No activation, reporter,
RE begin, STATE/status/RESULTS_RU/product/test/evidence edit, game/debugger/
input/capture, build/lint/test or git staging/commit is performed by this review.

Recommended sole Current NEXT: **RE-C441 r1/G3/N3 (baseline/review baseline2544;
next2545, review by2547): bind and implement one ordinary source-backed
Kotar-paper producer in the existing Hero owner, then verify one real terminal
grant/close/re-entry without duplication. PORT_ONLY. RE-C440 CLOSED PARTIAL at
4/10; activation/reporter gate before2545.**

Unresolved blocker: no user-only action. The exact paper item/producer is not
yet bound; absence must be recorded rather than bypassed.
