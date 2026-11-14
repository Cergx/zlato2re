# RE-C233 r1 close review — decision: close_completed; successor RE-C234

## Verdict

Close RE-C233 COMPLETED at 2/10 starts (1995–1996, final r1/G2).
All three acceptance criteria met. Early review on achieved outcome
(interval 2/3; eight ceiling starts unused). Successor RE-C234
r1/G2/N3: native reply1-branch dialogue continuation via read-only
sampling; no debugger, no memory text scan, no raw heap-anchor reuse.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 1995 | r1 | partial | Two menu-completed probes deadlocked on sampler-lock re-entry (reply2 click invoked under the held lock); third attempt refused by the operator-away gate. No reply2 data; fix identified (click outside the lock) |
| 1996 | r1 | completed | Native PID6588: reply1 click300,580 then exactly one state-gated reply2 click300,700; 75 Server samples, generation0->1->2->3, D_Say list empty; visible Page12723 bound; port consumer + focused test1/1 in5.513s; cleanup true |

Cycle 2/10; interval 2/3. Canonical reports preserved verbatim
in `reviews/archive/RE-C233/iteration-reports.md`.

## Actual behavior and limits

Real: the fixed probe ran under the operator-away gate
(idle185–230s). Native PID6588 produced 75 deterministic Server
samples: pointer `0x3F00000` valid throughout, `+0x2C4` head0/
keys[]/close0 on every sample, generation `+0x2C0` 0->1->2->3
(first gen2 at sample43, first gen3 at sample44). After the
reply1 click at300,580 reached generation2, exactly one
state-gated reply2 click at client300,700 (HWND path, outside the
sampler lock) advanced to generation3. The captured `reply2.png`
(viewed) shows `Верховный Жрец Котар: Перемены эти прошли не
сразу, а потому незаметно для большинства людей...`, exactly the
packaged Page12723 opening and the prior canonical fixture
`verified-reply31b4` (keys [12723,12724]). The D_Say list stayed
empty, so Page12723 is Client-side, not D_Say-backed; reply
keys12724,15021 remain packaged/evaluator-derived, not
native-list-observed. The live port consumer advances
`choose 2=12717` to Page12723/replies12724,15021, matching the
native page; the committed test pins Page12723, `choose 1=12724`
and `last_reply 12717`. One owned-process run, COMPLETED,
disposable reset true, no owned process left; no debugger, no
text scan, no heap-anchor reuse.

Not real / corrections: (1) evidence1996 writes
`server:66715648 (0x3FA0000)` but raw `arrival.json` shows
`66060288 (0x3F0000)` on all 75 samples — an evidence-only
transcription error; validity and the control are unaffected.
(2) The 1996 report says the focused test pins "both choices";
the committed test pins only `choose 1=12724` (plus
`last_reply 12717` proving the 12717 advance); 15021 as second
reply comes from the packaged fixture/evaluator context, not a
test assertion. (3) The gate record "generation2/sample44" is
the pre-click gate read; raw sample44 is already the first
generation3 sample — consistent with a pre/post advance, the
index names the first post-click sample. No Server page-ID/
state binding (list empty by control); no actor/timing/audio
parity; full terminal suite not complete. PORT_ONLY; UNMEASURED.

Falsification ledger: (1) reply2 Server D_Say join — RESOLVED
as controlled ABSENT (empty list + valid pointer + generation
0->3 across the branch advance); (2) reply2-page identity —
RESOLVED to packaged `[12723,12724,15021]` via exact visible-
text match plus the prior canonical fixture; (3) reply1 branch
of12711, the +0x5528 close-flag control, deeper Kotar
continuation past12723 and Client-side intro state —
unobserved, owned by C234.

## Acceptance — 3 of 3

1. Met: one owned-process native reply2-branch run exists
   (`runs/20261114T154553.275527Z-input-98c332a8`, PID6588) with
   provenance, target-window capture, 75 pre/post Server samples
   with the generation control, single-click evidence (manifest
   step-003 `CLICK@300:580` count1 + arrival `reply2` click at
   300,700 with HWND) and verified cleanup; no debugger attach,
   no text scan, no heap-anchor reuse.
2. Met: the reply2 page/reply state is bound to
   `[12723,12724,15021]` via exact visible-text identity plus
   the prior canonical fixture, with the Server emptiness
   control distinguishing Client-side from D_Say-backed; no
   invented record. The D_Say emptiness is itself a controlled
   ABSENT.
3. Met: one port-side consequence observed on a live consumer
   route tied to the binding — the port advances `choose 2=12717`
   to Page12723/12724,15021 exactly as the native run does, with
   the committed focused pin. Still-open joins named in the
   ledger above.

## Repeat note

1995's two deadlocks are one defect (sampler-lock re-entry),
fixed once in the 1996 probe (click outside the lock, HWND
path); the third 1995 attempt was a safety refusal, not a
method repeat. 1996 is the complementary success, not an
equivalent retry; no fragmentation.

## Successor

**RE-C234 r1/G2/N3**, baseline/review1996, cycle0/10, next1997,
review by1999/before2000: drive the native Kotar dialogue one
reply1-branch step forward (single state-gated click on the
12711 continuation's reply1 `15021`, then a fresh page check),
sampling the deterministic Server state before and after. Bind
the post-click state via Server keys if the list populates,
else packaged text with controls for a page, else the +0x5528
close transition with the generation control for a close; no
invented records. One observed port-side consequence tied to
the binding. Reuses the C232/C233 Server probe, pre/post
controls, packaged fixtures and speaker binding; forbids
re-deriving them, debugger attach, any memory text scan, and
raw heap-address reuse.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C233 CLOSED COMPLETED** at 1995–1996/2 starts
  (final r1); preserve all canonical reports; retain the ledger
  (native reply2 advance12711/15021,12717→12723/12724,15021 with
  75 Server samples, D_Say list empty/Client-side; port
  choose2=12717 consumer with focused pin; evidence-only
  server-value/choices-test/wording corrections; full terminal
  suite incomplete; PORT_ONLY).
- NEXT: RE-C234 r1/G2/N3 reply1-branch continuation,
  baseline/review1996, next1997 only after verified activation
  and ONE acknowledged C233 reporter; no debugger/scans/
  heap-anchor reuse; PORT_ONLY; optimization UNMEASURED.

## Paths

- Review: `reviews/review-RE-C233-r1-close.md`
- Closure: `reviews/archive/RE-C233/closure.json`
- Reporter inputs: `reviews/archive/RE-C233/reporter-inputs.json`
- Verification: `reviews/archive/RE-C233/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C233/task-plan-r1.md`,
  `reviews/archive/RE-C233/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C233-r1-to-RE-C234.receipt.json`
