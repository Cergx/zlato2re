<!-- re-reports {"cycle_id":"RE-C187","revision":1,"review_baseline":1874,"N":3} -->

# Active autonomous RE iteration reports

RE-C187r1/G3/N3 — live earned/restored Hero carried weight in the ordinary placed-terminal inventory consumer. Baseline/review1874; no starts yet, cycle0/10 interval0/3 next1875/review by1877, ONLY after verified transition and acknowledged C186 reporting. Begin durably before substantive work; N is a maximum, not a quota.

C186 genuinely CLOSED PARTIAL finalr6 at10/10: allTEN1865–1874 starts/reports preserved VERBATIM in reviews/archive/RE-C186/iteration-reports.md; nine COMPLETED,1870 PARTIAL; final interval1/1. Original groups1/3 bounded supported,2/4 partial. Review reviews/review-RE-C186-r6.md and audit/closure/reporter-inputs under that archive retain guard/predicate/identity/mutation corrections. Retained59/59 does not establish full acceptance. No C186 envelope finalizer, renamed missing-edge task or deferred-verdict promotion under C187.

Parent verifies authentic strategist bridge and ready reviews/transitions/RE-C186-r6-to-RE-C187.receipt.json with verify-transition, aligns compact sole STATE/NEXT preserving Iteration1874/history/lessons/corrections/all prior accounting, activates, then dispatches ONE verified @task C186 reporter with fresh parent-sampled recorded_utc and acknowledges it BEFORE1875. Archive/reset is not activation; pending review/reporting blocks RE. No substantive start occurs in this metadata.

BACKGROUND ONLY; desktop terminally paused. No Tk/Tcl/game/DXWnd/focus/input/capture/native-memory/debugger/audio/retry/new driver. Mode/STOP/pause/owner/roles/standing authorization unchanged; only operator clears STOP. PORT_ONLY, not native world-save/AI/GUI/commerce/parity; whole project incomplete; optimization UNMEASURED. No user-only prerequisite; UA-C023-ATTACH optional/deferred, UA-OMO-VERSION fulfilled.

<!-- re-start {"iteration": 1875, "iteration_id": "Iteration1875", "cycle_id": "RE-C187", "started_utc": "2026-11-08T10:28:03.807203+00:00"} -->

<!-- re-report {"iteration": 1875, "iteration_id": "Iteration1875", "cycle_id": "RE-C187", "outcome": "completed", "body_sha256": "86bea792614bfb6e2c0636328ea6590397953d3656365f243558efee8357c655"} -->
Iteration 1875 gives the ordinary placed terminal a calculated carried total for the LIVE owner.

**Input provenance, established before publishing anything.** The authored commander reply `7629` at `l10_1 (210,125)` earns the money and the sword together: `(812, 1000)` and `(532, 1)`. Their exact packaged records are `items\data\812.itm` (sha256 `d831bb24…`, embedded id 812, stat tail weight **0**) and `items\data\532.itm` (sha256 `f8820f88…`, embedded id 532, stat tail weight **20** native units). I pinned 532 by digest in `_SUPPORTED_WEIGHT_SOURCE_SHA256`, so the rewarded record's weight is bound to an exact source rather than parsed loosely.

**The consumer.** `inventory` now assembles its whole block — rows, then `carried total: 20 native units (2 kg) from 2 owned record(s)` — before printing, and the total comes from the existing `inventory.carried_weight` aggregate (packaged weight per unit times the record's amount). `item 0 532` additionally shows that row's own `packaged_weight` and its source member. An absent owner still says explicitly `Inventory unavailable` rather than zero; a resolved zero stays zero.

**Regressions, each with a bite.** The live total appears only after the reward and repeats identically; widening the same owner type to a three-unit sword changes the total to 60 units (so it follows amounts, not a constant or a saved count); a monkeypatched missing weight source prints `Refused: inventory source read failed` and **no** header, rows or total; the detail shows 20 units per unit from `items\data\532.itm`. Red-green: removing the total yields 2 failures, and printing the header before resolving the total yields 1 — the partial-publication case.

Help text and `replay/README.md` state the new readout, its unit and that no capacity denominator is introduced. Desktop paused; PORT_ONLY; optimisation unmeasured.

Suite after the fix: **154 OK in 363.53 s** (the only failure in the first run was my own over-broad assertion:
the help banner now legitimately contains the words "carried total", so the partial-publication test targets the
readout line instead).
<!-- /re-report -->

<!-- re-start {"iteration": 1876, "iteration_id": "Iteration1876", "cycle_id": "RE-C187", "started_utc": "2026-11-08T10:52:00.805914+00:00"} -->

<!-- re-report {"iteration": 1876, "iteration_id": "Iteration1876", "cycle_id": "RE-C187", "outcome": "completed", "body_sha256": "45a85c9f5659cdc84d42e01b9481ab7c49d75c67a271226ac8e4e3c14ba9e9c2"} -->
Iteration 1876 proves the carried total's lifecycle in one held ordinary CLI child, and finds a real defect on the way.

**The defect.** `print_item_detail` printed `Item: kind=… ` and `technical_name:` and only then resolved the packaged weight, so the injected source fault left a **published fragment** behind the refusal. It now resolves the name, description and weight first and prints the block once; a unit test (`test_item_detail_publishes_no_fragment_when_the_weight_source_fails`) pins that no `Item:` or `packaged_weight:` line appears when the source fails, and that the next read is normal.

**The lifecycle, measured in one process.** `inventory` before the reward says `Inventory unavailable` (never zero); the authored `7629` earns `(812, 1000)` and `(532, 1)`; `inventory` prints `carried total: 20 native units (2 kg)`; the armed fault at weight-resolve call 3 refuses `item 0 532` with **no** detail fragment; `inventory` prints the same total again; `restart` drops the owner through the supported lifecycle step, and the last read is unavailable again. Exactly two readouts carry a total, two say unavailable, and one refusal occurs.

**The total is recomputed, not matched.** The verifier rebuilds the expected units from the model's owner rows through `item_catalog.resolve_item_weight` and requires the printed line to carry that number — so a wrong constant fails even though a string match would pass. Ablations: wrong constant 3, detail printing before resolving 1, fault never firing 2, `restart` dropped 3 (named), and a toggling read mutation 1 (the repeat-identity pair). All restored byte-identically.

**My slips this start**: the first partial-publication assertion was polluted by the banner echoing argv (a sibling test id contains the bare token), a dropped `restart` crashed the verifier until I named it, and my first read-mutation was idempotent so the pair matched.

Suite **155 OK in 365.50 s**. PORT_ONLY; desktop paused; optimization UNMEASURED.
<!-- /re-report -->

<!-- re-start {"iteration": 1877, "iteration_id": "Iteration1877", "cycle_id": "RE-C187", "started_utc": "2026-11-08T11:05:53.771945+00:00"} -->

<!-- re-report {"iteration": 1877, "iteration_id": "Iteration1877", "cycle_id": "RE-C187", "outcome": "completed", "body_sha256": "bd53ac6732c67f8f9e3039f9df01a34b8a3fcf7b209e3f99aa385e731e1413ad"} -->
Iteration 1877 consumes the earned owner bytes in a DISTINCT ordinary process.

**The bytes.** The writer earns the commander reward through the authored `7629` and saves the supported owner checkpoint: `owner.json`, schema 3, profile `calculated-placed-hero-owner-closed-progress-v1`, 1583 bytes, whose owner rows are exactly `(812, 1000)` and `(532, 1)`. Its digest is published in the writer manifest, so the reader's consumed file is the writer's file.

**The resumed consumer.** A distinct child starts with `--resume-checkpoint` on those bytes; its **first** boundary already holds the consumed owner rows, so the state comes from the document and not from a page. Both `inventory` readouts print `carried total: 20 native units (2 kg)`, and the verifier recomputes that number from the consumed rows through `item_catalog.resolve_item_weight` rather than matching a string. The offered authored continuation `7628` reaches page 7631 and leaves the carried rows unchanged. Verifier **13/13**, writer pid 10748 and reader pid 18832.

**Content witnesses.** A document row rewritten to reference 1019 is **refused by the consumer** (`owner item technical name is unsupported`, exit 2); dropping the earned sword row or doubling its amount leaves valid-looking documents that the five named content predicates catch — document rows vs the earned set, resumed owner vs the consumed rows, and the recomputed total.

**My slips this start**, recorded: the reader launcher first overwrote the writer's artifacts (shared filenames), the writer manifest published no checkpoint digest, and two vacuous predicates (`or True`, `or … is not None`) slipped into my first verifier draft — the very class the C186 review named — and were removed before the canonical run.

No product change. PORT_ONLY; desktop paused; optimization UNMEASURED.
<!-- /re-report -->
