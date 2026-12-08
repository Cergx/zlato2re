# RE-C254 r3 review — 2026-11-16, Iteration2045

## Decision

**REVISE_APPROACH; SAME cycle/outcome, r4/G6/N3.** Original acceptance is
PARTIAL, not a completed cycle. Three COMPLETED starts2043–2045 retained;
late2043 begin disclosed, no failed/interrupted IDs. Final r3 interval1/3;
cycle3/10, seven ceiling starts remain. Baseline2042 remains; new review
baseline2045, next2046/review by2048 before2049. No reporter or REPORTS reset.

## Actual behavior and acceptance1–4

1. **PARTIAL.** D/V on_key branches now refuse old Kotar/inventory, and the
   Player key branch excludes calculated_journey_available. Old buttons and
   L13Movement remain retired. But a live parent inventory HUD path survives:
   input_play.py:4976–4998 -> _inventory_hud_action_allowed(:397–406) ->
   toggle_inventory(:4345–4367), with no journey exclusion at caller or sink.
   The ordinary observed-page launch still seeds an independent parent owner/
   quests/clock (:781–812); the HUD predicate accepts that owner. Disabled
   inventory buttons do not disable the image click binding (:5118–5119).
   Parent clock_tick(:5621–5631) also still updates/reschedules that clock.
   Old start_kotar_dialogue(:4261–4267), toggle_inventory and clock availability
   (:3349–3355) do NOT have the claimed journey-mode fail-closed guards.
   HUD bypass is the concrete remaining integration gap: one authority has not
   reached every ordinary parent caller. No new subsystem is needed.
2. **Supported at finite PORT_ONLY scope.** Retained r3 pixels show source
   refusal, L1_2 arrival3714,463, priest5224/visible568, inventory and localized
   Journal root482/child483/date. Boundary retains earned/arrival/priest-close
   five-field joins. Priest id is extracted from current List speakers output.
   Take exit parses the current emitted command. No physical/native input parity.
3. **Bounded recovery/Restart supported; original publication requirement still
   PARTIAL.** Visible reply refusal survives; fresh3354,643 Restart and Page16546
   are retained. Compose fault restores the exact real callable before raise,
   model snapshot and old PhotoImage. It occurs at render_journey_panel:5170,
   before ANY UI publication. The code then publishes image/status, destroys old
   choices and constructs new buttons sequentially (:5178–5199). This does not
   stage failure-bearing controls before install. At this closed farewell exit
   old_choices is empty (also visible in 05-refused.png), so the identity check
   does not prove preservation of offered reply widgets/callbacks. Preserve this
   useful early-preparation proof; do not claim arbitrary publication recovery.
4. **PARTIAL.** Parent reports gated Tk1/1 17.247s and narrow10/10 68.889s,
   default UI skipped; reviewer ran no game/tests/build. New r3 directory avoids
   r2 overwrite. But gate(:113–131) calls raise_panel BEFORE STOP/owner/idle
   checks; act and shot additionally raise first (:133–158). Initial mainloop
   open/lift/focus is ungated after root creation (:94–105), reply invokes at
   :197/:247 bypass gate, and capture sleeps AFTER its check. A refusal therefore
   can already have stolen focus, and not every action is guarded. Assertions
   propagate but no finally cleanup closes the UI on their failure. Reorder the
   existing gate before side effects; do not create another input driver.

## Corrections and remaining work

Treat the residual parent-effect bypass as ONE caller/lifecycle cutover, not a
new cycle per HUD/clock/render/test edge. Retire or route all exposed parent
progress readouts/mutators in journey mode, with a sink guard for old handlers;
retain unrelated resource/checkpoint modes. Use one held ordinary fitted route
after repair, including the actual parent HUD consumer and D/V/Player/clock
boundary. Do not demand a full world-state declaration, all-pairs matrix, full
suite, new frontend, new quest/edge/schema, or native debugger retry.

Original presentation and desktop-safety requirements remain part of that same
outcome: prepare failure-bearing frame/photo/offered controls before visible
replacement; preserve a reached finite failure boundary and exact restoration,
visible refusal and identical same-window retry. Pre-effect STOP/owner/idle
checks must precede root/lift/focus/action/capture; verify foreground without
stealing it before the activity check; latch refusal and clean up in finally.
Never acquire a desktop trial until that ordering is fixed.

Canonical evidence2045 says handlers fail closed and per-action gates; append
factual corrections rather than rewriting it or the report. boundary.source
remains literal test expectations (:342–351), not observed consumed-source
identities. Boundary recorded04:51:43Z/idle3301.797–3319.016; evidence's10:20Z
is not run time proof. Keep current r3 bytes; use a new run directory next time.
Direct on_key event-object calls prove callback branches, not Tk event delivery.
Inventory/Journal are text readouts; native landing/collision/timing/audio/world
save UNKNOWN. Optimization UNMEASURED; no whole milestone/project completion.

## Handoff

Archive r3 plan and pre-edit REPORTS verbatim; revision3-closure.json declares
cycle_closed:false. Finalize r4 plan/global/actions and REPORTS metadata only;
keep every canonical start/report body and prior history byte-identical. Ready
receipt LAST: reviews/transitions/RE-C254-r3-to-r4.json. Parent independently
verifies bridge role/definition/success/actual usage/nonempty result and
verify-revision, aligns factual STATE2045/sole NEXT and appends corrections,
then revise NOT activate. No closed-cycle reporter inputs. LOOP unchanged.
No user-only prerequisite; UA-C023-ATTACH optional, UA-OMO-VERSION fulfilled.
C248/C252/C253 and all earlier verdicts unchanged; STOP/mode/owner/roles unchanged.
