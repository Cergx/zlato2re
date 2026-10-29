# Iteration1393 — C085 scene overview implementation

Outcome: PARTIAL. Start1/10, interval1/3. Overview + click-to-camera implemented and accepted headlessly; movement/Zemfira continuation and fault drive remain. No native minimap semantics claimed.

## Acceptance crosswalk

1. **Native-backed contract — PARTIAL.** Coordinate contract pinned to the SAME scene/viewport/camera (RL_5 1200x1062, viewport 1024x720, shared clamp); no native state claimed.
2. **Viewer reversible transition — PARTIAL.** Overview window with live camera rectangle + mover marker; click selects clamped camera via shared action. Two distinct views incl. edge clamp proven headlessly; no entity motion.
3. **Same-session movement/Zemfira — UNMET.** Not exercised this iteration.
4. **Refusal/fault coverage — PARTIAL.** Outside-overview clicks refuse without mutation; connection-only fault drive remains.

## Implementation

- `replay/scene_overview.py`: overview_geometry / clamp_camera (pan_camera semantics) / overview_click_to_camera / render_overview. Throwaway contract check passed (edge clamps, outside refusal, distinct renders).
- `replay/input_play.py`: Scene overview button (movement-only), Toplevel window with live refresh on main refresh, click-to-camera through the shared camera assignment with follow disabled, outside clicks ignored, PORT_ONLY labelling.
- Acceptance `runs/iteration1393-c085-overview/viewer-scale1/acceptance.json`: camera_before [176,294] → t1 → edge [176,342]; overview 239x212; errors []; liveness 1. Full suite 655 passed. Attended session: no screen-grab GUI proof; headless Tk only.

## Next

Iter1394: same-session movement + current-camera Zemfira continuation after overview navigation, plus connection-only fault drive and second-scale accessibility.
