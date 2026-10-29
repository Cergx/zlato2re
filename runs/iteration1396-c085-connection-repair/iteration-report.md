# Iteration1396 — C085 viewer-connection repair

Outcome: PARTIAL. Start4/10, r2 interval1/3. Review gaps repaired: shared pan_camera action, full context gates, cached backing. Full suite 655 green. GUI-pixel proof and Zemfira order route remain.

## Acceptance crosswalk

1. **Overview + click-to-camera — PARTIAL.** Shared-action repair verified headlessly; context gates added; backing cached per scene. GUI pixels unclaimed (attended).
2. **Movement + Zemfira — UNMET this iteration.** No new drive; Iter1395 arrival/projection stand.
3. **Refusal/fault — PARTIAL.** Context gates widened to dialogue/presented state and competing windows; real-edge fault injection still open.

## Repairs

- `on_scene_overview_click` now routes through `movement.pan_camera(dx, dy)` (shared clamp + follow-disable policy) instead of direct assignment.
- `_overview_click_context_allowed` gates dialogue-open presentation and competing windows, plus existing walking/done gates.
- `overview_backing` caches the decoded scene image per scene object; `refresh_scene_overview` reuses it and redraws only overlays.
- Throwaway integration check: backing identity cached, click→pan_camera lands on target with follow disabled. Full suite 655 OK.

## Next

Iter1397: real-Tk or headless joined drive through the repaired path (overview open, two views, pan/follow coherence, movement arrival, Zemfira projection, refusal/fault at the shared edge), then GUI-pixel proof when unattended.
