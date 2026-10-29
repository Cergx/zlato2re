# Iteration 1407 — RE-C087 r1/G6/N3

**Outcome: completed.** Start recorded at `2026-10-29T05:49:43.337284+00:00`; this is the single counted C087 start so far. The unchanged readable-region-name acceptance contract passed in the calculated static viewer. No game or DXWnd was launched.

## Result

- Scanned all 45 SDB members (21,518 records). Region IDs 253–273 have 21 exact source-comment matches, all in `sdb\\user_interface.sdb`. The region script does not itself declare the SDB namespace; the exact content matches establish the viewer crosswalk, not native renderer consumption. Raw CP1251 bytes, all records, and package metadata are retained in `runs/iteration1407-c087-globalmap-name-join/namespace_probe.json`.
- Implemented exact text resolution and rendering in the existing static map preview. Missing, duplicate, or invalid required text fails closed rather than showing numeric IDs. The viewer preserves source IDs/provenance and uses the existing Cyrillic-capable UI font helper. Updated the existing global-map test and user-facing README; focused tests pass.
- Exercised `replay.input_play.main` with the real Tk viewer, controls, and desktop capture. The first and reopened 800×600 map surfaces showed readable Cyrillic labels and were fully visible. Closing/reopening preserved the sampled Hero owner, money/item, script, quests, diary, clock values/control, and calculated viewer state. A scoped `Pak.read` fault for the exact required member produced the named `ValueError`, no partial map window/photo, and unchanged state; the exact callable was restored and the same button/command succeeded on retry. After reopen, the ordinary Right-key route changed calculated position from `[2088, 1566]` to `[2100, 1566]`; the actual Quit button closed cleanly. Full trace/state is `runs/iteration1407-c087-globalmap-name-join/gui/globalmap-ui-acceptance.json`; screenshots are beside it.
- In a separate guarded project-local PAK copy, removed only the required SDB member, observed the same named refusal, restored the exact same archive path byte-for-byte, then used a fresh reader and renderer; restored resource and pixel hashes matched baseline. All unaffected members were cross-checked and configured authoritative inputs remained unchanged. Evidence: `runs/iteration1407-c087-globalmap-name-join/guarded-source-refusal.json`.

## Verification and limits

- `python -B -m unittest tests.test_global_map tests.test_dialogue`: 15 tests, OK.
- A desktop Tk/PIL pixel-score comparison was diagnostic only because the capture pipelines differ; it was not used to classify the label. Readability is established by the retained, visually inspected screenshots and the existing renderer test.
- An attempted dialogue continuation surfaced the existing fitted-content overflow (`182px required, 166px available`). C087 permits ordinary dialogue **or** movement; the acceptance continued through the successful ordinary movement path. No dialogue behavior was changed.
- Static preview only. Native map string lookup, font/layout parity, current location, selection, routes, and transfers remain unknown or unsupported. Evidence and source identities are in `evidence/product-iteration-1407.json`; durable ledger key `C087_ITER1407_PORT_ONLY_GLOBALMAP_NAMES`.

**Next:** finish/report this start, request an early verified `re-strategist` `@slow` review on achieved acceptance, apply its executable extend/revise/close decision, and continue the authorized full project. The overall project is incomplete.
