# Review RE-C612 r1/G3 - early interval review on acceptance

**Verdict: ACCEPT the observed gated exclusion, the unchanged crafted bytes and
the gated priority input; QUALIFY the modified-world sheet equality and the
priority consumer; EXTEND the same cycle with r2 (N=3, review baseline 2778,
start 2778 preserved).**

## What was actually delivered

- Iteration 2778 (commit `5d665daf1c`,
  `evidence/rl5-gated-exclusion-observed-20261220.json`): a crafted working
  copy under `runs/` is derived from the admitted save with
  `NativeSave.set_sheet_dword(1, value)` at the largest constitution value
  that still drops a clothing record (two identical rebuilds, verified with
  `_gated_worn_mods`). In the withdrawn viewer at 1280x720 and 1440x1040 the
  gated record's detail reads `not worn at load: constitution gate` with no
  rows, the worn-totals line names the exclusion count, the worn totals equal
  the gated aggregation and differ from the raw one, and the crafted copy's
  sha256 is unchanged after opening and selecting. `saved_effect_totals` is
  now aggregated from the gated set with the save clock; the unit check pins
  `effect_totals(kept) == filtered != raw` with non-empty dropped rows.

## Independently checked

- `tests/test_skirmish_viewer_path.py:9738-9895`: the crafted value search,
  the double rebuild, the dropped-reference selection, the marked detail, the
  exclusion count, the gated totals, the unchanged sha and the
  `saved_effect_totals` equality are real assertions, not echoes.
- `replay/input_play.py:938-968`: the priority input is computed once from the
  gated set with `effect_clock`, but the first clockless raw computation and
  the `except Exception: pass` around the gated one remain: if the gated
  aggregation ever fails, the priority silently keeps the OLD raw, clockless
  set - the exact wrong value this cycle removes.
- Own offline computation (no Tk, no game) on the admitted fixture at the
  crafted value 8 (drops clothing reference 381):
  `read_save_state(crafted)['saved_effect_totals']` equals both the sheet's
  `totals` and `hero_card(crafted)['effect_totals']`; the hero priority from
  `skirmish_priorities` actually CHANGES, 63 on the admitted save -> 62 on
  the crafted copy; the admitted save still drops nothing and its totals
  equal the card's.
- The modified world really moves the derived sheet: LIFE 80 -> 67, AP
  38 -> 30, capacity 48 -> 42, AC 13 -> 12, resist rows and worn bonuses
  change. The hidden test's summary check asserts only LIFE, AC and
  one-directional worn bonuses, so a stale AP or capacity line would pass.

## Limits that remain

- The worn totals are compared with an independently recomputed gated
  aggregation, never with `hero_card(crafted)['effect_totals']` (the plan's
  "equal to the card").
- `skirmish_priorities` (the actual turn-order consumer of
  `saved_effect_totals`) is not exercised, although the priority changes on
  the crafted copy.
- No current test pins the admitted save's hero priority (63), so a silent
  admitted-save regression of the changed input would go unnoticed.
- The silent raw fallback in `read_save_state` can restore the pre-cycle
  behavior without any signal.
- PORT_ONLY value-level hidden Tk; the crafted copy is an artificial sheet,
  not an admitted game state; one admitted fixture; the sheet is the port's
  formulas; no native reload comparison.

## Decision

The core outcome is achieved and honestly limited: the gated exclusion is
observed end to end at both sizes, the copy is read-only, and the priority
input now aggregates the gated set. The remaining edges are not cosmetic: the
modified world changes AP and capacity while the test checks neither, and the
priority consumer really moves (63 -> 62) without an assertion. A failure there
would change the verdict, so one bounded acceptance pass in the same cycle is
more useful than closing. This does not re-prove the delivered behavior.

**RE-C612 r2/G3, N=3, review baseline 2778.** Target: in the same hidden test,
assert the modified-world summary exactly (both directions, every derived field
the summary shows, against an independent `hero_card` call), assert the worn
totals equal the card's `effect_totals` and differ from raw, and assert the
hero priority equals an independent `native_priority` computation from the
card's totals input while recording the observed admitted (63) and crafted
(62) values; pin the admitted-save control (nothing dropped, totals equal raw
and the card) in the same pass. Remove the silent fallback so the priority
input cannot quietly revert to the raw clockless set, with a RED-first check if
a deterministic trigger exists, otherwise an explicit recorded boundary. Keep
the crafted-copy, sha and boundary facts.
