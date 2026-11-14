# RE-C232 r1 close review — decision: close_completed; successor RE-C233

## Verdict

Close RE-C232 COMPLETED at 3/10 starts (1992–1994, final r1/G2).
All three acceptance criteria met. Successor RE-C233 r1/G2/N3:
native reply2-branch dialogue continuation via read-only sampling;
no debugger, no memory text scan, no raw heap-anchor reuse.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 1992 | r1 | partial | Operator-away gate refused before launch (physical activity); zero process/input/capture/read; safety refusal only |
| 1993 | r1 | partial | Product fix: fresh l1_3 Kotar now starts from packaged `zlato_vars.scr` declarations; live consumer opens16546/13649, choose→12711/15021,12717; tests55/55,1/1,8/8; full file timed out incomplete; late begin disclosed |
| 1994 | r1 | completed | Native PID2264: pre-page16546/13649, one click300,580, post-page12711/15021,12717 visible; Server valid, D_Say list empty, generation0->2, 70 samples; cleanup true |

Cycle 3/10; interval 3/3; seven ceiling starts unused. Review at
spent N on achieved outcome. Canonical reports preserved verbatim
in `reviews/archive/RE-C232/iteration-reports.md`.

## Actual behavior and limits

Real: the native Kotar opening is packaged phrase16546 with reply
13649 (`Доброе утро, Вертас... 1. Я слушаю.`), proven visible in
step-002; exactly one reply click at client300,580 (step-003,
third input, final) produced the continuation phrase12711 with
replies15021/12717 (`Так вот... 1. Мне все это не очень
интересно... 2. Да, конечно...`), matching the prior observed
page `[12711,15021,12717]`. The deterministic Server dialogue
pointer stayed valid with the `+0x2C4` D_Say key list genuinely
empty (`head=0`, `keys=[]`, close0) while generation `+0x2C0`
transitioned 0->2 across 70 samples — the positive control
extending the C231 opening ABSENT through the post-reply route:
both pages Client-side, not D_Say-backed. The port's fresh l1_3
consumer (1993 product change) opens16546/13649 and advances to
12711/15021,12717 with the same texts. One owned-process run,
COMPLETED, disposable reset true, no owned process left; no
debugger, no text scan, no heap-anchor reuse.

Not real: no Server page-ID/state binding (list empty by control,
not by omission); no actor/timing/audio parity; full placed-
terminal file incomplete (400s timeout after >100 passes). Late
1993 begin disclosed, no backdating. PORT_ONLY; UNMEASURED.

Falsification ledger: (1) post-reply Server D_Say join —
RESOLVED as controlled ABSENT (empty list + valid pointer +
generation control); (2) second-page identity — RESOLVED to
packaged `[12711,15021,12717]` via visible-text match plus the
prior canonical page fixture; (3) reply2 branch, deeper Kotar
continuation and Client-side intro state — unobserved, owned by
C233.

## Acceptance — 3 of 3

1. Met: one owned-process native reply-advance run exists
   (`runs/20261114T071946.552841Z-input-832e5dac`, PID2264) with
   provenance, target-window capture, pre/post Server samples with
   the generation control, single-click evidence (manifest step-003
   `CLICK@300:580`, count1) and verified cleanup; no debugger
   attach, no text scan, no heap-anchor reuse.
2. Met: the second page/reply state is bound to
   `[12711,15021,12717]` via visible-text identity plus the prior
   canonical native fixture, with the Server emptiness control
   distinguishing Client-side from D_Say-backed; no invented
   record. The D_Say emptiness is itself a controlled ABSENT.
3. Met: one port-side consequence observed on a live consumer
   route tied to the binding — the 1993 fix opens the native
   morning page and advances exactly as the native run does.
   Still-open joins named in the ledger above.

## Repeat note

1992 is a safety refusal, not a method repeat. 1993's port fix
and 1994's native run are complementary, not equivalent; no
fragmentation. The 1994 run reproduces the 1991 pre-reply control
(valid pointer, empty list, generation active) then extends it
post-reply (0->2), per plan.

## Successor

**RE-C233 r1/G2/N3**, baseline/review1994, cycle0/10, next1995,
review by1997/before1998: drive the native Kotar dialogue one
reply2-branch step forward (single state-gated click on the
continuation's reply2, then a fresh page check), sampling the
deterministic Server state before and after. Bind the reply2
page via Server keys if the list populates, else packaged text
with controls, else documented ABSENT; one observed port-side
consequence tied to the binding. Reuses the C232 Server probe,
pre/post-reply controls, packaged fixture and speaker binding;
forbids re-deriving them, debugger attach, any memory text scan,
and raw heap-address reuse.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C232 CLOSED COMPLETED** at 1992–1994/3 starts
  (final r1); preserve all canonical reports; retain the ledger
  (native reply advance16546/13649→12711/15021,12717 with 70
  Server samples, D_Say list empty/Client-side; packaged
  `kotar_initial_world_inputs` fix with live consequence;
  full terminal file incomplete; PORT_ONLY).
- NEXT: RE-C233 r1/G2/N3 reply2-branch continuation,
  baseline/review1994, next1995 only after verified activation
  and ONE acknowledged C232 reporter; no debugger/scans/
  heap-anchor reuse; PORT_ONLY; optimization UNMEASURED.

## Paths

- Review: `reviews/review-RE-C232-r1-close.md`
- Closure: `reviews/archive/RE-C232/closure.json`
- Reporter inputs: `reviews/archive/RE-C232/reporter-inputs.json`
- Verification: `reviews/archive/RE-C232/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C232/task-plan-r1.md`,
  `reviews/archive/RE-C232/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C232-r1-to-RE-C233.receipt.json`
