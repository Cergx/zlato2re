# Iteration 1408 — RE-C087 r2/G6/N3

**Outcome: completed.** The single counted start began at `2026-10-29T07:35:14.858650+00:00`; C087 now has two starts out of the hard limit of ten, with one start in the current N=3 review interval. No GoldenLand or DXWnd process was launched.

## Result

- Closed C087 acceptance groups 4 and 5 without changing the prior 21-name source crosswalk. A scoped `Pak.read` fault for `sdb\\user_interface.sdb` produced the native, foregrounded dialog titled **Global map preview — named refusal** with the exact required-member message. The handler published no map window/photo and preserved supported session state; the active calculated clock remained active and advanced monotonically.
- The exact original reader callable was restored. The same button and callback then published the 800×600 map. The real-Tk full-desktop captures show the raised first and reopened map windows; same-session close/reopen preserved supported state. Right movement changed `[2088, 1566]` to `[2100, 1566]`, and the actual Quit button returned cleanly.
- The dialog teardown used the observer's `wm_close_fallback`; the native dialog HWND was verified destroyed before retry. No claim that its OK button was activated.
- Finite execution pre/post hashes matched for product code, the run-local observer, `local/host.json`, and consumed resource archives/members. The observer SHA-256 is `6257f5784ec5efdd3a598fbb009a8f293d52836fba6c4d0b175d372d011ab97e`; full pins and the actual GUI state are in `runs/iteration1408-c087-map-refusal/viewer-scale2/globalmap-ui-acceptance.json`.
- Reused Iteration 1407's guarded required-source removal/restoration/fresh-reader proof only after the current `sdb.pak`, `sdb\\user_interface.sdb`, `replay/global_map.py`, and `replay/sound_map.py` identities matched. The prior intervention artifact is `runs/iteration1407-c087-globalmap-name-join/guarded-source-refusal.json`.
- Updated `replay/README.md` with the ordinary action's named refusal and successful raised-window behavior.

## Verification and limits

- The retained actual-Tk harness returned `acceptance_result: PASS`; all five phases passed, pre/post identities matched, guarded-source reuse was valid, and no callback or driver errors were recorded. First/reopened full-desktop screenshots and modal screenshots are beside the manifest.
- Focused unit tests were not rerun in this iteration; Iteration 1407 records 15 passing `tests.test_global_map` and `tests.test_dialogue` tests. This iteration's changed callback path was exercised by the actual Tk lifecycle.
- The map remains a calculated PORT_ONLY static preview. Native map-string lookup, native font/layout parity, current location, selection, routes, and transfers remain unsupported or unknown. No authoritative or legacy input was written.

**Next:** request one fresh verified `re-strategist` `@slow` review on achieved C087 r2 acceptance before starting Iteration 1409; apply its executable decision and continue the authorized full project. C087 is not yet closed, and the whole project remains incomplete.
