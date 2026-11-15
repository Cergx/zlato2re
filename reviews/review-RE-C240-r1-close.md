# RE-C240 r1 close review — decision: close_completed; successor RE-C241

## Verdict

Close RE-C240 COMPLETED at 2/10 starts (2010–2011, final r1/G1).
Review at N (r1 interval 2/2) on achieved outcome: all three
acceptance criteria are met. 2010 sent ESC on the Kotar opening
page (PID9288): no menu on three screenshots, Save/slot/OK clicks
reached no menu, no candidate save. 2011 drove branch + farewell
close (PID11380), then ESC opened the native six-button menu in
gameplay — scan injection proven, dialogue ESC suppression
isolated. Verdict BASELINE_EQUAL / method closed: the game menu
cannot be entered from a dialogue page, so no menu save can
capture an in-dialogue state. Eight ceiling starts unused.
Successor RE-C241 r1/G5/N3: minimal day0 header relaxation with
a named live consumer, PORT_ONLY.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2010 | r1 | partial | Native PID9288: opening ESC no menu; Save/slot/OK clicks no menu; no candidate; aborted after OK |
| 2011 | r1 | completed | Native PID11380: branch gen2 + close gen3, gameplay ESC opens menu; method closed; ledger |

Cycle 2/10; r1 interval 2/2; eight ceiling starts unused.
Canonical reports preserved verbatim in
`reviews/archive/RE-C240/iteration-reports.md`.

## Actual behavior and limits

Real: ESC scan injection opens the native menu in gameplay
(`gameplay_menu.png`: Сохранить/Загрузить/Настройки/Меню/Выход/Назад)
but yields no menu on the opening dialogue page (`opening_menu/
opening_save/opening_slot0.png` all show Kotar phrase16546 +
reply `Я слушаю`). 2010 Server 67436544, head0/keys[]/close0,
generation 0→1; 2011 branch gen2, close gen3. Both runs: operator-
away gate (idle 353–393s / 184–235s), ReadProcessMemory only,
disposable reset true, no owned process, HKCU restored, no
debugger/scan/heap reuse/panel chase. Baseline slot0
6c838fdb…d3438 (159522 bytes) re-verified. No valid native
pre-close save exists: C238 closed F5, C240 closes menu save;
the only remaining acquisition is the read-only memory join.

Corrections and limits: (1) No fresh candidate digest exists —
no menu means no candidate file; BASELINE_EQUAL rests on
no-menu-entry plus the gameplay control, not a byte comparison.
No native state is claimed, so the C239 equality control holds
vacuously. (2) Two owned runs, not the planned one: 2011 was
the necessary positive control; bounded with verified cleanup.
(3) Opening page only; the post-reply probe never ran (2010
sampler threw before the reply branch); generalization to the
dialogue-modal case is inference. (4) 2011 PID is 11380 per
arrival.json, not null as evidence states. (5) 2011 ESC is
evidenced by screenshot plus script (`esc_control` is not
logged to clicks). (6) 2010 `attempt_menu_save` harness defect:
`original_grab` called with the process handle raises
`owned GX-Class window is unavailable` after OK; screenshots
and clicks were already captured, verdict unaffected. No
product, test, or canonical change in either start. PORT_ONLY;
optimization UNMEASURED.

Falsification ledger: (1) menu save writes in dialogue —
REFUTED (menu unreachable); (2) ESC injection broken —
REFUTED (gameplay control); (3) reward persistence edge —
OPEN, no pre-close comparator; (4) memory join — OPEN, only
remaining acquisition, needs a concrete hypothesis; (5) day0
parser relaxation — OPEN, fixtures pinned (successor).

## Acceptance — 3 of 3

1. Met with noted deviations: owned runs with provenance,
   capture and verified cleanup; no forbidden methods; the
   candidate is null with reason (no menu), baseline cited
   and re-verified.
2. Met: BASELINE_EQUAL / method-closed bound to the no-menu
   screenshots plus the gameplay positive control.
3. Met: closure recorded with no invented state; the ledger
   names every still-open join.

## Repeat note

No menu-save-in-dialogue rerun under any successor: the write
path is unreachable (no menu entry), not merely unwritten. The
opening-only scope does not justify re-probing; a post-reply
claim would need a new owned run only for a concrete
hypothesis — none exists.

## Successor

**RE-C241 r1/G5/N3**, baseline/review2011, cycle0/10,
next2012, review by2014/before2015: minimal day0 header
join takes both native post fixtures GREEN on the live
save-browser route with every C239 refusal preserved;
affected-scope plus existing save tests. PORT_ONLY; no
native acquisition; no new schema beyond the day0 join;
no validation weakening.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C240 CLOSED COMPLETED** at 2010–2011/2 starts
  (final r1); preserve both canonical reports and the
  corrections (no fresh candidate digest, two owned runs,
  opening page only, 2011 PID11380, harness defect;
  criteria3/3; no product; PORT_ONLY).
- NEXT: RE-C241 r1/G5/N3 day0 relaxation, baseline/review2011,
  next2012 only after verified activation and ONE acknowledged
  C240 reporter; minimal day0 join, both fixtures GREEN, C239
  discipline preserved; PORT_ONLY; UNMEASURED.

## Paths

- Review: `reviews/review-RE-C240-r1-close.md`
- Closure: `reviews/archive/RE-C240/closure.json`
- Reporter inputs: `reviews/archive/RE-C240/reporter-inputs.json`
- Verification: `reviews/archive/RE-C240/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C240/task-plan-r1.md`,
  `reviews/archive/RE-C240/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C240-r1-to-RE-C241.receipt.json`
