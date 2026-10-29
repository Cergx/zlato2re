# Iteration1399 — C085 fitted-cache and context repair

Outcome: PARTIAL. Start7/10, r3 interval1/3. Fitted per-scene/size backing cache, overlay-only refresh, and widened context gates implemented; throwaway integration passed; full suite 655 green. Joined drive, order route, pixels remain.

## Acceptance crosswalk

1. **Overview + click-to-camera — PARTIAL.** Publication (Iter1398 fix) stands; fitted cache per scene/size; overlays drawn on a copy; context covers scene-changed/inventory/dialogue/competing windows.
2. **Movement + Zemfira — UNMET this iteration.** No new drive; prior arrival/projection stand.
3. **Refusal/fault — PARTIAL.** Gates widened; real-edge fault injection still open.

## Repairs

- `overview_backing(scene, overview_size)`: decoded+fitted once per scene/size, cached by (id, size).
- `render_overview(..., scene_width=)`: draws overlays on a copy of the cached fitted backing; no re-decode/resize per refresh; cache never mutated.
- `refresh_scene_overview` passes `scene_width=scene.width`; click path unchanged through shared pan_camera.
- `_overview_click_context_allowed`: adds scene_changed, inventory_visible, dialogue_page/index gates; duplicate trade_window entry removed.
- Throwaway: backing identity cached at (239,212); overlay render differs from cache; click→pan lands with follow disabled. Full suite 655 OK.

## Next

Iter1400: joined drive through the cached path (overview open, two views, movement arrival, Zemfira projection, refusal/fault at the shared edge).
