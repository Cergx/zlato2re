# Iteration1272 — RE-C063 r1/G5 — PARTIAL (producer + readout + acceptance)

Durable begin `2026-10-27T03:08:06Z`, first C063 start (1/3 interval, 1/10 cycle).

## Producer

BT_INFO framing pinned on all 10 saves: name + 36 fixed bytes + caption + ASCII
area + 12 trailing bytes; cp1251 decoding; name = hero name (admission +
sheet cross-check), caption = preview location description.

## Integration

Parser returns `(name, caption, area)` with complete caller migration
(hero_record, browser, 1 test); model extended; browser shows Stored
name/caption columns and selection detail; disclaimer updated.

## Acceptance (scale 1, passed, zero callback errors)

Ordinary browser flow: slot0/slot1/return reads with source-backed values, no
stale text, visible quit, destroyed root. Refusal at parser level (truncated/
non-cp1251 raise SavError, files stay named); no live-file refusal exists since
the browser reads immutable inputs only.

Tests 6/6 new; suites 42/42; smoke passed. Evidence `product-iteration-1272.json`.
No native game; no save writes.
