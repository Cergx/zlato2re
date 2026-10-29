# Iteration1395 — C085 joined acceptance drive

Outcome: PARTIAL. Start3/10, interval3/3. Review due now at N3. Joined headless acceptance 13/13: overview nav, movement arrival, Zemfira projection, refusals, fault retry. Zemfira order route and GUI pixels remain. No product regression.

## Acceptance crosswalk

1. **Overview + click-to-camera — MET headlessly.** Two distinct views incl. edge clamp (176,342); mover/follow unchanged; outside refusal; fault restore + retry.
2. **Movement + Zemfira — PARTIAL.** Adjacent-cell command (718,439)→(74,81) arrives with moving=False at destination; current-camera marker resolves. Iterative stall reports were a wrong settle assertion (destination-None), not a product defect: tests define arrival as idle-at-destination. Zemfira order route not driven.
3. **Refusal/fault — MET headlessly.** Out-of-domain and outside-overview refusals preserve full state; exact restore + same-click retry applies once.

## Verification

- `runs/iteration1395-c085-joined/viewer-scale1/acceptance.json`: 13/13, arrival (74,81), errors empty.
- Full suite pending (bg_86); tree unchanged except prior overview work (655 green twice).
- Attended session: headless only, no foreground steal, no screen-grab claim.

## Next

Mandatory re-strategist @slow review now (N3 complete): assess evidence completeness, verification proportionality, repeated partial/no-product starts, and gameplay value. No C085 start beyond review without its executable decision.
