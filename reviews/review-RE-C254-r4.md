# RE-C254 r4 review — 2026-11-16, Iteration2046

## Decision

**REVISE_APPROACH; SAME cycle/outcome, r5/G6/N3.** Four COMPLETED starts
2043–2046 retained; late2043 begin disclosed, no failed/interrupted IDs.
Final r4 interval1/3; cycle4/10, six ceiling starts remain. Baseline2042;
new review_baseline2046, next2047/review by2049 before2050. No cycle close,
REPORTS reset or reporter. No new content or subsystem is required.

**One remaining gap: the ordinary acceptance harness does not yet exercise
and safely contain the original caller/publication boundary.** Finish that
same boundary, not another product slice or a generalized fault framework.

## Actual acceptance1–4

1. **Implementation supported; caller-level verification PARTIAL.** Actual
   source now excludes journey in HUD admission (input_play.py:5000–5009),
   guards old Kotar/inventory/clock sinks (:3384–3388,4264–4266,4350–4353),
   excludes clock availability and initial/rescheduled ticks (:3350–3355,
   5637–5648). D/V/Player branches remain cut over. These are real fixes, not
   merely disabled buttons. But the complete retained test contains no HUD
   click, old sink invocation, Player-key attempt or tick observation. It
   invokes D/V and checks button absence/disabled state (:170–184). Reported
   10/10 is not evidence that these missing callers ran. Do not call all
   caller-level regression complete from source inspection alone. Inert parent
   objects need not be removed; no full-world census is required.
2. **Supported at finite PORT_ONLY scope.** Reviewer viewed current refusal,
   L1_2 arrival3714,463, priest5224 with offered exit, and localized Journal
   root482/child483/date pixels. Retained boundary has earned/arrival/priest
   five-field joins; current listing supplies priest id. Inventory/Journal
   remain text readouts. Widget invokes/direct on_key are not physical input.
3. **Restart and finite early-compose recovery supported; reached control-
   preparation proof PARTIAL.** render_journey_panel now constructs photo,
   detached choice frame and reply buttons before image/status replacement
   (:5179–5215), cleaning the staged frame on construction failure. This fixes
   the previous sequential-construction design. The acquired fault is still
   compose before PhotoImage/frame/buttons, and the exit's old choices remain
   empty (test:206–225; viewed 05-refused.png). It does not exercise the newly
   changed failure-bearing control preparation with existing offered callbacks.
   Keep this useful proof; add ONE reached finite preparation refusal with
   nonempty offered controls, exact callable restoration before raise, old
   model/photo/control/callback preservation, visible refusal and identical
   same-window retry to offered play. No arbitrary Tk publication-failure matrix.
4. **PARTIAL despite real gate improvements.** Per-action control/idle check
   now precedes panel lift/focus; replies/captures are guarded, and capture's
   wait precedes the check. However initial gate is before resource loading
   (test:25–38), while play creates root at input_play.py:1066 and calls
   root.focus_force at:5631 before fake_mainloop's fresh check (:112).
   fake_mainloop itself calls root.update at:95 first. Cleanup is registered
   only at:125, AFTER control refusal/open/update/top-count failures can occur
   (:112–117). Entry delete/insert (:243–244) bypass action gate. Thus the
   original pre-effect/terminal-refusal/failure-cleanup envelope is unfinished.
   Repair this existing test before any further desktop trial: fresh admission
   at actual root creation/activation, cleanup immediately on owned root
   creation, no ungated entry mutation, and no later action/capture after
   refusal. One deterministic pre-effect refusal/cleanup observation is enough;
   no new input driver or watcher.

## Evidence correction / operational bottleneck

The 2046 report says the retained r3 trial is fresh, not a new r4 directory.
The test still uses runs/tk-journey-r3 with exist_ok=True (:55–56). Its current
boundary is recorded05:01:23Z/idle3882.359–3899.484, replacing the r3-reviewed
04:51:43Z/idle3301.797–3319.016 boundary. This is an observed artifact overwrite,
not proof that the older trial was preserved. Do not fabricate restoration.
Preserve current bytes and use a genuinely new directory for the next trial.
boundary.source strings are expectations, not consumed-byte acquisition.
Evidence2046 recorded11:05Z is not the observed acquisition time.

Parent reports Tk1/1 17.169s and combined10/10 68.930s/default UI skip.
Reviewer ran workflow status and read-only source/diff/artifact/hash checks;
no game, debugger, research, tests, build, formatter, agents or git mutation.
Repeated optimistic evidence claims and reused output path are the bottleneck,
not a missing game subsystem. Local harness repair stays with default; do not
request another review until original finite acceptance is achieved or N due.

## Executable handoff

Archive r4 plan and pre-edit REPORTS/global/actions verbatim; disposition is
revision4-closure.json with cycle_closed:false. Preserve all four canonical
start/report bodies. R5 finishes ONE held fitted ordinary acceptance boundary:
actual HUD/key/tick callers plus one reached offered-control preparation
refusal/retry, under corrected root-to-cleanup gates in a new artifact directory.
Use narrow changed-consumer checks only, no broad suite or source census.
Append factual corrections without rewriting evidence/reports. Ready revision
receipt LAST: reviews/transitions/RE-C254-r4-to-r5.json.

Parent independently verifies bridge role/definition/success/actual usage/result
and verify-revision; align STATE Iteration2046/full history/lesson high-water,
sole NEXT r5/G6/N3 next2047/review by2049; apply revise, NOT activate.
No closed-cycle reporter inputs. C248/C252/C253 and prior verdicts unchanged.
PORT_ONLY; native input/landing/collision/timing/audio/world-save UNKNOWN;
optimization UNMEASURED; project_complete:false. No user-only prerequisite;
UA-C023-ATTACH optional, UA-OMO-VERSION fulfilled. LOOP needs no change.
STOP/mode/owner/roles/sole OMP driver unchanged; only operator clears STOP.
