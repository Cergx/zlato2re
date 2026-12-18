# RE-C596 r1/G6 · 2026-12-18 · extend_budget

**Partial consumer result; keep C596 open.** Five starts (2695–2699), five
completed card reports. I matched the start and report IDs and each body
hash to its night report. No failed, interrupted or unfinished start. This is
a review of the five evidence files, retained diagnostics and code, not a
new binary census, capture, test run or independent commit audit.

No new gameplay or Viewer behavior. `replay/input_play.py:compose_movement_view`
uses the supplied sprite or `presentation.frame()` and participant bodies;
there is no demonstrated save → active wear profile → composite → final
frame. Keep the existing hero. Neither a native comparison nor a new
PORT_ONLY integration has been accepted.

## Corrections governing reuse of the original reports

Paths below are under `evidence/` unless otherwise indicated. Default should
carry these corrections into STATE and the live evidence without altering
the archived reports.

- **2695 N07 — `wear-had-trailer-table-20261218.json`.** Identical are
  the reported *trailers*, not the files. Nine ordered pairs cover the
  signed 3×3 neighbourhood, including the centre. Direction, row mapping
  and use are hypotheses. `wear-had-trailer-seq-20261218.json` places the
  count/pointer on the loader's **second argument**, not the SEQ receiver;
  the identity across callers is still open. In the retained
  `runs/wear-formats-20261218/wear-formats.json`, each profile has nine
  trailer entries but 9–11 actions. For all nine xbows_guns actions the
  first h2 pair differs from both the h1 cell and the corresponding full
  base grid (rt_stay: 138×195 vs 54×102 vs 648×510). Retire that specific
  dimension equality, not every possible h2 interpretation. Four reported
  layer checks are for rt_stay only. No seven-profile sheet join claimed.
- **2696 N14 — `wear-had-timing-fields-20261218.json`.** Withdraw the
  proposed **53 vs 48** test. All seven rt_go words are 70; at S=0 both
  explanations allow 53 ms. The varying word is **tb_go**: 85 or 82,
  giving **68 or 65 ms**, not 48. The retained HAD data also have 88 for
  *both* idle tags. `npc-profile-source-20261217.json` reports hero idle
  index 0 and walk index 5 (71/53); NPC 85/68 does not supply a hero
  tb_go observation. Template binding does not exclude upstream copying.
  Keep numeric agreement only, not different producers or action identity.
  A useful later comparison holds hero/template and setting fixed, confirms
  the two selected profiles and actual tb_go entry, and compares its word,
  pointer/source writes and steady tick outside transitions. A matching
  delta tests profile dependence, not provenance. No live work tonight.
- **2697 N03 — `wear-layer-conflicts-seq-20261218.json`.** The retained
  cell agrees on 513/418/8/12 (also base/helmet 16). But `cell_diagnostics`
  in `tools/wear_appearance_report.py` intersects coordinate sets, not
  colours. Reported 599 equal-value and 1701 weapon/armor overlaps over
  60 cells are not counts of pixels changed by reversal. Equal 2/2 cannot
  define a strict order on its own. **No evidence that a sort or tie-break
  exists**, that both layers are submitted, or which wins. The listed
  alternatives are not exhaustive. Even one observed winner would not
  distinguish all algorithms. Missing: a colour-sensitive witness.
- **2698 N04 — `wear-base-and-seq-read-20261218.json`.** Five layer kinds
  with 69 SEQs each, no base SEQ; the base still has HAD action records.
  Load sequence is not placement. Per-cell storage is not a read rule.
  `runs/wear-seq-structure-20261218/result.json` lists seven run_shield
  mixed files, but only noweapon_thrw and onehand_wpn have populated
  matching IAD pair tests. Use that detail over the older “five profiles
  and two others” wording. rt_stay_helmet varies **between** rows only.
  Missing: concrete same-row columns with different predicted reads and
  observable content. Frequency alone cannot settle indexing.
- **2699 N18 — `person-depth-sort-negative-20261218.json`.** Accept as
  two limited searches, not elimination. No named sort hit reported among
  180 Client imports does not establish an inline sort, exclude indirect
  comparators or even prove sorting. No native key identified in the
  consulted records is not field absence. `scene_render._composite_persons`
  stably orders pixel feet Y (scale ordinary persons only), then composites
  in sequence. `tests/test_person_placement.py` uses synthetic opaque
  sprites on **different** rows 2/4, not a native tie. Return only with
  a concrete submission/comparator trace or controlled overlapping native
  equal-foot observations varying insertion order. Do not change sorting.

## Decision and handoff

Extend the existing [night queue](../docs/NIGHT_QUEUE_2026-12-18.md) outcome:
r2 baseline 2699, **N=5**, 2700–2704 at most; cycle baseline 2694, five
starts retained, hard maximum ten. First finish the omitted N03 reversal
and N04 mixed-column controls **only where they add a new distinction**.
These are data questions, not reopening the draw-order verdict. Do not
repeat the counts. Then use independent READY N19 → N20 → N21. If a reader
becomes available, follow it to supported hero acceptance first. N12 and
N15 remain conditional, N16b follows N15, N17 blocked. No negative unlocks
anything. Stop earlier on exhaustion, STOP or 13:58:01 UTC; no extra starts
for paperwork, no replacement queue. No operator assistance needed.

The recurring cost is recording totals without the distinguishing rows,
then revisiting the same mechanism. Keep witness coordinates, values and
controls with each result. No measured renderer bottleneck or speedup;
no optimization cycle. Default verifies the revision, aligns the sole NEXT
and applies `revise`, not `activate`. No report reset or cycle reporter.
