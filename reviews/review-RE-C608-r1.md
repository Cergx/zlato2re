# Review RE-C608 r1/G3 - early interval review on acceptance

**Verdict: ACCEPT the delivered transfer, reread rebuild and round trip;
QUALIFY the refusal acceptance; EXTEND the same cycle with r2 (N=3,
review baseline 2773, starts 2772-2773 preserved).**

## What was actually delivered

- Iteration 2772 (commit `5702b78565`,
  `evidence/rl5-saved-item-transfer-20261220.json`): `read_save_state`
  records `saved_save_path`; the saved owner-item view carries each
  record's section ordinal and reference and one transfer action. On
  invoke: `NativeSave` over the working-copy bytes -> `move_item` ->
  two byte-identical `rebuild`s -> `load_world` reread confirming the
  split and the moved reference -> temp file + `os.replace` ->
  `read_save_state` reread rebuilding the view. At 1280x720 and
  1440x1040 the working-copy sha changed, an independent reread shows
  worn 10->9 / backpack 124->125 with the moved reference, a fresh
  Python process decodes the same split, and a fixture outside `runs/`
  keeps the action disabled with unchanged bytes.
- Iteration 2773 (commit `788211eb7d`,
  `evidence/rl5-saved-item-roundtrip-20261220.json`): the record is
  selected in its new backpack section and moved back through the same
  measured path; the final file rereads as a valid save with the
  original worn+backpack multiset and counts. Harness facts are
  recorded (a withdrawn Toplevel needs explicit geometry and re-applied
  pack options; clicks target the record tag's range start after the
  embedded icon). The Training-on/moving admission branch is recorded
  as unreachable through the registered controls.

## Independently checked

- `replay/input_play.py:3516-3624`: `resolved_transfer_path` realpaths the
  loaded save and admits only `runs/`; `transfer_selected_record`
  validates (rebuild equality, reread split and reference) BEFORE
  `os.replace`, so a raised `SavError` cannot write. The file write and
  the view rebuild happen only on success.
- `tests/test_skirmish_viewer_path.py:8999-9265`: the test asserts one-way
  counts and reference, the fresh-process decode, the round-trip
  multiset and counts, the enabled action text, and the disabled action
  plus unchanged sha for the fixture outside `runs/`.
- Both evidence JSONs: `port_only: true`, base commits consistent with the
  recorded iteration commits, limits stated honestly.

## Limits that remain

- The `SavError` refusal branch is unproven through the view: no assertion
  that a refused transfer leaves the working copy byte-identical and the
  open view unchanged with the named reason. `replay/save_editor.py`
  raises for a rejected record (cell conflicts, group minimum, reference
  mismatch) and the handler catches it - the safety property is
  structural, not observed.
- Per-group order after the round trip is documented as "may differ" but
  not asserted. `move_item` appends to the destination and rotates the
  source span, so the expected order is deterministic and assertable
  rather than unknown.
- The Training-on/moving admission branch is genuinely unreachable through
  the registered controls (starting Training retires the view; an open view
  blocks ground commands) - recorded boundary, not a gap to force.
- The "no working copy is loaded" branch is unreachable in the viewer,
  which always passes `--save-file`; it is defensive only.
- PORT_ONLY value-level hidden Tk; one admitted save fixture; no native
  reload comparison.

## Decision

The primary outcome (one measured transfer persists, the view is rebuilt
from the reread, a fresh reader agrees, the round trip conserves the
records) is achieved and honestly limited. The plan's own refusal item and
the per-group order are acceptance edges of the same outcome; they are
reachable and would change the verdict if the guard failed. Extending the
same cycle for one bounded acceptance pass is more useful than closing with
those edges unasserted, and does not repeat already-proven behavior.

**RE-C608 r2/G3, N=3, review baseline 2773.** Target: assert the refused
transfer (unchanged sha256 and unchanged view, named reason) - using a worn
record the measured transfer rejects, or, if none exists, a selection made
stale by one direct measured transfer on the working copy - and assert the
exact expected per-group order after the round trip (source span preserved
minus the moved record, record appended to the destination). Keep the
recorded boundaries. Do not re-prove the delivered behavior beyond the
focused test.
