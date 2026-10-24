# Iteration1208 — RE-C053 r3/G1

Outcome: **PARTIAL**. This was the second start since review baseline1206. C053 acceptance remains unmet; the composed both-scale acceptance matrix and the interval review remain due.

At fitted real-Tk scales1 and2, the existing L1_3 route first earned diary root482/child483 dated1124/5/11 through the supported Kotar path. After closing the Journal and dialogue, an actual click on the ordinary packaged-scene travel control loaded l1_2 through `tg_exit_L1_2.scr`; the displayed entry record was L1_2_e_L1_3 at input cell(309,51), direction3. This is the existing PORT_ONLY resource-scene route, not native travel or actor creation.

The ordinary handoff invalidated the live L1_3 `game_clock`, quest registry and diary registry. The old clock timer stopped (`clock_after_id=None`); status changed to unavailable and the old visible clock button was disabled. A physical click on that stale button left the session invalidated. The retained root482/child483 records and eight-word clock snapshot were byte-for-value unchanged across handoff and the disabled-control click at both scales.

A separate fresh viewer session at each fitted scale performed the existing ordinary L1_3 initialization. It created a distinct active clock, enabled the regular clock control, and started with an empty diary and empty Journal; the old earned diary remained unchanged but was not carried into the fresh session. The supported dialogue continued through choices0x3551,0x31AD,0x31B4 to page0x52. No unsupported persistence or in-place restoration was asserted.

All four real Tk sessions (handoff and fresh recovery at both scales) exited through visible Quit; each original mainloop returned, root was destroyed, callback/error list was empty, and cursor/foreground returned to their pre-run values. The independent native-derived diary content/date oracle remained pinned. The complete manifest and screenshots are under `runs/iteration1208-c053-scene-recovery/`.

Initial harness attempts exposed observation/assertion mistakes; diagnosis is recorded in `failed-attempt-diagnostics.md`. The same route artifact names were reused on retries, so earlier session screenshots/manifests were overwritten; the report does not claim those failed artifacts were retained.

No production source or permanent tests changed. This verifies only the calculated PORT_ONLY resource scene and fresh-session behavior, not native world travel, player identity/placement, persistence, or native clock/pause parity. The final dependent composed acceptance matrix remains for Iteration1209; review is due by that start. Whole RE project and C053 acceptance remain incomplete.