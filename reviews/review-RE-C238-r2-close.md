# RE-C238 r2 close review — decision: close_partial; successor RE-C239

## Verdict

Close RE-C238 PARTIAL at 4/10 starts (2005–2008, final r2/G1).
Early review at r2 interval1/2 on a materially invalidated
method: 2008 proved in-dialogue F5 does not write — opening,
Page12711 and Page15151 copies (PID17308) are all byte-identical
to the pre-existing baseline slot0 (6c838fdb…d3438, 159,522
bytes). The r1 pre/mid "saves" are therefore baseline
contamination, not native states; only post-close F5 writes a
native save. Criterion1 partial, criterion2 unmet (edge not
bound, method closed), criterion3 unmet. Six ceiling starts
unused. Successor RE-C239 r1/G5/N3: port native-authored
save-schema discipline (2008 baseline-control rule), PORT_ONLY.

## Accounting

| Start | Rev | Outcome | Result |
| --- | --- | --- | --- |
| 2005 | r1 | partial | Native PID3816: post-close F5 real (159,305 bytes, HUD `Игра сохранена`); no pre snapshot; no product |
| 2006 | r1 | partial | Native PID9136: pre 159,522 valid-looking + post 159,586 mid-write-invalid, both bracelet kind25/ref1019/1 + MainQuest1 **— 2008 correction: pre is a baseline copy; close-delta ABSENT withdrawn** |
| 2007 | r1 | partial | Native PID16040: Page12711/Page15151 both 159,522 identical wallet/quest **— 2008 correction: both are baseline copies; branch-delta ABSENT withdrawn** |
| 2008 | r2 | partial | Native PID17308: F5 at opening/Page12711/Page15151 all equal baseline slot0; F5 writes only post-close; pre states contaminated; no product |

Cycle 4/10; r2 interval 1/2; six ceiling starts unused.
Canonical reports preserved verbatim in
`reviews/archive/RE-C238/iteration-reports.md`.

## Actual behavior and limits

Real: native quick-save F5 does not write while a dialogue
page is open. 2008's three copies from one owned process under
the away gate (opening generation1, Page12711, Page15151) all
hash 6c838fdb…d3438 at 159,522 bytes — the pre-existing
baseline file, not a write at each page. Consequently 2006's
pre_close and 2007's mid/pre_close carry the same baseline
hash/size and are contamination. Only post-close F5 writes a
native save: 2005 post 159,305 bytes valid (HUD notification),
2006 post 159,586 bytes with a mid-write-invalid header.
All four runs: disposable reset true, no owned process,
ReadProcessMemory only — no debugger attach, no text scan,
no heap-anchor reuse, no panel chase. No valid native
pre-close state exists. The save-schema discipline successor owns the
baseline-control rule going forward.

Not real / corrections: (1) the r1 verdict's close-delta
ABSENT (2006) and branch-delta ABSENT (2007) are withdrawn —
both were comparisons against baseline copies. (2) The r1
"reward at or before Page12711" and "C235 port close-commit
is later than native" statements are withdrawn: with no
valid pre-close native save, the reward-persistence edge
(opening vs first reply vs close) is unresolved, and the
port close-commit timing has no native comparator. (3) No
port-side consequence exists; no product, test, or canonical
change in any of the four starts. PORT_ONLY; UNMEASURED.

Falsification ledger: (1) in-dialogue quick-save writes —
REFUTED (2008 baseline-equal triple); (2) close/branch
deltas — DISSOLVED, inputs were contamination; (3) reward
persistence edge — OPEN, needs a materially different
acquisition (menu save vs dialogue, or read-only memory
join); (4) port close-commit timing — OPEN, no native
comparator; no move on evidence.

## Acceptance — 0 of 3 (plus one partial)

1. Partial: one owned-process native run with provenance,
   capture, the gen1 save plus Page12711/Page15151 controls
   and verified cleanup all hold — but the saves are
   baseline copies because the method cannot write in
   dialogue; no debugger/scan/heap reuse/panel chase.
2. Unmet: the opening-vs-first-reply edge is not bound;
   the quick-save method is closed as materially invalid
   for in-dialogue snapshots.
3. Unmet: no observed port-side consequence tied to any
   binding; ledger above names every open join.

## Repeat note

2005–2007 looked like a narrowing sequence; 2008 proved the
shared probe invalid. No second attempt of in-dialogue F5
under any successor unless the write inhibition is first
disproven on fresh evidence. The mistake to keep: no
pre F5-vs-baseline equality control existed until 2008;
that control is now RE-C239's first product rule.

## Successor

**RE-C239 r1/G5/N3**, baseline/review2008, cycle0/10,
next2009, review by2011/before2012: port save-schema
discipline for native-authored saves — capture-source
equality control (every native-authored save pinned to
its capture point, baseline contamination refused),
invalid-header refusal with stable-copy retry, and the
2006-post/2005-post native pair as regression fixtures.
Read-only fixtures; no new native acquisition in the
first interval except the explicit menu-vs-dialogue
discriminator if cheap. No in-dialogue F5 rerun, no new
save schema, no debugger/scans/heap reuse, no panel chase.

## Optimization and user actions

Optimization UNMEASURED (no like-for-like baseline). No user-only
blocker. UA-C023-ATTACH stays optional/deferred; UA-OMO-VERSION
fulfilled.

## Recommended STATE/NEXT alignment (default applies; strategist edits no STATE)

- Record **RE-C238 CLOSED PARTIAL** at 2005–2008/4 starts
  (final r2); preserve all four canonical reports and the
  2006/2007/2008 corrections; retain the ledger (2005
  PID3816 post-close real; 2006 PID9136 post native
  mid-write, pre baseline; 2007 PID16040 mid/pre baseline;
  2008 PID17308 in-dialogue F5 triple baseline-equal,
  method closed; criterion1 partial, 2/3 unmet; deltas and
  timing-mismatch withdrawn; no product; PORT_ONLY).
- NEXT: RE-C239 r1/G5/N3 save-schema discipline,
  baseline/review2008, next2009 only after verified
  activation and ONE acknowledged C238 reporter;
  capture-source control + header refusal + native
  fixtures; no in-dialogue F5 rerun; PORT_ONLY; UNMEASURED.

## Paths

- Review: `reviews/review-RE-C238-r2-close.md`
- Closure: `reviews/archive/RE-C238/closure.json`
- Reporter inputs: `reviews/archive/RE-C238/reporter-inputs.json`
- Verification: `reviews/archive/RE-C238/reviewer-verification-r2.json`
- Archives: `reviews/archive/RE-C238/task-plan-r2.md`,
  `reviews/archive/RE-C238/iteration-reports.md` (byte-verbatim,
  verified by digest before reset)
- Receipt LAST: `reviews/transitions/RE-C238-r2-to-RE-C239.receipt.json`
