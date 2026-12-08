<!-- re-plan {"cycle_id":"RE-C315","revision":1,"status":"active","type":"Calculated Journey stopped ground goal lifetime at explicit Take","global_milestone":"G4","baseline_iteration":2184,"review_baseline":2184,"N":3,"latest_review":"reviews/review-RE-C314-r2-close.md"} -->

# RE-C315 r1 — Keep a stopped ground goal until explicit travel commits

## Outcome and accounting

In the ordinary calculated panel, a refused **Take selected exit** must leave
the existing source ground marker usable after Stop and across a subsequent
source redraw. A successful Take discards that source goal and publishes the
playable destination. `journey_take_exit_choice` clears both `ground_goal`
slots before `prepare_journey_panel()` and does not restore them on a refused
destination photo (`replay/input_play.py:5592–5619`). The retained source
photo can still show the old marker, but the backing goal is gone: a source
redraw no longer has its inputs (`5275–5283`). This is source-inspected; bind
and reproduce the visible failure before changing product.

Baseline and review baseline 2184; N3, first 2185, review by 2187 before
2188. Hard maximum 10 unique starts, including failed/interrupted ones.
Review early when the bounded outcome is achieved, the route is materially
invalidated, protected writes become necessary or equivalent failures leave
no useful in-plan alternative. N is not a quota.

## Intended consumer acceptance

1. Reuse the calculated l1_3 Kotar farewell route with earned bracelet and
   diary; choose a real footprint-valid map ground target with an exposed
   yellow goal, observe ordinary scheduled progress, and use Stop before
   the end. Retain the stopped token, XY and visible marker patch with
   exact goal level/cell and cell-center-to-image coordinates. Use the
   live authored `tg_exit_L1_2.scr` / `L1_2_e_L1_3` selection and the
   ordinary Take button, not the scheduled Approach. Show the old failure
   with a one-shot reached destination photo refusal: source frame is
   retained but both backing goal projections disappear. A normal source
   redraw via a known Step must distinguish the absent marker from the
   old frame, not just compare object identity.
2. After the bounded fix, the same attempted Take reports refusal without
   callback escape or a new route. Keep the stopped token/no pending timer,
   original goal/selection, source XY, displayed marker and earned progress
   at the refusal. A source Step redraw must paint the same goal at its
   original cell; account for any actual step movement separately. Restore
   the reached fault callable before it raises, match that refusal in both
   builds, and retain raw before/after values for the changed contract.
3. Retry the same selected Take in the same panel, with no reselection,
   Restart or Load. It must publish one `l1_2` handoff, no retained source
   goal, and the live Priest marker. Consume its offered 5224→568 via the
   ordinary panel with the earned bracelet and checked owner, overrides,
   ordered requests and diary/rows carried across Take. No implicit handoff
   from Stop/Step and no bypass of the existing moving-route Take guard.

## Dependent work and boundaries

Reuse the existing C312 authored edge, earned route and late `PhotoImage`
fault boundary, not its incomplete focus helper. First bind the ordinary
ground/Stop/Step goal producer and display; then stage goal retirement at
the successful Take boundary and check the held consumer. One narrow
distinguishing scenario, not another publication framework or a replay of
the C312 selector/motion matrix. No C314 timing rerun, route ranking change,
native trigger/placement/occupancy claim or protected-input mutation.

PORT_ONLY. Any real Tk acquisition must check owner/STOP/control and idle
before window creation/focus, check exact foreground and unchanged operator
activity immediately after focus and before each delivery or capture, and
fail closed on mismatch or new input. Do not use unconditional focus or the
C314 selector helper as-is. Generated Tk is not physical input. When
attended, work only on background-safe source/contract evidence; a skipped
UI run is not acceptance.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION
fulfilled. Default verifies specialist execution and the ready transition,
aligns STATE, activates C315, then dispatches and acknowledges the one C314
reporter before durable begin 2185. STOP/mode/owner/roles/LOOP unchanged.
