# RE-C234 r1 close review — decision: close_completed; successor RE-C235

## Verdict

Close RE-C234 COMPLETED at 2/10 starts (1997–1998, final r1/G2).
All three acceptance criteria met. Early review on achieved outcome
(interval 2/3; eight ceiling starts unused). Successor RE-C235
r1/G2/N3: native Kotar farewell-page closure transition via
read-only sampling; no debugger, no memory text scan, no raw
heap-anchor reuse.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 1997 | r1 | partial | Operator active (idle6.1s): no native launch. Added committed live-consumer pin for the reply1 branch: open16546/13649 -> choose1 15021 -> Page15151/reply13699; test1/1 in5.199s |
| 1998 | r1 | completed | Native PID13504: reply1 click300,580 then exactly one state-gated continuation-reply1 click300,665; 75 Server samples, generation0->1->2->3, D_Say list empty; visible Page15151/reply13699 bound; 1997 test pins the same route; cleanup true |

Cycle 2/10; interval 2/3. Canonical reports preserved verbatim
in `reviews/archive/RE-C234/iteration-reports.md`.

## Actual behavior and limits

Real: the 1997 port pin ran first (gate refusal, no launch),
then the fixed probe ran under the operator-away gate
(idle188–233s). Native PID13504 produced 75 deterministic
Server samples: pointer `66519040 (0x3F70000)` valid on all 75
with zero dialog errors, `+0x2C4` head0/keys[]/close0 on every
sample, generation `+0x2C0` 0->1->2->3 (first gen1 sample3,
first gen2 sample43, first gen3 sample44). After the reply1
click at300,580 reached generation2, exactly one state-gated
click at client300,665 with HWND984374 (arrival record, outside
the sampler lock, idle233.81s) advanced to generation3. The
captured `reply1.png` (viewed) shows `Верховный Жрец Котар:
Хм... Какой ты нетерпеливый. Короче говоря, тебе надо будет
найти проход в Марвию...` ending `1. Прощайте.`, exactly the
packaged Page15151 opening and the prior canonical fixture
`scenarios/kotar-farewell-0x3b2f.json` (visible text byte-match
on the opening sentence and the closing reply row). The D_Say
list stayed empty, so Page15151 is Client-side, not
D_Say-backed; reply key13699 remains packaged/evaluator-
derived, not native-list-observed. The live port consumer
advances `open -> choose 1 -> choose 1` to Page15151/13699
with `last_reply 15021`, matching the native page; the
committed test pins Page16546, Page12711, Page15151,
`choose 1=13699`, `last_reply 15021` and the `Какой ты
нетерпеливый` text. One owned-process run, COMPLETED,
disposable reset true, no owned process left; no debugger, no
text scan, no heap-anchor reuse.

Not real / corrections: (1) the 46 `errors` strings in
`arrival.json` are entity-channel `OSError(299)` partial reads
at `0x12110F28`, not dialog-sample failures — all 75 dialog
samples carry `error:null`, so the Server control is complete
and unaffected. (2) The plan's branch label `Нет, не очень...`
is not the clicked row: the native run clicked the 12711
continuation's reply1 at300,665, which the arrival record
phases as `reply1` and which reaches Page15151 (the actual
clicked-row text was not captured, only the post-click page).
(3) The gate record `generation2/sample44` is the pre-click
gate read; raw sample44 is already the first generation3
sample — consistent with a pre/post advance, the index names
the first post-click sample. No Server page-ID/state binding
(list empty by control); no actor/timing/audio parity; full
terminal suite not complete. PORT_ONLY; UNMEASURED.

Falsification ledger: (1) reply1-branch Server D_Say join —
RESOLVED as controlled ABSENT (empty list + valid pointer +
generation 0->3 across the branch advance); (2) reply1-branch
page identity — RESOLVED to packaged `[15151,13699]` via
exact visible-text match plus the prior canonical farewell
fixture; (3) the +0x5528 close-flag transition on the farewell
page, deeper Kotar continuation past15151 and Client-side
intro state — unobserved, owned by C235.

## Acceptance — 3 of 3

1. Met: one owned-process native reply1-branch run exists
   (`runs/20261114T170831.739753Z-input-3cf6c9ad` + probe
   `runs/iteration1998-c234`, PID13504) with provenance,
   target-window capture, 75 pre/post Server samples with the
   generation control, single-click evidence (manifest
   step-003 `CLICK@300:580` count1 + arrival `reply1` click at
   300,665 with HWND) and verified cleanup; no debugger attach,
   no text scan, no heap-anchor reuse.
2. Met: the reply1-branch page/reply state is bound to
   `[15151,13699]` via exact visible-text identity plus the
   prior canonical farewell fixture, with the Server emptiness
   control distinguishing Client-side from D_Say-backed; no
   invented record. The D_Say emptiness is itself a controlled
   ABSENT.
3. Met: one port-side consequence observed on a live consumer
   route tied to the binding — the port advances
   `open -> choose 1 -> choose 1` to Page15151/13699 exactly
   as the native run does, with the committed focused pin.
   Still-open joins named in the ledger above.

## Repeat note

1997's gate refusal is a safety stop, not a method attempt;
its port pin is the complementary consumer half of the 1998
native binding, not an equivalent retry. No fragmentation.

## Successor

**RE-C235 r1/G2/N3**, baseline/review1998, cycle0/10, next1999,
review by2001/before2002: close the native Kotar farewell
page exactly once (single state-gated click on the farewell
`1. Прощайте.` reply15021-branch row from Page15151, then a
fresh state check), sampling the deterministic Server state
before and after. Bind the outcome via the +0x5528 close
transition with the generation control, else Server keys if
the list populates, else packaged text with controls for a
further page, else documented ABSENT; no invented records.
One observed port-side consequence tied to the binding.
Reuses the C232/C233/C234 Server probe, pre/post controls,
packaged fixtures and speaker binding; forbids re-deriving
them, debugger attach, any memory text scan, and raw
heap-address reuse.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C234 CLOSED COMPLETED** at 1997–1998/2 starts
  (final r1); preserve all canonical reports; retain the ledger
  (native reply1-branch advance12711/15021,12717→15151/13699
  with 75 Server samples, D_Say list empty/Client-side; port
  open/choose1/choose1 consumer with focused pin; evidence-only
  error-channel/branch-label/gate-index corrections; full
  terminal suite incomplete; PORT_ONLY).
- NEXT: RE-C235 r1/G2/N3 farewell-page closure transition,
  baseline/review1998, next1999 only after verified activation
  and ONE acknowledged C234 reporter; no debugger/scans/
  heap-anchor reuse; PORT_ONLY; optimization UNMEASURED.

## Paths

- Review: `reviews/review-RE-C234-r1-close.md`
- Closure: `reviews/archive/RE-C234/closure.json`
- Reporter inputs: `reviews/archive/RE-C234/reporter-inputs.json`
- Verification: `reviews/archive/RE-C234/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C234/task-plan-r1.md`,
  `reviews/archive/RE-C234/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C234-r1-to-RE-C235.receipt.json`
