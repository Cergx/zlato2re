<!-- re-plan {"cycle_id":"RE-C461","revision":1,"status":"active","type":"Constrained Journey dialogue and authored reply layout","global_milestone":"G6","baseline_iteration":2601,"review_baseline":2601,"N":3,"latest_review":"reviews/review-RE-C460.md"} -->
# RE-C461 r1 — Keep Journey dialogue and replies reachable under resize

## Outcome and accounting

Make the actual production Journey Toplevel usable at its normal 1000×990 and
a constrained 640×480 client size: select an actor, reach the dialogue, read it,
then select an authored reply using the existing visible controls. PORT_ONLY/G6.
Baseline/review baseline 2601, **N3: next 2602, review by 2604**, ten-start
ceiling. C460 is genuinely closed partial; do not reopen its physical-driver
or checkpoint-proof tails. Activation and the C460 report acknowledgement
precede a durable begin.

## Inputs

- `replay/input_play.py`: `open_journey_panel` packs a scene-sized label and
  a fixed-height status canvas before the action rows; `prepare_journey_panel`
  rebuilds the last reply frame with a fixed 760 px wrap. The C460 test
  resizes the launcher, not this Toplevel. Treat the source as a layout lead;
  the C460 desktop stills do not prove an in-client rendering defect.
- C448's accepted ordinary consumer: `runs/iteration2561-c447/gui-good.journey`
  SHA-256 `c47637f72474d2c9fbaaeb54cf0342e3f86704b235f2f671622e97a1dc281c2c`,
  `evidence/product-iteration-2564.json`, `runs/iteration2564-c448/manifest.json`.
  Open the earned post-7651 Journey through the production launcher at `l1_3`.
  Exact `L10.P540_Turbernian_Commander` opens 7644 with `[7645,7646]`; 7645
  closes and changes only L12=1→2 among committed overrides.

## Dependent checkpoints and acceptance

1. With the supported gated production Tk path, resize and measure the **actual
   Journey Toplevel**, not the launcher. Join status/overlay, actor selection,
   Go/Dismiss and offered reply controls to the live client bounds. Determine
   which controls truly clip or cannot be reached; mapping/nonzero requested
   size alone is not a pass. Retain a positive normal-size control and a
   before-repair failure if a defect is reached; repair that boundary in the
   same iteration when feasible. Do not infer actual clipping from source.
2. Keep the existing widget set and scene/marker/hit contract. Let content
   fit or be reached by ordinary scrolling, with a usable scene area and no
   controls stranded outside the client; preserve status and reply readability.
   Avoid re-rendering the scene just to reflow controls. Use the same
   production layout across sizes; no test-only geometry manager, duplicate
   choices, new dialogue semantics, or changed actor/movement/exit admission.
   Confirm the visible Open/Go/List/reply/Dismiss path and reachable existing
   path/exit/motion controls, not simultaneous full-size display of every row.
3. On the resized actual panel, drive the existing selector/Go and exact
   visible reply widget with the gated Tk consumer. Require 7644 and ordered
   7645/7646; prove each reply can be brought fully inside the client with
   its centre resolving to that widget. Activate 7645 exactly once, observe
   closed page and L12=1→2, and compare the other committed state, owner,
   ordered requests, recipient ledger and walker against the before-reply
   state. The input document remains byte-identical. Verify retire/clear of
   the former reply controls and that resize back restores normal reachability.
   Cover one known marker hit at the same image-space point before/after the
   geometry change if its container changes. Retain actual bounds, widget
   hit results, ordered actions and named state delta; a requested size,
   `session.view` alone, or an off-client `.invoke()` is not acceptance.

Use focused tests on the affected widget/action path and the existing
nonwalking held-Load guard if touched. No repeat of the timed-out broad suite.
Gated production-widget actions are not physical input. Do not run the C459/C460
Win32 driver, force focus, send OS keys/pointer, or capture the desktop. Fail
closed before creation on desktop refusal; retain the named missing check,
finish reachable work and do not accept a skip. If real geometry refutes the
layout lead entirely, retain the actual consumer result and review early
rather than redesigning a working panel. Optimization unmeasured. No new
save schema, native/captured/admitted parity or whole-game completion.

## Handoff

Default verifies and binds the completed strategist bridge run for pending
C460, verifies `reviews/transitions/RE-C460-to-RE-C461.json`, aligns STATE
at 2601 and activates. Complete and acknowledge the single C460 reporter from
`reviews/archive/RE-C460/reporter-inputs.json` before begin2602.
Review: `reviews/review-RE-C460.md`. No user action.
