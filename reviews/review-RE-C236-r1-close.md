# RE-C236 r1 close review — decision: close_partial; successor RE-C237

## Verdict

Close RE-C236 PARTIAL at 2/10 starts (2000–2001, final r1/G1).
Criteria 2/3 met: 2001 natively binds the post-close re-entry
as a trade/inventory-panel route, not a dialogue page
(generation4 retained, D_Say empty, panel pixels viewed), and
the port pins the matching NoDialoguePage refusal (1/1
5.525s). Criterion1 unmet: the three-point re-talk attempt
bound was never delivered — 2000 delivered one click (second
point recorded but never clicked), 2001 delivered two world
interactions then menu cleanup cut the third. Early review on
completed+uncompletable-without-new-input basis (interval 2/3;
eight ceiling starts unused). Successor RE-C237 r1/G1/N3: one
bounded native probe of the trade-panel join (panel state vs
dialogue state), no debugger, no memory text scan, no raw
heap-anchor reuse.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2000 | r1 | partial | Native PID4460: close reproduced gen0->4, D_Say empty, close0; one re-talk click570,300 no change; second point recorded but scheduling cut by cleanup; bound not exhausted; no product |
| 2001 | r1 | completed | Native PID952: close reproduced gen0->4, D_Say empty, bracelet; two world interactions563,285/563,300 retained gen4, D_Say empty; retalk1.png shows trade/inventory panel, no dialogue page; port NoDialoguePage test1/1 5.525s; cleanup true |

Cycle 2/10; interval 2/3. Canonical reports preserved verbatim
in `reviews/archive/RE-C236/iteration-reports.md`.

## Actual behavior and limits

Real: 2001 ran under the away gate (idle236–297s). Native
PID952 produced the full 1999 close route (branch click
client300,665, farewell click client300,652, HWND2425638) with
45 dialog samples: pointer `66191360` valid on all 45 with
zero dialog errors, `+0x2C4` head0/keys[]/close0 throughout,
generation `+0x2C0` 0->1->2->3 (first gen1 sample3, gen2
sample43, gen3 sample44; gen4 confirmed by the re-talk
pre-reads, all error-null). The viewed `close.png` shows the
dialogue gone with HUD `Получен предмет: Браслет Алдана`. Two
bounded post-close world interactions at563,285 and563,300
each retained generation4 with an empty D_Say list
(after-reads full `_dialog_state`, not count-only). The
viewed `retalk0.png` shows the plain world after the first
interaction; the viewed `retalk1.png` shows the native
trade/inventory panel (two coin rows, 91 and 1000) over the
world, with no dialogue page. The committed port test replays
the exact close on a live consumer
(`open->choose13649->choose15021->choose13699` with
MainQuest=1) and pins `session.open()` raising NoDialoguePage
with no published view — the authored graph's own answer for
the post-close state. 2000 (PID4460, 55/55 error-null samples,
pointer65863680, gen0->4) delivered one re-talk click570,300
with no change and no product consequence. Both runs: result
code0, `reopened` null, disposable reset true, no owned
process; ReadProcessMemory only, no debugger, no text scan,
no heap-anchor reuse (verified by probe source inspection).

Not real / corrections: (1) the 2001 sampler's 45-sample
dialog array ends at generation3 — the gen4 claim rests on
the two re-talk after-reads and the viewed closed dialogue,
not the sampler tail; noted, not inflated. (2) 2000's
arrival `retalk` array records TWO points but the `clicks`
array carries only ONE retalk click (retalk0 at570,300) —
the second point was scheduled, never delivered; evidence
2000's `clicks_delivered:1` is the true count, and the
cycle attempt bound is 1-of-3 (2000) and 2-of-3 (2001),
never 2-of-2. (3) The 2001 re-talk interactions used
move-then-hold world input, not the sampler-lock click path;
both after-reads are genuine, but the third planned point
(570,290) was cut by menu cleanup in both runs' lineage.
(4) The trade panel is visible pixels only — no panel-state
memory join, no merchant-owner/price/funds binding; the
join stays OPEN for C237. (5) Full terminal suite not
complete. PORT_ONLY; UNMEASURED.

Falsification ledger: (1) post-close re-open dialogue page —
RESOLVED as no authored page (visible trade panel + retained
gen4 + empty D_Say + packaged graph NoDialoguePage); (2)
re-entry Server D_Say keys — RESOLVED as controlled ABSENT
(empty list under valid pointer across resting + both world
interactions); (3) attempt bound — UNMET as framed (1-of-3
and 2-of-3 delivered; third point never observed); (4)
trade-panel state join — OPEN, owned by C237; (5) native
owner/quest internals beyond the notification — OPEN, owned
by future persistence work.

## Acceptance — 2 of 3

1. Unmet: no run delivered the full three-point bounded
   re-talk sequence — 2000 delivered 1-of-3, 2001 2-of-3,
   with the third point cut by menu cleanup in both runs'
   lineage. All other run elements hold (owned process,
   provenance, target-window capture, resting + re-talk
   Server samples with the generation control, attempt
   counts recorded, verified cleanup, no debugger/scan/
   heap reuse).
2. Met: the re-entry state is bound — retained generation4
   with an empty D_Say list plus viewed trade/inventory
   panel pixels, i.e. a bound trade-panel route rather
   than a dialogue page or an unsupported-input outcome;
   no invented record, third-point gap disclosed.
3. Met: one port-side consequence observed on a live
   consumer route tied to the binding — the exact-close
   replay refuses a second `open()` with NoDialoguePage
   and publishes no page, with the committed 1/1 pin.
   Still-open joins named in the ledger above.

## Repeat note

Two starts; same third-point cleanup cut in both runs'
lineage signals a probe-scheduling defect (re-talk coded
behind the close click inside the sampler cadence), not a
game block. C237 must sequence its bounded probe BEFORE
cleanup; no third close-route rerun to chase the same
missing point.

## Successor

**RE-C237 r1/G1/N3**, baseline/review2001, cycle0/10, next2002,
review by2004/before2005: one bounded owned-process native
probe re-entering the post-close trade/inventory panel
(delivered BEFORE cleanup, attempt count exact) and reading
the deterministic Server dialogue state beside it, to bind
whether the panel route carries any dialogue-key/panel-state
signal or stays dialogue-silent. One observed port-side
trade-panel join consequence tied to the binding. Reuses the
C232–C236 Server probe, close route, Kotar arrival fixtures
and speaker binding; forbids re-deriving them, debugger
attach, any memory text scan, and raw heap-address reuse.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C236 CLOSED PARTIAL** at 2000–2001/2 starts
  (final r1); preserve both canonical reports; retain the
  ledger (2001 native PID952 close reproduced, two world
  interactions retained gen4/D_Say empty, viewed
  trade/inventory panel not a dialogue page; 2000 PID4460
  one re-talk click no change; attempt bound 1-of-3/2-of-3,
  third point never delivered; port NoDialoguePage 1/1
  5.525s; evidence-only sampler-tail/click-count/input-path
  corrections; full terminal suite incomplete; PORT_ONLY).
- NEXT: RE-C237 r1/G1/N3 trade-panel join, baseline/review2001,
  next2002 only after verified activation and ONE acknowledged
  C236 reporter; probe sequenced before cleanup; no
  debugger/scans/heap-anchor reuse; PORT_ONLY; optimization
  UNMEASURED.

## Paths

- Review: `reviews/review-RE-C236-r1-close.md`
- Closure: `reviews/archive/RE-C236/closure.json`
- Reporter inputs: `reviews/archive/RE-C236/reporter-inputs.json`
- Verification: `reviews/archive/RE-C236/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C236/task-plan-r1.md`,
  `reviews/archive/RE-C236/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C236-r1-to-RE-C237.receipt.json`
