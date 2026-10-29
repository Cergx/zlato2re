# Iteration1403 — C086 dismiss/reenter implementation

Outcome: PARTIAL. Start1/10, r1 interval1/3. Dismiss/reenter implemented with shared delivery contract; joined acceptance 15/15 headlessly (two cycles, farewell/grant/journal, refusals, real fault edge). Full suite pending; docs update remains.

## Acceptance crosswalk

1. **Dismiss/reenter exposure — MET headlessly.** `dismiss`/`reenter` commands with initial-only PORT_ONLY wording; help updated.
2. **Two cycles + farewell — MET headlessly.** Same keys/text/selectability regenerated twice with owner/script/quest/diary/clock retained; farewell closes with item1019×1 and Journal482.
3. **Refusals + fault — MET headlessly.** Active/dismissed/reply-after contexts refuse without mutation; injected clear-edge ConnectionError preserves full snapshot, exact restore + retry succeeds once.

## Implementation

- `replay/kotar_terminal.py`: `_dismiss` (effect-free initial guard, shared dismiss_port_only, presentation sync, progression assert), `_reenter` (dismissed-initial boundary, source regeneration via retained inputs, fresh active generation), loop wiring, help text, fresh-session presentation counters, ConnectionError in fault filter.
- Prior partial scaffolding completed, not duplicated: presentation sync and reenter generation were the missing pieces.

## Verification

- `runs/iteration1403-c086-dismiss/viewer-scale1/acceptance.json`: 15/15, errors empty.
- Full suite pending (bg_95).

## Next

Docs update (README/help semantics), then retained-repeat continuation proof in the same process.
