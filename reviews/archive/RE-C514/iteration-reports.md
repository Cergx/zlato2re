<!-- re-reports {"cycle_id":"RE-C514","revision":1,"review_baseline":2642,"N":1,"execution_status":"bounded","authorized_starts":1,"next_iteration":2643,"review_by_iteration":2643,"reporter_required":true} -->

# Active autonomous RE iteration reports

RE-C514 r1/G3: bounded static observation, pending verified activation.
Both plan baselines 2642; N1. Only authorized begin and review: 2643.
No starts or reports yet and none carried over. The zero-start C513
final plan and reports are archived verbatim in `reviews/archive/RE-C513/`;
no C513 reporter. No game launch or `/loop`.

<!-- re-start {"iteration": 2643, "iteration_id": "Iteration2643", "cycle_id": "RE-C514", "started_utc": "2026-12-02T13:59:18.612658+00:00"} -->

<!-- re-report {"iteration": 2643, "iteration_id": "Iteration2643", "cycle_id": "RE-C514", "outcome": "completed", "body_sha256": "972cd78542a3372350e5bc81f99154b9ed93633e1bdd4f6f330c12c872407ac5"} -->
# Iteration 2643 — RE-C514 combat research cycle 1: non-empty resource row

No game launch. One start. No INT3, writes, product change or `/loop`.

## Retained-data negative

All live branch-relevant actors in the Kotar scene (flags `0x42`,
`(flags&0x1c0)==0x40`) are keys 0–7 and 22. The two captured factor
invocations (C502 target key 2, C510 target key 3) had target-side handles
`-1` and `row3=0`: the term chain was skipped and only the empty-resource
path was exercised. Dead rows (keys 8–21) carry other masks
(`0x110/0x220/0x310/0x510`), not the `0x40` branch. No live non-empty row is
present in the retained captures.

## Static row source

From the retained `FUN_1400a870` dump: handles come from vtable
`+0x20()` (no arg) and `+0x1c(target)`/`+0x24(target)`; each handle is
resolved to a row by `vtable+0x28(handle)`; a non-zero row is used with
`vtable+0x2c(handle)` and `[row+0x7c]` in the term formula
(`(i*0.005+0.5) * (count + bias)`). A non-empty row therefore requires a
valid **target-side** handle, i.e. an equipped item/resource.

## Concrete scenario lead

Ordinary attack whose **target carries an equipped item**, best retained
candidate: the hero as target, attacked by an enemy (source = enemy key,
target = hero key 22). Basis: the handles/rows are target-side; the hero has
inventory/equipment items in retained save data (`hero_items.inv`,
save inventory), while the unarmed persons near Kotar have handles `-1`.

Confirming observation: a `FACTOR_CALL` with target = the equipped actor,
`F_ROW3 != 0`, `F_TERM3..F_TERML` executed, `[row+0x7c]` read, and the
percent including term contributions.

Caveats: the C506 observer pins source 22 and excludes key 22 as a target;
the handle↔equipment mapping is not pinned. A source-parameterized observer
and one live session are needed. The hero-as-target hypothesis is structural,
not yet observed.

## Fallback bounded result (saved C510)

Magnitude formula confirmed across two factors:
`magnitude = round(draw * (1 - factor/100))`.
C496: 6·0.78 = 4.68 → 5; C510: 7·0.79 = 5.53 → 6
(`FACTOR_ROUND` f32 5.53, `FINAL_ADD.rounded_check` 6). No tuning.

## Next step

Confirming the non-empty row requires a live session with an equipped target
and a source-parameterized observer. That is a game launch, so the window
stops here unless a no-game observer preparation cycle is taken first.
<!-- /re-report -->
