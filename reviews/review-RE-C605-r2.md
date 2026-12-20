# RE-C605 · 2026-12-20 · r2 interval review

**Verdict: accept and close RE-C605 as `completed`.** r2's stated outcome is
achieved at the recorded sample level with the qualifications below. The
mixed-record walk is pinned by hand-computed native expectations that I
re-derived independently, and the combined total is now also pinned through
its own entry point. The remaining gaps are boundaries the plan named, not
missing acceptance work.

## Accounting

- Cycle RE-C605: baseline 2763; two unique starts counted (2764, 2765);
  hard maximum 10, eight starts remain unused.
- This interval: review baseline 2764, N=6, starts 2764 (`completed`, r1) and
  2765 (`completed`, r2). No failed, interrupted, research-only or unfinished
  start; no late-recorded start.
- Closing preserves both starts and their reports. Successor RE-C606:
  baseline and review baseline 2765, N=min(6, 10)=6, first possible start
  2766.

## Iteration 2765 - accept with qualifications

Independently checked in the working tree at commit 69d1eb972 (code and
tests, not the report text):

- `tick_timed_durations` (`replay/effect_rows.py:356`) implements the
  documented walk: after a 0x10 removal the 0x20 branch re-applies to the
  predecessor; after a 0x20 high-branch removal the shifted record is
  processed fully; the index-0 wrap skips the garbage read and resumes at 0.
- `test_tick_timed_durations_mixed_walk` (`tests/test_effect_rows.py:424`):
  I re-derived every expected list by hand from the docstring and the code,
  never from the port's output. `[A(0x200), B(0x100)] @1 -> [(A, 0)]`: the
  0x20 low-word branch runs first (duration 2 min, leaving 1), then the 0x10
  deletion re-applies it to A, whose low-word duration is now 1, so it expires
  and only the low halfword is cleared. `[B, A] @1` wraps at index 0 and
  leaves A at 0x100. The zero-low-word high branch packs
  `(left%60)<<24 | (left//60)<<16` (0x02000000 @1 -> 0x01000000, @2 -> []).
  Two 0x20 records age independently (0x100, 0x200). `[A, B] @2` and `@3`
  empty via the cleared-low-word high branch (duration 0). A high-branch
  record before an expiring 0x10 is removed on the wrapped path. All six
  cases match my derivation.
- The consumer test (`tests/test_skirmish_viewer_path.py:9538`) imports
  `hero_card.effect_totals as combined_call` (9545) and asserts the
  consumer's `combined_effect_totals` equals it with the real worn rows and
  the kept record after the cast (9692) and after the busy turn (9648-ish),
  and pins the busy branch against
  `status_records=records_after_turn`; the refusal's invariance rests on the
  asserted unchanged ledger and selection.
- `test_status_row_modes_aggregate_natively` now pins replace/no-mode/
  max-absolute through `effect_totals` itself, and the base-10 relative
  expectation is captioned as a `modifier_value`-only property
  (`tests/test_hero_card.py:164`).

Qualifications:

1. **No per-tick combined loop at model level.** `combined_totals` still has
   no direct test caller (grep of `tests/` finds none): the equality is
   asserted at the two consumer stages only. Because `combined_totals` is a
   one-line delegation to `effect_totals`, a model-level loop would be
   tautological; the consumer stages are the meaningful proof. Recorded, not
   a defect.
2. **The busy pin is follow-through, not refusal invariance.** It compares the
   post-turn combined value with the call over the post-turn records; it does
   not compare a pre-refusal sample with a post-refusal one. The record ages
   during the NPC turn (0x200 -> 0x100), so a literal before/after equality
   would be wrong; the current form is honest, but refusal invariance itself
   is carried by the unchanged ledger and selection.
3. **The live round-3 removal was not observed** - the retreat did not
   survive. The reversion is proven on the ported reader with the real record
   at elapsed 2, as recorded.
4. **One live record only.** A second live record is unreachable without
   seeding product state (forbidden by the plan), so multi-record aging is
   model-level. PORT_ONLY, one admitted save, value-level sampling; the
   elapsed convention is the port's one minute per round, not native timing.
5. **Clock-gated rows remain outside the combined call** (`combined_totals`
   passes no phase/hour/minute while `hero_card.hero_card` passes the save
   clock). This is the one recorded narrow gap that is a real behavior
   difference rather than a reachability boundary; it becomes the successor's
   target.

No prior record needs a factual correction; the evidence already states 3-4
and the plan states 5.

## Next coherent outcome

**RE-C606 r1/G4, N=6, baseline and review baseline 2765: the combined total
applies the same save clock as the hero card.** `effect_rows.combined_totals`
and `active_totals` accept phase/hour/minute; the consumer derives them from
the same save clock the card uses (`load_info_clock` + `day_night`) and passes
them; a day-only row is included at day and excluded at night, a night-only
row the reverse, and an hour-window row respects the window, while ungated
values (including the live 0x450 record) stay unchanged. Keep the snapshot
lifecycle and the honest gated-row reachability limit.

## Recommended STATE alignment

Keep `Iteration: 2765` (no new start). Replace Current NEXT with the RE-C606 r1
task and record that RE-C605 closed completed at 2764-2765 with this review
and `reviews/archive/RE-C605/closure.json`. Do not edit STATE here.
