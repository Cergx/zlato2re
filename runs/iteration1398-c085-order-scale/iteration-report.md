# Iteration1398 — C085 order-route and scale stage

Outcome: PARTIAL. Start6/10, r2 interval3/3. Review due now at N3. Second-scale mapping verified headlessly; Zemfira terminal tests green (29); order route and GUI pixels remain.

## Acceptance crosswalk

1. **Overview + click-to-camera — MET headlessly.** Prior 13/13 drives stand.
2. **Movement + Zemfira — PARTIAL.** Terminal suite 29 green covers entry/order/close/policy/fault paths; no same-session order drive through the viewer this iteration.
3. **Refusal/fault — PARTIAL.** Prior headless fault coverage stands; real-edge injection open.

## Second-scale coverage

- Overview click mapping is scene-coordinate based: identical target (89,171) at scales 1 and 2. Display-scale viewport geometry differs (crop 819x614 vs 409x307) but the camera action clamps through the shared scenario bounds in both cases.
- Accessibility at the second scale is mapping-level only; no Tk rendering proof at scale 2 (attended session).

## Next

Mandatory re-strategist @slow review now (N3 complete): assess evidence completeness, verification proportionality, repeated partial starts, and gameplay value. No C085 start beyond review without its executable decision.
