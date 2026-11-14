# RE-C237 r1 close review — decision: close_partial; successor RE-C238

## Verdict

Close RE-C237 PARTIAL at 3/10 starts (2002–2004, final r1/G1).
N exhausted 3/3. Criterion2 met as documented ABSENT: three
owned native runs delivered the bounded panel probe BEFORE
cleanup with exact counts (1/1/2), every full Server read
stayed dialogue-silent (gen4, head0, keys[], close0), and
the C236 panel never reappeared — a non-repeatable input
route fact, not a panel-state model. Criterion1 partial:
probe sequencing/counts/cleanup/controls all hold, but no
panel screenshot exists so joint resting+panel samples are
resting-only. Criterion3 unmet: no port consequence.
Successor RE-C238 r1/G1/N3: native farewell-close
persistence join (pre/post-close save delta), no panel chase.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2002 | r1 | partial | Native PID6704: one probe563,290 before cleanup; before/after identical gen4/head0/keys[]/close0; panel.png shows selection icon only, no panel; no product |
| 2003 | r1 | partial | Native PID10600: one click563,300; before/after gen4/head0/keys[]/close0; panel.png selection icon only; two-click hypothesis recorded; no product |
| 2004 | r1 | partial | Native PID2364: two sequential clicks563,285/563,300 before cleanup; before/after gen4/head0/keys[]/close0; retalk1.png world only, still no panel; panel not repeatable; no product |

Cycle 3/10; interval 3/3; seven ceiling starts unused.
Canonical reports preserved verbatim in
`reviews/archive/RE-C237/iteration-reports.md`.

## Actual behavior and limits

Real: all three runs reproduced the 1999 farewell close under
the away gate, then delivered the bounded probe BEFORE menu
cleanup with exact delivered-click counts (2002:1 at563,290;
2003:1 at563,300; 2004:2 at563,285+563,300 — the exact 2001
pair). Every full `_dialog_state` read before and after each
probe is identical: generation4, head0, keys[], close0.
2002/2003 `panel.png` and 2004 `retalk1.png` show world or a
small selection/pickup icon, never the C236 trade/inventory
panel (coin rows91/1000). All runs: disposable reset true, no
owned process, ReadProcessMemory only — no debugger attach,
no text scan, no heap-anchor reuse. The 2004 two-click run
falsifies the 2003 select-then-open hypothesis for these
points in a fresh process.

Not real / corrections: (1) criterion2's ABSENT binds the
panel route under this input, not a panel-state memory model
— no panel-state claim is supported. (2) The 2001 panel
observation stands as one viewed run, not a repeatable
route; nothing in C237 re-verifies it. (3) No port-side
trade-panel join exists; the C236 NoDialoguePage pin is
unchanged and unextended. PORT_ONLY; UNMEASURED.

Falsification ledger: (1) panel carries dialogue keys —
RESOLVED as ABSENT under this input (empty D_Say under
valid reads across resting + all probes); (2) silent resting
beside visible panel — UNOBSERVED (no panel appeared);
(3) panel reproduces at 2001 points — REFUTED for one-click
563,290/563,300 and two-click 563,285+563,300 in fresh
processes; (4) port panel join — OPEN, needs a repeatable
panel route first; (5) native owner/quest internals beyond
the C235 notification — OPEN, owned by C238 persistence join.

## Acceptance — 1 of 3 (plus partial)

1. Partial: owned-process runs with provenance, resting Server
   samples with the generation control, probe-before-cleanup
   sequencing, exact delivered-click counts and verified
   cleanup all hold; no debugger/scan/heap reuse. Panel-half
   joint samples unmet — no panel screenshot exists.
2. Met as documented ABSENT: dialogue-silent Server state
   across all probes with searched structures (full
   head+keys+close+generation) and the generation control
   named; no invented record.
3. Unmet: no observed port-side consequence tied to the
   binding; falsification ledger above names every open join.

## Repeat note

Three starts; identical dialogue-silent gen4 across one- and
two-click probes at the exact 2001 points. The panel route is
a non-repeatable input fact. No further close/panel chase
unless the route is materially different (fresh points, fresh
state evidence) — C238 does not chase it.

## Successor

**RE-C238 r1/G1/N3**, baseline/review2004, cycle0/10, next2005,
review by2007/before2008: native farewell-close persistence
join — capture pre-close and post-close native saves around
the 1999 route and diff them through existing BT_* decoders
(read-only) for the bracelet/quest delta, or document ABSENT
with searched structures; one observed port-side consequence
tied to the binding. Reuses the C232–C237 probe/close route
and existing save decoders; forbids new save schema,
debugger attach, scans, heap-anchor reuse, and any further
panel-point chase.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C237 CLOSED PARTIAL** at 2002–2004/3 starts
  (final r1); preserve all three canonical reports; retain the
  ledger (2002 PID6704 one probe563,290 gen4 silent, icon
  only; 2003 PID10600 one click563,300 silent, icon only;
  2004 PID2364 two clicks563,285+563,300 silent, world only;
  C236 panel not reproduced; criterion2 ABSENT met, 1
  partial, 3 unmet; no product; PORT_ONLY).
- NEXT: RE-C238 r1/G1/N3 persistence join, baseline/review2004,
  next2005 only after verified activation and ONE acknowledged
  C237 reporter; read-only save diff, no new schema, no panel
  chase, no debugger/scans/heap reuse; PORT_ONLY; UNMEASURED.

## Paths

- Review: `reviews/review-RE-C237-r1-close.md`
- Closure: `reviews/archive/RE-C237/closure.json`
- Reporter inputs: `reviews/archive/RE-C237/reporter-inputs.json`
- Verification: `reviews/archive/RE-C237/reviewer-verification-r1.json`
- Archives: `reviews/archive/RE-C237/task-plan-r1.md`,
  `reviews/archive/RE-C237/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C237-r1-to-RE-C238.receipt.json`
