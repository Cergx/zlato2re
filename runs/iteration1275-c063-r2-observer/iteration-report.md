# Iteration1275 — RE-C063 r2/G5 — PARTIAL/BLOCKED (foreground unattainable)

Durable begin `2026-10-27T03:46:52Z`, first r2 start (4/10 cycle).

## What was built (no tree change yet except the save_dir override)

- `configured_save_slots(save_dir=None)`: guarded project-local override proven
  at unit level — corrupted copy refuses NAMED (`slot1.sav is unreadable:
  world zlib failed`), authoritative tree byte-identical and readable.
- r2 observer draft (`acceptance.py`): real Win32 pointer clicks at live widget
  rects, real wheel scroll-into-view over the details column, foreground HWND/
  PID/TID/title capture pre/post every input, on-screen rect guards.

## Why the run is BLOCKED, not failed

The operator session is ATTENDED (Chrome foreground with active tabs, visible
in the desktop screenshot). `focus_force`/topmost cannot take foreground from
an attended session, and must not: real pointer input would land in the
operator's browser. The harness correctly REFUSED (`foreground gate refused`)
instead of clicking blindly — no input was delivered anywhere, operator work
untouched. Three attempts failed safely: off-screen click guard caught y=1225,
wheel anchor corrected to the details column, then the gate refused.

## Artifacts preserved

Attempt dirs with manifests (gate-refusal failures), debug desktop/viewer shots,
guarded-saves copy. No production change committed in this iteration
(`save_browser.py` override is working-copy only). No save writes anywhere.

## Next

Retry the r2 observer only when the session is unattended (standing
`USER_AWAY_RUNTIME_ALLOWED`), or with explicit operator clearance to take
foreground. Do NOT weaken the gate to click without foreground.
