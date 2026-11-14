# RE-C235 r1 close review — decision: close_completed; successor RE-C236

## Verdict

Close RE-C235 COMPLETED at 1/10 starts (1999, final r1/G2).
All three acceptance criteria met. Early review on achieved outcome
(interval 1/3; nine ceiling starts unused). Successor RE-C236
r1/G1/N3: native Kotar post-close re-entry dialogue state via
read-only sampling; no debugger, no memory text scan, no raw
heap-anchor reuse.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 1999 | r1 | completed | Native PID2832: branch click300,665 to gen3, exactly one state-gated farewell click300,652; 65 Server samples, gen0->1->2->3->4, D_Say empty, +0x5528 stayed0; visible close + HUD `Браслет Алдана`; port mixed reward+deferred fix; tests3/3 13.633s; cleanup true |

Cycle 1/10; interval 1/3. Canonical report preserved verbatim
in `reviews/archive/RE-C235/iteration-reports.md`.

## Actual behavior and limits

Real: one owned-process run under the operator-away gate
(idle239–291s). Native PID2832 produced 65 deterministic
Server samples: pointer `66322432` valid on all 65 with zero
dialog errors, `+0x2C4` head0/keys[]/close0 on every sample,
generation `+0x2C0` 0->1->2->3->4 (first gen1 sample3, gen2
sample43, gen3 sample44, gen4 sample45). After the branch click
at300,665 reached generation3, exactly one state-gated farewell
click at client300,652 with HWND984020 (arrival record, outside
the sampler lock, idle290.86s) advanced to generation4. The
captured `branch.png` (viewed) shows the Page15151 farewell
(`Хм... Какой ты нетерпеливый...` ending `1. Прощайте.`);
`close.png` (viewed) shows the dialogue gone and the HUD
`Получен предмет: Браслет Алдана`. The D_Say list stayed empty
and `+0x5528` stayed0 through post-close gen4, so both joins
are controlled ABSENT; the binding is the visible close plus
the packaged placed_close record. The live port consumer
advances `open -> choose13649 -> choose15021 -> choose13699`
to `placed_close` with `last_reply 13699`, Hero bracelet
(kind25/ref1019/1), `L1_Svetlograd_s1_MainQuest=1` and two
ordered road requests, matching the native close; committed
tests 3/3 OK in13.633s. One owned-process run, COMPLETED,
disposable reset true, no owned process left; no debugger, no
text scan, no heap-anchor reuse.

Not real / corrections: (1) the 46 `errors` strings in
`arrival.json` are entity-channel `OSError(299)` partial reads
at `0x12110F28`, not dialog-sample failures — all 65 dialog
samples carry `error:null`, so the Server control is complete
and unaffected. (2) The committed quest effects (`MainQuest=1`,
two road requests) are packaged-authored, observed only in the
port; natively only the bracelet notification is proven. (3)
The mixed-guard test pins unpackaged-item refusal through the
ordinary loop, not the still-refused families
(party/trade/audio/tribes/person) sharing a close with an item
move — that refusal is code-present but not directly
regression-covered. (4) Full terminal suite not complete.
PORT_ONLY; UNMEASURED.

Falsification ledger: (1) farewell-close Server D_Say join —
RESOLVED as controlled ABSENT (empty list + valid pointer +
generation 0->4 across the close); (2) `+0x5528` close-flag
transition — RESOLVED as controlled ABSENT (stayed0 through
post-close gen4); (3) farewell-close identity — RESOLVED to
visible close + HUD notification + packaged placed_close;
(4) native owner/quest internals beyond the notification —
OPEN, owned by future persistence work; (5) post-close
re-entry dialogue state — OPEN, owned by C236.

## Acceptance — 3 of 3

1. Met: one owned-process native farewell-close run exists
   (`runs/20261114T173312.627097Z-input-26297592` + probe
   `runs/iteration1999-c235`, PID2832) with provenance,
   target-window capture, 65 pre/post Server samples with the
   generation control, single-click evidence (arrival `branch`
   click at300,665 + `close` click at300,652 with HWND) and
   verified cleanup; no debugger attach, no text scan, no
   heap-anchor reuse.
2. Met: the post-click close state is bound to the visible
   close + HUD notification + packaged placed_close, with the
   Server D_Say and close-flag joins documented as controlled
   ABSENT (searched `+0x2C4` walk, `+0x5528`, `+0x2C0` across
   65 samples); no invented record.
3. Met: one port-side consequence observed on a live consumer
   route tied to the binding — the port closes
   `open/choose13649/choose15021/choose13699` to the bracelet
   + quest state exactly as the native run closes, with the
   committed 3/3 pin. Still-open joins named in the ledger
   above.

## Repeat note

Single start; no fragmentation, no deadlock (click outside
the sampler lock, 65/65 samples, result code0).

## Successor

**RE-C236 r1/G1/N3**, baseline/review1999, cycle0/10, next2000,
review by2002/before2003: re-talk to Kotar after the 1999
farewell close (bounded state-gated world clicks with fresh
screenshot/state checks, stop at first re-open), sampling the
deterministic Server state across resting + re-entry. Bind the
re-entry page via Server keys, packaged text with controls, or
documented ABSENT with the generation control; if re-talk
input proves unsupported after bounded attempts, bind the
resting state and document the input block honestly. One
observed port-side re-open consequence tied to the binding.
Reuses the C232–C235 Server probe, close route, packaged
fixtures and speaker binding; forbids re-deriving them,
debugger attach, any memory text scan, and raw heap-address
reuse.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C235 CLOSED COMPLETED** at 1999/1 start
  (final r1); preserve the canonical report; retain the ledger
  (native farewell close300,652 with 65 Server samples, gen0->4,
  D_Say list empty + `+0x5528` stayed0/controlled ABSENT;
  visible close + HUD bracelet + packaged placed_close; port
  open/choose13649/choose15021/choose13699 consumer with
  bracelet/MainQuest/2 road requests and 3/3 pin; evidence-only
  error-channel/quest-derivation/guard-scope corrections; full
  terminal suite incomplete; PORT_ONLY).
- NEXT: RE-C236 r1/G1/N3 post-close re-entry, baseline/review1999,
  next2000 only after verified activation and ONE acknowledged
  C235 reporter; no debugger/scans/heap-anchor reuse; PORT_ONLY;
  optimization UNMEASURED.

## Paths

- Review: `reviews/review-RE-C235-r1-close.md`
- Closure: `reviews/archive/RE-C235/closure.json`
- Reporter inputs: `reviews/archive/RE-C235/reporter-inputs.json`
- Verification: `reviews/archive/RE-C235/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C235/task-plan-r1.md`,
  `reviews/archive/RE-C235/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C235-r1-to-RE-C236.receipt.json`
