# RE-C268 r1 review — lifecycle supported; repair its visible controls and acquisition

2026-11-17; factual high-water2082. Decision: **revise_approach** in SAME
C268, r1→r2/G1/N3; original baseline2081, review_baseline2082. Next2083,
review by2085 before2086; cycle1/10, nine ceiling starts remain. Preserve ONE
COMPLETED2082 start/report verbatim. This is not cycle closure or a reporter task.

## Actual behavior and original acceptance

1. **Supported PORT_ONLY.** One existing panel uses PlacedTerminalSession at
   explicit l2_2_1 origin1200,567 with admitted Zemfira. Current actor selector
   and Go reach1248,567/Page886; offered4391→4462→568 installs code0/flag1.
   Party uses live session.print_party, not a copied roster. This is not natural
   recruitment, moving companion sprites, AI/follow/formation or native parity.
2. **Supported at acquired finite scope.** Removal6645→900 empties the roster,
   result3 and retained inactive code0/flag1. Open15090 adds exactly one member,
   result2/HeroHasParty2 BEFORE reply15088; reply closes with povtor10. Offered
   4391→4443→568 changes to code1/flag1. Detached repeated_party_before/after
   preserve page886, offered keys, XY, roster/result/policy/committed, photo and
   choice IDs. Nine-stage file SHA256
   aa669a6fa01965a0c0f8b81325280ab7c2923c86e67ae2f7b533458494d3dfbb matches.
3. **Behavior supported; delivery boundary incomplete.** Test2455–2475 really
   calls _apply_party, asserts its empty/result3 return, restores the captured
   callable before raising, compares inspect/roster/result/policy/photo/choice
   IDs, then invokes identical offered900 without another gameplay action.
   Screenshot acquisition intervenes, not reselection or a state command.
   Restart clears page/policy/committed/result at1200,567, re-admits the roster;
   fresh offered892 is actually consumed, not merely displayed.

## Concrete gaps requiring revision, not a new outcome

- **Consumer-visible clipping.** input_play5858–5877 packs actor selector, Go,
  List speakers, Inventory, Recipient owners, Journal, new Party, Dismiss and
  Restart into ONE left-packed row in a1000px window. Retained05/06/07/09 cut
  Restart at the right boundary; the final control extends outside the target.
  Tests find_button(...).invoke() reaches it without proving a user can access
  the full control. New Party should not trade away existing Restart access.
  Reflow the existing rows minimally and verify actual widget/client/work-area
  rectangles plus pixels at declared display settings. No generic layout system.
- **Safety prerequisite before another desktop acquisition.** _choose_actor
  test108–134 changes combo selection, emits an event, calls panel.focus_force
  and direct Tcl focus with no fresh control/activity/foreground checks. The
  companion test calls it at2425 and2543 outside gate(). gate2337–2345 checks
  control/activity once, then lifts/focuses/updates and checks foreground only
  afterward; action/capture wrappers do not recheck activity after that focus
  sequence. _make_gated_tk guards the root, not those Toplevel operations.
  Thus the claim that this is a fully per-effect-gated path is not established
  by its environment flag or successful run. Reuse existing guards locally at
  the concrete effect sites, including window creation/selection/focus/action/
  capture, with activity refusal latched. Do not rerun until reachable effects
  have fresh applicable checks; do not build a new gate framework or repair the
  unrelated paid child under C268. No operator interruption was observed here;
  the missing checks are source facts, not a fabricated incident.
- Canonical evidence2082 observed.code0 incorrectly names CMD_ALLY_ALL_TARGET;
  retained06 shows code0 CMD_ALLY_DO_NOT_FIGHT/FLEE, retained07 shows code1
  CMD_ALLY_ALL_TARGET/unsupported. Its acceptance1 contains stray857. Parent
  appends these factual corrections to STATE/report commentary; preserve
  canonical evidence/report/raw bytes. Policy labels are not executed combat.

## Executable remaining work

Keep original acceptance1–3 and the same companion consumer. Repair the existing
control row and local safety call sites first, then one uniquely retained safe
GUI lifecycle confirms actual visible Restart/Party access, removal/reunion/
changed policy, the same reached preparation failure/immediate identical retry,
and Restart with fresh offered play. Reuse the existing test, narrow checks for
changed behavior, detached stage records and unobscured target pixels. Do not
invent a second party/session, save schema, native recruitment/AI, travel work,
all-field verifier/mutation matrix, broad suite, debugger or new driver. N3 is
an interval maximum for dependent repair→consumer work, not three required starts.

Reviewer read source, canonical evidence/reports, detached stages and five PNGs;
ran workflow status and review-owned archival/structural/hash verification only.
No runtime/tests/builds/agents/git mutation. Parent reports gated7/7 in136.643s,
narrow11 collected/6 UI skips/5 executed in29.431s; full suite unrun.
Optimization **UNMEASURED**. Concrete bottlenecks are a crowded graphical row and
incomplete acquisition gates, not missing generic infrastructure. Whole G1 and
project remain incomplete. Earlier partial verdicts, including C210/C223/C267,
are unchanged; no retrospective promotion.

No user prerequisite. UA-C023-ATTACH optional/deferred; UA-OMO-VERSION fulfilled.
LOOP/STOP/mode/owner/roles unchanged; only operator clears STOP.

## Handoff

Archives: reviews/archive/RE-C268/task-plan-r1.md and
iteration-reports-through-2082.md; global/user preimages retained alongside.
Revision disposition: reviews/archive/RE-C268/revision1-closure.json,
cycle_closed:false. Recovery: reviews/transitions/RE-C268-r1-to-r2.pre-revision.json.
Ready receipt LAST: reviews/transitions/RE-C268-r1-to-r2.json.
Parent verifies bridge exact role/definition/success/actual usage/nonempty result,
verify-revision, aligns factual STATE/NEXT, then revise NOT activate. No report
reset, closed-cycle reporter, successor cycle or additional review for this state.
Keep Iteration2082/full searchable STATE/lesson high-water; append qualifications
above. NEXT after verified revise: C268 r2/G1/N3, next2083/review by2085, same
companion integration with visible controls and safely acquired intended consumer.
Receipt does not prove specialist execution; parent verifies the bridge.
