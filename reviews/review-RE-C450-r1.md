# RE-C450 r1 early review — PARTIAL; same-cycle r2/G5/N2 Save-profile repair and consumer completion

**Decision: `revise_approach`; RE-C450 remains open as r2/G5/N2.**
`acceptance_met:false`, `gameplay_target_met:true`, `cycle_closed:false`,
`project_complete:false`. Baseline remains2568; r2 review baseline is2569.
This is an early material-route-invalidation review, not a cycle close, rename,
activation, REPORTS reset or reporter event. No new save schema is authorized
or needed.

## Accounting and observed behavior

At review entry `python tools/re_workflow.py status` reported cycle1/10,
starts_since_review1, no unfinished or unreported ID, helper decision`execute`,
and next2570. The early review is required by the assignment's material route
invalidation, not by N exhaustion. Canonical start/report2569 remains`partial`;
no failed or interrupted ID exists. R2 budgets starts2570–2571, review by2571.

Parent PID10264 launched child PID8632 with matching argv/cwd and observed
return0. The child consumed exact C449 schema29 SHA-256
`c47637f72474d2c9fbaaeb54cf0342e3f86704b235f2f671622e97a1dc281c2c`, restored
page-free at2454,1186, rendered7644 `[7645,7646]`, invoked7646 once, rendered
8390 `[7634,7635]`, invoked7634 once, reached10433 and dismissed it. The
ordered action log and two empty raw streams are retained. Manifest SHA-256 is
`4ef114ca579f8c15bac25e2b10214aa7df7e044d6fcb443ad36c37a4221711e7`; child
artifact SHA-256 is
`2ae4570f51c2f90cfec54f2a73e7b31bbab92e983a0d6d486bea640d587b20f9`.

The snapshots establish the actual effect boundary:

| Boundary | page / last reply | Hero rows | Requests | P543 ledger |
| --- | --- | --- | --- | --- |
| restored / page7644 | null or7644 / null | 532×1,812×995 | 2 | MON5 |
| page8390 after7646 | 8390 / 7646 | 532×2,812×995 | 2 | MON5 |
| page10433 after7634 | 10433 / 7634 | 532×2,812×995 | 2 | MON5 |
| dismissed / Save refusal | null / null | 532×2,812×995 | 2 | MON5 |

Therefore **reply7646 earns the additional sword532**. Reply7634 reaches the
next page but makes no observed owner, committed-scalar, request or ledger
change. The finish/evidence wording that attributes the sword grant to7634 is
incorrect and is superseded by this review; immutable bytes remain unchanged.
The event label`granted` after7634 does not prove a second grant.

Visible Save then refused with`paid Hero owner is not exactly 812=995 and
532=1`; no schema26 file was written. The recorded focused result is
`1 OK7.270s`. This review did not rerun it.

## Root cause and route decision

The refusal does **not** show that schema26 cannot represent the earned state.
`POST_8390_SCHEMA=26`, profile`calculated-placed-commander-post-8390-reward-v1`,
already accepts branch7634/7635, committed`L06=41/L11=2/L12=1/L13=1`, exact
Hero812×995+532×2, ordered P251 requests and sole P543 MON5. C384/C385 already
exercise that codec and production consumer.

Two production caller defects explain the reached refusal:

1. `PlacedSession._checkpoint_profile` tests the shared post-7651 committed
   map before the exact post-8390 branch/owner predicate. The earned state has
   the same committed map, so it is classified`post_7651`; that writer calls
   `_paid_l10_pair`, which correctly requires the pre-reward532×1 owner.
2. `journey_dismiss` clears`session.last_reply`. The post-8390 classifier and
   writer use that value as the earned branch. Even after classifier ordering
   is repaired, the current Journey path discards the branch before Save.

Repair those source/caller seams in the same cycle. Do not broaden
`_paid_l10_pair`, relax`post_8390_state`, infer a branch from the owner count,
add a schema, seed a reward or replace the actual Journey consumer with a
direct codec call. Preserve strict wrong-branch/owner/request refusals.

## R2 executable interval

Baseline2568; review baseline2569; **N2: starts2570–2571; review by2571**.
Cycle1/10 now, hard maximum10; nine ceiling starts remain after2569 and
seven will remain after the two-start r2 interval.

### 2570 — repair profile selection and branch lifetime

1. Make the exact closed-capital post-8390 predicate win before the generic
   post-7651 predicate when`last_reply`/explicit earned branch is7634 or7635
   and the complete owner is812×995+532×2. Keep pre-reward532×1 on schema29.
2. Preserve the accepted reward branch across Journey Dismiss long enough for
   visible Save. Either retain the existing branch field with stale-answer
   clearing moved to the next dialogue opening, or add an explicit earned
   branch field carried by transition snapshots/load/save. In both cases a
   later Commander reopen must start at the authored opening without using the
   prior reward reply as a page re-entry and without a second grant.
3. Update the C450 test's incorrect refusal expectation. Add focused controls
   for: earned7634 selects schema26; pre-reward selects schema29; wrong branch,
   altered owner and reordered requests still refuse; Dismiss→Save→reopen does
   not regrant. Run only the directly affected C450 method and existing
   schema26/post-7651 consumers after the last edit.

### 2571 — complete the actual production consumer

1. In a distinct background-safe child, repeat exact schema29→rendered
   7644→7646→8390→7634→10433→Dismiss through real production widgets. Assert
   the sole532 1→2 delta at7646 and no owner/scalar/request/ledger/progression
   delta at7634 beyond the authored exact transition allowlist. Visibly Save
   strict schema26 through the ordinary Journey control.
2. Move to a distinct live walker XY. Create one invalid schema26 by a named
   wrong-branch, altered-owner or reordered-request mutation. Issue held Load
   through the real path Entry/control; require named refusal with complete
   session/panel/path/file preservation, then retry the unchanged valid file
   through the same control without duplicate effects.
3. Launch a distinct fresh graphical child against the new schema26. Restore
   page-free at the exact saved walker, reopen Commander7644 and prove no
   second sword, payment, request, ledger row or progression. Compare complete
   document-derived owner/item records and all declared state using exact
   field-level transition allowlists.
4. Retain parent/child PID, exact argv/cwd/return, ordered actions, binary
   streams and current source/resource/document hashes. Run only the directly
   affected C450 focused method and shared schema26 consumer once after the
   last edit; review early on achieved acceptance or a material stop.

## Observable acceptance and limits

- Production Journey visibly writes schema26 for earned branch7634 with
  Hero812×995+532×2, exact committed map, ordered requests, sole P543 MON5,
  exact identity/walker/origin/resource pins and no direct codec shortcut.
- Held invalid Load preserves complete live state, panel/path and file bytes;
  valid same-control retry succeeds without duplicate effects.
- A distinct fresh graphical schema26 reader restores page-free and reopens
  Commander7644 without a second grant or progression.
- All claims remain production-Tk PORT_ONLY with real widgets, programmatic
  events and mocked mainloop. No physical pointer/screenshot, native/captured/
  admitted parity, second reward branch, equip action, P251 child55/Diary,
  P333, P382/P618 or whole-game completion is claimed.
- No user action is required. Optimization is UNMEASURED;7.270s is a
  correctness result, not a benchmark. G5 remains PARTIAL.

## Archives and default handoff

Verbatim r1 plan and pre-edit reports are
`reviews/archive/RE-C450/task-plan-r1.md` and
`reviews/archive/RE-C450/iteration-reports-r1-to-r2.md`. Their SHA-256 values
match the pre-revision files
`ef4e76c60d4a971cb1200784c357df3043d71d626b64cddbcd2adce3ef1cefe8` and
`583c91858965a824edae22a6ddc8af2844f30ce31638d701ba968d414c652bf7`.
Recovery preimage:
`reviews/transitions/RE-C450-r1-to-r2.pre-revision-ready.json`. Revision
closure:
`reviews/archive/RE-C450/revision-r1-to-r2.json`, with`cycle_closed:false`.
Ready revision receipt LAST:
`reviews/transitions/RE-C450-r1-to-r2.json`.

Default independently verifies the authentic specialist bridge receipt/result
and exact role/identity/success/usage/result evidence, binds its run ID, runs
`verify-revision` on the ready receipt, aligns sole STATE/NEXT without
rewriting owner edits, then runs`revise`. Do not run`verify-transition`/
`activate`, reset REPORTS or dispatch a reporter. Preserve start/report2569,
outcome`partial`, immutable finish/evidence bytes and every archive.

Recommended sole Current NEXT: **RE-C450 r2/G5/N2 (baseline2568; review
baseline2569; next2570, review by2571): repair post-8390 profile precedence
and Journey reward-branch lifetime without a new schema, then complete visible
schema26 Save, held invalid-Load preservation/valid retry and distinct fresh
graphical no-regrant resume. Sword532 is earned at7646; 7634 makes no observed
owner/request/ledger delta. PORT_ONLY. RE-C450 remains OPEN at1/10; no reporter.**

This review ran no test, build, formatter, game, debugger, input, capture,
activation, reporter, agent or git mutation.
