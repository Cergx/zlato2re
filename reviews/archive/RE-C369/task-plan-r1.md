<!-- re-plan {"cycle_id":"RE-C369","revision":1,"status":"active","type":"Persist the earned request-bearing Commander close in the walking terminal","global_milestone":"G5","baseline_iteration":2284,"review_baseline":2284,"N":3,"latest_review":"reviews/review-RE-C368.md"} -->
# RE-C369 r1 — Save and resume the Commander close after the palace return

## Outcome and accounting

Make the ordinary `--walk` player able to save at the reached position
after earning P251 progress, walking the cave and road exits and closing
Commander reply 7651, then resume and play from it with the two P251 requests, paid
ownership and Commander phase intact. Schema22 admits only Colonel/P551
and no requests; schema23 carries the pair at the palace-origin cave,
not the capital. This is a new durable play state, not another C368
travel proof or a general checkpoint format.

Cycle/review baseline 2284; N3. First 2285; review by 2287, before 2288.
Default verifies the C368 close, aligns STATE, activates it, acknowledges
its reporter and passes live STOP/owner/workflow gates before
`python tools/re_workflow.py begin --iteration 2285`.

## Dependent route

1. Reuse `test_c368_continuous_live_exit_go_to_commander_cli` in
   `tests/test_palace_walk.py`: pinned paid2 → earned P251 request branch
   → three real `exit-go` legs → offered 7651. From that actual close,
   identify the reached ordinary Save guard and the live Commander
   identity, XY and carried state; record a fresh-path pre-change
   attempt. C342 paid1's 7644/7645 is the positive control for the
   next offer, not proof with P251 progress present.
2. Reuse the exact Commander geometry/identity and staged install from
   schema22, and schema23's ordered-request and provenance validators.
   Use the existing bounded versioned checkpoint mechanism to admit
   only the observed post-7651 state. Keep schema22/23 identities,
   accepted populations and document contracts unchanged. Wire the
   ordinary walking Save, held Load and argv resume together; validate
   resource provenance, paid owner/ledger, complete scalar map,
   ordered requests, Restart origin and clear XY before installation.
3. In the real walking line consumer, write the earned state to a
   fresh path, change walker XY using legal movement, refuse a document
   with the request pair reordered, and load the valid file on the
   same child. A distinct OS process must resume from those exact
   writer bytes. Both readers then open the live Commander and play
   the supported authored next reply. Combine dependent milestones
   when the prerequisites and consumer fit in one start.

## Observable acceptance

- Save from the closed 7651 boundary, not an injected snapshot or a
  prebuilt success file. The document binds exact `L10_1_e_L10_5`
  and reached XY, `L06=41`, Colonel1, P5511, Hero `532×1 + 812×995`,
  sole P543 `MON_1_0_1=5`, and ordered StageEnable(`never`,`never_8`)
  then StageComplete(`never`,`never_7`). The named output and actual
  bytes agree; paid2 input bytes remain unchanged.
- Refuse a schema-shaped reordered pair through ordinary Load after
  moving to a different XY. The same child retains geometry, closed
  page, progress, paid state and adopted path; no success publication.
  Then valid Load restores the saved XY and exact boundary. Distinct
  ordinary `--walk --resume-checkpoint` restores the same snapshot
  before opening the Commander. No file rewrite on load or refusal.
- Each restored continuation opens the actual next offer and consumes
  the corresponding reply (expected 7644/7645, Colonel1→2; bind it in
  this state). Compare installed state before and after the reply:
  only the authored change, no second debit, grant or extra request.
  Run focused new and directly affected schema22/23 reader/writer checks.

## Boundaries and review

Background ordinary terminal, calculated PORT_ONLY. No graphical,
native/captured, generic save, quest/Diary installation, commerce,
Vega or optimization claim. No need to persist transient page history.
Use fresh project-local outputs; do not overwrite pinned fixtures.
No new user prerequisite; live STOP, ownership and protected-root
rules remain. If the exact earned state or authored continuation
cannot be bound after an in-plan pivot, record the first missing join
and review without weakening old profiles or staging a success.
Review at N or earlier under normal workflow rules.

Latest review: `reviews/review-RE-C368.md`.
