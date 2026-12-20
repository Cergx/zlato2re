# Review RE-C608 r2/G3 - interval review on acceptance

**Verdict: ACCEPT r2; CLOSE RE-C608 COMPLETED at three starts (2772-2774).**

## What was actually delivered

- Iteration 2774 (commit `0227c6ad3`,
  `evidence/rl5-saved-item-refusal-and-order-20261220.json`; start recorded
  LATE, counted normally): the naturally rejected backpack record
  (reference 46) is selected in the rebuilt view and its action invoked - the
  detail line reports `Transfer refused: both paired cells are occupied`, the
  working copy's sha256 is unchanged, the open view's text is unchanged and no
  window is rebuilt. A real defect was found and fixed on the way: the handler
  caught only `save_reader.SavError` while `save_editor` raises
  `replay.save_reader.SavError` (the same file loaded as two module
  instances), so the refusal escaped as a Tk callback error. The round
  trip's per-group order is now asserted exactly: worn = the original minus
  the moved record with it appended at the end, backpack = the original; the
  multiset check stays.
- Checks run: `transfer_persists` 1 OK (24 s).

## Independently checked

- `replay/input_play.py:3528-3600`: `transfer_selected_record` keeps the
  shared admission (`_saved_inventory_refusal`) and the `runs/` path guard,
  builds `NativeSave` over the working-copy bytes, validates the rebuild
  equality and the expected reread split/reference BEFORE `os.replace`, and
  now catches both `SavError` classes. The file write and the view rebuild
  happen only after validation, so a refused transfer cannot write by
  construction as well as by observation.
- `tests/test_skirmish_viewer_path.py:8999-9296`: the joined hidden test
  asserts the refusal's unchanged sha256, unchanged window count, unchanged
  Text contents and the `Transfer refused:` label, plus the exact final worn
  and backpack sequences computed from the original parsed save. The
  one-way counts, the fresh-process decode and the disabled action for a
  fixture outside `runs/` remain asserted.
- The evidence JSON is `port_only: true` with the iteration/cycle and an
  honest limits string; the commit is the recorded iteration commit.

## Limits that remain

- PORT_ONLY, value-level hidden Tk sampling; one admitted save fixture; no
  native reload comparison in this cycle; the demo/viewer state is not a
  live actor restore.
- The exact refusal reason is recorded in the evidence but the regression
  pins the `Transfer refused:` prefix plus unchanged bytes/view, not the
  reason string. The safety property is pinned; the reason text is a
  mutable user-facing contract.
- The Training-on/moving and the "no working copy" branches stay
  unreachable through the registered controls: starting Training retires the
  view and an open view blocks ground commands; the viewer always passes
  `--save-file`. Recorded boundaries, not gaps to force.
- G3 remains PARTIAL at the milestone level: saved detail continuity,
  equip/use beyond the measured transfer, paired-cell semantics for the
  player and a native reload comparison stay open.

## Decision

The r2 acceptance edges are asserted: a refused transfer is observed through
the view with no write and no rebuild, and the round-trip order is exact. The
primary outcome of the cycle - one measured saved owner-item transfer that
persists through a validated reread and round-trips - was accepted at r1 and
is not weakened here. No clearly more useful bounded item remains inside
RE-C608: the untouched branches are unreachable through the registered
controls, and another test-only revision would not change the verdict.
Closing COMPLETED records the bounded plan acceptance, not native parity.

**Next coherent outcome - RE-C609 r1/G3.** The saved owner-item view should
show a worn ring/bracelet record's paired screen side and offer one measured
swap of that pair through the same validated persistence path
(`NativeSave.swap_worn_pair` exists but has no consumer). Plan written with
N=4, baseline 2774.
